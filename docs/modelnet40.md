# The ModelNet40 axis: what happens when you *do* retrain

The KITTI study freezes both detectors. The single most natural objection to it is therefore:
*"of course upsampling doesn't help — you never let the network adapt to the new distribution."*

This branch of the work answers that objection on an independent axis. On ModelNet40, **PointNet++ is
retrained from scratch at every point count**, so the network sees the upsampled distribution during
training. The task is shape classification rather than detection, and the reference is a clean synthetic
surface rather than a LiDAR scan.

**The answer is still negative.** With retraining, on the complete-input line, all five upsamplers score
below the original 1024-point baseline. On the restoration line, exactly one method (PU-Net) beats the
degraded baseline by +0.42 pp — and remains 0.68 pp below the original.

Everything is under [`../modelnet40/`](../modelnet40/).

---

## Protocol

Two lines mirror the KITTI design, but the classifier is retrained rather than frozen:

| Line | Construction | Classifier |
|---|---|---|
| **A — densification** | Original 1024 → ×4 up → **4096** | PointNet++ **retrained from scratch at 4096** |
| **B — restoration** | Down ×4 → **256** → ×4 up → **1024** | PointNet++ **retrained from scratch at 256 and at 1024** |

- Six methods: EAR, PDANS, PU-Net, PU-GCN, PU-EdgeFormer, plus each line's baseline.
- 2468 valid test samples for all geometry metrics.
- **Geometry reference is the corresponding Original 1024 point cloud** — no mesh, no dense surface, no P2F.
  Original therefore has CD = HD = 0 by definition, and every method's CD/HD is a *distance from* Original.
  Lower is closer to the target, not "better than the target."

## Results

Geometry from `modelnet40/reports/modelnet40_geometry_vs_original_line{A,B}.csv`;
classification from `modelnet40/reports/modelnet40_pointnet2_line{A,B}_classification_summary.csv`.

### Line A — densification (baseline = Original 1024)

| Method | pts | CD vs Orig | HD vs Orig | NUC | Best OA | Δ pp | Final OA | Δ pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Original baseline** | 1024 | 0 | 0 | 1.081 | **91.95%** | — | **91.31%** | — |
| PU-GCN | 4096 | 0.0347 | 0.1019 | **0.523** | 91.63% | −0.32 | 91.00% | −0.32 |
| PDANS | 4096 | **0.0259** | 0.0838 | 0.662 | 91.62% | −0.33 | 90.87% | −0.44 |
| EAR | 4096 | 0.0292 | 0.0989 | 0.815 | 91.48% | −0.47 | 90.85% | −0.46 |
| PU-Net | 4096 | 0.0520 | 0.0881 | 0.606 | 90.95% | −1.00 | 90.55% | −0.76 |
| PU-EdgeFormer | 4096 | 0.0303 | **0.0457** | 0.675 | 90.54% | −1.41 | 90.13% | −1.18 |

**All five methods are below the baseline, on both accuracy columns — 10 of 10 endpoints negative.**
Quadrupling the point count of an already-complete shape, with the classifier retrained at that count,
does not help. This is the ModelNet40 analogue of KITTI Line A's "the ceiling is do-no-harm," and it holds
even though the retraining objection has been removed.

### Line B — restoration (baseline = Downsampled ×4, 256 points)

| Method | pts | CD vs Orig | HD vs Orig | NUC | Best OA | Δ pp | Final OA | Δ pp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Downsampled ×4 baseline** | 256 | 0.0464 | 0.1986 | 2.088 | **90.85%** | — | **90.46%** | — |
| **PU-Net** | 1024 | 0.0646 | **0.1083** | 1.084 | **91.27%** | **+0.42** | **90.65%** | **+0.19** |
| PDANS | 1024 | 0.0627 | 0.1905 | 1.065 | 90.34% | −0.51 | 89.46% | −1.00 |
| PU-GCN | 1024 | **0.0558** | 0.1514 | 1.513 | 90.06% | −0.79 | 89.63% | −0.83 |
| PU-EdgeFormer | 1024 | 0.0619 | 0.1776 | 1.121 | 89.32% | −1.53 | 88.58% | −1.89 |
| EAR | 1024 | 0.0767 | 0.1932 | 0.961 | 88.81% | −2.04 | 88.02% | −2.44 |

**PU-Net is the only method anywhere in this study to beat its own baseline on a retrained downstream
network.** The size of the win is the point: +0.42 pp on the test-selected column, +0.19 pp on the clean
one, against an available headroom of 1.10 pp (90.85 → 91.95). It recovers at most 38% of what
downsampling destroyed, and remains **−0.68 pp below the original cloud**.

---

## What this adds to the KITTI result

**1. It closes the retraining loophole.** The KITTI experiments cannot distinguish "upsampled points are
bad" from "the frozen detector was never trained on them." Here the network *is* trained on them, and Line
A is still uniformly negative. The most economical explanation covering both datasets is that ×4
densification of an already-adequate scan adds no recoverable information — not that the downstream model
was merely unadapted.

**2. Geometry and task performance are decoupled on Line A, and coupled on Line B.** This is the most
interesting structure in the table, and it matches the KITTI mechanism analysis.

On **Line A**, geometric quality does not predict accuracy at all:

