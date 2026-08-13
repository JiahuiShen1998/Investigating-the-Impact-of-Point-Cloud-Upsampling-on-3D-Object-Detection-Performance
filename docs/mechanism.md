# Why upsampling hurts: four measured mechanisms

The headline result is negative, so the interesting question becomes *why*. Four mechanisms were isolated,
each with its own measurement. They are ordered by how much of the failure they explain.

Source data: [`results/mechanism/`](../results/mechanism/), plus the geometry and retention analyses in
[`code/analysis/`](../code/analysis/).

---

## 1. Generated points crowd out real measurements

PointRCNN consumes 16384 points. Exact-4N hands it a cloud four times larger. Something has to go, and what
goes is mostly real.

Line A, measured on 256 frames
(`results/kitti_unified_x4_input_preserving_e1_e2_20260718/reports/e2_observed_retention_v2/`):

| Quantity (median) | PDANS | PU-GCN | PU-EdgeFormer | PU-Net |
|---|---:|---:|---:|---:|
| Observed rows as a fraction of E2's 16384 | 26.6% | 23.3% | 23.4% | 24.3% |
| Distinct original measurements retained | 23.7% | 20.8% | 20.8% | 21.6% |
| Original 0.1 m voxel coverage retained | 64.1% | 53.6% | 50.8% | 41.5% |

The baseline retains **100%** of its own voxel coverage by construction. So the detector receives a cloud
that is nominally denser but carries roughly **a quarter of the original evidence**, having lost between a
third and 60% of the occupied original voxels outright.

This is the largest single effect, and it is a direct consequence of exact-4N combined with a fixed budget:
generated points compete for the same slots as real ones, and there are three times as many of them.

## 2. Generated geometry does not land on real surfaces

If generated points were merely *redundant* — sitting on surfaces already observed — crowding out would cost
resolution but not correctness. They are not redundant. They are frequently wrong.

At 0.2 m voxel resolution, on 32 sampled frames
([`results/mechanism/centerpoint_voxel_summary.csv`](../results/mechanism/centerpoint_voxel_summary.csv)):

| Line A variant | generated-point voxel **precision** | occupied voxels with **no real support** |
|---|---:|---:|
| PDANS | 47.5% | 45.0% |
| PU-GCN | 37.2% | 55.3% |
| PU-EdgeFormer | 29.5% | 61.9% |
| PU-Net | 17.2% | 68.0% |

Even the best method places **more than half** of its generated points in voxels that contain no real
measurement, and **45%** of the occupied voxels in its output cloud are pure invention. For PU-Net, more than
two thirds are.

Line B is worse in the way that matters most. Because it starts from `N/4` points, its reference recall — the
fraction of *original* occupied voxels it manages to reconstruct — is only **54.8–59.0%**, while its
generated-point precision is **23.8–46.0%**. It is simultaneously failing to recover what was removed and
adding structure that was never there. This is the direct explanation for why Line B's deficit (−27.43) is
three times Line A's (−8.50) even after the patch extractor was repaired.

The failure also shows up as complete detection collapse on individual frames: under the repaired Line B
configuration, PU-GCN and PU-EdgeFormer produce **58 and 59 frames with no detections at all**, against 9
for the baseline.

## 3. New voxel occupancy is itself a harm channel

This is the cleanest causal result in the project, and it is a genuinely useful finding independent of the
negative headline.

For a voxel-based detector, the question is not only "are the generated coordinates accurate?" but "does the
generated point **activate a voxel that would otherwise be empty?**" Adding a constraint that generated
points may not create any new active voxel — leaving everything else unchanged — **repairs CenterPoint's
large Car regression on its own.**

So occupancy is a first-class damage channel. A generated point that is 10 cm off a real surface is not just
a slightly noisy measurement; if it lights up a previously empty voxel, it injects structure into the BEV
feature map that the detector was never trained to see.

> **Provenance caveat.** This constraint was discovered inside the V4 selector, whose implementation also
> reads detector runtime proposals and therefore violates the forward-only rule (see
> [detector-aware.md](detector-aware.md)). **V4 is retained as a mechanism explanation, not as a method.**
> The voxel-anchoring constraint itself is purely geometric and is forward-legal; implementing it
> standalone, decoupled from the proposal gate, remains an untested and legitimate direction.

## 4. Budget truncation amplifies, but does not cause

The most natural objection to the whole study is that the detectors' fixed budgets are doing all the damage.
Two experiments rule that out.

### CenterPoint's voxel cap

Pre-cap voxel counts (median over 32 frames) and how often the 40000-voxel test cap is hit:

