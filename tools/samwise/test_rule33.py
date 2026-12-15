"""Portable synthetic fixtures. No credentials, network or project imports."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check_rule33 as gate


def code(body="print(42)"):
    return ("# SPDX-FileCopyrightText: Jeromie Beasley\n"
            "# SPDX-License-Identifier: MIT\n" + body + "\n")


class Rule33(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.repo = Path(d.name) / "candidate"
        self.repo.mkdir()
        self.pins = Path(d.name) / "trusted.json"
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.policy = copy.deepcopy(gate.POLICY)
        self.policy["source"] = "fixture only"
        for path in self.policy["sha256"]:
            text = "synthetic fixture for " + path
            if path == "README.md":
                text = ("# Test\n\n## Licensing and citation\n[x](LICENSE) "
                        "[x](LICENSES/MIT.txt) [x](LICENSES/CC-BY-4.0.md) [x](CITATION.cff)\n")
            if path == "CITATION.cff":
                text = ('authors:\n  - family-names: "Beasley"\n    given-names: "Jeromie"\n'
                        'license:\n  - MIT\n  - CC-BY-4.0\n')
            self.write(path, text)
            self.policy["sha256"][path] = gate.sha(gate.metadata(path, text.encode()))
        self.write("old.py", "# Copyright another source\n")
        self.base = self.commit()

    def git(self, *args):
        return gate.git(self.repo, *args)

    def write(self, path, data):
        target = self.repo / path
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(data.encode() if isinstance(data, str) else data)

    def commit(self):
        self.git("add", "-A")
        self.git("-c", "commit.gpgSign=false", "commit", "-qm", "fixture")
        return gate.resolve(self.repo, "HEAD")

    def check(self, *paths):
        self.pins.write_text(json.dumps(self.policy))
        c = subprocess.run([sys.executable, gate.__file__, "--repo", str(self.repo),
                            "--base", self.base, "--policy", str(self.pins)],
                           capture_output=True, text=True)
        self.assertEqual(c.returncode, int(bool(paths)), c.stdout + c.stderr)
        report = json.loads(c.stdout)
        self.assertEqual(report["rule"], 33)
        self.assertEqual(report["status"], "FAIL" if paths else "PASS")
        self.assertEqual({p for p, _ in report["errors"]}, set(paths))

    def test_cli_error_rule(self):
        c = subprocess.run([sys.executable, gate.__file__, "--repo", str(self.repo),
                            "--head", "noSuchRevision"], capture_output=True, text=True)
        self.assertEqual(c.returncode, 2, c.stdout + c.stderr)
        report = json.loads(c.stdout)
        self.assertEqual(report["rule"], 33)
        self.assertEqual(report["status"], "ERROR")

    def test_accepted(self):
        self.write("result.py", code())
        self.write("paper.md", code("new paper").replace("MIT", "CC-BY-4.0").replace("# ", ""))
        self.commit()
        self.write("LICENSE", "")
        self.check()  # working directory edits are ignored

    def test_missing(self):
        for path in self.policy["sha256"]:
            (self.repo / path).unlink()
        self.commit()
        self.check(*self.policy["sha256"])

    def test_empty_or_tampered(self):
        for path in self.policy["sha256"]:
            self.write(path, " \n" if path == "LICENSE" else "MIT / CC-BY-4.0 never granted")
        self.commit()
        self.check(*self.policy["sha256"])

    def test_symlink(self):
        self.git("update-index", "--add", "--cacheinfo", "120000",
                 self.git("hash-object", "-w", "LICENSE").decode().strip(), "LICENSE")
        self.git("-c", "commit.gpgSign=false", "commit", "-qm", "link")
        self.check("LICENSE")

    def test_ambiguous(self):
        failures = {"new.py": "print('unlabeled')", "vendor/dep.py": code(),
                    "article.md": code(), "bad.py": code("# SPDX-License-Identifier: GPL-3.0"),
                    "data.csv": "value", "old.py": code(), "sample.py": code("# Adapted from X"),
                    "empty.py": "", "image.py": b"\0\0", "huge.py": "x"*(gate.LIMIT+1)}
        for path, data in failures.items():
            self.write(path, data)
        self.commit()
        self.check(*failures)

    def test_metadata_author(self):
        p = self.repo / "CITATION.cff"
        self.write("CITATION.cff", p.read_text().replace("Jeromie", "Jeromie N."))
        self.commit()
        self.check("CITATION.cff")

    def test_prior_metadata(self):
        p = self.repo / "README.md"
        self.write("README.md", "All rights reserved\n" + p.read_text())
        self.commit()
        self.check("README.md")

    def test_deletion(self):
        (self.repo / "old.py").unlink()
        self.commit()
        self.check("old.py")

    def test_review_by_digest(self):
        self.policy["reviewed"]["vendor/input.csv"] = {
            "sha256": gate.sha(b"x"), "terms": "external terms",
            "evidence": "https://example.invalid/receipt/1"}
        self.write("vendor/input.csv", "x")
        self.commit()
        self.check()
        self.write("vendor/input.csv", "y")
        self.write("vendor/other.csv", "x")
        self.commit()
        self.check("vendor/input.csv", "vendor/other.csv")

    def test_bad_policy(self):
        for value in ('{}', '{"source": "a", "source":"b"}', '[]'):
            self.pins.write_text(value)
            with self.assertRaises(ValueError):
                gate.load_policy(self.pins)

    def test_invalid_commit(self):
        with self.assertRaises(ValueError):
            gate.check(self.repo, "noSuchRevision", self.base, self.policy)


if __name__ == "__main__":
    unittest.main()
