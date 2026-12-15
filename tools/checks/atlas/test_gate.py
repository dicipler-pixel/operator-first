# SCRIPT: test_gate.py
"""Exercise the Atlas CLI against isolated, temporary submission folders."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().with_name("atlas_gate.py")


class AtlasCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "submission"
        (self.folder / "src").mkdir(parents=True)
        self.record = self.folder / "atlas.json"
        (self.folder / "src/check.py").write_text(
            "assert (-2)**2 == 2**2 and -2 != 2\nprint('equal squares, different traces')\n",
            encoding="utf-8",
        )
        (self.folder / "replay.out").write_text("equal squares, different traces\n", encoding="utf-8")
        self.data = {
            "schema_version": 1,
            "id": "atlas-local-001",
            "origin": "L2 Spectrum of the local Frobenius operator",
            "destination": "L4 Census of rational points over the finite field",
            "operator": "Square the signed trace before comparing two counts.",
            "preserved": "The squared trace determines the absolute trace.",
            "lost": "The sign disappears for any nonzero trace.",
            "conditions": "Compare two opposite integer traces at the same prime.",
            "failure": "The traces 2 and -2 have identical squares but different signs.",
            "evidence": "Run python3 src/check.py to reproduce the sign collision.",
            "novelty": "Independent control for the stated loss of orientation.",
            "next_question": "Which extra observation distinguishes the two signs?",
            "grade": "measured",
            "references": ["Continuous Atlas v6, B198 (2026-11-30)"],
            "replay": "src/check.py",
            "receipt": "replay.out",
            "control": "src/check.py",
        }
        self.write()

    def write(self, **edits):
        self.record.write_text(json.dumps({**self.data, **edits}), encoding="utf-8")

    def check_cli(self, *paths, valid=False):
        run = subprocess.run(
            [sys.executable, str(CLI), *map(str, paths or (self.record,))],
            cwd=self.root, capture_output=True, text=True, timeout=10,
        )
        output = run.stdout + run.stderr
        self.assertNotIn("Traceback", output)
        if valid:
            self.assertEqual(run.returncode, 0, output)
        else:
            self.assertEqual(run.returncode, 1, output)
            self.assertTrue(output.strip(), "Rejection needs a diagnostic")

    def test_supported_grades_and_shared_control(self):
        for grade in ("proved", "exhaustively replayed", "measured", "open"):
            with self.subTest(grade=grade):
                self.write(grade=grade)
                self.check_cli(valid=True)

    def test_each_field_required(self):
        for field in self.data:
            with self.subTest(field=field):
                other = self.data.copy()
                del other[field]
                self.record.write_text(json.dumps(other), encoding="utf-8")
                self.check_cli()

    def test_invalid_values(self):
        for field, value in (
            ("schema_version", True), ("schema_version", 2), ("grade", "unproved"),
            ("grade", "measured or open"), ("operator", "   "), ("lost", "TODO"),
            ("origin", 123), ("references", []), ("references", "B198"),
            ("references", ["B198"]), ("references", ["   "]), ("references", [None]), ("id", None),
        ):
            with self.subTest(field=field, value=value):
                self.write(**{field: value})
                self.check_cli()

    def test_malformed_records(self):
        # The last duplicate is valid. A parser that silently takes it would pass.
        duplicate = '{"grade":"unproved",' + json.dumps(self.data)[1:]
        for raw in (b"{", b"[]", b"null", b"\xff", duplicate.encode()):
            with self.subTest(raw=raw[:20]):
                self.record.write_bytes(raw)
                self.check_cli()

    def test_bad_evidence_files(self):
        (self.folder / "empty").touch()
        (self.folder / "blank").write_bytes(b"   \r\n")
        (self.root / "outside").write_text("foreign evidence", encoding="utf-8")
        for field in ("replay", "receipt", "control"):
            for path in ("missing", "empty", "blank", "src", "atlas.json", "../outside",
                         "src/../replay.out", str(self.folder / "replay.out")):
                with self.subTest(field=field, path=path):
                    self.write(**{field: path})
                    self.check_cli()

    def test_receipt_must_be_separate(self):
        self.write(receipt="src/check.py")
        self.check_cli()
        self.write(control="replay.out")
        self.check_cli()

    def test_missing_record(self):
        self.check_cli(self.folder / "absent.json")

    def test_symlink_file_and_directory(self):
        try:
            (self.folder / "link").symlink_to("replay.out")
            (self.folder / "alias").symlink_to("src", target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Symlinks unavailable here: {error}")
        for path in ("link", "alias/check.py"):
            with self.subTest(path=path):
                self.write(control=path)
                self.check_cli()

    def test_mixed_batch_fails_in_either_order(self):
        bad = self.folder / "invalid.json"
        bad.write_text("{}", encoding="utf-8")
        self.check_cli(self.record, bad)
        self.check_cli(bad, self.record)


if __name__ == "__main__":
    unittest.main()