| Line A input | pre-cap voxels | frames hitting cap (of 32) |
|---|---:|---:|
| Original baseline | 14,944 | **0** |
| PDANS | 36,913 | 6 |
| PU-GCN | 45,108 | 29 |
| PU-EdgeFormer | 46,182 | 29 |
| PU-Net | 55,384 | 32 |

Line A clearly saturates the cap. **But Line B never hits the cap at all** — its pre-cap counts are 14,247 to
16,484, all below 40000 — and Line B still collapses by 17–53 AP. The cap cannot explain a failure that
occurs in its absence.

### PointRCNN's point budget (E3)

E3 doubles the budget to 32768 and fills observed-first:

| Input | E3 − E2, 3D Moderate |
|---|---:|
| Line A PDANS | **+2.84** |
| Line A PU-GCN | **+6.68** |
| Line A PU-EdgeFormer | **+6.67** |
| Line A PU-Net | **+10.55** |
| Line B PDANS | −0.04 |
| Line B PU-GCN | −0.40 |
| Line B PU-EdgeFormer | −0.54 |
| Line B PU-Net | −1.30 |

A larger budget recovers a real but partial amount on Line A and **nothing whatsoever on Line B**. Note also
that both *baselines* score 1.6–1.9 AP lower under E3 — a bigger budget is not free.

The region-split protocol closes the argument: with zero point loss inside the detection domain, all 24
Moderate endpoints remain negative. **Truncation is an amplifier confined to Line A. Generation quality is
the cause.**

---

## Where the loss lands: ground-truth transitions

Per-object tracking of what happens to each GT box relative to the baseline
([`results/mechanism/gt_transition_summary_full_val.csv`](../results/mechanism/gt_transition_summary_full_val.csv)).

Fraction of Car objects that go from **baseline true positive → false negative**, full validation set,
PointRCNN:

| Method | Line A | Line B |
|---|---:|---:|
| PDANS | 23.1% | 35.4% |
| PU-GCN | 32.7% | 55.4% |
| PU-EdgeFormer | 47.9% | 67.0% |
| PU-Net | 80.9% | 76.5% |

The reverse transition — objects the baseline missed that a method recovers — is an order of magnitude
smaller: 1.2% to 10.5% on Line A, and under 5.6% on Line B. CenterPoint shows the same direction.

Upsampling is not trading some detections for others. **It is destroying detections the baseline already had,
and recovering very few in exchange.** Loss also concentrates at distance, which is exactly where generated
geometry is least constrained by observed support
([`results/mechanism/gt_transition_summary_by_distance.csv`](../results/mechanism/gt_transition_summary_by_distance.csv),
and `figures/mechanism/loss_by_distance.png`).

---

## Alternative explanations that were tested and rejected

Each of these was a live hypothesis, and each was killed by a dedicated experiment rather than by argument.

| Hypothesis | Test | Verdict |
|---|---|---|
| PointRCNN's 16384-point truncation is the cause | E3 at 32768 points | **Rejected** — nothing recovers on Line B |
| CenterPoint's 40000-voxel cap is the cause | Line B voxel counts | **Rejected** — Line B never hits the cap and still collapses |
| Point loss inside the detection domain is the cause | region-split, zero point loss | **Rejected** — 24/24 Moderate endpoints still negative |
| Degenerate patch extraction crippled Line B | repaired `c2048` r=4 m: 2048 unique points/patch, 0% duplicate fill, 99.96% coverage | **Rejected** — Line B deficit still 3× Line A's |
| PU-Net's collapse reflects the method | normalization / inverse-transform defect found in the wrapper | **Confirmed as a pipeline bug** — PU-Net numbers are not a capability result |
| The gains from detector-aware selection (V1) are real | 16-seed variance probe | **Rejected** — the `+1.22` was the max of 16 draws; true effect −0.44 ± 1.77 |

The patch-extraction test deserves emphasis because it was the most plausible remaining escape route.
Three generations of patch extractor were built (chunk → `cover_knn_v3` → `surface-c32`/`c2048`), and the
final one achieves unique support, zero duplicate fill and 99.96% source coverage simultaneously. Line B
still loses 27.43 AP. That line of investigation is closed.

One lever remains untried and is recorded here for completeness: the `merged_raw` candidate pool is
oversampled 2.3×, and `strict_x4_from_merged_raw.py` currently discards more than half of it with a uniform
`rng.choice`. Replacing that with a quality ranking requires no network retraining. Given that pool-wide
precision is only 23–46%, it is unlikely to close a 27 AP gap — but it is cheap and it is legal.
