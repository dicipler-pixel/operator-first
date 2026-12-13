# Zero Hour · Who left together?

Grade: exhaustively replayed

Jeromie Beasley · 13 December 2026 · Finite follow-up on published coincidence histograms

**With four equal detector incidences, 299 of 594 matched positions still force different partner counts. Pool the two cross-output matchings and only 10 do.** Exchange the labels within one output of the plus record throughout and the first number drops to 18. Permit the better of those two labelings separately at each position and it drops to 11. One position still distinguishes the partners when the cross total can agree.

[Download the interactive comparison](Pairs.html) with GitHub's **Download raw file** button. Open the file offline. Use **DD · 3.60 mm** first, then **K = 6,421**. [All 594 comparisons](paired.csv) · [Original six pair bins](bins.csv) · [Plan and follow-ups](design.md)

## A worked example you can check by hand

Use DD, row 48 counting from zero, at nominal 3.60 mm. Number the detectors 1 = T1, 2 = R1, 3 = T2 and 4 = R2. Only deletions are allowed after fixing the detector labels. Put K = 6,854, the largest common retained incidence feasible across all 1,188 inputs. The numbers below are **constructed** after exchanging the labels 3 and 4 for plus, the more permissive comparison here.

| Retained pairs | Minus | Plus after exchange |
|---|---:|---:|
| 12 and 34, each | 1,203 | 1,203 |
| 13 and 24, each | 1,087 | 654 |
| 14 and 23, each | 4,564 | 4,997 |
| Every detector incidence | 6,854 | 6,854 |
| All cross-output pairs | 11,302 | 11,302 |

The partner books differ by at least **433 / 6,854 = 6.3175%** in total variation. The displayed pair attains the bound. With original labels the minimum numerator is 3,437. Allow the exchange and the largest incidence permitting identical books is 1,203 + 654 + 4,564 = 6,421. At 6,422 one count of disagreement is compulsory.

## What disappeared on pooling?

| Analyzer basis | Matched rows | Cross total forces difference | Full labeled books force difference | Forced under either labeling |
|---|---:|---:|---:|---:|
| AA | 99 | 3 | 99 | 3 |
| DA | 99 | 3 | 99 | 3 |
| DD | 99 | 2 | 99 | 3 |
| HH | 99 | 1 | 1 | 1 |
| HV | 99 | 1 | 1 | 1 |
| VV | 99 | 0 | 0 | 0 |
| Total | 594 | 10 | 299 | 11 |

The 289 extra differences all come from AA, DA and DD. With K = 5,000 the fixed, exchanged, either and pooled counts are 297, 11, 6 and 3. At 1,000 all vanish. See [label controls](labels.out). The smaller values of K and the label exchange were tested after seeing the basis split.

**What failed.** No general distinction survives arbitrary thinning. The minus comparison across center and edges still loses its strict separation at radius four even when full matching counts are kept. The plus and pooled tests also give many ties. The [full sweep](replay.out) keeps all 13 radii, same-basis and mixed-basis comparisons and both capacity rules. Radii count rows, with r+1 rows at each edge. Consecutive windows overlap.

## Why the minimum is exact

