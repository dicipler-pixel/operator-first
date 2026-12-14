# SCRIPT: test_policy.py
"""Policy tests for the v1.1 preflight: grade, identity, legacy folders, migration entries, shallow paths.

Each test builds a throwaway repository, so nothing here depends on the state of the checkout.
"""
import datetime
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("preflight.py")
TODAY = datetime.date.today()

RECORD = {
    "schema_version": 1, "id": "policy-v1", "origin": "a named origin",
    "destination": "a named destination", "operator": "a named operation",
    "preserved": "what survives", "lost": "what is lost", "conditions": "the conditions",
    "failure": "the falsifier", "evidence": "run python3 replay.py", "grade": "measured",
    "references": ["Atlas v6 B198 (2026-11-30)"], "novelty": "no novelty claimed",
    "next_question": "what next", "replay": "replay.py", "receipt": "replay.out",
    "control": "replay.py",
}


class Repo:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir(parents=True)
        self.n = 0
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")
        (self.root / "submissions" / "legacy").mkdir(parents=True)
        (self.root / "submissions" / "legacy" / "note.txt").write_text("x\n")
        import hashlib as _h
        (self.root / "submissions" / "legacy" / "SHA256SUMS").write_text(
            _h.sha256(b"x\n").hexdigest() + "  note.txt\n")
        (self.root / "tools" / "checks" / "atlas").mkdir(parents=True)
        (self.root / "tools" / "checks" / "atlas" / "migrations.json").write_text(json.dumps({"entries": []}))
        (self.root / "submissions" / "README.md").write_text("# Submissions\n")
        self.git("add", "-A"); self.git("commit", "-qm", "base"); self.git("tag", "b0")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True, text=True)

    def packet(self, name="p1", record=None, readme="Grade: measured\n", manifest=True):
        folder = self.root / "submissions" / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "replay.py").write_text("# SCRIPT: replay.py\nprint(8, 4)\n")
        (folder / "replay.out").write_text("8 4\n")
        (folder / "atlas.json").write_text(json.dumps(record or RECORD))
        (folder / "README.md").write_text(readme)
        if manifest:
            import hashlib
            rows = [hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(folder).as_posix()
                    for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
            (folder / "SHA256SUMS").write_text("\n".join(rows) + "\n")
        return folder

    def entry_commit(self, path, tree, days=30):
        (self.root / "tools/checks/atlas/migrations.json").write_text(json.dumps({"entries": [{
            "path": path, "reviewed_tree": tree,
            "expires": str(TODAY + datetime.timedelta(days=days)),
            "reviewer": "a named reviewer", "reviewed_on": str(TODAY)}]}))
        self.commit()
        return self.git("rev-parse", "HEAD").stdout.strip()

    def commit(self, tag=None):
        # a counter in the message keeps two otherwise identical commits from hashing the same
        self.n += 1
        self.git("add", "-A"); self.git("commit", "-qm", f"case {self.n}")
        if tag: self.git("tag", "-f", tag)

    def run(self, base="b0", profile="erdos"):
        p = subprocess.run([sys.executable, str(SCRIPT), profile, base],
                           cwd=self.root, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr


class Grade(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.tmp.cleanup)

    def test_literal_openers_do_not_hide_a_grade(self):
        from atlas_gate import packet_grade
        for example in ("example `<!--`", "example `<pre>`", "example ``<code>``",
                        "example ``a ` <!--``", "    <!--", "> <pre>", "~~~ <!--\n~~~"):
            with self.subTest(example=example):
                text = example + "\nGrade: measured"
                self.assertEqual(packet_grade(text, "measured"), "measured")
                with self.assertRaisesRegex(ValueError, "found 2"):
                    packet_grade("Grade: open\n" + text, "measured")

    def test_multiline_and_escaped_openers(self):
        from atlas_gate import packet_grade
        for example in ("`<!--\nfoo`", "`<pre>\nfoo`", r"\<pre>", r"\<!--",
                        "``a\n` <pre>\nb``", "`a\n<!--\nb`"):
            with self.subTest(example=example):
                text = f"Example {example} in prose.\n\nGrade: open\n"
                self.assertEqual(packet_grade(text, "open"), "open")
                with self.assertRaisesRegex(ValueError, "found 2"):
                    packet_grade("Grade: measured\n\n" + text, "measured")
        with self.assertRaises(ValueError):
            packet_grade("Grade: measured `<pre>\nfoo`", "measured")
        with self.assertRaisesRegex(ValueError, "found 2"):
            packet_grade("Grade: measured\nExample `a\n\nGrade: open\nb`", "measured")

    def test_midline_examples_do_not_start_html_blocks(self):
        from atlas_gate import packet_grade
        for example in ("Example <!-- in prose.", "Example <pre> in prose.",
                        "Example `x`<!--`y` in prose.", "Example `<!--` in prose.",
                        "Example `x`<pre>`y` in prose.", "Example <PRE class='a'>",
                        "<!-- note --> Example <!-- in prose.", "Example <code>"):
            with self.subTest(example=example):
                text = f"{example}\n\nGrade: open\n"
                self.assertEqual(packet_grade(text, "open"), "open")
                with self.assertRaisesRegex(ValueError, "found 2"):
                    packet_grade("Grade: measured\n\n" + text, "measured")
        for block in ("<!--\nGrade: open\n-->", "  <pre>\nGrade: open\n</pre>"):
            with self.subTest(block=block):
                self.assertEqual(packet_grade("Grade: measured\n\n" + block, "measured"), "measured")
        with self.assertRaises(ValueError):
            packet_grade("Grade: measured <!-- note --> never measured", "measured")

    def test_visible_suffix_is_part_of_grade(self):
        from atlas_gate import packet_grade
        for suffix in ("<code>never measured</code>", "`never measured`", "<pre>open</pre>"):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                packet_grade("Grade: measured " + suffix, "measured")
        self.assertEqual(packet_grade("Grade: measured <!-- note -->", "measured"), "measured")

    def test_single_exact_grade_passes(self):
        self.r.packet(); self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 0, out)

    def test_two_grade_lines_fail(self):
        self.r.packet(readme="Grade: proved\nGrade: measured\n"); self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)
        self.assertIn("exactly one", out)

    def test_prose_never_declares_a_grade(self):
        self.r.packet(record=dict(RECORD, grade="proved"), readme="This is not proved anywhere.\n")
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)
        self.assertIn("found 0", out)

    def test_grade_must_match_the_record(self):
        self.r.packet(readme="Grade: proved\n"); self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)
        self.assertIn("contradicts", out)

    def test_retired_vocabulary_is_not_a_grade(self):
        self.r.packet(readme="Grade: computed exhaustively\n"); self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)


    def test_negated_grade_and_proof_pending_fail(self):
        self.r.packet(readme="Grade: open / never measured\n")
        self.r.commit()
        self.assertEqual(self.r.run()[0], 1)
        self.r.packet(readme="Grade: proof pending. This remains unproved.\n")
        self.r.commit()
        self.assertEqual(self.r.run()[0], 1)

    def test_examples_are_not_declarations(self):
        from atlas_gate import packet_grade
        for text in ("```text\nGrade: measured\n```", "~~~~\n~~~\nGrade: measured\n~~~~",
                     "    Grade: measured", "> Grade: measured", "<pre>\nGrade: measured\n</pre>", "<!--\nGrade: measured\n-->"):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "found 0"):
                    packet_grade(text, "measured")
        self.assertEqual(packet_grade("**Grade:** measured\n```\nGrade: open\n```", "measured"),
                         "measured")

    def test_inline_comment_preserves_conflicting_field(self):
        from atlas_gate import packet_grade
        with self.assertRaisesRegex(ValueError, "found 2"):
            packet_grade("Grade: open <!-- proposed -->\nGrade: measured", "measured")

    def test_manifest_required_only_on_erdos(self):
        folder = self.r.packet(manifest=False)
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)
        self.assertIn("SHA256SUMS", out)
        (self.r.root / "papers").mkdir()
        folder.rename(self.r.root / "papers" / "one")
        self.r.commit()
        code, out = self.r.run(profile="operator")
        self.assertEqual(code, 0, out)


