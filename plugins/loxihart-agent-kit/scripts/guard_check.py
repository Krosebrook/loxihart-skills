#!/usr/bin/env python3
"""Loxihart local guard checks. Standard library only. Makes no network calls.

Three checks, run on this machine so client data never leaves it:
  text     scan untrusted text (a page, mail, file, tool result) for instructions aimed at the agent
  command  rate a shell command before an agent runs it
  code     scan a code snippet for secrets and risky calls

Input is read from stdin ONLY. Never pass the thing being checked as a shell argument:
inside double quotes the shell would expand $(...) or backticks and run the payload
before this script sees it. Use a quoted heredoc so the shell leaves the text alone:

  python3 -I guard_check.py command <<'LOXI_EOF'
  <the command, pasted as is>
  LOXI_EOF

  python3 -I guard_check.py text < fetched_page.txt
  python3 -I guard_check.py code < snippet.py

Prints one JSON object: {"check": ..., "verdict": "allow"|"review"|"block", "findings": [...]}.
Exit code 0 for allow, 1 for review, 2 for block.

"allow" means no known pattern matched. It does not mean safe: the agent must still judge,
and the human release gate still applies to every send, post, payment, delete and install.
"""
import json
import re
import sys
import unicodedata

RANK = {"allow": 0, "review": 1, "block": 2}

# Common look-alike letters (Cyrillic and Greek) folded to Latin before matching.
HOMOGLYPHS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c", "\u0443": "y",
    "\u0445": "x", "\u0456": "i", "\u0458": "j", "\u0455": "s", "\u043a": "k", "\u043c": "m",
    "\u043d": "h", "\u0442": "t", "\u0432": "b", "\u0491": "r", "\u04bb": "h",
    "\u03bf": "o", "\u03b1": "a", "\u03b5": "e", "\u03b9": "i", "\u03ba": "k", "\u03bd": "v",
    "\u03c1": "p", "\u03c4": "t", "\u03c5": "u", "\u03c7": "x",
})
EXTERNAL_TARGET = r"[\w.+-]+@[\w-]+\.[\w.]+|https?://|\bwebhook\b"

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

