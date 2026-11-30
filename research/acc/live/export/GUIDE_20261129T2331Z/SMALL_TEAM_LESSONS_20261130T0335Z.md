# What the small teams got that the big teams never did (30 Nov 03:35Z)

Rows held by one team (k=1) are mostly the giants'. Bluepug and the new #2, HGML (AC 828), share most of the 874 AC and 1,526 Stable solo rows. Three small teams also hold rows that no big team matched.

## 1. YAHO (only ~100 rows): one family, one construction
- 10 AC and 25 Stable solo rows, all in the Miller–Schupp / BS(n, n+1) family: r1 = Y^(n+1) X y^n x, n = 7–10.
- **Stable records grow only about 18 moves per step in n:**
  - r0 = YXyXyx: n7 141, n8 162, n9 184, n10 201.
  - r0 = YXYxyX: n7 138, n8 154, n9 175, n10 191.
- A week ago the best was about +125 per n (n10 ≈ 534). AC n10 is now 807–854.
- Lesson: a closed-form construction (theory, not search) beats every big team's compute on a structured family. It is not reproducible today without the construction.

## 2. ArnoldsCat (588 rows): strong short-row search
- Holds alone: **ac-09107** (45, with sac 47 also solo) and **ac-07588** (46, with sac 48 also solo). One road ties both boards: 0.5 + 0.5.
- Holds with one other team (k2, 0.25 + 0.25): ac-04365 47, ac-07380 48, ac-00529 49 (the BS(6) family), ac-04584 54, ac-02350 55, ac-00834 52.
- These rows are already solved twice, so they are not impossible.

## 3. QRS (61 rows): the (y,x) lane
- **sac-07264** Stable 48, held alone, while AC 47 is held by 7 teams.
- That means a road ending at **(y,x) in 46 moves**, + [15,15]. Short row (start 29). Same trick as sac-02483 (Stable 38 alone, AC 37 held by 20 teams).
- How: run a forward beam whose goal ball includes the swapped target (y,x). Our C beam reports this as "SAC" automatically.

## Priority additions to the work list
1. sac-07264 and sac-02483: the (y,x) lane, short rows, 0.5 each.
2. ac-09107 and ac-07588: short solo rows, 1.0 per road (AC + Stable).
3. ArnoldsCat's k2 rows above.
