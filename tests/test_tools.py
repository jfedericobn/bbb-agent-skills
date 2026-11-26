"""Exercise filesystem behavior using disposable fixtures."""

from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "tools/skills.py"
DETECTOR = ROOT / "skills/bbb-project-triage/scripts/detect.py"

spec = importlib.util.spec_from_file_location("bbb_skills", INSTALLER)
skills = importlib.util.module_from_spec(spec)
spec.loader.exec_module(skills)


class ToolTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)

    def run_install(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, str(INSTALLER), "install", "--dest", str(self.root), *args],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def test_validate(self):
        self.assertEqual(skills.validate(), 5)

    def test_all_clients_in_both_scopes(self):
        names = skills.skill_catalog()["skills"]
        for scope in ("project", "user"):
            with self.subTest(scope=scope):
                self.run_install("--agent", "all", "--scope", scope)
                for target in skills.TARGETS.values():
                    for name in names:
                        path = self.root / target[scope == "user"] / name
                        source = skills.SKILLS / name
                        self.assertEqual(path.joinpath("SKILL.md").read_bytes(),
                                         source.joinpath("SKILL.md").read_bytes())
                        self.assertEqual(skills.skill_files(path), skills.skill_files(source))

    def test_selective_dry_run_and_repeat_install(self):
        args = ("--agent", "codex", "--skill", "bbb-router")
        preview = self.run_install(*args, "--dry-run")
        self.assertIn("Would install", preview.stdout)
        self.assertFalse((self.root / ".agents").exists())
        self.run_install(*args)
        self.assertEqual({path.name for path in (self.root / ".agents/skills").iterdir()},
                         {"bbb-router", "bbb-project-triage"})
        repeated = self.run_install(*args)
        self.assertEqual(repeated.stdout.count("Already current"), 2)

    def test_conflict_preflight_preserves_all_clients(self):
        location = self.root / ".github/skills/bbb-router"
        location.mkdir(parents=True)
        (location / "SKILL.md").write_text("Local content")
        self.run_install("--agent", "all", success=False)
        self.assertFalse((self.root / ".claude").exists())
        self.assertEqual((location / "SKILL.md").read_text(), "Local content")

    def test_symlink_is_rejected(self):
        (self.root / ".agents").symlink_to(self.root / "other", target_is_directory=True)
        self.run_install("--agent", "codex", success=False)
        self.assertFalse((self.root / "other").exists())

    def test_install_failure_removes_created_skills(self):
        from unittest.mock import patch

        with redirect_stdout(io.StringIO()), patch.object(skills.shutil, "copyfile", side_effect=OSError):
            with self.assertRaises(OSError):
                skills.install(["codex"], "project", self.root, ["bbb-router"], dry_run=False)
        self.assertFalse((self.root / ".agents/skills/bbb-router").exists())

    def test_detector_mixed_checkout_and_supplied_target(self):
        core = self.root / "bbb"
        for directory in ("bigbluebutton-web", "bbb-apps-akka", "bigbluebutton-html5"):
            (core / directory).mkdir(parents=True)
        (core / "bigbluebutton-html5/package.json").write_text(json.dumps({
            "dependencies": {"bigbluebutton-html-plugin-sdk": "v1.0.0-beta.3"}
        }))
        subprocess.run(["git", "init", "-q", str(core)], check=True)
        subprocess.run([
            "git", "-C", str(core), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
            "commit", "--quiet", "--allow-empty", "-m", "Fixture",
        ], check=True)
        subprocess.run(["git", "-C", str(core), "-c", "tag.gpgSign=false", "tag", "v4.0.4"], check=True)

        plugin = self.root / "plugin"
        plugin.mkdir()
        (plugin / "package.json").write_text(json.dumps({
            "dependencies": {"bigbluebutton-html-plugin-sdk": "0.0.105"}
        }))
        for prefix in ("moodle45/mod", "moodle53/public/mod"):
            module = self.root / prefix / "bigbluebuttonbn"
            (module / "classes").mkdir(parents=True)
            (module / "version.php").write_text("<?php $plugin->component = 'mod_bigbluebuttonbn';")
        unrelated = self.root / "unrelated"
        unrelated.mkdir()
        (unrelated / "package.json").write_text("[]")
        integration = self.root / "integration"
        integration.mkdir()
        (integration / "composer.json").write_text(json.dumps({"require": {"example/bigbluebutton-api": "^1"}}))

        def detect(*args):
            result = subprocess.run(
                [sys.executable, str(DETECTOR), str(self.root), *args],
                check=True, text=True, capture_output=True,
            )
            return json.loads(result.stdout)

        report = detect()
        self.assertIsNone(report["deployed_version"])
        self.assertEqual(len(report["candidates"]), 5)
        candidates = {candidate["kind"]: candidate for candidate in report["candidates"]}
        self.assertEqual(candidates["bigbluebutton-core"]["source_release"], "4.0.4")
        self.assertNotIn("sdk_check", candidates["client-plugin-candidate"])
        supplied = detect("--deployed-version", "4.0.4")
        detected_plugin = next(item for item in supplied["candidates"] if item["kind"] == "client-plugin-candidate")
        self.assertIn("1.0.0-beta.3", detected_plugin["sdk_check"])


if __name__ == "__main__":
    unittest.main()