class Identity(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.tmp.cleanup)

    def test_identifier_contract(self):
        import re
        from atlas_gate import canonical_id
        schema = json.loads(SCRIPT.with_name("schema.json").read_text())
        pattern = schema["properties"]["id"]["pattern"]
        for value in ("policy-v1", "erdos30.openmath.l62.pruning-correction", "a_b"):
            self.assertTrue(canonical_id(value))
            self.assertIsNotNone(re.search(pattern, value))
        for value in ("policy-v1 ", "policy-v1\n", " policy-v1", "policy-\u200bv1",
                      "policy v1", "policy--v1", "Policy-v1", "policy-v1.", "pölicy"):
            with self.subTest(value=value):
                self.assertFalse(canonical_id(value))
                self.assertIsNone(re.search(pattern, value))

    def test_ambiguous_ids_rejected_before_comparison(self):
        self.r.packet("a")
        self.r.commit("registered")
        for value in ("policy-v1 ", "policy-v1\n"):
            self.r.packet("b", record=dict(RECORD, id=value))
            self.r.commit()
            code, output = self.r.run("registered")
            self.assertEqual(code, 1, output)
            self.assertIn("id: use lowercase", output)

    def test_two_packets_with_one_id_fail(self):
        self.r.packet("a", record=dict(RECORD, id="same"))
        self.r.packet("b", record=dict(RECORD, id="same"))
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)
        self.assertIn("also used by", out)


    def test_unchanged_base_id_cannot_be_reused(self):
        self.r.packet("a")
        self.r.commit("packet")
        self.r.packet("b")
        self.r.commit()
        code, out = self.r.run("packet")
        self.assertEqual(code, 1, out)
        self.assertIn("also used by submissions/a", out)

    def test_same_folder_can_keep_id(self):
        self.r.packet("a")
        self.r.commit("packet")
        self.r.packet("a", readme="# Update\nGrade: measured\n")
        self.r.commit()
        code, out = self.r.run("packet")
        self.assertEqual(code, 0, out)

    def test_other_operator_root_on_newer_base_counts(self):
        for root in ("research", "papers"):
            (self.r.root / root).mkdir()
            self.r.packet("a").rename(self.r.root / root / "a")
            self.r.commit(root)
            if root == "research":
                self.r.git("reset", "-q", "--hard", "b0")
        code, out = self.r.run("research", "operator")
        self.assertEqual(code, 1, out)
        self.assertIn("also used by research/a", out)


