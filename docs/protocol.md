# Experimental protocol

Everything in this study is constrained by one idea: **if you want to ask whether generated points carry
useful information, the comparison must not be won or lost by point count.** Most of the protocol below
exists to remove confounders that would otherwise let a method win for the wrong reason.

## Data and evaluation

- **Dataset:** KITTI 3D Object Detection benchmark.
- **Split:** the standard `val` split, **3769 frames**. Development subsets are drawn from it (below).
- **Metric:** offline KITTI AP_R40, computed by the official evaluation code.
- **IoU thresholds:** Car 0.7; Pedestrian and Cyclist 0.5.
- **Reported endpoints:** BBox / BEV / 3D × Easy / Moderate / Hard (AOS where available). Moderate is the
  headline number by KITTI convention.

### Subsets

| Name | Size | Role |
|---|---:|---|
| `full` | 3769 | Final claims. |
| `pilot256` | 256 | **Development set.** Used to design and threshold the V1–V5 selectors, so it cannot support a final claim on its own. |
| `holdout64` | 64 | **Disjoint holdout** — the first 64 val ids not in `pilot256`. Never used in design. |

A subset-size power analysis for these sizes is in [measurement-noise.md](measurement-noise.md). The short
version: 256 frames carries MDE₉₅ ≈ 3.4 AP and 64 frames is far worse, so small-subset results are screening
tools, not evidence.

## The exact-4N output protocol

Every upsampled frame contains **exactly `N` observed points plus `3N` generated points**, where `N` is the
input point count for that line. This is checked per frame, not on average; verification code is in
[`code/protocol/`](../code/protocol/).

Why it matters: an earlier audit of "4×" outputs found that one method's real expansion ratio was **1.008×**
and another's output was silently truncated at a 100k point cap. Comparisons across those outputs were
measuring pipeline artifacts. Exact-4N removes that entire class of error.

### Line A — densification

```
input:  N observed points (the original KITTI cloud)
output: N observed (all preserved) + 3N generated = 4N
```

Asks: **does adding points help when the scan is already complete?**

Line A has a structural problem worth stating plainly, because it bounds what any method can achieve here:
the observed cloud is simultaneously the input and the only available reference. There is no signal that
says whether a generated point is right or wrong, so there is no quality objective to optimize. **Line A's
ceiling is "do no harm."** The best measured result is −8.50 AP (PDANS, paired region-split).

### Line B — restoration

```
downsample: deterministic 4x -> M = floor(N/4) points
input:      M points
output:     M observed (all preserved) + 3M generated = 4M ~= N
```

Asks: **can a method recover the original sensor resolution?**

Line B is the scientifically stronger line because it has **a free oracle — the original cloud itself** — and
a proven headroom: the downsampled baseline scores 65.75 and the original scores 82.26, so **+16.51 AP** is
demonstrably available to anything that reconstructs the missing measurements. Line B's failure is therefore
a genuine statement about generation quality, not about the absence of a target.

## Three detector-input levels

The upstream exact-4N cloud is fixed; these describe how it reaches the detector.

**E1 — the raw exact-4N cloud.** No detector-side selection.

**E2 — PointRCNN's canonical input.** This is the real operating point:

1. FOV and range filtering,
2. **0.1 m voxel representative points**,
3. depth-band quota assignment over `[0,20) / [20,40) / [40,60) / [60,70.4]` by candidate count using
   largest-remainder allocation,
4. fixed **16384** points.

Deterministic, label-free and AP-free by construction.

**E3 — a 32768-point sensitivity experiment.** Observed points are placed first, then the budget is filled
from the same E1 generated pool. **E3 is not a better configuration** — both baselines actually score
1.6–1.9 AP *lower* under E3. It exists purely to test whether PointRCNN's point budget is the cause of the
failure. (It is not: see [mechanism.md](mechanism.md).)

## The region-split protocol

Introduced to eliminate the detector's point budget as a confounder entirely.

- The frame is **recursively partitioned using only test-frame point coordinates.** No GT, no predictions,
  no AP enter the partitioning.
- No region exceeds 16384 points, so **no point is dropped inside the detection domain**.
- Regions carry a **3 m halo** so objects on a boundary still see their context.
- Each predicted box is assigned to the core region containing its **center**.
- Merged predictions pass a global class-wise **rotated-BEV NMS at threshold 0.1**.

### Two hard rules for reading region-split numbers

> **1. Never difference a region-split number against a native full-frame number.** Always subtract the
> paired region-split baseline computed in the same run.
>
> **2. Never compare across workspaces.** Partition granularity depends on the densest source present in
> the same workspace, so the *baseline itself moves*: the same 256 frames score **81.18** in the V1 workspace
> and **71.63** in the surface-c32 workspace — a 9.5 AP swing in a quantity that is supposed to be fixed.

There is also a known confound inside this path, documented because it biases in the methods' favour:
because every region holds ≤16384 points, PointRCNN never subsamples and instead pads to 16384 by
**randomly duplicating existing points**. The two arms take unequal amounts of that padding — in the
surface-c32 workspace the baseline is padded to 85.7% duplicated rows (each real point copied ~6.98×) while
the methods need only 42–44% (~1.75×). The methods therefore lose 27–62 AP *while holding an advantage*.
This padding is also the dominant noise source measured in [measurement-noise.md](measurement-noise.md);
replacing it with deterministic fill (`np.resize`) would be lossless and should drive σ toward zero.

## Detector configurations (frozen)

Neither detector is retrained, fine-tuned, or reconfigured between conditions. **Only the input point cloud
changes.**

### PointRCNN

- `tools/cfgs/default.yaml` with the released `PointRCNN.pth`; Car-only.
- RPN input **16384** points.
- PointNet++ MSG radii `0.1/0.5 → 0.5/1.0 → 1.0/2.0 → 2.0/4.0`.
- RPN and RCNN score threshold 0.3; RCNN NMS 0.1.
- Intensity is **not** used as an input feature.
- A separate three-class OpenPCDet PointRCNN (`pointrcnn_8369.pth`, SHA256 `46a5a67e…`) is used for the
  three-class and region-split experiments.

### CenterPoint

- OpenPCDet `kitti_models/centerpoint.yaml` with `checkpoint_epoch_80.pth` (80 epochs on original KITTI).
- `MeanVFE → VoxelResBackBone8x → HeightCompression → BaseBEVBackbone → CenterHead`.
- Point-cloud range `[0, −40, −3, 70.4, 40, 1]`; voxel size `0.05 × 0.05 × 0.1` m.
- **Max 5 points per voxel; max 40000 voxels at test time.** No shuffling at test time.

These constants are *public configuration*, and using them for budget design is not detector feedback.
Using a detector's **runtime output** for the same purpose is — see [detector-aware.md](detector-aware.md).

## Fairness rules

1. Output point count is **exactly equal** across conditions.
2. Every observed point is **preserved**, with recorded provenance.
3. Only the input changes — **the detector and its weights are frozen**.
4. All sampling is **deterministic**.
5. **No GT labels, GT boxes, detector scores or AP** may select points or thresholds that enter the detector.
6. Screen at small scale, confirm at full scale.
7. Distinguish engineering bugs from protocol effects from genuine method capability.

Rule 5 has a subtle form that is easy to violate accidentally: sweeping a hyperparameter across the
evaluation set and reporting the best cell is selection on the evaluation set, even if no label was read
directly. The dose sweep in [results.md](results.md) is therefore presented as a curve, never as a chosen
operating point.
