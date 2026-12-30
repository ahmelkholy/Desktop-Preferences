"""Find, reuse and export project files without installing anything."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
ALIASES = json.loads((ROOT / "aliases.json").read_text(encoding="utf-8"))


def source(path):
    item = (ROOT / path).resolve()
    if ROOT not in item.parents or not item.is_file():
        raise ValueError(f"Missing or external file: {path}")
    return item


def export(name, destination):
    destination = destination.resolve()
    if destination == ROOT or ROOT in destination.parents:
        raise ValueError("Choose a new folder outside the checkout")
    folder = PROJECTS[name]["folder"]
    files = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", folder + "/"]
    ).decode("utf-8").split("\0")
    planned = {p: p for p in files if p}
    planned.update({p: target for p, target in ALIASES.items() if p.startswith(folder + "/")})
    copies = []
    for path, target in planned.items():
        relative = Path(path).relative_to(folder)
        if ".." in relative.parts:
            raise ValueError("Invalid project path")
        copies.append((source(target), destination / relative))
    if not copies:
        raise ValueError("Project is not present in this checkout")
    destination.mkdir(parents=True, exist_ok=False)
    for src, dst in copies:
        dst.parent.mkdir(parents=True, exist_ok=True)
        with src.open("rb") as reader, dst.open("xb") as writer:
            shutil.copyfileobj(reader, writer)
        shutil.copymode(src, dst)


def find(term):
    matches = {}
    for p in subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"]).decode().split("\0"):
        if p and "/" in p:
            matches[p] = []
    for alias, name in ALIASES.items():
        matches.setdefault(name, []).append(alias)
    for path, aliases in sorted(matches.items()):
        if any(term.casefold() in p.casefold() for p in [path, *aliases]):
            print(path, *aliases, sep="\n    also used at ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list")
    commands.add_parser("find").add_argument("text")
    out = commands.add_parser("export")
    out.add_argument("project", choices=sorted(PROJECTS))
    out.add_argument("destination", type=Path)
    if TOOLS:
        run = commands.add_parser("run")
        run.add_argument("tool", choices=sorted(TOOLS))
        run.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.action == "list":
        for name, spec in PROJECTS.items():
            print(f"{name:32} {spec['folder']}   {spec['purpose']}")
    elif args.action == "find":
        find(args.text)
    elif args.action == "export":
        export(args.project, args.destination)
    else:
        script = source(TOOLS[args.tool])
        return subprocess.call([sys.executable, str(script), *args.arguments], cwd=script.parent)
    return 0


TOOLS = {}
if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