class Legacy(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.tmp.cleanup)

    def _add(self, name):
        (self.r.root / "submissions" / "legacy" / name).write_text("new\n")
        self.r.commit()

    def test_manifest_shaped_name_is_not_an_exemption(self):
        self._add("SHA256SUMS-notes.md")
        code, out = self.r.run()
        self.assertEqual(code, 1, out)

    def test_manifest_shaped_edit_is_not_an_exemption(self):
        self._add("SHA256SUMS-notes.md")
        self.r.git("tag", "notes")
        (self.r.root / "submissions/legacy/SHA256SUMS-notes.md").write_text("edited\n")
        self.r.commit()
        code, out = self.r.run("notes")
        self.assertEqual(code, 1, out)
        self.assertIn("legacy folder", out)

    def test_ordinary_addition_fails(self):
        self._add("notes.txt")
        code, out = self.r.run()
        self.assertEqual(code, 1, out)

    def test_existing_source_edit_fails_without_a_packet(self):
        # v2: the manual path is only for an exact correction of an existing SHA256SUMS
        (self.r.root / "submissions" / "legacy" / "note.txt").write_text("y\n")
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)

    def test_existing_manifest_correction_is_a_note(self):
        (self.r.root / "submissions" / "legacy" / "SHA256SUMS").write_text(
            __import__("hashlib").sha256(b"x\n").hexdigest() + "  ./note.txt\n")
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 0, out)
        self.assertIn("LEGACY", out)

    def test_upgrade_adding_a_packet_to_a_legacy_folder_passes(self):
        self.r.packet_readme_legacy = True
        folder = self.r.root / "submissions" / "legacy"
        (folder / "replay.py").write_text("# SCRIPT: replay.py\nprint(8, 4)\n")
        (folder / "replay.out").write_text("8 4\n")
        (folder / "atlas.json").write_text(json.dumps(RECORD))
        (folder / "README.md").write_text("Grade: measured\n")
        import hashlib
        rows = [hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(folder).as_posix()
                for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
        (folder / "SHA256SUMS").write_text("\n".join(rows) + "\n")
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 0, out)
        self.assertIn("PASS", out)

    def test_packet_is_fully_validated_even_under_a_migration_entry(self):
        folder = self.r.root / "submissions" / "legacy"
        (folder / "replay.py").write_text("# SCRIPT: replay.py\nprint(8, 4)\n")
        (folder / "replay.out").write_text("8 4\n")
        (folder / "atlas.json").write_text(json.dumps(RECORD))
        (folder / "README.md").write_text("Grade: proved\n")   # contradicts grade measured
        import hashlib
        rows = [hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(folder).as_posix()
                for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
        (folder / "SHA256SUMS").write_text("\n".join(rows) + "\n")
        self.r.commit()
        tree = self.r.git("rev-parse", "HEAD:submissions/legacy").stdout.strip()
        base = self.r.entry_commit("submissions/legacy", tree)
        # the branch must diverge from the base that carries the entry, or the diff is empty
        self.r.git("reset", "-q", "--hard", "b0")
        (folder / "replay.py").write_text("# SCRIPT: replay.py\nprint(8, 4)\n")
        (folder / "replay.out").write_text("8 4\n")
        (folder / "atlas.json").write_text(json.dumps(RECORD))
        (folder / "README.md").write_text("Grade: proved\n")
        rows = [hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(folder).as_posix()
                for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
        (folder / "SHA256SUMS").write_text("\n".join(rows) + "\n")
        self.r.commit()
        code, out = self.r.run(base=base)
        self.assertEqual(code, 1, out)
        self.assertIn("contradicts", out)

    def test_new_file_in_a_legacy_operator_project_fails(self):
        (self.r.root / "research" / "old").mkdir(parents=True)
        (self.r.root / "research" / "old" / "a.txt").write_text("a\n")
        self.r.git("add", "-A"); self.r.git("commit", "-qm", "base2"); self.r.git("tag", "-f", "o0")
        (self.r.root / "research" / "old" / "b.txt").write_text("b\n")
        self.r.commit()
        code, out = self.r.run(base="o0", profile="operator")
        self.assertEqual(code, 1, out)


class Migration(unittest.TestCase):

    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.tmp.cleanup)

    def _branch_with_entry(self, days=30, tree=None):
        (self.r.root / "submissions" / "legacy" / "new.txt").write_text("n\n")
        self.r.commit()
        head_tree = self.r.git("rev-parse", "HEAD:submissions/legacy").stdout.strip()
        entry = {"path": "submissions/legacy", "reviewed_tree": tree or head_tree,
                 "expires": str(TODAY + datetime.timedelta(days=days)),
                 "reviewer": "a named reviewer", "reviewed_on": str(TODAY)}
        (self.r.root / "tools/checks/atlas/migrations.json").write_text(json.dumps({"entries": [entry]}))
        self.r.commit()
        base = self.r.git("rev-parse", "HEAD").stdout.strip()
        self.r.git("reset", "-q", "--hard", "b0")
        (self.r.root / "submissions" / "legacy" / "new.txt").write_text("n\n")
        self.r.commit()
        return base

    def test_entry_at_base_covering_the_tree_passes(self):
        base = self._branch_with_entry()
        code, out = self.r.run(base=base)
        self.assertEqual(code, 0, out)
        self.assertIn("MIGRATED", out)

    def test_expired_entry_fails(self):
        base = self._branch_with_entry(days=-1)
        code, out = self.r.run(base=base)
        self.assertEqual(code, 1, out)
        self.assertIn("expired", out)

    def test_unrelated_expiry_does_not_stop_valid_packet(self):
        self.r.entry_commit("submissions/legacy", "0" * 40, days=-1)
        self.r.git("tag", "expired")
        self.r.packet("different")
        self.r.commit()
        code, out = self.r.run("expired")
        self.assertEqual(code, 0, out)

    def test_cannot_remove_registration_even_with_matching_tree(self):
        folder = self.r.packet("registered")
        self.r.commit("registered")
        (folder / "atlas.json").unlink()
        self.r.commit("removed")
        tree = self.r.git("rev-parse", "HEAD:submissions/registered").stdout.strip()
        self.r.git("reset", "-q", "--hard", "registered")
        base = self.r.entry_commit("submissions/registered", tree)
        self.r.git("reset", "-q", "--hard", "removed")
        code, out = self.r.run(base)
        self.assertEqual(code, 1, out)
        self.assertIn("cannot remove", out)

    def test_entry_for_another_tree_fails(self):
        base = self._branch_with_entry(tree="0" * 40)
        code, out = self.r.run(base=base)
        self.assertEqual(code, 1, out)

    def test_entry_added_by_the_pull_request_does_not_count(self):
        (self.r.root / "submissions" / "legacy" / "new.txt").write_text("n\n")
        head_tree = None
        self.r.commit()
        head_tree = self.r.git("rev-parse", "HEAD:submissions/legacy").stdout.strip()
        (self.r.root / "tools/checks/atlas/migrations.json").write_text(json.dumps({"entries": [
            {"path": "submissions/legacy", "reviewed_tree": head_tree,
             "expires": str(TODAY + datetime.timedelta(days=30)),
             "reviewer": "self", "reviewed_on": str(TODAY)}]}))
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)


class Shallow(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.tmp.cleanup)

    def test_editing_a_root_file_is_not_a_failure(self):
        (self.r.root / "submissions" / "README.md").write_text("# Submissions\n\nedited\n")
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 0, out)
        self.assertIn("NOTE", out)

    def test_adding_a_result_at_a_root_fails(self):
        (self.r.root / "submissions" / "loose.md").write_text("result\n")
        self.r.commit()
        code, out = self.r.run()
        self.assertEqual(code, 1, out)


if __name__ == "__main__":
    unittest.main()
