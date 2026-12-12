# SCRIPT: test_preflight.py
"""Exercise the committed-tree check in a disposable repository."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import test_gate

SCRIPT = Path(__file__).resolve().with_name("preflight.py")


class Preflight(unittest.TestCase):
    def setUp(self):
        fixture = test_gate.AtlasCLI("test_supported_grades_and_shared_control")
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        self.fixture = fixture
        self.repo = fixture.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Gate test")
        self.git("commit", "--allow-empty", "-qm", "base")
        self.git("tag", "base")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "test")

    def check(self, expected, profile="erdos"):
        run = subprocess.run([sys.executable, str(SCRIPT), profile, "base"],
                             cwd=self.repo, text=True, capture_output=True, timeout=15)
        self.assertEqual(run.returncode, expected, run.stdout+run.stderr)
        self.assertNotIn("Traceback", run.stderr)

    def packet(self, parent):
        folder = self.repo / parent / "test-result"
        folder.parent.mkdir()
        self.fixture.folder.rename(folder)
        (folder / "README.md").write_text("Grade: measured\n")
        files = [p for p in folder.rglob("*") if p.is_file()]
        (folder / "SHA256SUMS").write_text("".join(
            hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.relative_to(folder).as_posix()+"\n"
            for p in files))
        self.commit()
        return folder

    def test_committed_bytes_and_stale_hash(self):
        self.check(0)
        folder = self.packet("submissions")
        self.check(0)
        (folder / "replay.out").write_text("changed\n")
        self.check(0)  # The snapshot is unchanged.
        self.commit()
        self.check(1)

    def test_missing_record_is_not_a_legacy_exemption(self):
        folder = self.packet("submissions")
        (folder / "atlas.json").unlink()
        self.commit()
        self.check(1)
        (folder / "atlas.json").write_text(json.dumps(self.fixture.data))
        self.check(1)  # Untracked record.

    def test_symlink_is_not_evidence(self):
        folder = self.packet("research")
        self.check(0, "operator")
        (folder / "replay.out").unlink()
        (folder / "replay.out").symlink_to("README.md")
        self.commit()
        self.check(1, "operator")

    def test_paper_requires_record(self):
        folder = self.packet("papers")
        (folder / "atlas.json").unlink()
        self.commit()
        self.check(1, "operator")


if __name__ == "__main__":
    unittest.main()