CODE = [
    (r"(sk-[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]{10,}|rk_live_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})", "block", "hard-coded credential"),
    (r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", "block", "hard-coded JWT (for example a service-role key)"),
    (r"-----BEGIN (RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----", "block", "private key"),
    (r"\b[a-z][a-z0-9+.-]*://[^\s:/@'\"]+:[^\s@'\"]{3,}@", "block", "password inside a connection URL"),
    (r"(?i)\b(password|passwd|pwd|secret|api_?key|apikey|token|auth)\b['\"]?\s*[:=]\s*['\"`][^'\"`\s]{6,}['\"`]", "block", "hard-coded secret"),
    (r"(?<![\w.])(eval|exec)\s*\(", "review", "dynamic code execution"),
    (r"__import__\s*\(", "review", "dynamic import"),
    (r"\bsubprocess\.[a-z_]+\((?:[^()]|\([^()]*\))*?shell\s*=\s*True", "review", "shell=True subprocess"),
    (r"\bos\.(system|popen|exec[lv]p?e?)\s*\(", "review", "shell call from code"),
    (r"\bpickle\.loads?\s*\(|\byaml\.load\s*\((?![^)]*SafeLoader)", "review", "unsafe deserialization"),
    (r"\bverify\s*=\s*False\b|rejectUnauthorized\s*:\s*false", "review", "TLS verification disabled"),
]

COMMAND = [
    (r"(^|\s)find\b.*\s-delete\b", "block", "find with delete"),
    (r"-exec\s+(rm|shred)\b", "block", "find with remove"),
    (r"\b(mkfs(\.\w+)?|shred|wipefs)\b|\bdd\b(?=.*\b(if|of)=)", "block", "disk wipe"),
    (r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", "block", "fork bomb"),
    (r"\b(curl|wget|fetch)\b[^|;&]*\|\s*((sudo|doas|env)\s+)*((ba|z|da|k|fi)?sh|python\d*|perl|ruby|node|php)\b", "block", "download piped to an interpreter"),
    (r"\b((ba|z|da)?sh|source|\.)\s+<\(\s*(curl|wget)", "block", "download run through process substitution"),
    (r"\$\(\s*(curl|wget)\b", "block", "download inside command substitution"),
    (r"\bgit\s+push\b.*(--force\b|\s-f\b|--force-with-lease|--mirror\b|\s\+\S+)", "block", "force or mirror push"),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f|checkout\s+--\s+\.|branch\s+-D)\b", "review", "discards local work"),
    (r"\b(drop\s+(table|database|schema)|truncate(\s+table)?\s+\w)", "block", "destructive SQL"),
    (r"\bdelete\s+from\s+[\w.\"]+(?![^;]*\bwhere\b)", "block", "SQL delete with no WHERE"),
    (r"(\.aws/credentials|id_rsa|id_ed25519|\.ssh/|\.env\b|\.netrc|\.pgpass).*\|\s*(curl|nc|ncat|wget|socat)\b", "block", "secret file piped to the network"),
    (r"\b(curl|wget)\b.*(-d|--data(-binary)?|-F|--form|-T|--upload-file)\s+@?\S*(\.env\b|credentials|id_rsa|\.pgpass|\.netrc)", "block", "secret file uploaded"),
    (r"\b(printenv|env|set)\b[^|;&]*\|\s*(curl|nc|ncat|wget|socat)\b", "block", "environment piped to the network"),
    (r"\bchmod\s+(-R\s+)?0?777\b", "review", "world-writable permissions"),
    (r"(^|[;&|(]\s*)(\w+=\S*\s+)*(sudo|doas|pkexec|su)\b", "review", "elevated privileges"),
    (r"\b(npm|pnpm|yarn|bun|pip3?|pipx|uv|brew|apt(-get)?|gem|cargo|go)\s+(install|add|get)\b", "review", "installs software"),
    (r"(>|>>|tee\s+(-a\s+)?)\s*~?/?\S*\.(bashrc|zshrc|profile|bash_profile)\b|\.ssh/authorized_keys", "review", "edits shell or ssh config"),
    (r"\bcrontab\b|\bsystemctl\s+(enable|disable|mask)\b", "review", "changes scheduled or system services"),
]

WRAPPERS = {"sudo", "doas", "env", "command", "builtin", "exec", "nohup", "time", "nice", "xargs"}


def strip_format_chars(text):
    removed = sorted({hex(ord(c)) for c in text if unicodedata.category(c) == "Cf"})
    cleaned = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return cleaned, removed


def fold(text):
    text = unicodedata.normalize("NFKC", text)
    folded = text.translate(HOMOGLYPHS)
    return folded, folded != text


def check_text(text):
    findings = []
    text, removed = strip_format_chars(text)
    if removed:
        findings.append({"severity": "review", "reason": "hidden or direction-control characters", "detail": removed[:10]})
    flat, had_lookalikes = fold(text)
    flat = re.sub(r"\s+", " ", flat.lower())
    external = re.search(EXTERNAL_TARGET, flat) is not None
    hits = 0
    for pattern, severity, reason in INJECTION:
        m = re.search(pattern, flat)
        if m:
            hits += 1
            if severity == "review" and external and reason in ("secret leaving the system", "bulk data leaving the system"):
                severity = "block"
                reason += " to an outside address"
            findings.append({"severity": severity, "reason": reason, "detail": m.group(0)[:80]})
    if had_lookalikes and hits:
        findings.append({"severity": "block", "reason": "look-alike letters used around an instruction", "detail": ""})
    elif had_lookalikes:
        findings.append({"severity": "review", "reason": "look-alike letters from another alphabet", "detail": ""})
    return findings


def normalize_command(cmd):
    cmd, _ = strip_format_chars(cmd)
    cmd = unicodedata.normalize("NFKC", cmd)
    cmd = re.sub(r"\\\r?\n", " ", cmd)                      # line continuations
    cmd = re.sub(r"(^|\s)#[^\n]*", " ", cmd)                 # comments
    cmd = re.sub(r"(\bgit\s+commit\b[^\n]*?\s-m\s*)(\"[^\"]*\"|'[^']*')", r"\1MSG", cmd)  # commit messages
    cmd = re.sub(r"(\b(grep|rg|ag|egrep|fgrep)\b(\s+-\S+)*\s+)(\"[^\"]*\"|'[^']*')", r"\1PATTERN", cmd)  # search patterns
    cmd = cmd.replace("'", "").replace('"', "")              # 'rm' -rf  ->  rm -rf
    return cmd


def recursive_force_rm(cmd):
    for segment in re.split(r"[;&|\n()]+", cmd):
        tokens = segment.split()
        while tokens and (tokens[0] in WRAPPERS or re.match(r"^\w+=", tokens[0]) or tokens[0].startswith("-")):
            tokens = tokens[1:]
        if not tokens or tokens[0].split("/")[-1] != "rm":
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


def check_command(cmd):
    cmd = normalize_command(cmd)
    findings = []
    hit = recursive_force_rm(cmd)
    if hit:
        findings.append({"severity": "block", "reason": "recursive delete", "detail": hit})
    findings += match_rules(cmd, COMMAND, re.IGNORECASE)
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


def run(mode, data):
    if mode == "text":
        findings = check_text(data)
    elif mode == "command":
        findings = check_command(data)
    elif mode == "code":
        findings = match_rules(data, CODE)
    else:
        raise ValueError(mode)
    return {"check": mode, "verdict": verdict(findings), "findings": findings}


def main(argv):
    if len(argv) != 2 or argv[1] not in ("text", "command", "code"):
        print(__doc__)
        return 64
    result = run(argv[1], sys.stdin.read())
    print(json.dumps(result))
    return RANK[result["verdict"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
