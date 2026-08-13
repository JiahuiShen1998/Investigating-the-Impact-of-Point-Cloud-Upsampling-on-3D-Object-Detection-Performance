# Complete results

Every number here comes from a CSV or JSON in [`results/`](../results/). Where a table in the README is
abbreviated, the full version is here.

**Reading rules that apply throughout:**

1. Always state the **scale** (256 / 64 / 3769 frames) and the **denominator** (native baseline or paired
   region-split baseline). These are not interchangeable.
2. **Never subtract a region-split number from a native number**, or from a region-split number produced in a
   different workspace.
3. Deltas under ~2.4 AP at full scale, or ~3.5 AP on the region-split track, are inside the measurement noise
   floor — see [measurement-noise.md](measurement-noise.md).

---

## 1. PointRCNN, full validation (3769 frames), Car

Source: [`results/main_tables/pointrcnn_full_val_e1_e2_ap_r40.csv`](../results/main_tables/pointrcnn_full_val_e1_e2_ap_r40.csv)

### E2 — the canonical 16384-point detector input

| Input | BBox Mod | BEV Mod | 3D Easy | **3D Mod** | 3D Hard | empty frames |
|---|---:|---:|---:|---:|---:|---:|
| Original baseline | 94.08 | 88.98 | 92.27 | **82.26** | 77.95 | 94 |
| Downsampled ×4 baseline | 79.95 | 76.40 | 85.18 | **65.75** | 61.38 | 143 |
| Line A · PDANS | 81.75 | 78.02 | 84.61 | **67.22** | 62.40 | 81 |
| Line A · PU-GCN | 71.77 | 66.79 | 80.17 | **58.28** | 53.47 | 244 |
| Line A · PU-EdgeFormer | 58.80 | 53.83 | 65.68 | **44.96** | 40.19 | 276 |
| Line A · PU-Net † | 23.89 | 18.74 | 11.76 | **8.38** | 7.44 | 621 |
| Line B · PDANS | 60.33 | 54.57 | 65.01 | **44.08** | 39.17 | 214 |
| Line B · PU-GCN | 38.61 | 36.19 | 45.93 | **28.68** | 24.13 | 625 |
| Line B · PU-EdgeFormer | 33.49 | 27.74 | 33.76 | **20.57** | 17.62 | 704 |
| Line B · PU-Net † | 20.51 | 15.52 | 12.41 | **8.78** | 7.76 | 800 |

† PU-Net wrapper defect — see the note at the end of this document.

The empty-prediction column is worth reading alongside the AP. The baseline fails to detect anything in 94 of
3769 frames; PU-EdgeFormer on Line B fails in 704. These methods do not degrade detection gracefully; on
hundreds of frames they eliminate it.

### E1 — the raw exact-4N cloud

E1 shows the same ordering with slightly different magnitudes, confirming the failure is upstream of
PointRCNN's canonical preprocessing rather than an artifact of it:

| Input | 3D Mod (E1) | 3D Mod (E2) |
|---|---:|---:|
| Line A · PDANS | 64.51 | 67.22 |
| Line A · PU-GCN | 56.96 | 58.28 |
| Line A · PU-EdgeFormer | 42.98 | 44.96 |
| Line A · PU-Net † | 9.72 | 8.38 |
| Line B · PDANS | 45.13 | 44.08 |
| Line B · PU-GCN | 29.69 | 28.68 |
| Line B · PU-EdgeFormer | 20.72 | 20.57 |
| Line B · PU-Net † | 8.88 | 8.78 |

### E3 — 32768-point observed-first sensitivity

Source: [`results/main_tables/pointrcnn_full_val_e3_32768_ap_r40.csv`](../results/main_tables/pointrcnn_full_val_e3_32768_ap_r40.csv)

| Input | 3D Easy / Mod / Hard | **E3 − E2 Mod** |
|---|---|---:|
| Original baseline | 92.03 / 80.38 / 77.52 | −1.88 |
| Downsampled baseline | 84.59 / 64.14 / 57.50 | −1.61 |
| Line A · PDANS | 86.27 / 70.06 / 65.27 | **+2.84** |
| Line A · PU-GCN | 85.19 / 64.95 / 58.66 | **+6.68** |
| Line A · PU-EdgeFormer | 71.54 / 51.63 / 45.65 | **+6.67** |
| Line A · PU-Net † | 27.92 / 18.93 / 17.88 | **+10.55** |
| Line B · PDANS | 64.92 / 44.04 / 39.16 | −0.04 |
| Line B · PU-GCN | 45.09 / 28.28 / 23.83 | −0.40 |
| Line B · PU-EdgeFormer | 32.50 / 20.03 / 16.20 | −0.54 |
| Line B · PU-Net † | 10.99 / 7.48 / 7.19 | −1.30 |

