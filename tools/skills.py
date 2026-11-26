#!/usr/bin/env python3
"""List, validate, or install the canonical BigBlueButton Agent Skills."""

import argparse
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
TARGETS = {
    "claude": (".claude/skills", ".claude/skills"),
    "codex": (".agents/skills", ".agents/skills"),
    "cursor": (".cursor/skills", ".cursor/skills"),
    "vscode": (".github/skills", ".copilot/skills"),
}
NAME = re.compile(r"bbb-[a-z0-9]+(?:-[a-z0-9]+)*")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def skill_catalog():
    return load_json(ROOT / "catalog.json")


def skill_files(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"Expected a real directory: {directory}")
    files = []
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Skill contains a symbolic link: {path}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"Expected a regular file: {path}")
        relative = path.relative_to(directory)
        if "__pycache__" not in relative.parts and path.suffix not in {".pyc", ".pyo"}:
            files.append(relative)
    return files


def require(condition, description):
    if not condition:
        raise ValueError(description)


def validate():
    catalog = skill_catalog()
    skills = catalog["skills"]
    releases = set(catalog["releases"])
    directories = {path.name for path in SKILLS.iterdir() if path.is_dir()}
    require(directories == skills.keys(), "Skill directories differ from the catalog")
    scenarios = {path.stem for path in (ROOT / "eval/scenarios").glob("*.json")}
    require(scenarios == skills.keys(), "Evaluation scenarios differ from the catalog")
    for name, entry in skills.items():
        require(NAME.fullmatch(name) and len(name) <= 64, f"Invalid skill name: {name}")
        require(set(entry["targets"]) == releases, f"{name}: missing release targets")
        require(all(dependency in skills and dependency != name for dependency in entry.get("requires", [])),
                f"{name}: invalid skill dependency")
        require(entry["scenario"] == f"eval/scenarios/{name}.json", f"{name}: incorrect scenario path")
        require("docs" in entry["sources"] and releases <= entry["sources"].keys(),
                f"{name}: missing docs or release source")
        for urls in entry["sources"].values():
            require(bool(urls) and all(urlparse(url).scheme == "https" and urlparse(url).netloc for url in urls),
                    f"{name}: invalid source URLs")

        directory = SKILLS / name
        files = skill_files(directory)
        require(Path("SKILL.md") in files, f"{name}: missing SKILL.md")
        for relative in (path for path in files if path.suffix == ".md"):
            path = directory / relative
            content = path.read_text(encoding="utf-8")
            if relative == Path("SKILL.md"):
                frontmatter = re.match(r"\A---\nname: ([^\n]+)\ndescription: ([^\n]+)\n---\n\n\S", content)
                require(frontmatter and frontmatter[1] == name and 0 < len(frontmatter[2].strip()) <= 1024,
                        f"{name}: invalid name or description frontmatter")
                require(len(content.splitlines()) <= 500, f"{name}: SKILL.md exceeds 500 lines")
            route_names = re.findall(r"`(bbb-[a-z0-9]+(?:-[a-z0-9]+)*)`", content)
            for route in route_names:
                if route in {"bbb-webhooks", "bbb-apps-akka", "bbb-common-web"}:
                    continue
                require(route in skills, f"{path}: unknown skill {route}")
            for link in re.findall(r"\]\(([^)]+)\)", content):
                if urlparse(link).scheme or link.startswith("#"):
                    continue
                target = (path.parent / link.split("#", 1)[0]).resolve()
                require(target.is_relative_to(directory) and target.is_file(), f"{path}: missing local link {link}")

        scenario = load_json(ROOT / f"eval/scenarios/{name}.json")
        require(scenario["id"] == name and name in scenario["skills"]
                and set(scenario["skills"]) <= skills.keys() and set(scenario["targets"]) == releases,
                f"{name}: scenario ID, skill, or release mismatch")
        for key in ("setup", "prompt", "verification"):
            require(isinstance(scenario[key], str) and scenario[key].strip(), f"{name}: missing scenario {key}")
        checks = scenario["checks"]
        require(isinstance(checks, list) and checks
                and all(isinstance(check, str) and check.strip() for check in checks), f"{name}: invalid scenario checks")
    return len(skills)


def select_skills(catalog, selected):
    names = dict.fromkeys(selected or catalog)
    pending = list(names)
    for name in pending:
        for dependency in catalog[name].get("requires", []):
            if dependency not in names:
                names[dependency] = None
                pending.append(dependency)
    return names


def install(agents, scope, root, names, dry_run):
    plan = []
    if any(path.is_symlink() for path in (root, *root.parents)):
        raise ValueError(f"Install root follows a symbolic link: {root}")
    root = root.resolve()
    for agent in agents:
        for name in names:
            source = SKILLS / name
            target = root / TARGETS[agent][scope == "user"] / name
            if target.resolve() != target or target.is_symlink():
                raise ValueError(f"Install path follows a symbolic link: {target}")
            files = skill_files(source)
            if target.exists():
                if files != skill_files(target) or any(
                    (source / path).read_bytes() != (target / path).read_bytes() for path in files
                ):
                    raise ValueError(f"Existing skill differs: {target}")
                print(f"Already current: {target}")
            else:
                # Reject non-directory ancestors during preflight, before any client is changed.
                for parent in target.parents:
                    if parent.exists() and not parent.is_dir():
                        raise ValueError(f"Expected a directory: {parent}")
                plan.append((source, target, files))
    if dry_run:
        for _, target, _ in plan:
            print(f"Would install: {target}")
        return

    created = []
    try:
        for source, target, files in plan:
            target.mkdir(parents=True, exist_ok=False)
            created.append(target)
            for path in files:
                destination = target / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / path, destination)
    except OSError:
        for target in reversed(created):
            shutil.rmtree(target)
        raise
    for target in created:
        print(f"Installed: {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    commands.add_parser("validate")
    installer = commands.add_parser("install")
    installer.add_argument("--agent", choices=[*TARGETS, "all"], required=True, action="append")
    installer.add_argument("--scope", choices=("project", "user"), default="project")
    installer.add_argument("--dest", type=Path)
    installer.add_argument("--skill", action="append")
    installer.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    try:
        if args.command == "validate":
            print(f"Validated {validate()} skills and evaluation scenarios.")
            return
        catalog = skill_catalog()["skills"]
        if args.command == "list":
            print("\n".join(catalog))
            return
        agents = TARGETS if "all" in args.agent else dict.fromkeys(args.agent)
        unknown = set(args.skill or []) - catalog.keys()
        require(not unknown, f"Unknown skills: {', '.join(sorted(unknown))}")
        names = select_skills(catalog, args.skill)
        default_root = Path.home() if args.scope == "user" else Path.cwd()
        install(agents, args.scope, args.dest or default_root, names, args.dry_run)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
