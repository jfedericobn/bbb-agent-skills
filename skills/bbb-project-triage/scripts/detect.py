#!/usr/bin/env python3
"""Report local BigBlueButton project evidence as JSON."""

import argparse
from itertools import islice
import json
from pathlib import Path
import re
import subprocess

SDK_PACKAGE = "bigbluebutton-html-plugin-sdk"
SERVER_SDK = {"4.0.4": "1.0.0-beta.3", "3.0.42": "0.0.105"}
SKIP = {"build", "dist", "node_modules", "vendor", "target"}
METADATA_LIMIT = 128 * 1024
CHILD_LIMIT = 128


def read_metadata(path):
    if path.is_symlink() or not path.is_file():
        return ""
    try:
        with path.open("rb") as source:
            data = source.read(METADATA_LIMIT + 1)
        if len(data) <= METADATA_LIMIT:
            return data.decode("utf-8")
    except (OSError, UnicodeError):
        pass
    return ""


def dependency_map(package):
    try:
        data = json.loads(read_metadata(package))
    except ValueError:
        return {}
    if not isinstance(data, dict):
        return {}
    dependencies = {}
    for key in ("dependencies", "devDependencies", "peerDependencies", "require", "require-dev"):
        values = data.get(key)
        if isinstance(values, dict):
            dependencies.update({name: value for name, value in values.items() if isinstance(value, str)})
    return dependencies


def git_ref(directory):
    if not (directory / ".git").exists():
        return None, None

    def read_ref(*args):
        try:
            result = subprocess.run(
                ["git", "-C", str(directory), *args],
                capture_output=True, text=True, timeout=2, check=False,
            )
        except (OSError, subprocess.TimeoutExpired, UnicodeError):
            return None
        if result.returncode == 0:
            return result.stdout.strip() or None
        return None

    tag = read_ref("describe", "--exact-match", "--tags", "HEAD")
    if tag and re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        return tag, tag.removeprefix("v")
    return tag or read_ref("symbolic-ref", "--short", "HEAD"), None


def real_child(root, relative):
    path = root / relative
    try:
        return path.resolve() == path
    except (OSError, RuntimeError):
        return False


def recognize(directory):
    kinds = []

    def exists(relative):
        return real_child(directory, relative) and (directory / relative).exists()

    if all(exists(marker) for marker in ("bigbluebutton-web", "bbb-apps-akka", "bigbluebutton-html5/package.json")):
        package = directory / "bigbluebutton-html5/package.json"
        kinds.append(("bigbluebutton-core", ["bigbluebutton-web", "bbb-apps-akka", "bigbluebutton-html5/package.json"],
                      dependency_map(package).get(SDK_PACKAGE)))

    package = directory / "package.json"
    dependencies = dependency_map(package)
    if SDK_PACKAGE in dependencies:
        is_core_client = directory.name == "bigbluebutton-html5" and all(
            (directory.parent / marker).is_dir() for marker in ("bigbluebutton-web", "bbb-apps-akka")
        )
        kind = "bigbluebutton-core-client" if is_core_client else "client-plugin-candidate"
        kinds.append((kind, ["package.json"], dependencies[SDK_PACKAGE]))

    if "mod_bigbluebuttonbn" in read_metadata(directory / "version.php") and exists("classes"):
        kinds.append(("moodle-bigbluebutton-activity", ["version.php", "classes"], None))

    scalelite_markers = ("Gemfile", "docs/configuration-README.md")
    if all(exists(marker) for marker in scalelite_markers):
        if "scalelite" in read_metadata(directory / scalelite_markers[1]).lower():
            kinds.append(("scalelite", list(scalelite_markers), None))

    composer = dependency_map(directory / "composer.json")
    for manifest, entries in (("package.json", dependencies), ("composer.json", composer)):
        if any(re.search(r"(?:^|[/@-])bigbluebutton(?:$|[/@-])", name, re.IGNORECASE)
               for name in entries if name != SDK_PACKAGE):
            kinds.append(("api-integration-candidate", [manifest], None))
    return kinds


def inspect(target, deployed_version=None):
    target = target.resolve(strict=True)
    if not target.is_dir():
        raise ValueError("the workspace must be a directory")

    roots = [target, *islice(target.parents, 5)]
    children = list(islice(target.iterdir(), CHILD_LIMIT + 1))
    roots.extend(sorted(
        child for child in children[:CHILD_LIMIT]
        if child.name not in SKIP and not child.name.startswith(".")
        and not child.is_symlink() and child.is_dir()
    ))
    for root in tuple(roots):
        if root == target or target in root.parents:
            for relative in ("mod/bigbluebuttonbn", "public/mod/bigbluebuttonbn"):
                path = root / relative
                if real_child(root, relative) and path.is_dir():
                    roots.append(path)

    candidates = []
    expected_sdk = SERVER_SDK.get((deployed_version or "").removeprefix("v"))
    for directory in dict.fromkeys(roots):
        kinds = recognize(directory)
        if not kinds:
            continue
        checkout_ref, version_tag = git_ref(directory)
        for kind, evidence, sdk in kinds:
            candidate = {
                "kind": kind,
                "root": str(directory),
                "evidence": evidence,
                "checkout_ref": checkout_ref,
                "source_release": version_tag if kind == "bigbluebutton-core" else None,
                "declared_sdk": sdk,
            }
            if kind == "client-plugin-candidate" and expected_sdk:
                if sdk.removeprefix("v") != expected_sdk:
                    candidate["sdk_check"] = (
                        f"Confirm the lockfile resolves to {expected_sdk} for the supplied server; "
                        f"the declared dependency is {sdk}."
                    )
            candidates.append(candidate)
    return {
        "target": str(target),
        "deployed_version": deployed_version,
        "scan_limited": len(children) > CHILD_LIMIT,
        "candidates": candidates,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("--deployed-version", help="Already established deployment version")
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.workspace, args.deployed_version), indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