E3 is a **sensitivity experiment, not a recommended configuration** — both baselines score lower under it.
Its purpose is to test the point-budget hypothesis, and its answer is that the budget explains part of Line
A's loss and none of Line B's. Even at 32768 points and observed-first ordering, Line A PDANS (70.06) is
still 12 AP below the original baseline.

---

## 2. CenterPoint, full validation (3769 frames), all classes

Source: [`results/main_tables/centerpoint_full_val_exact4n_ap_r40.csv`](../results/main_tables/centerpoint_full_val_exact4n_ap_r40.csv)
(`observed_first` track), baselines from
[`results/main_tables/centerpoint_full_val_baselines_e1_ap_r40.csv`](../results/main_tables/centerpoint_full_val_baselines_e1_ap_r40.csv)

3D AP_R40, Easy / Moderate / Hard:

| Input | Car | Pedestrian | Cyclist |
|---|---|---|---|
| Original baseline | 88.39 / **79.28** / 76.74 | 54.04 / **50.65** / 46.25 | 79.24 / **64.61** / 60.99 |
| Downsampled baseline | 81.40 / **64.60** / 59.97 | 27.20 / **24.57** / 21.67 | 25.81 / **15.46** / 14.49 |
| Line A · PDANS | 82.44 / 64.47 / 60.81 | 49.59 / 45.25 / 41.68 | 71.06 / 46.10 / 43.48 |
| Line A · PU-GCN | 80.01 / 59.93 / 56.57 | 47.52 / 44.50 / 40.83 | 70.71 / 45.60 / 42.96 |
| Line A · PU-EdgeFormer | 68.04 / 47.25 / 44.17 | 42.15 / 37.08 / 33.86 | 54.83 / 35.82 / 34.11 |
| Line A · PU-Net † | 22.81 / 14.99 / 14.19 | 24.48 / 21.69 / 19.39 | 37.06 / 24.40 / 23.45 |
| Line B · PDANS | 69.62 / 46.75 / 42.59 | 31.47 / **28.20** / 24.76 | 28.12 / 15.52 / 14.90 |
| Line B · PU-GCN | 60.42 / 39.07 / 34.97 | 27.74 / 24.96 / 21.59 | 30.98 / **16.85** / 16.19 |
| Line B · PU-EdgeFormer | 39.38 / 24.75 / 21.67 | 17.40 / 15.60 / 13.65 | 13.49 / 7.04 / 6.93 |
| Line B · PU-Net † | 17.53 / 11.72 / 10.44 | 14.05 / 11.92 / 10.53 | 8.74 / 5.02 / 4.75 |

**The only positives in the entire matrix**, both on Line B against the *downsampled* baseline:
PDANS Pedestrian **+3.63**, PU-GCN Cyclist **+1.39** (plus PU-GCN Pedestrian +0.39 and PDANS Cyclist +0.06,
both effectively zero).

Two reasons not to build on these. First, they occur only on the classes with the smallest and least stable
GT populations, and only against the weakest baseline in the study. Second, Car — the class with reliable
statistics — is negative by 17.85 in the same run. A method that helps only where measurement is worst and
hurts where it is best is showing noise structure, not capability.

Both tracks (`reconstructed_e1` and `observed_first`) are in the CSV and agree to within 0.05 AP on Line B
and within 1.6 AP on Line A, where observed-first ordering slightly helps.

---

## 3. Paired three-class region-split, pilot256

Source: [`results/region_split/paired_region_split_pilot256_all_methods.csv`](../results/region_split/paired_region_split_pilot256_all_methods.csv)

Δ vs the paired region-split baseline (baselines: Car 77.82 / Ped 58.21 / Cyc 78.29 for 3D Moderate):

| Method | Car 3D | Car BEV | Ped 3D | Ped BEV | Cyc 3D | Cyc BEV |
|---|---:|---:|---:|---:|---:|---:|
| PDANS | −8.94 | −7.28 | **−0.14** | −2.23 | −6.71 | −1.45 |
| PU-GCN | −16.31 | −16.43 | −2.74 | −3.23 | −20.82 | −25.22 |
| PU-EdgeFormer | −16.54 | −18.44 | −2.07 | −4.20 | −22.11 | −25.43 |
| PU-Net-fixed | −51.64 | −54.65 | −33.19 | −33.16 | −49.37 | −51.26 |

**All 24 Moderate endpoints negative.** This is the strongest single piece of evidence in the study, because
region-split removes point loss inside the detection domain entirely — the usual escape hatch is closed.

The CSV also contains Easy and Hard. Across all 72 endpoints (4 methods × 3 classes × 2 metrics × 3
difficulties) exactly **two** are positive: PDANS Pedestrian 3D Hard at +0.33 and PU-EdgeFormer Pedestrian
3D Easy at +0.38. Both are far inside the noise floor.