- PU-EdgeFormer achieves by far the best Hausdorff distance (0.0457, less than half of PU-GCN's 0.1019)
  and finishes **last** in classification (−1.41 pp).
- PU-GCN achieves the most uniform distribution (NUC 0.523 against the Original's own 1.081) and still
  loses 0.32 pp.
- PDANS is closest in Chamfer distance (0.0259) and loses 0.33 pp.

The ranking by CD, by HD, by NUC and by accuracy are four different rankings.

On **Line B**, they align — and they align through *coverage*, not through average error:

- PU-Net cuts Hausdorff distance nearly in half (0.1986 → **0.1083**, the only large reduction) and pulls
  NUC from 2.088 to 1.084, essentially the Original's own value. It is the only classification winner.
- PU-GCN has the *best* Chamfer distance among Line B methods (0.0558) but leaves NUC *worse* than the
  degraded baseline in dispersion terms (1.513) — and loses 0.79 pp.

The quantity that tracks task performance is **worst-case coverage and distributional uniformity**, not
mean surface error. That is the same conclusion the KITTI side reaches from a different direction: there,
Car AP tracks *generated-point voxel precision* — how often a generated point lands where real structure
exists — rather than any average distance
(`figures/mechanism/support_vs_ap.png`, [mechanism.md](mechanism.md)).

**3. It corroborates that the KITTI PU-Net numbers are a pipeline defect, not the method.** PU-Net is the
worst method by a wide margin on KITTI (8.38 AP against an 82.26 baseline) and the **best** method on
ModelNet40 Line B. The two pipelines use different adapters; the KITTI wrapper is missing the per-patch
normalization and inverse transform that the pretrained network expects. The cross-dataset inversion is
independent evidence for that diagnosis. See the PU-Net caveat in [results.md](results.md).

**4. Method ordering does not transfer across datasets or tasks.** KITTI gives
PDANS > PU-GCN > PU-EdgeFormer > PU-Net on both detectors. ModelNet40 Line B gives
PU-Net > PDANS > PU-GCN > PU-EdgeFormer > EAR. Any claim of the form "method X is the best upsampler"
should be read as scoped to a dataset, a task, and a downstream model.

---

## Caveats

**ModelNet40's PointNet++ setup has no validation split.** The standard pipeline has train and test only,
and the "best" checkpoint is selected when *test* instance accuracy improves. **`Best OA` is therefore
selected on the evaluation set.** `Final OA` (epoch 200) is the clean column and is reported alongside
throughout. The conclusions do not change between them — PU-Net's Line B win shrinks from +0.42 pp to
+0.19 pp, and Line A stays uniformly negative — but the clean column is the one to quote. This is the same
class of problem the KITTI protocol rules out by construction; see
[scope-and-limitations.md](scope-and-limitations.md).

**CD and HD are computed across unequal cardinalities** (4096 vs 1024 on Line A, 256 or 1024 vs 1024 on
Line B). They measure discrete-set consistency, not continuous-surface accuracy. In particular, the Line B
256-point baseline shows a *lower* CD (0.0464) than every 1024-point upsampled version (0.0558–0.0767).
Do not read that as "downsampling improves geometry" — a sparse subset of true points has small one-sided
distances by construction. HD and NUC are the more informative columns on that line.

**No variance estimate exists for these accuracy numbers.** They are single training runs. The KITTI side
established that this problem's effect sizes routinely sit inside the measurement noise
([measurement-noise.md](measurement-noise.md)); no equivalent probe was run here. **A +0.19 pp difference
from a single retraining run should not be treated as established.** Re-running Line B with several
training seeds is the obvious missing experiment.

> ### ⚠️ Superseded tables still present in `modelnet40/reports/`
>
> A protocol revision on 2026-07-27 **deleted the dense-mesh / dense-surface geometry reference and removed
> P2F entirely**, and recomputed all geometry directly against the corresponding Original point cloud.
>
> These files predate that revision and contain **mesh-reference** geometry (recognizable because they list
> a non-zero CD ≈ 0.0495 for the Original baseline, which is now 0 by definition):
>
> - `modelnet40_final_thesis_summary_table_with_pu_edgeformer.{md,csv}`
> - `modelnet40_geometry_vs_classification_final_summary.{md,csv}`
> - anything reporting `exact P2F`
>
> **Their classification columns are still valid** — the revision did not touch training. Only the geometry
> columns are superseded. Current geometry lives in `modelnet40_geometry_vs_original_line{A,B}.csv`.
> Details: `modelnet40/presentations/ModelNet40_Presentation_Revision_Notes.md`.

---

## Contents of `modelnet40/`

| Path | Contents |
|---|---|
| `reports/` | Geometry-vs-Original tables (current), per-line and two-line classification summaries, per-sample metrics, generation and provenance audits |
| `figures/modelnet40/` | Accuracy absolute and delta plots per line, geometry delta plots, geometry-vs-accuracy scatters, qualitative point-cloud examples, interactive HTML viewers. Index: `figures/modelnet40/figure_index.md` |
| `presentations/` | Slide decks (PPTX + PDF) and the revision notes that define the current geometry protocol |
| `configs/` | Per-branch PointNet++ training configs, including the two-line ×4 set |
| `scripts/` | Generation, geometry evaluation, training and figure scripts |
| `jobs/` | HPC job submission scripts |

Datasets, checkpoints, logs and raw outputs (~12 GB) are not included; they live in the HPC workspace.
