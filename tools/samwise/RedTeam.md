# Rule 33 independent checks

13 December 2026 · All 24 decisions matched the expected result. Four positive controls passed. Twenty policy violations or ambiguous cases were rejected.

The initial 17 cases revealed five false accepts. A file containing only headers, a commercial-use restriction, a copied-source declaration, a README override invoking CC0 and a change to a reviewed file all passed unexpectedly. After repair, I repeated the original checks with seven additional cases. The new cases include a symbolic link, missing and blank grant documents, an incorrect license link, a mismatched article license, fresh prose and a valid review.

## Repeat

Use a trusted Operator First Git checkout containing [ba30c5fe](https://github.com/dicipler-pixel/operator-first/commit/ba30c5fe53b7fd15857e50097250b40a381b5e07). Beside the checker run the following on Linux with Git and Python 3.

~~~sh
python3 redteam33.py /path/to/operator-first > actual.out
cmp actual.out redteam33.out
~~~

The script reads only the five public policy records from the reference commit. It creates temporary Git commits and invokes the checker with a base and a head. Each expected rejection must return exit code 1. It never publishes changes. A successful check cannot establish authorship, detect every natural-language restriction or verify rights in a source by itself. The example review URL is a synthetic fixture.

| File | SHA-256 |
|---|---|
| `redteam33.py` | `30f041d555f32738b5e48c484de4c7ee284d363cd379e9b12a3f1097f5c43b45` |
| `redteam33.out` | `7ffeec83ff46b511b0668ecda5731f01d1623d630942aaa860b547bbd6c810e2` |
| `check_rule33.py` | `c6a720d09734fe1673053cd8a986a978fbb323f48513d4808660ee00121e3361` |

## Full result

~~~text
Match approved-baseline PASS
Match symlink-policy FAIL
Match missing-CC FAIL
Match empty-MIT FAIL
Match bad-readme-link FAIL
Match wrong-article-license FAIL
Match new-prose PASS
Match valid-review PASS
Match remove-root FAIL
Match change-MIT FAIL
Match clear-CC FAIL
Match wrong-citation FAIL
Match remove-author FAIL
Match vendor FAIL
Match third-party FAIL
Match duplicate-SPDX FAIL
Match strip-credit FAIL
Match null-file FAIL
Match SPDX-only FAIL
Match noncommercial FAIL
Match copied FAIL
Match README-override FAIL
Match new-authored PASS
Match review-drift FAIL
~~~
