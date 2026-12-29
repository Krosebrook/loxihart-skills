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
PATH_PREFIX = r"[^\s;&|()`]{0,200}(?:\([^\s;&|()`]{0,60}\)[^\s;&|()`]{0,120}){0,3}/"

COMMAND = [
    (r"(^|\s)find\b" + SEG + r"\s-delete\b", "block", "find with delete"),
    # The path may hold $VAR or ${VAR} (find -exec $HOME/bin/rm); ( and ` stay out so the scan stays bounded.
    (r"-(exec|execdir|ok|okdir)\s+(?:" + PATH_PREFIX + r")?(rm|shred)\b", "block", "find with remove"),
    (r"-(exec|execdir|ok|okdir)\s+\$", "review", "find runs a command named by a variable"),
    (r"\b(mkfs(\.\w+)?|shred|wipefs)\b|\bdd\b(?=" + SEG + r"\b(if|of)=)", "block", "disk wipe"),
    (r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", "block", "fork bomb"),
    (r"\b(curl|wget|fetch)\b[^|;&\n]{0,400}\|\s*((sudo|doas|env)\s+)*((ba|z|da|k|fi)?sh|python\d*|perl|ruby|node|php)\b", "block", "download piped to an interpreter"),
    (r"(^|[\s;&|(])((ba|z|da)?sh|source|\.)\s+<\(\s*(curl|wget)", "block", "download run through process substitution"),
    (r"(\$\(|`)\s*(?:" + PATH_PREFIX + r")?(curl|wget)\b", "block", "download inside command substitution"),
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
    "env": {"-u", "-C", "--unset", "--chdir"},  # -S is not here: its value is the command itself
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
SHELL_DASH_C = re.compile(r"^-[A-Za-z]*c[A-Za-z]*$")
SHELL_VALUE_FLAGS = {"-o", "+o", "-O", "+O", "--rcfile", "--init-file"}
ENV_SPLIT_PREFIX = re.compile(r"^(?:--split-string(?:=|$)|-[A-BD-RT-Za-tv-z0]*S)+")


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


def mark_case_arms(cmd, depth=0):
    """Normalize `case` pattern boundaries and `;;` / `;&` / `;;&` outside quotes so multi-arm
    `case` bodies are scanned as separate statements without breaking pipelines or quotes.
    Also recurse into the quoted argument of `shell -c` or `eval` up to bounded depth."""
    out = []
    i, n = 0, len(cmd)
    case_stack = []  # entries: [state, pat_sub, in_bt] with state in {"need_in", "pattern", "body"}
    quoted_code = 0  # 0=none, 1=saw shell, 3=saw shell -c or eval
    at_cmd_start = True
    last_wrapper = ""
    expect_wrap_val = False
    expect_shell_val = False
    word_stop = " \t\r\n;|&()`<>\\'\""

    def scrub_pat(s):
        # Quoted pattern text is data: its ( and ) must not end the arm, as in 'case) in x').
        return "".join("_" if ch in ";&|()\n" else ch for ch in s)

    def scrub_pat_keep_subst(s):
        # Like scrub_pat, but $(...) and `...` inside a double-quoted pattern stay as they are,
        # so the code they run is still scanned: "case) $(id)" must not end the arm early.
        # Only a plain substitution is counted. Quotes, escapes, ${...}, backticks, comments, heredocs
        # or a case inside it can hold a ) that does not close it, as in $(printf ')') or ${v:-)},
        # so such a pattern is kept raw, as main does.
        if re.search(r"(^|[^\w-])(case|esac)([^\w-]|$)|[#\\'\"{}`]|<<", s[s.find("$("):]):
            return s
        out, j, depth, in_bt = [], 0, 0, False
        while j < len(s):
            ch = s[j]
            if ch == "\\" and j + 1 < len(s):
                out.append(s[j:j + 2])
                j += 2
                continue
            if in_bt:
                in_bt = ch != "`"
            elif ch == "`" and depth == 0:
                in_bt = True
            elif s.startswith("$(", j):
                depth += 1
                out.append("$(")
                j += 2
                continue
            elif depth:
                depth += (ch == "(") - (ch == ")")
            elif ch in ";&|()\n":
                ch = "_"
            out.append(ch)
            j += 1
        return "".join(out)

    while i < n:
        c = cmd[i]
        in_pat = bool(case_stack and case_stack[-1][0] == "pattern" and case_stack[-1][1] == 0 and not case_stack[-1][2])
        if c == "'":
            end = cmd.find("'", i + 1)
            if end == -1:
                out.append(cmd[i:])
                break
            inner = cmd[i + 1:end]
            if in_pat:
                out.append("'" + scrub_pat(inner) + "'")
            elif quoted_code == 3 and depth < 4:
                out.append("'" + mark_case_arms(inner, depth + 1) + "'")
            else:
                out.append(cmd[i:end + 1])
            if expect_wrap_val:
                expect_wrap_val = False
            elif expect_shell_val:
                expect_shell_val = False
            else:
                quoted_code = 0
                at_cmd_start = False
                last_wrapper = ""
            i = end + 1
            continue
        if c == '"':
            j = i + 1
            while j < n:
                if cmd[j] == "\\" and j + 1 < n:
                    j += 2
                elif cmd[j] == '"':
                    break
                else:
                    j += 1
            if j >= n:
                out.append(cmd[i:])
                break
            inner = cmd[i + 1:j]
            if in_pat and "$(" not in inner and "`" not in inner:
                out.append('"' + scrub_pat(inner) + '"')
            elif in_pat:
                out.append('"' + scrub_pat_keep_subst(inner) + '"')
            elif quoted_code == 3 and depth < 4:
                out.append('"' + mark_case_arms(inner, depth + 1) + '"')
            else:
                out.append(cmd[i:j + 1])
            if expect_wrap_val:
                expect_wrap_val = False
            elif expect_shell_val:
                expect_shell_val = False
            else:
                quoted_code = 0
                at_cmd_start = False
                last_wrapper = ""
            i = j + 1
            continue
        if c == "\\" and i + 1 < n:
            if in_pat and cmd[i + 1] in ";|&()":
                out.append("_")
            else:
                out.append(cmd[i:i + 2])
            quoted_code = 0
            at_cmd_start = False
            last_wrapper = ""
            expect_wrap_val = False
            expect_shell_val = False
            i += 2
            continue
        if c in " \t\r":
            out.append(c)
            i += 1
            continue
        if c == "\n":
            out.append(" " if in_pat else "\n")
            if not in_pat:
                at_cmd_start = True
            quoted_code = 0
            last_wrapper = ""
            expect_wrap_val = False
            expect_shell_val = False
            i += 1
            continue
        if case_stack and case_stack[-1][0] == "pattern":
            if c == "`":
                case_stack[-1][2] = not case_stack[-1][2]
                out.append("`")
                at_cmd_start = case_stack[-1][2]
                quoted_code = 0
                last_wrapper = ""
                expect_wrap_val = False
                expect_shell_val = False
                i += 1
                continue
            if not case_stack[-1][2]:
                if c == "$" and i + 1 < n and cmd[i + 1] == "(":
                    out.append("$(")
                    case_stack[-1][1] += 1
                    quoted_code = 0
                    at_cmd_start = True
                    last_wrapper = ""
                    expect_wrap_val = False
                    expect_shell_val = False
                    i += 2
                    continue
                if c == "(":
                    if case_stack[-1][1] > 0:
                        out.append("(")
                        case_stack[-1][1] += 1
                    else:
                        out.append(" ")
                    quoted_code = 0
                    last_wrapper = ""
                    expect_wrap_val = False
                    expect_shell_val = False
                    i += 1
                    continue
                if c == ")":
                    if case_stack[-1][1] > 0:
                        out.append(")")
                        case_stack[-1][1] -= 1
                        at_cmd_start = False
                    else:
                        out.append(") ")
                        case_stack[-1][0] = "body"
                        at_cmd_start = True
                    quoted_code = 0
                    last_wrapper = ""
                    expect_wrap_val = False
                    expect_shell_val = False
                    i += 1
                    continue
                if in_pat and c == "|":
                    out.append("_")
                    quoted_code = 0
                    i += 1
                    continue
                if in_pat and c in ";&":
                    if depth > 0:
                        out.append("_")
                        quoted_code = 0
                        i += 1
                        continue
                    case_stack.pop()
        if case_stack and case_stack[-1][0] == "need_in" and c in ";&|":
            case_stack.pop()
        if case_stack and case_stack[-1][0] == "body":
            if cmd.startswith(";;&", i):
                out.append("; case _ in ")
                case_stack[-1] = ["pattern", 0, False]
                at_cmd_start = False
                quoted_code = 0
                last_wrapper = ""
                expect_wrap_val = False
                expect_shell_val = False
                i += 3
                continue
            if cmd.startswith((";&", ";;"), i):
                out.append("; case _ in ")
                case_stack[-1] = ["pattern", 0, False]
                at_cmd_start = False
                quoted_code = 0
                last_wrapper = ""
                expect_wrap_val = False
                expect_shell_val = False
                i += 2
                continue
        if c in word_stop or (c == "$" and i + 1 < n and cmd[i + 1] == "("):
            out.append("$(" if c == "$" else c)
            at_cmd_start = c in ";&|({`$"
            quoted_code = 0
            last_wrapper = ""
            expect_wrap_val = False
            expect_shell_val = False
            i += 2 if c == "$" else 1
            continue
        j = i
        while j < n and cmd[j] not in word_stop and not (cmd[j] == "$" and j + 1 < n and cmd[j + 1] == "("):
            j += 1
        word = cmd[i:j]
        out.append(word)
        i = j
        if word == "case" and at_cmd_start:
            case_stack.append(["need_in", 0, False])
            at_cmd_start = False
            quoted_code = 0
            last_wrapper = ""
            expect_wrap_val = False
            expect_shell_val = False
        elif case_stack and case_stack[-1][0] == "need_in" and word == "in":
            case_stack[-1] = ["pattern", 0, False]
            at_cmd_start = False
            quoted_code = 0
            last_wrapper = ""
            expect_wrap_val = False
            expect_shell_val = False
        elif case_stack and case_stack[-1][0] in ("pattern", "body") and word == "esac" and (
            at_cmd_start or in_pat
        ):
            case_stack.pop()
            at_cmd_start = False
            quoted_code = 0
            last_wrapper = ""
            expect_wrap_val = False
            expect_shell_val = False
        elif expect_wrap_val:
            expect_wrap_val = False
            at_cmd_start = True
            quoted_code = 0
        elif expect_shell_val:
            expect_shell_val = False
        elif quoted_code == 1:
            if word == "--":
                quoted_code = 0
            elif word in SHELL_VALUE_FLAGS:
                expect_shell_val = True
            elif SHELL_DASH_C.match(word):
                quoted_code = 3
            elif not word.startswith(("-", "+")):
                quoted_code = 0
        elif quoted_code == 3:
            if word != "--":
                quoted_code = 0
        elif at_cmd_start and last_wrapper and word == "--":
            last_wrapper = ""
        elif at_cmd_start and last_wrapper and word.startswith("-"):
            if word in WRAPPER_VALUE_FLAGS.get(last_wrapper, set()):
                expect_wrap_val = True
        elif at_cmd_start and "=" in word and (not last_wrapper or last_wrapper in ("env", "sudo", "doas")):
            quoted_code = 0
        elif at_cmd_start:
            base = word.split("/")[-1]
            if base == "eval":
                quoted_code = 3
                last_wrapper = ""
                at_cmd_start = False
            elif base in SHELLS:
                quoted_code = 1
                last_wrapper = ""
                at_cmd_start = False
            elif base in WRAPPERS:
                last_wrapper = base
                quoted_code = 0
                at_cmd_start = True
            elif word in SHELL_KEYWORDS:
                last_wrapper = ""
                quoted_code = 0
                at_cmd_start = True
            else:
                last_wrapper = ""
                quoted_code = 0
                at_cmd_start = False
        else:
            last_wrapper = ""
            quoted_code = 0
            at_cmd_start = False
    return "".join(out)


def normalize_command(cmd):
    cmd, _ = strip_format_chars(cmd)
    cmd = unicodedata.normalize("NFKC", cmd)
    cmd = strip_continuations(cmd)                           # line continuations, quote-aware
    cmd = strip_comments(cmd)                                # comments, quote-aware
    cmd = mark_case_arms(cmd)                                # case arm closers/delimiters, quote-aware
    cmd = re.sub(r"(\bgit\s+commit\b[^\n]{0,400}?\s-m\s*)(\"(?:[^\"`$]|\$(?!\())*\"|'[^']*')", r"\1MSG", cmd)  # commit messages; "$(..)" and backticks stay visible
    cmd = re.sub(r"(\b(grep|rg|ag|egrep|fgrep)\b(\s+-\S+){0,20}\s+)(\"(?:[^\"`$]|\$(?!\())*\"|'[^']*')", r"\1PATTERN", cmd)  # search patterns; "$(..)" and backticks stay visible
    cmd = cmd.replace("'", "").replace('"', "")              # 'rm' -rf  ->  rm -rf
    cmd = re.sub(r"\\(?=[A-Za-z])", "", cmd)                 # \rm  ->  rm
    return cmd


def unwrap_tokens(tokens, start=0, strip_chars=""):
    """Remove leading wrappers (sudo, env, xargs...), their options and option values, and VAR=value.
    Walks an index and a pending LIFO stack iteratively so long runs stay linear."""
    wrapper_heads = []
    pending = []
    i, n = start, len(tokens)

    def peek():
        nonlocal i
        while True:
            if pending:
                t = pending[-1].strip(strip_chars) if strip_chars else pending[-1]
                if not t:
                    pending.pop()
                    continue
                return t
            if i < n:
                t = tokens[i].strip(strip_chars) if strip_chars else tokens[i]
                if not t:
                    i += 1
                    continue
                return t
            return None

    def pop_tok():
        nonlocal i
        if pending:
            t = pending.pop()
            return t.strip(strip_chars) if strip_chars else t
        t = tokens[i]
        i += 1
        return t.strip(strip_chars) if strip_chars else t

    while True:
        tok = peek()
        if tok is None:
            break
        head = tok.split("/")[-1]
        if head in WRAPPERS:
            pop_tok()
            wrapper_heads.append(head)
            value_flags = WRAPPER_VALUE_FLAGS.get(head, set())
            while True:
                flag = peek()
                if flag is None or not flag.startswith("-"):
                    break
                pop_tok()
                if flag == "--":
                    break
                if head == "env":
                    split_match = ENV_SPLIT_PREFIX.match(flag)
                    if split_match:
                        # env -S 'rm -rf /': the value is a command line, so keep parsing env options from it.
                        # Forms: -S CMD, -SCMD, --split-string CMD, --split-string=CMD.
                        # Stripping repeated -S / --split-string= prefixes at once keeps runs linear with no drop cap.
                        rest = flag[split_match.end():]
                        if rest:
                            parts = rest.split()
                            if parts:
                                pending.extend(reversed(parts))
                        continue
                if flag in value_flags:
                    if peek() is not None:
                        pop_tok()
            if head == "timeout":
                nxt = peek()
                if nxt is not None and re.match(r"^\d", nxt):
                    pop_tok()
        elif re.match(r"^\w+=", tok) or tok.startswith("-"):
            pop_tok()
        else:
            break
    extra = list(reversed(pending)) if pending else None
    return wrapper_heads, i, extra


def strip_wrappers(tokens):
    """Return tokens remaining after removing leading wrappers, options, and VAR=value."""
    _, next_index, extra = unwrap_tokens(tokens)
    return (extra + tokens[next_index:]) if extra else tokens[next_index:]


def shell_c_body_offset(get_tok, limit):
    """Return the token offset of the command body after `shell [opts] -c`, or None."""
    k = 1
    while k < limit:
        opt = get_tok(k)
        if not opt:
            k += 1
            continue
        if opt == "--" or not opt.startswith(("-", "+")):
            return None
        if SHELL_DASH_C.match(opt):
            return k + 1
        if opt in SHELL_VALUE_FLAGS:
            k += 2
            continue
        k += 1
    return None


def stage_scan(stage, arm=False):
    """Return (wrapper_heads, command_heads) for one stage, unwrapping wrappers, case arms,
    shell keywords, and `shell -c` prefixes in linear time."""
    words = stage.split()
    wrapper_heads = []
    command_heads = []
    i = 0
    arm_ready = arm
    while i < len(words):
        # A case arm's ) is read before the keyword check, so a pattern spelled like a keyword,
        # (case) or case), is not taken for a nested case: case case in (case) curl ... | bash.
        if arm_ready and ")" in words[i].lstrip("("):
            arm_ready = False
            rest = words[i].rsplit(")", 1)[1].strip("(){}")
            if not rest:
                i += 1
            else:
                words[i] = rest
            continue
        word = words[i].strip("(){}")
        if not word or word in SHELL_KEYWORDS:
            i += 1
            continue
        if word == "case":
            arm_ready = False
            i += 1
            seen_in = ""
            while i < len(words):
                seen_in = words[i].strip("(){}")
                i += 1
                if seen_in in ("in", "esac"):
                    break
            else:
                break
            if seen_in == "esac":
                continue
            while i < len(words):
                w = words[i]
                if w.strip("(){}") == "esac":
                    i += 1
                    break
                if ")" in w.lstrip("("):
                    arm_ready = True
                    break
                i += 1
            continue
        arm_ready = False
        heads, next_index, extra = unwrap_tokens(words, start=i, strip_chars="(){}")
        wrapper_heads.extend(heads)
        unwrapped = bool(heads) or next_index > i or bool(extra)
        if extra:
            rem_len = len(extra)
            first_token = extra[0]
        elif next_index < len(words):
            rem_len = 0
            first_token = words[next_index]
        else:
            break
        head = first_token.strip("(){}").split("/")[-1]
        if head:
            command_heads.append(head)
        if head in SHELLS:
            limit = rem_len + (len(words) - next_index)
            body_k = shell_c_body_offset(
                lambda k: (extra[k] if k < rem_len else words[next_index + (k - rem_len)]).strip("(){}"),
                limit,
            )
            if body_k is not None:
                arm_ready = False
                if body_k < rem_len:
                    tail = extra[body_k:]
                    pos = next_index - len(tail)
                    if pos > i:
                        words[pos:next_index] = tail
                        i = pos
                    else:
                        words = tail + words[next_index:]
                        i = 0
                else:
                    i = next_index + (body_k - rem_len)
                continue
        if unwrapped and (
            head == "case" or head in SHELL_KEYWORDS or ")" in first_token.lstrip("(")
        ):
            if extra:
                pos = next_index - len(extra)
                if pos > i:
                    words[pos:next_index] = extra
                    i = pos
                else:
                    words = extra + words[next_index:]
                    i = 0
            else:
                i = next_index
            continue
        break
    return wrapper_heads, command_heads


def recursive_force_rm(cmd):
    for segment in re.split(r"[;&|\n()`]+", cmd):
        words = segment.split()
        i = 0
        while i < len(words):
            _, next_index, extra = unwrap_tokens(words, start=i)
            rem_len = len(extra) if extra else 0
            if extra:
                first_token = extra[0]
            elif next_index < len(words):
                first_token = words[next_index]
            else:
                break
            head = first_token.split("/")[-1]
            if head in SHELLS:
                # bash -c '<command>': quotes are already gone, so check what follows -c as its own command.
                limit = rem_len + (len(words) - next_index)
                body_k = shell_c_body_offset(
                    lambda k: extra[k] if k < rem_len else words[next_index + (k - rem_len)],
                    limit,
                )
                if body_k is None:
                    break
                if body_k < rem_len:
                    tail = extra[body_k:]
                    pos = next_index - len(tail)
                    if pos > i:
                        words[pos:next_index] = tail
                        i = pos
                    else:
                        words = tail + words[next_index:]
                        i = 0
                else:
                    i = next_index + (body_k - rem_len)
                continue
            if head != "rm":
                break
            tail_tokens = (extra[1:] + words[next_index:]) if extra else words[next_index + 1:]
            flags = "".join(t[1:] for t in tail_tokens if re.match(r"^-[A-Za-z]+$", t))
            longs = {t for t in tail_tokens if t.startswith("--")}
            recursive = "r" in flags or "R" in flags or "--recursive" in longs
            force = "f" in flags or "--force" in longs
            if recursive and force:
                return " ".join([first_token] + tail_tokens)[:80]
            if recursive and any(t in ("/", "/*", "~", "~/", "$HOME", "*", ".") for t in tail_tokens):
                return " ".join([first_token] + tail_tokens)[:80]
            break
    return None


def pipe_to_interpreter(cmd):
    """curl ... | /bin/bash, | env -i bash, | sudo -u x sh: strip wrappers and paths from each stage."""
    cmd = cmd.replace("|&", "|")  # |& pipes stderr too; it is still a pipe
    # Two passes. The first keeps | (bash) and | { bash; } in one pipeline; <( and >( start a new one.
    # The second also starts a pipeline at every ( $( and {, so a nested
    # echo $(curl ... | /bin/bash) or then (curl ... | /bin/bash) is scanned on its own.
    for splitter in (r"\|\||&&|[<>]\(|[;&\n`]", r"\|\||&&|[<>$]?\(|[;&\n`{]"):
        for pipeline in re.split(splitter, cmd):
            seen_download = False
            for stage in pipeline.split("|"):
                _, heads = stage_scan(stage)
                if not heads:
                    continue
                if seen_download and any(INTERPRETERS.match(h) for h in heads):
                    return " | ".join(s.strip() for s in pipeline.split("|"))[:80]
                if any(h in DOWNLOADERS for h in heads):
                    seen_download = True
    return None


def eval_after_prefix(cmd):
    """eval as the command word of any segment, behind any number of VAR=value words, wrappers
    (command, sudo, env...) or keywords. The regex rule has bounded prefixes to stay fast; this
    token walk has no limit and is linear, so a long prefix cannot hide eval."""
    # Two passes, as in pipe_to_interpreter: the second keeps $( and ( inside a segment, so a case
    # whose quoted pattern holds $(...) still reaches its arm: case $v in "x $(id)") eval "$CMD".
    for splitter in (r"\|\||&&|[;&|\n`({]|\$\(", r"\|\||&&|[;&|\n`]"):
        for segment in re.split(splitter, cmd):
            wrappers, _ = stage_scan(segment)
            if "eval" in wrappers:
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
