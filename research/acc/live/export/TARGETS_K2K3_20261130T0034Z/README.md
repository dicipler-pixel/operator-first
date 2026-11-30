# New targets: solved rows held by 2 or 3 teams (board pulled 30 Nov 00:34Z)

- All of these are already solved by someone, so none is impossible. The off-limits rows are removed.
- `targets_k2_k3.csv`: 1,673 rows (1,321 held by 2 teams, 352 by 3). A tie pays 0.25 (k=2) or 0.125 (k=3).
  - Sorted shortest first. Rows with a record of 60 or less: 126 at k=2, 31 at k=3. Start at the top: short rows are searchable.
- `double_targets.csv`: AC rows where the Stable twin's record is exactly AC + 2 and also held by 2–3 teams.
  - **One AC road at the record ties both boards** (+ [16,15] for Stable), worth 0.375–0.5. Do these first.
- Stable rows whose record is AC + 1 (e.g. sac-00787: Stable 46 while AC 45 has 20 holders) need a road ending at (y,x) one move earlier, + [15,15].
- Rows held by 4–5 teams were not needed: there are enough rows at 2–3.

Hand-off as before: verified `cid: [moves]` lines in a .txt file in the Drive folder.
