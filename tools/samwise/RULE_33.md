# Samwise Rule 33 — License before publication

For every new public result, identify the rights holder, the source, the scope of reuse and the citation before release. Link the evidence from the result. Licensing does not certify the research.

## Operator First standard

- Apply [MIT](../../LICENSES/MIT.txt) to author-owned software, Lean proof sources, scripts and workflows.
- Apply [CC BY 4.0](../../LICENSES/CC-BY-4.0.md) to author-owned scholarly prose, notes, figures, tables and original datasets. Credit Jeromie Beasley where applicable. Preserve coauthors and identify changes.
- Preserve [file-specific terms and earlier grants](../../LICENSE), including earlier CC0 material. Keep original attribution on third-party material. Record the source and evidence for any redistribution. Do not apply a blanket grant to quotes, external datasets, imports, forks, media or challenge materials.
- Require owner review for unclear rights, conflicting terms or changes to grants. A private challenge needs a release decision before publication. No automated relicensing, rewriting historical notices or treating missing evidence as permission.
- Include the [citation record](../../CITATION.cff), license scope and exceptions in releases. Check the actual exported files, especially archives. A public repository alone cannot document permission.

## Rollout

This is a pilot for Operator First. The checker reads committed Git objects. A metadata pass verifies this repository's approved records. It cannot establish authorship or legal ownership. The stricter changed-file path uses explicit headers or reviewed records. Legacy files, other layouts and unknown formats need human review. Do not copy these repository-specific pins to another project.

The workflow tests candidate code in an unprivileged pull request job. Its initial run tests the candidate and current metadata only. Once installed it reads the checker from the base commit and compares the proposed merge tree with the current base. Metadata failures and operational errors fail the job. During migration, file findings produce a warning. A green pilot is not clearance for release. An independent reviewer must check changes to this workflow, checker, pins and exceptions.

Before requiring this check, replay open PRs on their actual bases, resolve the findings, turn advisory failures into nonzero exits, and verify a known pass and rejection after installation. Keep evidence by commit. Any changed file invalidates a digest-specific review. No broad folder exceptions.

See [checker instructions](Checker.md) and the [workflow](../../.github/workflows/samwise-license.yml).

## Pre-installation evidence

The [42-PR sweep](Sweep.md) and [replay output](Sweep-replay.txt) record the work queued before this pilot. The strict checker also flags this pilot itself for rights review. Never use the bootstrap test result to waive that review.
