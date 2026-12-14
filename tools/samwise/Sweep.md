# Samwise Rule 33 trial on Operator First
13 December 2026 · Read-only run · Pre-installation snapshot

**Leave strict enforcement off.** The five repository records on [main](https://github.com/dicipler-pixel/operator-first/tree/ba30c5fe53b7fd15857e50097250b40a381b5e07) passed the metadata check. The 42 open pull request heads before #74 were checked and all 42 would be blocked. The automated checks examined license evidence only. These 42 PRs predate the draft. These results measure migration work, not legal violations or the quality of the mathematics.

Each tested head inherited at least one unchanged record outside the current policy, including the earlier citation file. Each also changed files needing their own evidence. Refreshing the base alone cannot be assumed to clear the rule.

| Evidence needed outside the five metadata records | Changed paths |
|---|---:|
| Software or Lean ownership and MIT declaration, or individual review | 260 |
| Scholarly text ownership and CC BY 4.0 declaration, or individual review | 138 |
| Other formats, import-sensitive paths or additional review | 611 |
| **Total requiring review** | **1009** |

The total counts each PR and path once. It does not count unique works. The 42 PRs changed 1012 paths in total, including 3 metadata paths. A human should check source ownership before adding any header or assigning terms. Carry forward existing grants. Inspect the largest packets first, then repeat against each updated branch and its own base. No branch, review or GitHub rule changed during this sweep.

## What an update would change

A second, isolated Git trial combined each PR with the latest tip of its own target. Of the 16 targeting main, 15 integrated cleanly and all 15 cleared the metadata checks. Every one of those 15 still failed changed-path checks. The other 26 target a stack branch. Of those, 22 combined cleanly and retained both metadata and changed-path failures.

Across all targets the 37 clean combinations flagged 954 non-package paths. The other five PRs (#15, #37, #49, #52 and #53) conflicted in Git, so there is no combined-tree verdict for them. Earlier failures on the exact submitted heads still stand. These projections use Git's default merge behavior on the recorded commits, with no manual resolution, remote update, branch switch, or checkout of PR code.

## Replay method

[Open Operator First PRs](https://github.com/dicipler-pixel/operator-first/pulls) were enumerated through GitHub. The [Sweep.csv](Sweep.csv) table gives each exact PR tip, target name, current target SHA, merge base, GitHub-reported base SHA, counts and source link. There were 16 PRs targeting main and 26 targeting other branches. All 42 heads matched their remote refs. In 20 cases the tip of the target branch had advanced beyond the shared ancestor. The GitHub base SHA matched the computed merge base in all cases. The no-rename file counts agreed with GitHub.

Checker SHA-256 `c6a720d09734fe1673053cd8a986a978fbb323f48513d4808660ee00121e3361`. Reproduce each tested row from a separate trusted copy of the checker with the relevant Git objects available in the clone. Replace the shell variables below with that row's values. The comparison uses the PR's own delta and full metadata at its tip. The second trial is reported separately in the dry_merge, dry_metadata and dry_other CSV columns.

```sh
common=$(git -C "$repo" merge-base "$target" "$head_sha")
git -C "$repo" diff --name-status --no-renames "$common" "$head_sha"
python3 check_rule33.py --repo "$repo" --head "$head_sha" --base "$common"
# Optional second trial. Stop on a merge conflict. Use an isolated clone with local git identity configured.
tree=$(git -C "$repo" merge-tree --write-tree --no-messages "$target" "$head_sha") || exit 1
candidate=$(git -C "$repo" commit-tree "$tree" -p "$target" -p "$head_sha" -m "Rule 33 dry run") || exit 1
python3 check_rule33.py --repo "$repo" --head "$candidate" --base "$target"
```

## Portable replay of the frozen list

Use Python 3.10+ and Git 2.38+ in a trusted, separate clone of Operator First. The CSV is a snapshot. New PRs and later pushes need another inventory. The fetch below reads the remote repository. It changes only the local clone. The replay creates temporary unreferenced Git objects and never pushes or updates remote branches.

```sh
git clone --no-checkout https://github.com/dicipler-pixel/operator-first.git operator-sweep
git -C operator-sweep fetch origin '+refs/pull/*/head:refs/audit/pr/*'
python3 replay_sweep.py operator-sweep
```

If a historical object is no longer reachable, the replay must stop. [Recorded replay](Sweep-replay.txt) reproduced all 42 rows, including five merge conflicts, without differences. MATCH means a reproduced result, even when the reproduced result is a gate failure.

## Per-PR trial

The two metadata columns count distinct failing files. Inherited means unchanged from the merge base. Review counts exclude those five records.

| PR | Head | Target | Paths | Inherited metadata | Changed metadata | Other flagged paths | Head result | Dry merge |
|---|---|---|---:|---:|---:|---:|---|---|
| [#2](https://github.com/dicipler-pixel/operator-first/pull/2) | `92a95a42` | `proof-check/ci-repair-2026-09-05` | 5 | 5 | 0 | 5 | FAIL | FAIL |
| [#3](https://github.com/dicipler-pixel/operator-first/pull/3) | `1619b042` | `proof-check/offset-core-2026-09-05` | 8 | 5 | 0 | 8 | FAIL | FAIL |
| [#4](https://github.com/dicipler-pixel/operator-first/pull/4) | `41fbf3b9` | `proof-check/mixed-intake-2026-09-05` | 15 | 5 | 0 | 15 | FAIL | FAIL |
| [#5](https://github.com/dicipler-pixel/operator-first/pull/5) | `7818a3c4` | `proof-check/offset-core-2026-09-05` | 4 | 5 | 0 | 4 | FAIL | FAIL |
| [#6](https://github.com/dicipler-pixel/operator-first/pull/6) | `10efd332` | `proof-check/offset-endpoint-2026-09-05` | 51 | 5 | 0 | 51 | FAIL | FAIL |
| [#7](https://github.com/dicipler-pixel/operator-first/pull/7) | `41d9523a` | `proof-check/ci-repair-2026-09-05` | 17 | 5 | 0 | 17 | FAIL | FAIL |
| [#8](https://github.com/dicipler-pixel/operator-first/pull/8) | `2ded71b0` | `proof-check/light-ledger-2026-09-06` | 22 | 5 | 0 | 22 | FAIL | FAIL |
| [#9](https://github.com/dicipler-pixel/operator-first/pull/9) | `63c11a65` | `gravity/finite-projector-proof-audit` | 6 | 5 | 0 | 6 | FAIL | FAIL |
| [#13](https://github.com/dicipler-pixel/operator-first/pull/13) | `21348c9e` | `catalog/upg-cascade-sync-20260907` | 319 | 5 | 0 | 319 | FAIL | FAIL |
| [#15](https://github.com/dicipler-pixel/operator-first/pull/15) | `01a42b04` | `main` | 39 | 5 | 0 | 39 | FAIL | CONFLICT |
| [#16](https://github.com/dicipler-pixel/operator-first/pull/16) | `67b638d6` | `research/all-eyes-live-sweeps` | 106 | 4 | 1 | 105 | FAIL | FAIL |
| [#17](https://github.com/dicipler-pixel/operator-first/pull/17) | `8abd8cc2` | `research/elemental-peel` | 89 | 4 | 1 | 88 | FAIL | FAIL |
| [#18](https://github.com/dicipler-pixel/operator-first/pull/18) | `4c90eaa4` | `main` | 62 | 5 | 0 | 62 | FAIL | FAIL |
| [#19](https://github.com/dicipler-pixel/operator-first/pull/19) | `3c3a8b28` | `main` | 45 | 5 | 0 | 45 | FAIL | FAIL |
| [#20](https://github.com/dicipler-pixel/operator-first/pull/20) | `80fa4f7f` | `main` | 67 | 5 | 0 | 67 | FAIL | FAIL |
| [#21](https://github.com/dicipler-pixel/operator-first/pull/21) | `f4e682ff` | `main` | 6 | 1 | 0 | 6 | FAIL | FAIL |
| [#24](https://github.com/dicipler-pixel/operator-first/pull/24) | `2279bda8` | `main` | 9 | 1 | 0 | 9 | FAIL | FAIL |
| [#25](https://github.com/dicipler-pixel/operator-first/pull/25) | `7e9f1ddc` | `research/elemental-foundations` | 8 | 5 | 0 | 8 | FAIL | FAIL |
| [#29](https://github.com/dicipler-pixel/operator-first/pull/29) | `677a5397` | `main` | 1 | 1 | 0 | 1 | FAIL | FAIL |
| [#35](https://github.com/dicipler-pixel/operator-first/pull/35) | `209fb105` | `collatz-barrier-lean` | 8 | 1 | 1 | 7 | FAIL | FAIL |
| [#36](https://github.com/dicipler-pixel/operator-first/pull/36) | `c0d83003` | `main` | 5 | 1 | 0 | 5 | FAIL | FAIL |
| [#37](https://github.com/dicipler-pixel/operator-first/pull/37) | `8dd78e1b` | `formalize/two-rail-minimal-topology` | 3 | 1 | 0 | 3 | FAIL | CONFLICT |
| [#38](https://github.com/dicipler-pixel/operator-first/pull/38) | `be1fcdda` | `main` | 1 | 1 | 0 | 1 | FAIL | FAIL |
| [#39](https://github.com/dicipler-pixel/operator-first/pull/39) | `d0030540` | `acc-length-well-eye-2026-09-12` | 2 | 1 | 0 | 2 | FAIL | FAIL |
| [#41](https://github.com/dicipler-pixel/operator-first/pull/41) | `ad529d9c` | `main` | 4 | 1 | 0 | 4 | FAIL | FAIL |
| [#43](https://github.com/dicipler-pixel/operator-first/pull/43) | `68f6d869` | `main` | 5 | 1 | 0 | 5 | FAIL | FAIL |
| [#44](https://github.com/dicipler-pixel/operator-first/pull/44) | `59cbbea6` | `acc-smith-mixer-2026-09-12` | 1 | 1 | 0 | 1 | FAIL | FAIL |
| [#46](https://github.com/dicipler-pixel/operator-first/pull/46) | `10246d3e` | `main` | 9 | 1 | 0 | 9 | FAIL | FAIL |
| [#47](https://github.com/dicipler-pixel/operator-first/pull/47) | `69689a04` | `gpt/acc-cap31-frontier-2026-09-12` | 4 | 1 | 0 | 4 | FAIL | FAIL |
| [#49](https://github.com/dicipler-pixel/operator-first/pull/49) | `9feb519a` | `formalize/collatz-capacity-realizer` | 2 | 2 | 0 | 2 | FAIL | CONFLICT |
| [#51](https://github.com/dicipler-pixel/operator-first/pull/51) | `032f5550` | `formal/yang-mills-matrix-boundary-2026-09-12` | 8 | 5 | 0 | 8 | FAIL | FAIL |
| [#52](https://github.com/dicipler-pixel/operator-first/pull/52) | `848125d7` | `formal/yang-mills-schur-congruence-2026-09-13` | 8 | 5 | 0 | 8 | FAIL | CONFLICT |
| [#53](https://github.com/dicipler-pixel/operator-first/pull/53) | `63232d9c` | `formal/collatz-realization-cylinders-2026-09-13` | 3 | 2 | 0 | 3 | FAIL | CONFLICT |
| [#55](https://github.com/dicipler-pixel/operator-first/pull/55) | `e349bb43` | `formal/collatz-moving-anchor-interface-2026-09-13` | 2 | 2 | 0 | 2 | FAIL | FAIL |
| [#57](https://github.com/dicipler-pixel/operator-first/pull/57) | `08d3a667` | `formal/collatz-no-fixed-window-2026-09-13` | 2 | 2 | 0 | 2 | FAIL | FAIL |
| [#58](https://github.com/dicipler-pixel/operator-first/pull/58) | `4eae20d2` | `main` | 10 | 1 | 0 | 10 | FAIL | FAIL |
| [#59](https://github.com/dicipler-pixel/operator-first/pull/59) | `4791f63a` | `main` | 2 | 1 | 0 | 2 | FAIL | FAIL |
| [#62](https://github.com/dicipler-pixel/operator-first/pull/62) | `6a2c3bdc` | `proof-check/earth-moon-kakeya-extension-2026-09-05` | 21 | 5 | 0 | 21 | FAIL | FAIL |
| [#66](https://github.com/dicipler-pixel/operator-first/pull/66) | `dfd17c9c` | `formal/collatz-realization-cylinders-2026-09-13` | 3 | 2 | 0 | 3 | FAIL | FAIL |
| [#69](https://github.com/dicipler-pixel/operator-first/pull/69) | `471cdc6f` | `formal/acc-complete-frontier-2026-09-13` | 3 | 1 | 0 | 3 | FAIL | FAIL |
| [#72](https://github.com/dicipler-pixel/operator-first/pull/72) | `3b83bebd` | `main` | 9 | 1 | 0 | 9 | FAIL | FAIL |
| [#73](https://github.com/dicipler-pixel/operator-first/pull/73) | `671757c4` | `main` | 18 | 1 | 0 | 18 | FAIL | FAIL |
