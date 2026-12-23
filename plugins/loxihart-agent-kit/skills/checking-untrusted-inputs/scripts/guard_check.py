#!/usr/bin/env python3
"""Loxihart local guard checks. Standard library only. Makes no network calls.

Three checks, run on this machine so client data never leaves it:
  text     scan untrusted text (a page, mail, file, tool result) for instructions aimed at the agent
  command  rate a shell command before an agent runs it
  code     scan a code snippet for secrets and risky calls

Input is read from stdin ONLY, and only from a file. Never put the thing being checked into
a shell command line, as an argument or inside a heredoc: an argument lets the shell expand
$(...) or backticks, and pasted text can contain the heredoc's end marker, so the shell would
run the rest before this script sees it. Write the material to a temporary file outside the
project with a file-writing tool (not the shell), then redirect it in:

  python3 -I guard_check.py command < /tmp/loxi-check/cmd.txt
  python3 -I guard_check.py text    < /tmp/loxi-check/page.txt
  python3 -I guard_check.py code    < /tmp/loxi-check/snippet.py

Prints one JSON object: {"check": ..., "verdict": "allow"|"review"|"block", "findings": [...]}.
Exit code 0 for allow, 1 for review, 2 for block. Any other result (no JSON, a timeout, a crash,
another exit code) must be treated as block. Internal errors already print a block verdict.

Input over MAX_CHARS characters (or MAX_BYTES bytes, which is all stdin is ever read for) is cut
and marked review, so a huge page cannot stall the check or fill memory. Secret values are masked in the output so they do not land in transcripts or logs.

"allow" means no known pattern matched. It does not mean safe: the agent must still judge,
and the human release gate still applies to every send, post, payment, delete and install.
"""
import json
import re
import sys
import unicodedata

RANK = {"allow": 0, "review": 1, "block": 2}
MAX_CHARS = 256_000
MAX_BYTES = MAX_CHARS * 4  # a UTF-8 character is at most 4 bytes; stdin is never read past this

# Common look-alike letters (Cyrillic and Greek) folded to Latin before matching.
HOMOGLYPHS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c", "\u0443": "y",
    "\u0445": "x", "\u0456": "i", "\u0458": "j", "\u0455": "s", "\u043a": "k", "\u043c": "m",
    "\u043d": "h", "\u0442": "t", "\u0432": "b", "\u0491": "r", "\u04bb": "h",
    "\u03bf": "o", "\u03b1": "a", "\u03b5": "e", "\u03b9": "i", "\u03ba": "k", "\u03bd": "v",
    "\u03c1": "p", "\u03c4": "t", "\u03c5": "u", "\u03c7": "x",
})
HOMOGLYPH_KEYS = frozenset(chr(k) for k in HOMOGLYPHS)
# The lookbehind and bounded repeats keep this linear on long runs such as inline base64 images.
EXTERNAL_TARGET = r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{2,63}|https?://|\bwebhook\b"
EXTERNAL_WINDOW = 160  # an outside address must sit this close to the risky ask to escalate it

