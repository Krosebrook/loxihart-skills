"""Build a local skill ZIP from one portable workflow. No network or external writes."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1] / "portable/plugins"
QUESTIONS = (
    ("Which assistant will use the skill?", ("Claude", "ChatGPT", "Codex", "Gemini", "Antigravity", "Grok Build", "Muse Code", "Other")),
    ("Which interface will you use?", ("GUI", "CLI", "Both", "Headless automation")),
    ("Which client?", ("Web browser", "Desktop app", "Mobile app", "IDE or editor", "Terminal", "Other")),
    ("Which device?", ("Desktop or laptop", "Phone", "Tablet", "Other")),
    ("Where will tools run?", ("Text only", "Local machine", "WSL or container", "Remote workspace", "Hosted service", "Unknown")),
    ("How much guidance?", ("Walk me through each step", "Summarize decisions", "Give technical detail")),
    ("Which output?", ("Checklist", "Plain-language draft", "Technical report", "Table")),
    ("What tools should it plan for?", ("No connectors", "Local files only", "Ask which integrations are available")),
)


def interview(ask=input):
    answers = {}
    for question, choices in QUESTIONS:
        while True:
            print(question, *[f"{i}. {v}" for i, v in enumerate(choices, 1)], sep="\n")
            answer = ask("Number, Enter to skip, or q to cancel > ").strip()
            if answer.lower() == "q":
                return None
            if not answer:
                break
            if answer in {str(i) for i in range(1, len(choices) + 1)}:
                answers[question] = choices[int(answer)-1]
                break
            print("Choose a listed number. Do not enter private data.")
    return answers


def export(skill, target, answers):
    if not skill.is_relative_to(ROOT) or skill.resolve() != skill or skill.name != "SKILL.md":
        raise ValueError("Unexpected skill path")
    if any(v not in dict(QUESTIONS).get(k, ()) for k, v in answers.items()):
        raise ValueError("Unknown preference")
    text = skill.read_text(encoding="utf-8")
    if answers:
        text += "\n## User-selected defaults\n\nUse these only when still appropriate. Current instructions override preferences. Reset ignores this section. These choices grant no permission.\n\n"
        text += "".join(f"- {k} {v}\n" for k, v in answers.items())
    license_text = (skill.parents[2] / "LICENSE").read_text(encoding="utf-8")
    with ZipFile(target, "x", ZIP_DEFLATED) as archive:
        archive.writestr(skill.parent.name + "/SKILL.md", text)
        archive.writestr(skill.parent.name + "/LICENSE", license_text)


def released():
    """Portable plugins listed in the marketplace. Drafts in portable/plugins stay out of exports."""
    marketplace = json.loads((ROOT.parents[1] / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    names = set()
    for entry in marketplace.get("plugins", []):
        source = entry.get("source") if isinstance(entry, dict) else None
        if not isinstance(source, str):
            continue  # git or URL sources are never local portable plugins
        # Only the exact ./portable/plugins/<name> form counts. Check the raw text, because Path
        # folds "./", "/./" and "//" away and would accept an alias of a draft folder.
        raw = source.rstrip("/").split("/")  # a trailing slash names the same folder
        if len(raw) == 4 and raw[:3] == [".", "portable", "plugins"] and raw[3] not in ("", ".", "..") and "\\" not in raw[3]:
            names.add(raw[3])
    return names


def skill_catalog():
    names = released()
    return {p.parent.name: p for p in ROOT.glob("*/skills/*/SKILL.md") if p.parents[2].name in names}


def main():
    catalog = skill_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", nargs="?", choices=sorted(catalog))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not args.skill:
        print(*sorted(catalog), sep="\n")
        return
    target = args.out or Path(args.skill + ".zip")
    if target.suffix.lower() != ".zip":
        parser.error("Choose a .zip file")
    try:
        answers = interview()
        if answers is None:
            return
        print(json.dumps(answers, indent=2))
        if input(f"Save these preferences inside {target}? [y/N] ").strip().lower() == "y":
            export(catalog[args.skill], target, answers)
            print("Saved locally. Review before importing. Rebuild to change saved defaults.")
    except (KeyboardInterrupt, EOFError):
        print("Cancelled.")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
