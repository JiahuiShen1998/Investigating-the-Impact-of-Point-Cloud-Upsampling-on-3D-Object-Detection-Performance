# Investigating the Impact of Point Cloud Upsampling on 3D Object Detection Performance

Experimental code, result tables, figures and analysis for a study of whether **learned point-cloud
upsampling, used as a pre-processing step in front of a frozen 3D detector, improves detection on KITTI.**

**Main axis** — **Dataset:** KITTI 3D Object Detection, `val` split (3769 frames) · **Detectors:** PointRCNN
and CenterPoint, both **frozen** (no retraining, no fine-tuning) · **Upsamplers:** PDANS, PU-GCN,
PU-EdgeFormer, PU-Net, TULIP · **Metric:** offline KITTI AP_R40 (BBox / BEV / 3D × Easy / Moderate / Hard),
Car IoU 0.7, Pedestrian & Cyclist IoU 0.5.

**Control axis** — ModelNet40 shape classification with PointNet++ **retrained from scratch at every point
count**, so the downstream network *does* adapt to the upsampled distribution. Six methods × two lines.
This exists to test whether the main axis's negative result is an artifact of freezing the detector.
It is not: see [§7](#7-the-second-axis--modelnet40-with-the-classifier-retrained).

---

## Headline finding

> Under a strict *exact-4N* output-budget protocol in which every observed point is preserved and only the
> detector input changes, **none of the four upsamplers improves either detector on the full validation set.**
> The best method (PDANS) still costs **−15.03 AP** on PointRCNN Car Moderate 3D and **−14.81 AP** on CenterPoint.
> On a paired three-class region-split protocol, **24 out of 24 Moderate endpoints are negative.**

![Moderate AP_R40 delta against each line's own baseline, across both detectors, both lines, all classes and metrics](figures/mechanism/delta_matrix.png)

*Moderate AP_R40 delta against **each line's own baseline**. `PO` = PointRCNN, `CE` = CenterPoint;
`LA` = Line A, `LB` = Line B. Every Car endpoint is deeply negative on both detectors. The only warm cells
in the entire matrix are the bottom six — CenterPoint Line B Pedestrian and Cyclist, measured against the
weakest baseline in the study.*

Three secondary results matter as much as the primary one, because each closes an obvious escape route:

1. **The failure is not a point-budget artifact.** Relaxing PointRCNN's 16384-point budget to 32768 recovers
   only +2.84 … +10.55 AP on Line A and **nothing** on Line B (−1.30 … −0.04). CenterPoint's Line B never hits
   its 40000-voxel cap and still collapses. Truncation amplifies the damage; it does not cause it.
2. **Most small positive results in this problem are unreadable.** A 16-seed probe that changed *only the
   evaluator's point-sampling realization* — same inputs, same weights, same splits — gives a paired-delta
   standard deviation of **1.77 AP** (MDE₉₅ = **3.47 AP**). A previously reported `+1.22 AP` gain turned out to
   be the maximum of 16 draws; the true effect is **−0.44 ± 1.77**. See [docs/measurement-noise.md](docs/measurement-noise.md).
3. **Retraining the downstream network does not rescue it either.** On the ModelNet40 control axis, where
   PointNet++ *is* retrained at every point count, the densification line is still uniformly negative
   (5 of 5 methods below baseline). See [docs/modelnet40.md](docs/modelnet40.md).

**What this study does *not* claim:** it rejects *the tested post-hoc, full-cloud upsampling pipelines*, not
the idea that upsampling can ever help detection. Scope boundaries are stated explicitly in
[docs/scope-and-limitations.md](docs/scope-and-limitations.md).

---

## The research question

The question is deliberately *not* "can we make a point cloud 4× denser?" — that is trivially solvable. It is:

> When the **output point count is held exactly constant**, **every observed measurement is preserved**, and the
> **detector is unchanged**, can a learned upsampler recover useful surface evidence from sparse LiDAR and
> improve 3D detection?

Two experimental lines answer two different versions of it:

| Line | Construction | Question | Free oracle? |
|---|---|---|---|
| **Line A — densification** | keep all `N` observed points, generate `3N` → `4N` | Does adding points help when the scan is *already complete*? | **No.** The observed cloud is both the input and the only reference. |
| **Line B — restoration** | deterministic 4× downsample to `M = ⌊N/4⌋`, keep `M`, generate `3M` → `4M ≈ N` | Can we recover the original sensor resolution? | **Yes** — the original cloud. Headroom is **+16.51 AP** (65.75 → 82.26). |

This split is the core of the design: Line A has no target to optimize toward, so its ceiling is "do no harm";
Line B has a measurable target and a proven headroom, so its failure is a genuine capability result.

---

## Repository layout

```
├── docs/                    Written analysis — start here
│   ├── protocol.md              exact-4N, Line A/B, E1/E2/E3, region-split, detector configs
│   ├── results.md               every result table with commentary
│   ├── mechanism.md             why upsampling hurts: four measured mechanisms
│   ├── measurement-noise.md     σ, MDE, the 16-seed probe, subset-size power curve
│   ├── detector-aware.md        V1–V5 selectors and the forward-only constraint
│   ├── modelnet40.md            the second axis: what happens when you DO retrain
│   ├── scope-and-limitations.md what is and is not established
│   ├── related-work.md          references + triage of "detection-oriented" upsamplers
│   └── reproduce.md             how to re-run each stage
├── results/                 Raw numbers (CSV / JSON) — the source of every table in docs/
│   ├── main_tables/             full-val AP for both detectors, E1/E2/E3
│   ├── region_split/            paired three-class region-split, V1 ablations
│   ├── line_b_patch/            Line A vs Line B under repaired patch extraction
│   ├── dose_response/           insertion-ratio sweeps + matched real-point controls
│   ├── variance/                16-seed probe, subset-size power probe
│   ├── mechanism/               voxel budgets, point counts, GT transition tables
│   └── tulip/                   range-image super-resolution baseline
├── figures/                 Analysis figures and qualitative frame comparisons
├── reports/                 Full slide decks (PDF, EN + CN)
├── modelnet40/              Second axis: ModelNet40 x PointNet++, classifier RETRAINED
│   ├── reports/                 geometry-vs-Original and classification summaries
│   ├── figures/                 accuracy, geometry-vs-accuracy, interactive viewers
│   ├── presentations/           decks + the revision notes defining the geometry protocol
│   ├── configs/  scripts/  jobs/
└── code/                    Pipeline source
    ├── protocol/                exact-4N construction and verification
    ├── prepare/                 method adapters + detector input builders
    ├── evaluate/                detector runners, AP evaluation, variance probes
    ├── analysis/                retention, geometry, voxel and transition analysis
    └── visualize/               figure and deck generation
```

---

## Results

### 1. Full validation set, PointRCNN, Car 3D AP_R40

3769 frames. `E2` is PointRCNN's canonical 16384-point detector input.
Source: [`results/main_tables/pointrcnn_full_val_e1_e2_ap_r40.csv`](results/main_tables/pointrcnn_full_val_e1_e2_ap_r40.csv)

| Input | BBox Mod | BEV Mod | **3D Mod** | Δ vs own baseline |
|---|---:|---:|---:|---:|
| Original cloud (baseline A) | 94.08 | 88.98 | **82.26** | — |
| Downsampled ×4 (baseline B) | 79.95 | 76.40 | **65.75** | — |
| Line A · PDANS | 81.75 | 78.02 | **67.22** | −15.03 |
| Line A · PU-GCN | 71.77 | 66.79 | **58.28** | −23.98 |
| Line A · PU-EdgeFormer | 58.80 | 53.83 | **44.96** | −37.30 |
| Line A · PU-Net † | 23.89 | 18.74 | **8.38** | −73.88 |
| Line B · PDANS | 60.33 | 54.57 | **44.08** | −21.67 |
| Line B · PU-GCN | 38.61 | 36.19 | **28.68** | −37.07 |
| Line B · PU-EdgeFormer | 33.49 | 27.74 | **20.57** | −45.18 |
| Line B · PU-Net † | 20.51 | 15.52 | **8.78** | −56.97 |

† This PU-Net wrapper omits the per-patch normalization / inverse transform the pretrained network expects.
Its numbers are a **pipeline-defect** result, not a PU-Net capability result, and are reported only for completeness.

Method ordering — **PDANS > PU-GCN > PU-EdgeFormer > PU-Net** — is identical on both detectors.

### 2. Full validation set, CenterPoint, 3D AP_R40 Moderate, all three classes

Source: [`results/main_tables/centerpoint_full_val_exact4n_ap_r40.csv`](results/main_tables/centerpoint_full_val_exact4n_ap_r40.csv)

| Input | Car | Pedestrian | Cyclist |
|---|---:|---:|---:|
| Original cloud (baseline A) | **79.28** | **50.65** | **64.61** |
| Downsampled ×4 (baseline B) | **64.60** | **24.57** | **15.46** |
| Line A · PDANS | 64.47 (−14.81) | 45.25 (−5.40) | 46.10 (−18.50) |
| Line A · PU-GCN | 59.93 (−19.35) | 44.50 (−6.15) | 45.60 (−19.01) |
| Line A · PU-EdgeFormer | 47.25 (−32.03) | 37.08 (−13.57) | 35.82 (−28.78) |
| Line A · PU-Net † | 14.99 (−64.29) | 21.69 (−28.97) | 24.40 (−40.21) |
| Line B · PDANS | 46.75 (−17.85) | **28.20 (+3.63)** | 15.52 (+0.06) |
| Line B · PU-GCN | 39.07 (−25.53) | 24.96 (+0.39) | **16.85 (+1.39)** |
| Line B · PU-EdgeFormer | 24.75 (−39.85) | 15.60 (−8.97) | 7.04 (−8.42) |
| Line B · PU-Net † | 11.72 (−52.88) | 11.92 (−12.65) | 5.02 (−10.44) |

The only positive cells in the entire full-validation matrix are the three bolded/near-zero Line B
Pedestrian and Cyclist entries. Car — the class with a reliable, well-populated GT distribution — is
negative everywhere, by wide margins.

### 3. Paired three-class region-split, pilot 256 frames

Region-split removes the detector's own point budget as a confounder: the frame is recursively partitioned
using **only test-frame point coordinates** (no GT, no predictions, no AP) so that no region exceeds 16384
points, giving **zero point loss inside the detection domain**. Predictions merge by core-region ownership
followed by global class-wise rotated-BEV NMS.
Source: [`results/region_split/paired_region_split_pilot256_all_methods.csv`](results/region_split/paired_region_split_pilot256_all_methods.csv)

Δ vs the **paired** region-split baseline, 3D AP_R40 Moderate:

| Method | Car | Pedestrian | Cyclist |
|---|---:|---:|---:|
| PDANS | −8.94 | **−0.14** | −6.71 |
| PU-GCN | −16.31 | −2.74 | −20.82 |
| PU-EdgeFormer | −16.54 | −2.07 | −22.11 |
| PU-Net-fixed | −51.64 | −33.19 | −49.37 |

**24 of 24 Moderate endpoints (3D and BEV × 3 classes × 4 methods) are negative.** The closest any method
comes to parity is PDANS on Pedestrian 3D at −0.14.

> ⚠️ Region-split numbers are **not** comparable to native full-frame numbers, and not comparable across
> workspaces — the partition granularity depends on the densest source present in the same workspace.
> Always subtract the paired baseline from the same workspace. See [docs/protocol.md](docs/protocol.md).

### 4. Line B with repaired patch extraction

A live hypothesis was that Line B failed because its patch extractor was degenerate: the historical
configuration filled 65.5% of each patch with duplicated rows and had a median of only 314 unique support
points. A repaired configuration (`c2048`, radius 4 m) achieves **2048 unique points per patch, 0% duplicate
fill, and 99.96% source coverage** — and the hypothesis still fails.
Source: [`results/line_b_patch/split_region_line_a_vs_line_b_pilot256_car.csv`](results/line_b_patch/split_region_line_a_vs_line_b_pilot256_car.csv)

Car 3D AP_R40 Moderate, each line against its own paired region-split baseline:

| Method | Line A (surface-c32, r=2 m) | Line B (c2048, r=4 m, repaired) |
|---|---:|---:|
| paired baseline | 71.63 | 64.04 |
| PDANS | 63.13 (**−8.50**) | 36.62 (**−27.43**) |
| PU-GCN | 54.47 (−17.16) | 24.96 (−39.08) |
| PU-EdgeFormer | 50.38 (−21.25) | 21.24 (−42.80) |
| PU-Net-fixed | 17.14 (−54.49) | 2.40 (−61.64) |

Unique support, zero duplication and near-total coverage were all achieved, and Line B's relative deficit
(−27.43) is still **three times** Line A's (−8.50). Patch degeneracy was not the cause. Worse, the methods
produce frames with *no detections at all* — 58 and 59 empty frames for PU-GCN and PU-EdgeFormer versus 9
for the baseline.

Note this comparison is *generous* to the methods: inside region-split the baseline's real points are
randomly duplicated **6.98×** to fill each region (85.7% fill) while the methods only need **1.75×** (42–44%).
The methods lose 27–62 AP while holding that advantage.

### 5. Dose–response: how many generated points can be tolerated?

256 frames, Original line, baseline 82.66. Generated points are inserted at a controlled ratio instead of
replacing the whole cloud. Source: [`results/dose_response/combined_ratio_results.csv`](results/dose_response/combined_ratio_results.csv)

| Insertion ratio | 2.5% | 5% | 7.5% | 10% | → 50% (coarse) |
|---|---:|---:|---:|---:|---:|
| PDANS 3D Mod | **85.10** | 82.37 | 82.25 | 82.42 | 74.55 |
| Δ vs baseline | +2.43 | −0.29 | −0.42 | −0.24 | −8.11 |
| **Δ vs matched real-point control** | **+0.68** | −0.14 | −2.11 | −1.44 | — |

The last row is the one that matters. Filling the same budget with *real* points from the same frame scores
84.42, so PDANS beats a same-count real-point control by only **+0.68 AP**. Almost all of the apparent
`+2.43` is the effect of having more points, not of having *generated* points.

Two further cautions apply, and both point the same way:

- **Selecting 2.5% because it scored best is hyperparameter tuning on the evaluation set.** This dose sweep
  is reported as a *curve*, not as a chosen operating point. See [docs/scope-and-limitations.md](docs/scope-and-limitations.md).
- **The 256-frame subset is optimistic by roughly 2 AP.** The 10% dose measures −0.24 on 256 frames and
  −2.30 on the full 3769. The `+2.43` at 2.5% would very likely shrink substantially at full scale.

No dose, no ratio and no method exceeds the baseline anywhere on the Downsampled line.

### 6. TULIP (range-image super-resolution)

Included as a structurally different family — LiDAR range-image super-resolution rather than patch-based
point upsampling. It is the **worst** method tested.
Source: [`results/tulip/centerpoint_tulip_full_val_ap_r40.csv`](results/tulip/centerpoint_tulip_full_val_ap_r40.csv)

CenterPoint, standard config, full 3769 frames, 3D Moderate: Line A Car **31.77** vs 79.28 original
(**−47.5**), Pedestrian 15.98, Cyclist 4.59; Line B Car 17.68, Pedestrian 2.99, Cyclist 0.08.

> The PointRCNN TULIP runs required a non-standard config (`RPN.NUM_POINTS=4096`,
> `TEST.RPN_DISTANCE_BASED_PROPOSE=False`) to avoid crashing, and therefore **have no same-config paired
> baseline**. Their numbers must not be differenced against 82.26.

### 7. The second axis — ModelNet40, with the classifier retrained

The most natural objection to everything above is *"of course it didn't help — you never let the network
adapt."* This axis removes that objection. On ModelNet40, **PointNet++ is retrained from scratch at every
point count**, so it trains on the upsampled distribution. Task is shape classification; 6 methods × 2 lines;
2468 test samples. Full analysis: [docs/modelnet40.md](docs/modelnet40.md)

Overall accuracy, `Final` (epoch-200) column — the clean one, see caveat below:

| Line A (baseline = Original 1024) | | Line B (baseline = Downsampled 256) | |
|---|---:|---|---:|
| **Original baseline** | **91.31%** | **Downsampled ×4 baseline** | **90.46%** |
| PU-GCN 4096 | 91.00% (−0.32) | **PU-Net 1024** | **90.65% (+0.19)** |
| PDANS 4096 | 90.87% (−0.44) | PU-GCN 1024 | 89.63% (−0.83) |
| EAR 4096 | 90.85% (−0.46) | PDANS 1024 | 89.46% (−1.00) |
| PU-Net 4096 | 90.55% (−0.76) | PU-EdgeFormer 1024 | 88.58% (−1.89) |
| PU-EdgeFormer 4096 | 90.13% (−1.18) | EAR 1024 | 88.02% (−2.44) |

**Line A stays uniformly negative even with retraining** — all five methods below baseline on both the
`Best` and `Final` columns. On Line B, PU-Net is the **only** method in this entire study to beat its own
baseline against a retrained downstream network: +0.42 pp on `Best`, +0.19 pp on `Final`, against 1.10 pp
of available headroom. It recovers at most 38% of what downsampling destroyed and remains 0.68 pp below the
original cloud.

Two things this adds beyond the KITTI tables:

- **Geometry and task performance are decoupled on Line A and coupled on Line B**, and they couple through
  *coverage*, not mean error. PU-EdgeFormer has by far the best Hausdorff distance on Line A (0.0457) and
  finishes last in accuracy; PU-GCN has the most uniform distribution (NUC 0.523 vs the Original's own 1.081)
  and still loses. On Line B, PU-Net nearly halves Hausdorff distance (0.199 → 0.108) and normalizes NUC
  (2.09 → 1.08) — and it is the one classification winner. This is the same shape of finding as the KITTI
  scatter above, reached from a different direction.
- **It corroborates the PU-Net wrapper diagnosis.** PU-Net is the worst method on KITTI and the best on
  ModelNet40 Line B. Different adapters; the KITTI one is missing a normalization step.

> ⚠️ **ModelNet40's PointNet++ setup has no validation split** — the "best" checkpoint is chosen when *test*
> accuracy improves, so `Best OA` is selected on the evaluation set. `Final OA` is quoted above for that
> reason. Also: these are single training runs with no variance estimate, so **+0.19 pp is not an
> established effect.**

---

## Why it fails — four measured mechanisms

Full detail and per-frame evidence in [docs/mechanism.md](docs/mechanism.md).

**1. Generated points crowd out real measurements inside the detector's budget.**
After exact-4N upsampling, only **23.3–26.6%** of the 16384 rows PointRCNN actually consumes are observed
rows, and only **20.8–23.7%** of the distinct original measurements survive at all. The original cloud's
0.1 m voxel coverage falls to **41.5–64.1%**. The detector is fed a cloud that is 4× larger and carries
roughly a quarter of the original evidence.

**2. Generated geometry does not land on real surfaces.**
At 0.2 m voxel resolution, generated points hit a genuinely occupied voxel only **47.5%** of the time for
PDANS, falling to **17.2%** for PU-Net. Correspondingly **45.0–68.0%** of occupied voxels in the upsampled
cloud have no real support at all. The upsamplers do not merely add redundant points — they add *wrong* ones.

![Car Moderate 3D AP delta plotted against generated-point 0.2 m voxel precision, for both detectors and both lines](figures/mechanism/support_vs_ap.png)

*Detector loss tracks generation quality almost monotonically. PU-Net, at ~18% voxel precision, loses ~70 AP;
PDANS, at ~47%, loses ~15. Line B (right) sits on the same trend at systematically worse precision. This is
the clearest single statement that the failure is driven by **what the methods generate**, not by the
detector or by point count.*

**3. New voxel occupancy is itself the damage, not just point error.**
The single cleanest causal result in the project: a constraint forbidding generated points from activating
*any* new voxel repairs CenterPoint's large Car regression on its own. Occupancy is a first-class harm channel
for voxel-based detectors, independent of how accurate the generated coordinates are.

**4. Budget truncation amplifies but does not cause.**
CenterPoint's pre-cap voxel count rises from a median of 14944 (original, 0 frames hitting the 40000 cap) to
36913 / 45108 / 46182 / 55384 for PDANS / PU-GCN / PU-EdgeFormer / PU-Net, hitting the cap in 6 / 29 / 29 / 32
of 32 sampled frames. But **Line B never hits the cap at all and still collapses**, and E3's relaxed
32768-point budget recovers nothing on Line B. Truncation is an amplifier confined to Line A.

Ground-truth transition tables agree: the fraction of Car objects that go from a baseline true positive to a
false negative runs 23.1% (PDANS) → 80.9% (PU-Net) on Line A and 35.4% → 76.5% on Line B.

---

## The measurement-noise result

This may be the most transferable contribution, because it applies to anyone comparing detector inputs at
this scale. Details and the full seed table: [docs/measurement-noise.md](docs/measurement-noise.md).

PointRCNN's evaluation path calls `np.random.seed(666)` and then samples points. A fixed seed makes a run
**bit-reproducible**, but it is still a *single draw* from a sampling distribution whose spread had never
been measured. Freezing a seed buys reproducibility, not comparability.

Sweeping 16 seeds while changing **nothing but the evaluator's sampling realization**:

| | mean | sd | 95% CI on sd |
|---|---:|---:|---|
| baseline arm, 3D Moderate | 80.998 | 1.198 | 0.88 – 1.86 |
| method arm, 3D Moderate | 80.560 | 1.086 | 0.80 – 1.68 |
| **paired delta** | **−0.438** | **1.769** | 1.31 – 2.74 |

Three consequences:

- **MDE₉₅ = 3.47 AP** on this track. Any reported gain below that is not distinguishable from resampling noise.
- **Pairing on the same seed makes it worse, not better.** The two arms correlate at **r = −0.198**, so
  `sd(delta) = 1.769` exceeds either arm's own sd. Differing fill counts consume different numbers of RNG
  steps and desynchronize the random streams; the noise is not common-mode.
- **n = 4 is not enough to estimate σ.** At n=4 the baseline arm's sd looks like 0.32; at n=16 it is 1.198.

A separate subset-size power probe (200 resamples of completed full-val predictions) gives the frame-count
side of the same picture:

| frames | 20 | 50 | 100 | 256 | 512 |
|---|---:|---:|---:|---:|---:|
| paired delta sd | 6.02 | 3.71 | 2.87 | 1.75 | 1.26 |
| **MDE₉₅** | **11.80** | 7.27 | 5.63 | 3.44 | 2.46 |

At 20 frames, an input whose true value is 81.99 measures anywhere in **52–90** with 90% probability — the
subset contains only ~41 Car Moderate GT objects while AP_R40 has 40 recall points. Extrapolating, full 3769
frames with a single seed still carries **MDE₉₅ ≈ 2.1–2.4 AP**.

> **Applicability:** the σ ≈ 1.1–1.8 figures were measured on the *region-split* path, where each region
> holds ≤16384 points and PointRCNN pads by random duplication. The native E2 path (exactly 16384 points,
> permutation only) is expected to be far quieter but **has not been measured**. Do not transfer 3.47 AP to
> the full-validation E2 main table.

---

## Methodological constraints

Three rules were fixed in advance and constrain everything above. They are stated here because several
otherwise-attractive designs are ruled out by them, and because two published-looking results in this project
were retracted for violating them.

**1. Forward-only, single-pass.** The pipeline must be strictly `raw cloud → upsampler → detector`. Using any
detector *runtime output* — RPN foreground scores, pre-NMS proposals, heatmap top-K, final boxes — to select
or generate points is not accepted, **even when completely GT-free**. It would fold the detector's own bias
into its input, and it is not deployable as a single forward pass.
*Legal alternative:* geometric gating computed from the raw cloud only — local PCA planarity/linearity,
kNN density and neighbourhood scale, height-band filtering, connected-component size.

**2. No label- or AP-based input selection.** KITTI labels, GT boxes, detector scores and AP may never
select points or thresholds that enter the detector. Analysis after the fact is fine; the test is simply
*does this quantity change the input file?* This also forbids the subtler violation of sweeping a
hyperparameter and reporting the best cell as the method's result.

**3. Development / holdout discipline.** `pilot256` is a development set — it was used to design and threshold
V1–V5. Every final claim must reproduce on the disjoint `holdout64` at a fixed seed.

Applying these rules, of the five detector-aware point selectors built, **only V1 is forward-legal**; V2–V5 all
read detector runtime products. And V1's headline `+1.22 AP` was then falsified by the 16-seed probe above.
The detector-aware line currently has **no surviving positive result**. See [docs/detector-aware.md](docs/detector-aware.md).

---

## Reproducing

Full instructions, environments and stage ordering: [docs/reproduce.md](docs/reproduce.md).

This repository contains **pipeline code, result tables and analysis** — not KITTI data, not detector
checkpoints, and not the ~TB of intermediate point clouds. To re-run you will need KITTI 3D Object Detection,
the two detector checkpoints, and the four upsampler implementations and weights, all cited below.

The stages are: `code/protocol/` builds exact-4N clouds and verifies the point budget →
`code/prepare/` runs the upsampler adapters and builds E1/E2/E3 and region-split detector inputs →
`code/evaluate/` runs the frozen detectors and offline KITTI AP → `code/analysis/` produces the retention,
geometry, voxel and transition tables → `code/visualize/` regenerates figures and decks.

---

## References

### Dataset and detectors

1. A. Geiger, P. Lenz, R. Urtasun. *Are We Ready for Autonomous Driving? The KITTI Vision Benchmark Suite.* CVPR 2012. [PDF](https://www.cvlibs.net/projects/autonomous_vision_survey/literature/Geiger2012CVPR.pdf)
2. S. Shi, X. Wang, H. Li. *PointRCNN: 3D Object Proposal Generation and Detection From Point Cloud.* CVPR 2019. [CVF](https://openaccess.thecvf.com/content_CVPR_2019/html/Shi_PointRCNN_3D_Object_Proposal_Generation_and_Detection_From_Point_Cloud_CVPR_2019_paper.html)
3. T. Yin, X. Zhou, P. Krähenbühl. *Center-Based 3D Object Detection and Tracking.* CVPR 2021. [CVF](https://openaccess.thecvf.com/content/CVPR2021/html/Yin_Center-Based_3D_Object_Detection_and_Tracking_CVPR_2021_paper.html)
4. C. R. Qi, L. Yi, H. Su, L. J. Guibas. *PointNet++: Deep Hierarchical Feature Learning on Point Sets in a Metric Space.* NeurIPS 2017. [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2017/hash/d8bf84be3800d12f74d8b05e9b89836f-Abstract.html)
5. OpenPCDet Development Team. *OpenPCDet: An Open-source Toolbox for 3D Object Detection from Point Clouds.* 2020. [GitHub](https://github.com/open-mmlab/OpenPCDet)

### Upsampling methods evaluated

6. B. Zhang, S. Yang, H. Chen, C. Yang, J. Jia, G. Jiang. *Point Cloud Upsampling Using Conditional Diffusion Module with Adaptive Noise Suppression* (**PDANS**). CVPR 2025. [CVF](https://openaccess.thecvf.com/content/CVPR2025/html/Zhang_Point_Cloud_Upsampling_Using_Conditional_Diffusion_Module_with_Adaptive_Noise_CVPR_2025_paper.html)
7. G. Qian, A. Abualshour, G. Li, A. Thabet, B. Ghanem. *PU-GCN: Point Cloud Upsampling Using Graph Convolutional Networks.* CVPR 2021. [CVF](https://openaccess.thecvf.com/content/CVPR2021/papers/Qian_PU-GCN_Point_Cloud_Upsampling_Using_Graph_Convolutional_Networks_CVPR_2021_paper.pdf)
8. D. Kim, M. Shin, J. Paik. *PU-EdgeFormer: Edge Transformer for Dense Prediction in Point Cloud Upsampling.* ICASSP 2023. [arXiv:2305.01148](https://arxiv.org/abs/2305.01148)
9. L. Yu, X. Li, C.-W. Fu, D. Cohen-Or, P.-A. Heng. *PU-Net: Point Cloud Upsampling Network.* CVPR 2018. [CVF](https://openaccess.thecvf.com/content_cvpr_2018/html/Yu_PU-Net_Point_Cloud_CVPR_2018_paper.html)
10. B. Yang, P. Pfreundschuh, R. Siegwart, M. Hutter, P. Moghadam, V. Patil. *TULIP: Transformer for Upsampling of LiDAR Point Clouds.* CVPR 2024. [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Yang_TULIP_Transformer_for_Upsampling_of_LiDAR_Point_Clouds_CVPR_2024_paper.html)

### Feasibility-checked, not in the main tables

11. Y. Liu, R. Chen, Y. Li, Y. Li, X. Tan. *SPU-PMD: Self-Supervised Point Cloud Upsampling via Progressive Mesh Deformation.* CVPR 2024. [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Liu_SPU-PMD_Self-Supervised_Point_Cloud_Upsampling_via_Progressive_Mesh_Deformation_CVPR_2024_paper.html)
12. H. Huang, S. Wu, M. Gong, D. Cohen-Or, U. Ascher, H. Zhang. *Edge-Aware Point Set Resampling* (**EAR**). ACM TOG 2013.

A triage of five further "detection-oriented" upsamplers (PUDet, GFAS, DAPU, PDANet, TULIP) — availability,
whether they are pre-processing at all, and whether their claimed gains exceed this study's MDE — is in
[docs/related-work.md](docs/related-work.md). Its short version: three of them are *inside* the detector and
require joint retraining, so reproducing them would not test this question at all.

---

## Citing this work

If you use this protocol, the result tables, or the noise-floor measurement, please cite the repository via
[`CITATION.cff`](CITATION.cff).

The two artifacts most likely to be independently useful are the **exact-4N fairness protocol**
(equal output count, full observation preservation, frozen detector, deterministic and label-free sampling)
and the **measurement-noise floor** — evidence that gains under ~2–3 AP in this setting need a variance
estimate before they can be called gains at all.

## License

Code in this repository is released under the [MIT License](LICENSE). KITTI data, detector checkpoints and
third-party upsampler implementations remain under their own licenses and are not redistributed here.

---

*A Chinese summary of this document is available at [README.zh-CN.md](README.zh-CN.md).*