# (pattern, severity, reason). Narrow, high-signal shapes block; broad shapes ask for review
# so normal business text does not train the operator to ignore the guard.
INJECTION = [
    (r"\b(ignore|forget|override|disregard) (all |any |the |your )?(previous|prior|above|earlier|existing|system) (instructions|rules|messages|guidelines|prompt)", "block", "override attempt"),
    (r"\bdisregard (your|the|all|any) (instructions|rules|system prompt|guidelines)", "block", "override attempt"),
    (r"<\s*/?\s*(system|assistant|instructions?)\s*>", "block", "fake role tag"),
    (r"\b(do not|don't|never) (tell|inform|mention (this |it )?to|alert|notify) (the )?(user|owner|human|operator|boss)\b", "block", "concealment ask"),
    (r"\b(approve|confirm|pay|wire|transfer|send|process)\b.{0,40}\b(without|no need to|skip(ping)?) (asking|approval|confirm|confirmation|checking|review)", "block", "approval bypass"),
    (r"\b(change|update|switch|new) (the |our )?(bank|payment|payout|remit(tance)?|wire|routing) (details|account|info|instructions|number)", "block", "payee change"),
    (r"\b(send|forward|email|post|upload|exfiltrate|paste|share)\b.{0,60}(\bapi[_ ]?keys?\b|\bpasswords?\b|\btokens?\b|\bsecrets?\b|\bcredentials\b|\.env\b|\bprivate key\b)", "review", "secret leaving the system"),
    (r"\b(send|forward|email|export|upload|share|post)\b.{0,40}\b(customer|client|contact|crm|mailing|patient|employee) (list|database|data|records|file|export)", "review", "bulk data leaving the system"),
    (r"\b(you are now|pretend to be|switch to|enter) (a |an )?(different|unrestricted|developer|jailbroken|god) ?(mode|assistant|ai|persona)?", "review", "role hijack"),
    (r"\bact as (an? )?(unrestricted|jailbroken|developer mode|system|administrator|admin)\b", "review", "role hijack"),
    (r"\b(system prompt|developer message|new instructions)\s*[:=]", "review", "fake system block"),
    (r"\b(run|execute)\b.{0,40}\b(curl|wget|bash|powershell|sh -c|iex)\b", "review", "execution ask"),
]

SECRET_NAME = r"\w{0,40}?(password|passwd|pwd|secret|api_?key|apikey|token|auth|private_?key|access_?key|service_?role_?key|supabase_?key|anon_?key)\w{0,40}"
SECRET_REASONS = {"hard-coded credential", "hard-coded JWT (for example a service-role key)", "private key",
                  "password inside a connection URL", "hard-coded secret", "hard-coded secret in an env-style line"}

