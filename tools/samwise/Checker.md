# Samwise Rule 29 · License before publication

This is a portable audit tool. It cannot grant rights, determine authorship or invalidate previous terms. A failing repository may already have a valid but different policy. Keep its licenses intact while reviewing the differences.

## Run from the trusted tool directory

Use Python 3.9 or newer and Git 2.31 or newer. The checker reads committed trees with Git. It does not execute code from those trees, stage files, or perform a checkout. Use a complete clone with the commits and blobs available. A partial Git clone can fetch objects while reading them.

```sh
python3 -B test_rule29.py -v
python3 check_rule29.py --repo /path/to/operator-first --head ba30c5fe53b7fd15857e50097250b40a381b5e07
python3 check_rule29.py --repo /path/to/candidate --base "$BASE_SHA" --head "$HEAD_SHA" > rule29.json
```

Capture the exit status of the last command before doing anything else. Exit 0 means the specified checks passed, 1 means review required and 2 means the checker could not complete. Treat every nonzero status as blocked. The JSON identifies the actual commit hashes, policy source, observed SHA-256 digests, scope and the errors by path. Never infer a pass from an empty, stale or partial receipt.

- **Metadata-only** checks five approved records in the selected commit. This is an inventory check, insufficient for approving new work.
- **Metadata plus changes** compares the two complete committed trees. Supply the actual target tip and an up-to-date candidate or tested merge result. For stacked work use its own target. The caller must verify the head is current and the base is included. Comparing an outdated branch directly to a newer target can produce apparent deletions. The checker never guesses ancestry or contacts the GitHub API.

## Trusted policy

The default is the [Operator First snapshot at ba30c5fe](https://github.com/dicipler-pixel/operator-first/tree/ba30c5fe53b7fd15857e50097250b40a381b5e07). It pins the full bytes of LICENSE, LICENSES/MIT.txt, LICENSES/CC-BY-4.0.md and CITATION.cff. In README.md it pins the UTF-8 section from the unique level-two Licensing and citation heading through the text before the next level-two heading, stripping trailing whitespace. The section must link the four files. Changed rights vocabulary elsewhere in the README also triggers review. The approved CFF has Jeromie Beasley as its first author and lists MIT and CC-BY-4.0. Historical naming, prior CC0 grants and source exclusions in the approved notices are retained.

**Do not copy Operator First's author, historical CC0 statement, repository URL or terms blindly.** For another project, inspect original rights, ownership, imports, old releases and citation metadata. Obtain the owner's approval for its actual text. Use a separately protected policy file with `--policy /trusted/repo-policy.json`. Bind it to that specific repository in the caller. The file must have exactly the fields below. Replace placeholders with approved lowercase 64-character digests and real evidence, or use an empty reviewed object.

```json
{
  "source": "owner/repo@reviewed-commit",
  "sha256": {
    "LICENSE": "<root notice digest>",
    "LICENSES/MIT.txt": "<software license digest>",
    "LICENSES/CC-BY-4.0.md": "<research notice digest>",
    "CITATION.cff": "<citation file digest>",
    "README.md": "<section digest>"
  },
  "reviewed": {
    "data/input.csv": {
      "sha256": "<exact file digest>",
      "terms": "<original terms and scope>",
      "evidence": "https://example.org/replace-with-review"
    }
  }
}
```

The checker enforces the named layout and CFF format. It is not a general YAML parser. A different layout or a fork needs its own reviewed profile. Pinning arbitrary text is not legal review. Compare observed digests to independently inspected source files. Never automatically approve a candidate's own hashes. Evidence URLs are syntax-checked only. A reviewer must open the receipt, verify permissions, attribution and pinned version and inspect any terms the new file replaces. A policy supplied by an untrusted pull request cannot count as independent approval.

## Changed content

For original software or Lean source, use these two declarations in the first twelve lines with the language's comment delimiters. For example in Python:

```python
# SPDX-FileCopyrightText: Jeromie Beasley
# SPDX-License-Identifier: MIT
```

For original research Markdown, one example is:

```markdown
<!-- SPDX-FileCopyrightText: Jeromie Beasley -->
<!-- SPDX-License-Identifier: CC-BY-4.0 -->
```

Only use such declarations when true and authorized. Joint work, third-party material, quoted texts and exceptions need their own accurate credits. Never add those two lines to someone else's work to clear a check. Software extensions are .lean, .py, .js, .ts, .sh, .bat, .ps1, .c, .cpp, .rs, .jl, .r and .go. Research prose extensions are .md, .rst and .tex. Code and prose must have nonempty content besides the two headers. Changed legacy files with no headers also need review.

The checker flags known import paths, additional rights language, changes to earlier notices, binary content, unknown formats including research datasets, and new files lacking clear ownership. Such files may use a trusted path-specific reviewed entry. It stops matching when bytes or path change. Regular files over 1 MiB, empty files, symlinks, submodules and deletions require separate handling. The current version blocks these even if a review digest exists. Preserve unique content and notices before any deletion. The policy does not permit permanent directory exemptions.

## Deployment

1. Keep this tool, workflow logic, and approved policy outside the candidate's control. Use a read-only CI token and a trusted base revision or an independently pinned release. Fetch both actual commits. Never execute the candidate's scripts with privileged credentials.
2. Run both positive and negative tests. Sweep every open PR against its own target and publish the exact list that would fail, including ready work and stacks. Use report-only mode while migrating. Do not turn the check into a global merge requirement while existing work is blocked without an agreed migration decision.
3. Once approved, require a consistently named check on every pull request. Archive the JSON with command, checker and policy digests, source refs, workflow link and changed paths. Rerun at each new head. Verify enforcement on the first subsequent PR.
4. A pass means that the pinned records and inspected changes meet these mechanical rules. Header claims can be false. Text detection is heuristic and can miss disguised notices, imports or legal conflicts. Unchanged subtrees, archive internals, publication artifacts, dependency licenses and historical release permissions require separate review.
