"""Public CLI tests. Every test owns its entire Git checkout."""

import json
import os
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "harness.py"
PY = sys.executable


class Kit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "project with spaces"
        self.root.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(
            HOME=tmp.name, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull
        )
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.runner = self.root / ".harness/run.py"
        self.result = self.root / ".git/harness-kit-result-v1.json"
        self.hook = self.root / ".git/hooks/pre-commit"
        self.settings = self.root / ".harness/checks.json"
        self.init()

    def call(self, *args, code=0):
        p = sp.run(
            args,
            env=self.env,
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def git(self, *args, **kwargs):
        return self.call("git", *args, **kwargs)

    def init(self, *args):
        return self.call(PY, "-I", SOURCE, "init", self.root, *args)

    def cli(self, *args, **kwargs):
        return self.call(PY, "-I", self.runner, *args, **kwargs)

    def test_preservation(self):
        self.assertFalse((self.root / "CLAUDE.md").exists())
        self.assertFalse(self.hook.exists())
        guide = self.root / "AGENTS.md"
        guide.write_text("existing")
        self.settings.write_text('{"custom":["true"]}')
        self.init("--agents")
        self.init("--agents")
        self.assertEqual(guide.read_text(), "existing")
        self.assertIn("resume", (self.root / "CLAUDE.md").read_text())
        self.assertEqual(json.loads(self.settings.read_text()), {"custom": ["true"]})

    def test_partial_staging(self):
        f = self.root / "two words"
        f.write_text("<<<<<<< bad\n")
        self.git("add", f)
        f.write_text("done")
        self.assertIn("merge marker", self.cli("guard", code=1))
        self.git("add", f)
        f.write_text(">>>>>>> bad\n")
        self.assertIn("1 checked", self.cli("guard"))

    def test_symlink_replaced_with_regular_file(self):
        f = self.root / "changing"
        f.symlink_to("target")
        self.git("add", "changing")
        self.git("commit", "-qm", "link")
        f.unlink()
        f.write_text("<<<<<<< branch")
        self.git("add", "changing")
        self.assertIn("merge marker", self.cli("guard", code=1))

    def test_all_and_binary(self):
        (self.root / "file").write_text("<<<<<<< branch\n")
        (self.root / "binary").write_bytes(b"\x00\n<<<<<<< branch")
        self.git("add", "file", "binary")
        self.git("commit", "-qm", "fixture")
        self.cli("guard")
        self.assertIn("1 skipped", self.cli("guard", "--all", code=1))

    def test_hook_snapshot_and_removal(self):
        self.cli("hook", "install")
        source = self.runner.read_bytes()
        self.runner.write_text("raise SystemExit(0)")
        f = self.root / "file"
        f.write_text("<<<<<<< conflict")
        self.git("add", "file")
        self.assertIn("merge marker", self.git("commit", "-qm", "blocked", code=1))
        f.write_text("fixed")
        self.git("add", "file")
        self.git("commit", "-qm", "fixed")
        self.runner.write_bytes(source)
        self.cli("hook", "remove")
        self.assertFalse(self.hook.exists())

    def test_hook_ownership(self):
        self.hook.write_text("mine")
        self.cli("hook", "install", code=1)
        self.cli("hook", "remove", code=1)
        self.assertEqual(self.hook.read_text(), "mine")
        self.git("config", "core.hooksPath", "custom")
        self.assertIn("Custom hooks", self.cli("hook", "install", code=1))

    def test_verify_requires_project_checks(self):
        self.assertIn("No project checks", self.cli("verify", code=2))
        self.assertIn("FAIL", self.cli("resume"))

    def test_add_no_shell(self):
        self.cli(
            "add",
            "unit",
            "--",
            PY,
            "-c",
            "import sys; assert sys.argv[1]=='$HOME'",
            "$HOME",
        )
        self.cli("add", "unit", "--", PY, code=1)
        self.assertIn("PASS", self.cli("verify"))
        self.assertIn("unit", self.cli("resume"))

    def test_first_failure_stops(self):
        self.cli("add", "first", "--", PY, "-c", "raise SystemExit(7)")
        self.cli("add", "next", "--", PY, "-c", "raise SystemExit(9)")
        self.cli("verify", code=7)
        self.assertEqual(json.loads(self.result.read_text())["ran"], ["first"])

    def test_command_and_output_stay_private(self):
        self.cli("check", "--", PY, "-c", "print('sentinel')")
        self.assertNotIn("sentinel", self.result.read_text())
        self.assertIn("PASS", self.cli("resume"))
        self.cli("check", "--", "no-such-executable-9876", code=1)
        self.assertIn("INCOMPLETE", self.cli("resume"))

    def test_edit_invalidates(self):
        f = self.root / "file"
        f.write_text("one")
        self.cli("check", "--", PY, "-V")
        f.write_text("two")
        self.assertIn("STALE", self.cli("resume"))
        f.write_text("one")
        self.git("add", "file")
        self.assertIn("STALE", self.cli("resume"))

    def test_changed_while_checking(self):
        self.cli(
            "check",
            "--",
            PY,
            "-c",
            "from pathlib import Path; Path('x').touch()",
            code=3,
        )
        self.assertIn("CHANGED", self.result.read_text())
        self.assertIn("STALE", self.cli("resume"))

    def test_untrusted_config_never_runs_implicitly(self):
        self.cli(
            "add",
            "side-effect",
            "--",
            PY,
            "-c",
            "from pathlib import Path; Path('x').touch()",
        )
        self.cli("resume")
        self.cli("hook", "install")
        self.git("add", ".")
        self.git("commit", "-qm", "local")
        self.assertFalse((self.root / "x").exists())

    def test_malformed_config(self):
        for data in ['{"a":["a"], "a":["b"]}', '{"a":"shell"}', "[]", "null"]:
            self.settings.write_text(data)
            self.cli("verify", code=1)

    def test_no_symlink_config(self):
        src = self.root / "external"
        src.write_text("{}")
        self.settings.unlink()
        self.settings.symlink_to(src)
        self.cli("add", "check", "--", "true", code=1)
        self.assertEqual(src.read_text(), "{}")


if __name__ == "__main__":
    unittest.main()