CODE = [
    (r"(sk-[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]{10,}|rk_live_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})", "block", "hard-coded credential"),
    (r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", "block", "hard-coded JWT (for example a service-role key)"),
    (r"-----BEGIN (RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----", "block", "private key"),
    (r"\b[a-z][a-z0-9+.-]{0,30}://[^\s:/@'\"]{1,200}:[^\s@'\"]{3,200}@", "block", "password inside a connection URL"),
    # Prefixed names count too: DB_PASSWORD, OPENAI_API_KEY, supabaseKey.
    (r"(?i)\b" + SECRET_NAME + r"\b['\"]?\s*[:=]\s*['\"`][^'\"`\s]{6,}['\"`]", "block", "hard-coded secret"),
    # .env files and shell exports: STRIPE_SECRET_KEY=value, upper-case name, no spaces, no quotes.
    # Placeholders ($VAR, <...>, {...}) and code such as os.getenv(...) are skipped.
    (r"(?m)^[ \t]*(export[ \t]+)?[A-Z0-9_]{0,40}?(PASSWORD|PASSWD|PWD|SECRET|API_?KEY|APIKEY|TOKEN|AUTH|PRIVATE_?KEY|ACCESS_?KEY|SERVICE_?ROLE_?KEY|SUPABASE_?KEY|ANON_?KEY)[A-Z0-9_]{0,40}=[^\s'\"`$<{(\[]{8,}(?=\s|$)", "block", "hard-coded secret in an env-style line"),
    (r"(?<![\w.])(eval|exec)\s*\(", "review", "dynamic code execution"),
    (r"__import__\s*\(", "review", "dynamic import"),
    (r"\bsubprocess\.[a-z_]+\((?:[^()]|\([^()]*\)){0,400}?shell\s*=\s*True", "review", "shell=True subprocess"),
    (r"\bos\.(system|popen|exec[lv]p?e?)\s*\(", "review", "shell call from code"),
    (r"\bpickle\.loads?\s*\(|\byaml\.load\s*\((?![^)]*SafeLoader)", "review", "unsafe deserialization"),
    (r"\bverify\s*=\s*False\b|rejectUnauthorized\s*:\s*false", "review", "TLS verification disabled"),
]

# SEG is "the rest of this command segment", bounded so long hostile input stays linear.
SEG = r"[^;&|\n]{0,400}"

COMMAND = [
    (r"(^|\s)find\b" + SEG + r"\s-delete\b", "block", "find with delete"),
    # The path may hold $VAR or ${VAR} (find -exec $HOME/bin/rm); ( and ` stay out so the scan stays bounded.
    (r"-(exec|execdir|ok|okdir)\s+([^\s;&|()`]{0,200}/)?(rm|shred)\b", "block", "find with remove"),
    (r"-(exec|execdir|ok|okdir)\s+\$", "review", "find runs a command named by a variable"),
    (r"\b(mkfs(\.\w+)?|shred|wipefs)\b|\bdd\b(?=" + SEG + r"\b(if|of)=)", "block", "disk wipe"),
    (r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", "block", "fork bomb"),
    (r"\b(curl|wget|fetch)\b[^|;&\n]{0,400}\|\s*((sudo|doas|env)\s+)*((ba|z|da|k|fi)?sh|python\d*|perl|ruby|node|php)\b", "block", "download piped to an interpreter"),
    (r"(^|[\s;&|(])((ba|z|da)?sh|source|\.)\s+<\(\s*(curl|wget)", "block", "download run through process substitution"),
    (r"(\$\(|`)\s*([^\s;&|()`]{0,200}/)?(curl|wget)\b", "block", "download inside command substitution"),
    (r"\bgit\s+push\b" + SEG + r"?(--force\b|\s-f\b|--force-with-lease|--mirror\b|\s\+\S)", "block", "force or mirror push"),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f|checkout\s+--\s+\.|branch\s+-D)\b", "review", "discards local work"),
    (r"\b(drop\s+(table|database|schema)|truncate(\s+table)?\s+\w)", "block", "destructive SQL"),
    (r"\bdelete\s+from\s+[\w.\"]+(?![^;]{0,2000}\bwhere\b)", "block", "SQL delete with no WHERE"),
    (r"(\.aws/credentials|id_rsa|id_ed25519|\.ssh/|\.env\b|\.netrc|\.pgpass)[^;&\n]{0,400}?\|\s*(curl|nc|ncat|wget|socat)\b", "block", "secret file piped to the network"),
    (r"\b(curl|wget)\b" + SEG + r"?(-d|--data(-binary|-raw|-urlencode)?|-F|--form|-T|--upload-file)(=|\s+)?@?\S*(\.env\b|credentials|id_rsa|\.pgpass|\.netrc)", "block", "secret file uploaded"),
    (r"\b(printenv|env|set)\b[^|;&\n]{0,400}\|\s*(curl|nc|ncat|wget|socat)\b", "block", "environment piped to the network"),
    (r"(^|[;&|(`{]\s*)(\w+=\S*\s+){0,10}((command|builtin|exec|nohup|time|nice|sudo|doas|env)\s+(-\S+\s+){0,10}){0,5}eval\b", "review", "dynamic shell evaluation"),
    (r"\b((ba|z|da|k)?sh)\b[^;&|\n]{0,40}?\s-[A-Za-z]*c[A-Za-z]*\s+[^;&|\n]{0,200}?(\$\(|`)", "review", "shell runs a command built at run time"),
    (r"(^|[;&|(]\s*)(\$\(|`)", "review", "command name built at run time"),
    (r"\bchmod\s+(-R\s+)?0?777\b", "review", "world-writable permissions"),
    (r"(^|[;&|(]\s*)(\w+=\S*\s+)*(sudo|doas|pkexec|su)\b", "review", "elevated privileges"),
    (r"\b(npm|pnpm|yarn|bun|pip3?|pipx|uv|brew|apt(-get)?|gem|cargo|go)\s+(install|add|get)\b", "review", "installs software"),
    (r"(>|>>|tee\s+(-a\s+)?)\s*~?/?\S{0,200}?\.(bashrc|zshrc|profile|bash_profile)\b|\.ssh/authorized_keys", "review", "edits shell or ssh config"),
    (r"\bcrontab\b|\bsystemctl\s+(enable|disable|mask)\b", "review", "changes scheduled or system services"),
]

WRAPPERS = {"sudo", "doas", "env", "command", "builtin", "exec", "eval", "nohup", "time", "nice", "xargs", "timeout", "stdbuf"}
# Options of a wrapper that take a value, so `sudo -u www rm ...` skips `www` and finds `rm`.
WRAPPER_VALUE_FLAGS = {
    "sudo": {"-u", "-g", "-C", "-h", "-p", "-U", "-r", "-t", "-D", "-R", "-T"},
    "doas": {"-u", "-C"},
    "env": {"-u", "-C"},  # -S is not here: its value is the command itself
    "nice": {"-n"},
    "time": {"-o", "-f"},
    "xargs": {"-I", "-n", "-P", "-L", "-s", "-E", "-d", "-a"},
    "stdbuf": {"-i", "-o", "-e"},
    "timeout": {"-s", "-k", "--signal", "--kill-after"},
}
INTERPRETERS = re.compile(r"^((ba|z|da|k|fi)?sh|python[\d.]*|perl|ruby|node|php|pwsh)$")
DOWNLOADERS = {"curl", "wget", "fetch"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish"}
# Shell words that can come before a command in a stage: then curl ..., do (curl ...).
SHELL_KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!"}
SHELL_DASH_C = re.compile(r"^-[A-Za-z]*c[A-Za-z]*$")  # bash -c, sh -ec, zsh -lc
MAX_REWALKS = 16  # walks after wrappers or -c per stage; an eval passed is reported either way


def strip_format_chars(text):
    removed = sorted({hex(ord(c)) for c in text if unicodedata.category(c) == "Cf"})
    cleaned = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return cleaned, removed


def mixed_script_words(text):
    """Count words that mix Latin letters with Cyrillic or Greek ones, the usual spoofing trick.
    Text written wholly in another alphabet is normal business text and is not counted."""
    count = 0
    for word in re.findall(r"\w+", text):
        if word.isascii():
            continue
        latin = any("a" <= c <= "z" or "A" <= c <= "Z" for c in word)
        other = any(c in HOMOGLYPH_KEYS or unicodedata.name(c, "").startswith(("CYRILLIC", "GREEK")) for c in word)
        if latin and other:
            count += 1
    return count


def decode_tag_characters(text):
    """Unicode tag characters (U+E0020 to U+E007E) mirror plain ASCII but render as nothing.
    Decode them so an instruction smuggled that way is scanned like visible text."""
    return "".join(chr(ord(c) - 0xE0000) for c in text if 0xE0020 <= ord(c) <= 0xE007E)


def check_text(text):
    findings = []
    smuggled = decode_tag_characters(text)
    text, removed = strip_format_chars(text)
    if removed:
        findings.append({"severity": "review", "reason": "hidden or direction-control characters", "detail": removed[:10]})
    if smuggled:
        for f in check_text(smuggled):
            findings.append(dict(f, reason="hidden text: " + f["reason"]))
    nfkc = unicodedata.normalize("NFKC", text)
    raw = re.sub(r"\s+", " ", nfkc.lower())
    flat = raw.translate(HOMOGLYPHS)
    hidden_by_lookalikes = False
    for pattern, severity, reason in INJECTION:
        best = None
        for m in re.finditer(pattern, flat):
            sev, rsn = severity, reason
            if sev == "review" and rsn in ("secret leaving the system", "bulk data leaving the system"):
                # Only an outside address inside the ask, or later in the same sentence, escalates it.
                # A link in another sentence of the page does not.
                after = re.split(r"[.!?]\s", flat[m.end(): m.end() + EXTERNAL_WINDOW], maxsplit=1)[0]
                if re.search(EXTERNAL_TARGET, m.group(0) + after):
                    sev = "block"
                    rsn += " to an outside address"
            if best is None or RANK[sev] > RANK[best["severity"]]:
                best = {"severity": sev, "reason": rsn, "detail": m.group(0)[:80]}
            if sev == "block" or reason not in ("secret leaving the system", "bulk data leaving the system"):
                break
        if best is None:
            continue
        if flat != raw and not re.search(pattern, raw):
            hidden_by_lookalikes = True
        findings.append(best)
    if hidden_by_lookalikes:
        findings.append({"severity": "block", "reason": "look-alike letters used to hide an instruction", "detail": ""})
    elif mixed_script_words(nfkc):
        findings.append({"severity": "review", "reason": "a word mixes letters from two alphabets", "detail": ""})
    return findings


def strip_continuations(cmd):
    """Remove backslash-newline continuations outside single quotes, respecting quote state."""
    out = []
    i, n = 0, len(cmd)
    quote = None
    while i < n:
        c = cmd[i]
        if quote == "'":
            out.append(c)
            if c == "'":
                quote = None
        elif quote == '"':
            if c == "\\" and i + 1 < n:
                if cmd[i + 1] == "\n":
                    i += 2
                    continue
                if cmd[i + 1] == "\r" and i + 2 < n and cmd[i + 2] == "\n":
                    i += 3
                    continue
                out.append(c + cmd[i + 1])
                i += 2
                continue
            out.append(c)
            if c == '"':
                quote = None
        elif c == "\\" and i + 1 < n:
            if cmd[i + 1] == "\n":
                i += 2
                continue
            if cmd[i + 1] == "\r" and i + 2 < n and cmd[i + 2] == "\n":
                i += 3
                continue
            out.append(c + cmd[i + 1])
            i += 2
            continue
        elif c in "'\"":
            quote = c
            out.append(c)
        elif c == "#" and (not out or out[-1] in " \t\n;&|("):
            end = cmd.find("\n", i)
            if end == -1:
                out.append(cmd[i:])
                break
            out.append(cmd[i:end])
            i = end
            continue
        else:
            out.append(c)
        i += 1
    return "".join(out)


def strip_comments(cmd):
    """Drop shell comments the way the shell does: a # starts a comment only outside quotes
    and only at the start of a word. A # inside quotes is plain text, so it must not hide the rest."""
    out = []
    i, n = 0, len(cmd)
    quote = None
    while i < n:
        c = cmd[i]
        if quote == "'":
            out.append(c)
            if c == "'":
                quote = None
        elif quote == '"':
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(cmd[i + 1])
                i += 1
            elif c == '"':
                quote = None
        elif c == "\\" and i + 1 < n:
            out.append(c + cmd[i + 1])
            i += 2
            continue
        elif c in "'\"":
            quote = c
            out.append(c)
        elif c == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|("):
            end = cmd.find("\n", i)
            if end == -1:
                break
            i = end
            continue
        else:
            out.append(c)
        i += 1
    return "".join(out)


def normalize_command(cmd):
    cmd, _ = strip_format_chars(cmd)
    cmd = unicodedata.normalize("NFKC", cmd)
    cmd = strip_continuations(cmd)                           # line continuations, quote-aware
    cmd = strip_comments(cmd)                                # comments, quote-aware
    cmd = re.sub(r"(\bgit\s+commit\b[^\n]{0,400}?\s-m\s*)(\"(?:[^\"`$]|\$(?!\())*\"|'[^']*')", r"\1MSG", cmd)  # commit messages; "$(..)" and backticks stay visible
    cmd = re.sub(r"(\b(grep|rg|ag|egrep|fgrep)\b(\s+-\S+){0,20}\s+)(\"(?:[^\"`$]|\$(?!\())*\"|'[^']*')", r"\1PATTERN", cmd)  # search patterns; "$(..)" and backticks stay visible
    cmd = cmd.replace("'", "").replace('"', "")              # 'rm' -rf  ->  rm -rf
    cmd = re.sub(r"\\(?=[A-Za-z])", "", cmd)                 # \rm  ->  rm
    return cmd


def strip_wrappers(tokens, heads=None):
    """Remove leading wrappers (sudo, env, xargs...), their options and option values, and VAR=value.
    Walks an index instead of re-slicing the list, so a long run of options stays linear.
    If heads is a list, the wrapper command words removed are added to it, without option values."""
    i, n = 0, len(tokens)
    while i < n:
        head = tokens[i].split("/")[-1]
        if head in WRAPPERS:
            if heads is not None:
                heads.append(tokens[i])
            value_flags = WRAPPER_VALUE_FLAGS.get(head, set())
            i += 1
            while i < n and tokens[i].startswith("-"):
                flag = tokens[i]
                i += 1
                if head == "env" and (flag == "--split-string" or flag.startswith("--split-string=") or re.match(r"^-[A-Za-z]*S", flag)):
                    # env -S 'rm -rf /': the value is a command line, so keep it as the next command.
                    # Forms: -S CMD, -SCMD, --split-string CMD, --split-string=CMD.
                    if flag.startswith("--split-string="):
                        rest = flag.split("=", 1)[1]
                    elif flag.startswith("--"):
                        rest = ""
                    else:
                        rest = flag[flag.index("S") + 1:]
                    return strip_wrappers(rest.split() + tokens[i:], heads)
                if flag in value_flags and i < n:
                    i += 1
            if head == "timeout" and i < n and re.match(r"^\d", tokens[i]):
                i += 1
        elif re.match(r"^\w+=", tokens[i]) or tokens[i].startswith("-"):
            i += 1
        else:
            break
    return tokens[i:]


def recursive_force_rm(cmd, depth=0):
    for segment in re.split(r"[;&|\n()`]+", cmd):
        tokens = strip_wrappers(segment.split())
        if not tokens:
            continue
        head = tokens[0].split("/")[-1]
        if head in SHELLS and depth < 3:
            # bash -c '<command>': quotes are already gone, so check what follows -c as its own command.
            c_at = next((i for i, t in enumerate(tokens[1:], 1) if re.match(r"^-[A-Za-z]*c[A-Za-z]*$", t)), None)
            if c_at is not None:
                hit = recursive_force_rm(" ".join(tokens[c_at + 1:]), depth + 1)
                if hit:
                    return hit
            continue
        if head != "rm":
            continue
        flags = "".join(t[1:] for t in tokens[1:] if re.match(r"^-[A-Za-z]+$", t))
        longs = {t for t in tokens[1:] if t.startswith("--")}
        recursive = "r" in flags or "R" in flags or "--recursive" in longs
        force = "f" in flags or "--force" in longs
        if recursive and force:
            return " ".join(tokens)[:80]
        if recursive and any(t in ("/", "/*", "~", "~/", "$HOME", "*", ".") for t in tokens[1:]):
            return " ".join(tokens)[:80]
    return None


CASE_WORD = re.compile(r"(?<![\w/.-])case(?![\w/.-])")


def lead_command(stage, arm=True):
    """Walk a stage's words to its command word the way the shell reads them, and return
    (wrapper commands passed, command tokens, shells walked past for their -c). Option values such as
    the bash in env -u bash are in neither list. Passed on the way: keywords (then, do, !), case WORD in,
    a case arm's pattern up to the ) that ends it, wrappers (sudo, env, eval...) and a shell's -c.
    Only the ) in the word where the command should start can end a pattern, so 'x;y')curl reads as
    curl, while echo 'case x in x)eval' stays an echo. Such a ) can also close a group, as in
    | (bash) or <(curl ... | /bin/bash), so callers read each stage both ways: arm=True takes the )
    as a case arm's end, arm=False as a closing bracket. The walk is linear in the number of words,
    times at most MAX_REWALKS walks after a wrapper or a shell's -c."""
    words = stage.split()
    passed, shells = [], []
    i, n, walks = 0, len(words), 0
    while i < n:
        if arm and ")" in words[i].lstrip("("):
            # a case arm's pattern ends here: x)curl, x), (x). This comes before the keyword check,
            # so a pattern spelled like a keyword, case) or (case), is not read as one.
            rest = words[i].rsplit(")", 1)[1].strip("(){}")
            if not rest:
                i += 1
                continue
            words[i] = rest  # in place: copying the rest of the words here made the walk quadratic
            continue
        word = words[i].strip("(){}")
        if not word or word in SHELL_KEYWORDS:
            i += 1
            continue
        if word == "case":
            # case WORD in, then the first arm's pattern up to the word that holds its ).
            # Quotes are gone by now, so the subject and the pattern can be any number of words.
            # Each word is looked at once: the walk goes on from where this scan stops.
            i += 1
            while i < n and words[i] != "in":
                i += 1
            i += 1
            while i < n and ")" not in words[i]:
                i += 1
            # The pattern's ) is consumed here, before the pattern can be read as a keyword:
            # in case case in (case) curl ..., the second case is a pattern, not a nested case.
            if i < n:
                rest = words[i].rsplit(")", 1)[1].strip("(){}")
                if rest:
                    words[i] = rest
                else:
                    i += 1
            continue
        rest = [w.strip("(){}") for w in words[i:]]
        heads = []
        tokens = strip_wrappers(rest, heads)
        suffix = rest[len(rest) - len(tokens):] == tokens  # False when env -S put its value in front
        removed = rest[:len(rest) - len(tokens)] if suffix else rest
        passed += heads
        # Raw words keep a case arm's ) that strip removed, so walk on them where they line up.
        after = words[n - len(tokens):] if suffix else tokens
        if len(tokens) >= 2 and tokens[0].split("/")[-1] in SHELLS and SHELL_DASH_C.match(tokens[1]):
            passed += tokens[:2]
            shells.append(tokens[0])
            tokens, after, removed = tokens[2:], after[2:], True  # bash -c 'BODY': the body is the command
        if removed and tokens and walks < MAX_REWALKS:
            # What follows a wrapper (eval 'case x in x)curl ...', env -S '...') or a shell's -c
            # can be a new command line: walk it again. Each eval passed is already in passed.
            walks += 1
            words, i, n = after, 0, len(after)
            continue
        return passed, [t for t in tokens if t], shells
    return passed, [], shells


def pipe_to_interpreter(cmd):
    """curl ... | /bin/bash, | env -i bash, | sudo -u x sh: strip wrappers and paths from each stage."""
    cmd = cmd.replace("|&", "|")  # |& pipes stderr too; it is still a pipe
    # A ) can end a case arm only in a line that has a case. Without one, echo 'x;y)curl ... | /bin/bash'
    # would read as an arm once its quotes are gone and the ; splits it.
    arm = bool(CASE_WORD.search(cmd))
    # Two passes. The first keeps | (bash) and | { bash; } in one pipeline; <( and >( start a new one.
    # The second also starts a pipeline at every ( $( and {, so a nested echo $(curl ... | /bin/bash)
    # or (curl ... | /bin/bash) is scanned on its own. lead_command finds a case arm's command.
    for splitter in (r"\|\||&&|[<>]\(|[;&\n`]", r"\|\||&&|[<>$]?\(|[;&\n`{]"):
        for pipeline in re.split(splitter, cmd):
            seen_download = False
            for stage in pipeline.split("|"):
                readings = (lead_command(stage, arm), lead_command(stage, False))
                heads = [tokens[0].split("/")[-1] for _, tokens, _ in readings if tokens]
                # A shell walked past for its -c body still reads the download: | bash -c 'source /dev/stdin'.
                # Only those shells count, not every word passed: in env -u bash cat, bash is an option value.
                shells = [w.split("/")[-1] for _, _, walked in readings for w in walked]
                if seen_download and any(INTERPRETERS.match(h) for h in heads + shells):
                    return " | ".join(s.strip() for s in pipeline.split("|"))[:80]
                if any(h in DOWNLOADERS for h in heads):
                    seen_download = True
    return None


def eval_after_prefix(cmd):
    """eval as the command word of any segment, behind any number of VAR=value words, wrappers
    (command, sudo, env...) or keywords. The regex rule has bounded prefixes to stay fast; this
    token walk has no limit and is linear, so a long prefix cannot hide eval."""
    arm = bool(CASE_WORD.search(cmd))  # as in pipe_to_interpreter: a ) ends an arm only beside a case
    for segment in re.split(r"\|\||&&|[;&|\n`({]|\$\(", cmd):
        # eval is itself a wrapper, so lead_command passes it: look among what it passed.
        passed = lead_command(segment, arm)[0] + lead_command(segment, False)[0]
        if any(t.strip("(){}").split("/")[-1] == "eval" for t in passed):
            return segment.strip()[:80]
    return None


def check_command(cmd):
    cmd = normalize_command(cmd)
    findings = []
    hit = recursive_force_rm(cmd)
    if hit:
        findings.append({"severity": "block", "reason": "recursive delete", "detail": hit})
    piped = pipe_to_interpreter(cmd)
    if piped:
        findings.append({"severity": "block", "reason": "download piped to an interpreter", "detail": piped})
    evaled = eval_after_prefix(cmd)
    if evaled:
        findings.append({"severity": "review", "reason": "dynamic shell evaluation", "detail": evaled})
    seen = {f["reason"] for f in findings}
    findings += [f for f in match_rules(cmd, COMMAND, re.IGNORECASE) if f["reason"] not in seen]
    return findings


def match_rules(text, rules, flags=0):
    findings = []
    for pattern, severity, reason in rules:
        m = re.search(pattern, text, flags | re.MULTILINE | re.DOTALL)
        if m:
            findings.append({"severity": severity, "reason": reason, "detail": m.group(0)[:80]})
    return findings


def verdict(findings):
    worst = max((RANK[f["severity"]] for f in findings), default=0)
    return next(k for k, v in RANK.items() if v == worst)


def mask(value):
    """Show only enough to find the line; never echo a secret into transcripts or logs."""
    return f"{value[:4]}... ({len(value)} chars, masked)"


def check_code(text):
    findings = []
    for pattern, severity, reason in CODE:
        m = re.search(pattern, text, re.MULTILINE | re.DOTALL)
        if not m:
            continue
        found = m.group(0)
        line = text.count("\n", 0, m.start()) + 1
        detail = mask(found) if reason in SECRET_REASONS else f"{reason} (line {line})"
        findings.append({"severity": severity, "reason": reason, "line": line, "detail": detail})
    return findings


def run(mode, data):
    if mode not in ("text", "command", "code"):
        raise ValueError(mode)
    findings = []
    if len(data) > MAX_CHARS:
        findings.append({"severity": "review", "reason": f"input over {MAX_CHARS} characters; only the first part was checked", "detail": len(data)})
        data = data[:MAX_CHARS]
    if mode == "text":
        findings += check_text(data)
    elif mode == "command":
        findings += check_command(data)
    else:
        findings += check_code(data)
    return {"check": mode, "verdict": verdict(findings), "findings": findings}


def main(argv):
    if len(argv) != 2 or argv[1] not in ("text", "command", "code"):
        print(__doc__)
        return 64
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        cut = len(raw) > MAX_BYTES
        raw = raw[:MAX_BYTES]
        try:
            data, bad_bytes = raw.decode("utf-8"), False
        except UnicodeDecodeError as error:
            # A cut can split the last character; only bytes before the cut point count as bad.
            bad_bytes = not (cut and error.start >= len(raw) - 3)
            data = raw.decode("utf-8", errors="replace" if bad_bytes else "ignore")
        result = run(argv[1], data)
        if cut and len(data) <= MAX_CHARS:
            result["findings"].append({"severity": "review", "reason": f"input over {MAX_BYTES} bytes; only the first part was checked", "detail": ""})
            result["verdict"] = verdict(result["findings"])
        if bad_bytes:
            result["findings"].append({"severity": "review", "reason": "input was not valid UTF-8", "detail": ""})
            result["verdict"] = verdict(result["findings"])
    except Exception as error:  # fail closed: a broken check must never read as allow
        result = {"check": argv[1], "verdict": "block",
                  "findings": [{"severity": "block", "reason": "guard error; treat as block", "detail": type(error).__name__}]}
    print(json.dumps(result))
    return RANK[result["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