---

## 4. Line A vs Line B under repaired patch extraction

Source: [`results/line_b_patch/split_region_line_a_vs_line_b_pilot256_car.csv`](../results/line_b_patch/split_region_line_a_vs_line_b_pilot256_car.csv)

### The patch problem and its repair

`surface-c32` requires `min_ball_points=2048`. On Line B at radius 2 m this **throws** — Line B has only
~30k points per frame, and the densest 2 m ball in a whole frame holds just **1,383**. So Line B had been
running on the older `cover_knn_v3` extractor, which was independently known to be harmful.

Widening the primary radius to 4 m fixes it completely (20-frame validation):

| | old Line B config (`cover_knn_v3`) | **repaired `c2048` r=4 m** |
|---|---:|---:|
| unique support p50 / p10 | 314 / 256 | **2048 / 2048** |
| duplicate-filled rows | 65.5% | **0%** |
| source point coverage | — | **99.96%** (12 of 30,067 uncovered) |
| XY diameter p50 | 15.14 m | **11.10 m** (*more* local) |
| XY diameter p90 | 28.90 m | 65.17 m (the only regression) |
| patches per frame | ~72 | ~30 (15 primary + 16 supplementary) |

The mechanism is `supplement_expands_radius: true` with `supplement_knn_floor: 2048` — supplementary centers
grow their radius until they gather 2048 unique points, at the cost of a few very wide patches in sparse
regions.

This mattered because it meant **every historical Line B result had been computed on inputs known to be
degraded**, so Line B had never been fairly tested.

### The result after repair

Car 3D AP_R40, each line against its own paired region-split baseline:

| Variant | BBox Mod | BEV Mod | 3D Mod | Δ 3D Mod | empty frames |
|---|---:|---:|---:|---:|---:|
| **Line A** baseline (surface-c32, r=2 m) | 87.62 | 83.69 | **71.63** | — | — |
| Line A · PDANS | 79.74 | 74.00 | 63.13 | **−8.50** | — |
| Line A · PU-GCN | 70.01 | 66.17 | 54.47 | −17.16 | — |
| Line A · PU-EdgeFormer | 65.22 | 59.66 | 50.38 | −21.25 | — |
| Line A · PU-Net-fixed | 25.05 | 22.42 | 17.14 | −54.49 | — |
| **Line B** baseline (c2048, r=4 m) | 76.43 | 72.75 | **64.04** | — | 9 |
| Line B · PDANS | 53.07 | 48.46 | 36.62 | **−27.43** | 14 |
| Line B · PU-GCN | 33.99 | 33.07 | 24.96 | −39.08 | 58 |
| Line B · PU-EdgeFormer | 30.19 | 25.35 | 21.24 | −42.80 | 59 |
| Line B · PU-Net-fixed | 6.00 | 4.20 | 2.40 | −61.64 | 31 |

**The hypothesis is falsified.** Unique support, zero duplication and 99.96% coverage were all achieved, and
Line B's relative deficit is still three times Line A's. The empty-frame column shows the severity: PU-GCN
and PU-EdgeFormer erase detection entirely on ~23% of frames.

The CSV also contains two further Line B variants, neither of which helps: raw E1 input (PDANS −20.0) and
cross-patch consensus selection (PDANS −24.2).

### Retracted claims

Three earlier conclusions of ours were wrong and are recorded here so they are not re-cited:

- ~~"surface-c32 is physically impossible on Line B"~~ — false; r=4 m works.
- ~~"locality and uniqueness are mutually exclusive on Line B"~~ — false; the repaired config achieves both,
  and is in fact *more* local at p50.
- ~~"one cell of the 2×2 design is empty"~~ — false.

---

## 5. Dose–response

Source: [`results/dose_response/combined_ratio_results.csv`](../results/dose_response/combined_ratio_results.csv)
· 256 frames, Original line, baseline **82.66**

Instead of replacing the whole cloud, generated points are inserted at a controlled ratio.

**Fine protocol** (nested E2 replacement), Car 3D AP_R40 Moderate:

| ratio | PDANS | PU-GCN | PU-EdgeFormer | PU-Net | matched real-point control |
|---|---:|---:|---:|---:|---:|
| 2.5% | **85.10** (+2.43) | 82.69 (+0.03) | 81.97 (−0.69) | 79.10 (−3.56) | 84.42 |
| 5.0% | 82.37 (−0.29) | 82.17 (−0.49) | 82.08 (−0.58) | 77.82 (−4.84) | 82.52 |
| 7.5% | 82.25 (−0.42) | 81.88 (−0.78) | 79.39 (−3.27) | 75.64 (−7.03) | 84.35 |
| 10% | 82.42 (−0.24) | 79.65 (−3.01) | 77.04 (−5.62) | 71.67 (−10.99) | 83.86 |

