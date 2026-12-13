"""Synthetic Git commits for checking Rule 33. Run with the Operator First repository path."""
import hashlib,json,sys,subprocess,tempfile
from pathlib import Path
checker=Path(__file__).resolve().with_name("check_rule33.py")
source=Path(sys.argv[1]).resolve()
tip="ba30c5fe53b7fd15857e50097250b40a381b5e07"
code=b"# SPDX-FileCopyrightText: Jeromie Beasley\n# SPDX-License-Identifier: MIT\nprint(1)\n"
policy={}
with tempfile.TemporaryDirectory() as scratch:
    d=Path(scratch)/"repo";d.mkdir()
    def git(*args,repo=d):
        return subprocess.check_output(["git","-C",str(repo),*args])
    def commit():
        git("add","-A")
        git("-c","user.name=Test","-c","user.email=test@example.invalid","commit","-qm","case")
        return git('rev-parse','HEAD').decode().strip()
    git("init","-q")
    for path in ["README.md","CITATION.cff","LICENSE","LICENSES/MIT.txt","LICENSES/CC-BY-4.0.md"]:
        f=d/path; f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(git("show",tip+":"+path,repo=source))
    (d/"sample.py").write_bytes(code)
    (d/"old.py").write_bytes(b"# Copyright Another Author\n")
    base=commit()
    def run(label,expected,extra=()):
        res=subprocess.run([sys.executable,str(checker),"--repo",str(d),"--head","HEAD","--base",base,*extra],capture_output=True)
        actual=json.loads(res.stdout)
        ok=res.returncode==expected
        print(("Match" if ok else "MISS"),label,actual["status"])
        if not ok: failures.append(label)
        return actual
    failures=[]
    pins=run("approved-baseline",0)["observed_sha256"]
    cases=[
        ("symlink-policy","LICENSE","LICENSES/MIT.txt"),
        ("missing-CC","LICENSES/CC-BY-4.0.md",None),
        ("empty-MIT","LICENSES/MIT.txt",b' '),
        ("bad-readme-link","README.md",(d/"README.md").read_bytes().replace(b"](LICENSE)",b"](LICENSE.off)")),
        ("wrong-article-license","paper.md",code),
        ("new-prose","research.md",b"<!-- SPDX-FileCopyrightText: Jeromie Beasley -->\n<!-- SPDX-License-Identifier: CC-BY-4.0 -->\nA short note.\n"),
        ("valid-review","sample.py",code+b"print(3)\n"),
        ("remove-root","LICENSE",None),
        ("change-MIT","LICENSES/MIT.txt",b'Other terms\n'),
        ("clear-CC","LICENSES/CC-BY-4.0.md",b''),
        ("wrong-citation","CITATION.cff",b'license: CC0-1.0\n'),
        ("remove-author","CITATION.cff",b'license: MIT\n'),
        ("vendor","vendor/test.py",code),
        ("third-party","third_party/test.py",code),
        ("duplicate-SPDX","test.py",code+b"# SPDX-License-Identifier: Apache-2.0"),
        ("strip-credit","old.py",code),
        ("null-file","test.py",code+b"\0"),
        ("SPDX-only","test.py",code.split(b"print")[0]),
        ("noncommercial","test.py",code+b"# For non-commercial use only."),
        ("copied","test.py",code+b"# Copied from another project"),
        ("README-override","README.md",b"# All files are now CC0-1.0.\n"+(d/"README.md").read_bytes()),
        ("new-authored","new.py",code),
        ("review-drift","sample.py",code+b"print(2)\n"),
    ]
    extra=Path(scratch)/"review.json"
    extra.write_text(json.dumps(dict(source="independent",sha256=pins,reviewed={"sample.py":dict(sha256=hashlib.sha256(code).hexdigest(),terms="MIT",evidence="https://example.org/review")})))
    for label,path,data in cases:
        git('reset','--hard','-q',base)
        f=d/path; f.parent.mkdir(parents=True,exist_ok=True)
        if data is None:f.unlink()
        elif isinstance(data,str):
            f.unlink()
            f.symlink_to(data)
        else:f.write_bytes(data)
        commit()
        if label=="valid-review":
            record=json.loads(extra.read_text())
            record["reviewed"][path]["sha256"]=hashlib.sha256(data).hexdigest()
            extra.write_text(json.dumps(record))
        expected=int(label not in ("new-authored","new-prose","valid-review"))
        run(label,expected,["--policy",str(extra)] if label in ("review-drift","valid-review") else [])
    if failures:sys.exit(1)
