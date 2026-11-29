# Final-day guide for the second ACC team (board pulled 29 Nov 23:31Z)

**Deadline:** 30 Nov end of day AoE = **1 Dec 12:00 UTC**.

**Quota:** 40 submissions per UTC day, AC and Stable combined, resetting at 00:00 UTC. That gives 40 on 30 Nov and 40 more on 1 Dec before noon. Quota is not the bottleneck.

## 1. Two corrections
- **A first solve pays 1 point, not 2.0.** Official rule: the k teams tied for the shortest line each get 2^(1−k). One team gets 1, two get ½ each, three get ¼ each.
- **Unsolved rows have expected value of about 0.**
  - The 2,672 unsolved rows have not changed since at least 14 Nov, across 88 teams, including Bluepug, which holds 93% of all AC records.
  - The shortest unsolved rows are 13 letters, the size of AK(3), the famous open case.
  - At most one cheap background run here. No swarm.

## 2. Stop long-row swarms
- 12 agents ran for 19 h on rows with 70–230 move records and produced no verified line.
- Our own test, the C beam at width 5000 on 18 of Bluepug's long solo rows, solved 1 of 18. The other 17 never get over the hump.
- Rank-3 (stabilize) search does not help below about 80 moves:
  - Bluepug's own AC and Stable lengths show no saving there.
  - Our exact radius-7 rank-4 test found 0 shortcuts in 74,220 states.
- **Do not spend the last day on rank 3 or on long rows.**

## 3. What to work on: short rows held by 1–3 teams
`short_lowk_targets.csv` lists 44 rows with a record of 50 or less and k ≤ 3. A tie pays 2^-k: 0.5 for k=1, 0.25 for k=2.

| row | record | k | tie pays | our best | note |
|---|---:|---:|---:|---:|---|
| **ac-04157** | 38 | 1 | 0.5 | 39 | **one move off**; the same 38 road + [16,15] also ties sac-04157 (40, k1): **+1.0 total**. The owner's session is searching it now. |
| **sac-02483** | 38 | 1 | 0.5 | — | AC record 37 is held by 20 teams. Stable 38 = AC + 1, so the holder found a road to **(y,x) in 36** (+ [15,15]) or similar. Find a 37 AC road, then hunt for (y,x) one move earlier. |
| ac-02812 / sac-02812 | 42 / 43 | 1 / 1 | 0.5 each | — | Stable = AC + 1 again: the (y,x) lane. |
| ac-00018 / sac-00018 | 42 / 44 | 1 / 1 | 0.5 each | — | one 42 AC road ties both |
| ac-05303 | 43 | 1 | 0.5 | — | |
| ac-06446 | 43 | 1 | 0.5 | — | |

**Methods that fit 35–50-move rows:**
1. Bidirectional search: a forward beam from the start meets a deep exact goal ball (all states within 8–9 moves of (x,y), and the swapped ball for (y,x)).
2. Window re-optimisation of an existing road: replace every 8–14-move segment by the shortest equivalent.
3. The (y,x) lane for Stable: a road ending at (y,x) gets + [15,15]. When it is one move shorter than the best (x,y) road, it beats the Stable "AC + 2".
4. Splice and reorder across your 207 loop-shortened roads, looking for opening or tail swaps between roads of the same row.

Run every candidate through the official verifier. Only lengths at or under the record matter.

## 4. Hand-off
- Put verified lines, one per line as `cid: [m1, m2, ...]`, in a .txt file in this Drive folder and tell the owner.
- The owner's session re-verifies each line, re-pulls the board, drops lines already sent or no longer scoring, does a dry run, then sends.
- The SAIR key is not shared.
- Rows 09839, 02257, 09311, 06403, 04718 and 05378 are off limits.