The [four-detector result](https://github.com/dicipler-pixel/light-ledger-lean/blob/0963516dae4b882cdfb3f3ddbd55380a7faa35ba/LightBridges/FourDoors.lean) implies equal opposite edges, by adding two incidence equations and subtracting the others. Each retained six-bin table therefore has the form (a,b,c,c,b,a) in the order 12,13,14,23,24,34. Its sum is 2K and a+b+c = K. Write p and q for the three capacities of each record, taking the minimum of each pair of opposite bins. For common K feasible in both, define

$$H=\\sum_{j=1}^3\\min(p_j,q_j),\\qquad D_{\\min}=\\frac{\\max(0,K-H)}{K}.$$

For the two normalized six-bin distributions, total variation equals one minus shared mass. Each shared matching is bounded by its smaller capacity. If H ≥ K, fill K units entirely inside the common capacities. Otherwise fill all H shared units first. Each record has enough capacity to add K−H units. No matching has spare capacity on both sides, so the remaining units are disjoint. This proves the formula and supplies integer witnesses. Normalizing the six bins introduces no extra factor of two because each matching appears twice.

The pooled crossing count equals 2(K−a). Feasible a values form an integer interval from max(0,K−p₂−p₃) to min(K,p₁), and analogously for q. The distance between these intervals divided by K is the minimum pooled distance. Whenever the intervals overlap, both books can use the same a = min(K,p₁,q₁). Filling the other coordinates as close together as possible then attains the full bound. The [label control](labels.py) constructs this pair. Exchanging 3 and 4 interchanges the last two matching capacities. Pairing their sorted values maximizes their total overlap, since at every height the number of jointly occupied slots is then the smaller of the two counts at that height.

## Evidence and limits

The grade applies to the stated finite scans and controls. The distance argument is written mathematics. The linked Lean module covers feasibility of a single table. It does not formalize this minimum-distance extension.

The original singles are **not forced equal**. These are incidences in edited pair tables and can count overlapping coincidences. The marked rows are a scan of already published records taken in different preparations. The exchange is a test of the reliance on label identity. It gives no evidence of a wiring error. No visibility, entanglement, delay, photon storage or experimental significance follows. DD row 48 was identified after the sweep. A new run can test it prospectively.

### Reproduce

From this directory use Python 3.12. The main comparisons have no external dependencies.

    python replay.py > /tmp/zero-hour-run.txt
    diff -u replay.out /tmp/zero-hour-run.txt
    python control.py
    python labels.py /tmp/zero-hour-paired.csv
    diff -u paired.csv /tmp/zero-hour-paired.csv
    python view.py > /tmp/zero-hour-pairs.html
    cmp Pairs.html /tmp/zero-hour-pairs.html
    node check-view.js

The main script exhausts 13,962 small capacity cases and verifies explicit witnesses for the declared comparisons. The negative controls must reject bad input, impossible incidence, broken balance, excess capacity and impossible equal crosses before printing PASS. The viewer test uses Node 24 and a simulated document. It checks arithmetic and controls only.

For the direct check use [the deposited ZIP](https://zenodo.org/records/18833943/files/dataset.zip?download=1). The archive digest is pinned in both readers. Use NumPy 2.3.5 and SciPy 1.17.0 for the independent linear programs.

    python extract.py dataset.zip > /tmp/zero-hour-bins.csv
    cmp bins.csv /tmp/zero-hour-bins.csv
    python independent.py dataset.zip

[Independent output](independent.out) covers 2,367 optimizations directly on the 12 retained bins, including the exact-cross condition where feasible. The second reader initially reversed two column indices. Its header assertion caught the mistake before scoring. Corrected positional parsing agrees with named parsing on every row and all 594 nominal stage matches. The repeated DA example is a regression check included in the optimization count.

**Credit.** T. Faleo and colleagues, [paper](https://doi.org/10.1364/OPTICAQ.596943), [Zenodo 18833943](https://doi.org/10.5281/zenodo.18833943), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived CSV selects, reorders and integer-formats the original six twofold counts. Basis, stage, preparation and row are preserved. Derived tables, scripts and display are AI-assisted work for this research project.

## Related records

- [Optical replays and both displays](https://github.com/dicipler-pixel/light-ledger-lean/tree/a4c7a2b90c9d2557447c2a53887a0aade22719e4/research/zero-hour) retain the original source list and the alternate pressure backgrounds.
- [Finite Maxwell recovery](https://github.com/dicipler-pixel/maxwell-lean/tree/a8f6c1774abcf7b2b02c002c80a5c2ee141ec2e9/research/recovery) concerns identifiability from another preparation.
- [Elemental ladder](https://github.com/dicipler-pixel/elemental-peeling-lean/blob/dd385ed9df9d20f1631ededbd5cebef429a6dada/EXTENDED_WINDOWS.md) and [visible-band tests](https://github.com/dicipler-pixel/votkp-lean/tree/3bee34016f799afaba6bd40843c8f448ddceb91d/research/zero-hour) concern two different uses of the disk coordinate.
- [Count Me as One](https://github.com/dicipler-pixel/count-me-as-one-lean/blob/a85cf2a056189fcd3ab46411337a4a4f4648a73d/FigureEightAnchors/Ladder.lean) gives the reciprocal trace recurrence used in the threshold check. [Earlier combined work](https://github.com/dicipler-pixel/operator-first/pull/17) retains its own review history.