**Coarse protocol** (independent sampling), PDANS: 10% → 82.54, 15% → 79.47, 25% → 77.90, 35% → 76.67,
40% → 75.22, 50% → 74.55. Monotone decline. Every other method declines faster.

Three observations, in order of importance:

1. **The matched control is the real comparison.** Filling the same budget with *real* points from the same
   frame scores 84.42 at 2.5%, so PDANS beats a same-count real-point control by only **+0.68**. Nearly all
   of the apparent +2.43 comes from having more points, not from having *generated* points.
2. **Picking 2.5% because it scored highest would be tuning on the evaluation set.** This is reported as a
   dose *curve*. There is no "chosen optimal dose" in this study — see
   [scope-and-limitations.md](scope-and-limitations.md).
3. **256 frames is optimistic by roughly 2 AP.** The 10% dose measures −0.24 here and −2.30 on the full 3769
   frames (79.95 vs 82.26). The +2.43 at 2.5% would very likely shrink substantially at full scale, and
   +2.43 is already close to the full-scale MDE₉₅ of 2.1–2.4 AP.

**No method at any ratio exceeds the baseline anywhere on the Downsampled line.**

---

## 6. V4 and the holdout

V4 inserts a very small number of generated points (~+2.4% of points, median **447.5 points/frame**) only
inside voxels that already contain real measurements. Its results are recorded because they are the most
positive in the project — and because they do not hold up.

| Protocol | Car 3D | Ped 3D | Cyc 3D |
|---|---:|---:|---:|
| native pilot256 | +0.26 (BEV −1.54) | +2.74 | +1.52 |
| native holdout64 | +4.07 | −0.83 | −3.93 |
| **paired region-split holdout64** | **+1.75** | **+7.75** | **+2.22** |

Source: [`results/region_split/paired_region_split_holdout64_v4.csv`](../results/region_split/paired_region_split_holdout64_v4.csv)

The paired region-split holdout64 row is positive on all six endpoints, which looks like the strongest result
in the study. It is not usable, for two independent reasons:

1. **V4 is not forward-legal.** It reads V3's internal detector proposals. See
   [detector-aware.md](detector-aware.md).
2. **The direction is not stable.** It flips with split, with class, and with PointRCNN's sampling
   realization (`workers=0` vs `workers=2`). holdout64 carries an MDE₉₅ well above 5 AP, so most of these
   cells are unreadable in any case.

What survives is the *mechanism* — restricting insertion to already-occupied voxels prevents a specific,
large harm — not the method.

---

## 7. TULIP

Source: [`results/tulip/centerpoint_tulip_full_val_ap_r40.csv`](../results/tulip/centerpoint_tulip_full_val_ap_r40.csv)

TULIP is a range-image LiDAR super-resolution method, structurally different from patch-based point
upsamplers. It is **the worst method tested**, comparable to the defective PU-Net wrapper.

CenterPoint, standard config, full 3769 frames, 3D Moderate:

| Input | Car | Pedestrian | Cyclist |
|---|---:|---:|---:|
| Original baseline | 79.28 | 50.65 | 64.61 |
| TULIP Line A | **31.77** (−47.5) | 15.98 (−34.7) | 4.59 (−60.0) |
| TULIP Line B | 17.68 | 2.99 | 0.08 |

TULIP does not follow exact-4N — it produces 29,795–51,404 points on Line A (0.41× the original) and
26,366–47,528 on Line B (1.51×), being a 64×1024 range-image back-projection. Intensity is preserved
(mean ≈ 0.20), so this is not a zero-fill artifact.

> **PointRCNN TULIP runs are not comparable.** They required `RPN.NUM_POINTS=4096` and
> `TEST.RPN_DISTANCE_BASED_PROPOSE=False` to avoid crashing, and **no same-config paired baseline exists**.
> The recorded Car 3D Moderate figures (Line A 35.02, Line B 16.97) must not be differenced against 82.26.

---

## The PU-Net caveat

Every PU-Net number marked † comes from a wrapper that does **not** perform the per-patch normalization and
inverse transform the pretrained network expects. These are **pipeline-defect results, not PU-Net capability
results**, and they should not be cited as evidence about PU-Net.

They are retained for two reasons: they were part of the executed protocol and removing them retroactively
would be selective reporting; and they usefully bound what a badly conditioned upsampling front-end does to
a detector — 8.38 AP against an 82.26 baseline.

A fixed variant (`PU-Net-fixed`) appears in the region-split and Line B patch tables and performs
substantially better (17.14 vs 8.38 on comparable protocols) while still finishing last among the four
methods.
