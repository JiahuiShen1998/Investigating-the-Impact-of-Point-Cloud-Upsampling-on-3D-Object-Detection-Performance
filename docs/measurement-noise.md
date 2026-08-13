# The measurement-noise floor

Almost every contested result in this project has a magnitude under 3 AP, and for most of the project's
duration **no error bar existed for any of them.** This document is the correction. It is probably the most
transferable part of the study, because the problem is not specific to upsampling — it affects anyone
comparing detector inputs at these scales.

Data: [`results/variance/`](../results/variance/) ·
Probe: [`code/evaluate/run_pointrcnn_sampling_variance_probe.py`](../code/evaluate/run_pointrcnn_sampling_variance_probe.py),
[`code/evaluate/subset_size_power_probe.py`](../code/evaluate/subset_size_power_probe.py)

---

## The problem: a frozen seed buys reproducibility, not comparability

`eval_rcnn.py` sets `np.random.seed(666)` at the top of `eval_one_epoch_joint` (and 1024 in three other
places), runs the DataLoader with `shuffle=False` and `--workers 0`. Every run is therefore **bit-identical**.

That is reproducibility. It is not comparability. The seeded run is **one draw** from a sampling
distribution, and the spread of that distribution had never been measured. Two inputs compared at seed 0
differ by their true effect *plus* the difference between two arbitrary draws.

The randomness is real and it is in three places in `lib/datasets/kitti_rcnn_dataset.py`
(`--random_select` defaults to `True` during eval and cannot be disabled from the command line):

| Path | Condition | What is random |
|---|---|---|
| native | input > 16384 points | stratified near/far `np.random.choice` picks a strict subset — **high variance** |
| region-split | input ≤ 16384 points | `np.random.choice(choice, extra_count, replace=...)` **duplicates existing points** to pad, then `np.random.shuffle` |
| E2 | exactly 16384 points | permutation only; the set is unchanged, affecting only PointNet++'s FPS starting point |

An early symptom, before any of this was understood: the same three-class holdout64 experiment gave results
differing by ~6 AP **with the sign flipped** between `--workers 0` and `--workers 2`. Forked workers each
advance the RNG independently, so `workers=2` is simply a different draw.

## The 16-seed probe

`eval_rcnn.py` was given `EVAL_SEED_OFFSET = int(os.environ.get('POINTRCNN_EVAL_SEED','0'))` and the four
seed sites became `1024/666 + OFFSET`. **At offset 0 the behaviour is bit-identical to before**, verified by
exactly reproducing the historical 82.3995 / 88.3782. Every seed runs in its own workspace with symlinked
inputs and a fresh detector directory, so **the evaluator's sampling realization is the only thing that
varies.** Inputs, checkpoint, splits and merge rules are frozen.

Protocol: split-region / pilot256 / V1 workspace, seeds 0–15.
Data: [`results/variance/pointrcnn_16seed_paired_delta.csv`](../results/variance/pointrcnn_16seed_paired_delta.csv),
[`results/variance/pointrcnn_ap_by_seed_16seed.json`](../results/variance/pointrcnn_ap_by_seed_16seed.json).

### Car 3D AP_R40 Moderate

| | mean | sd | 95% CI on sd | range |
|---|---:|---:|---|---|
| `original_baseline` | 80.998 | **1.198** | 0.88 – 1.86 | 78.89 – 82.87 |
| `full` (V1 method arm) | 80.560 | **1.086** | 0.80 – 1.68 | 79.14 – 82.40 |
| **paired delta** | **−0.438** | **1.769** | 1.31 – 2.74 | −3.51 … +2.23 |

BEV Moderate: baseline 88.830 ± 0.961, method 88.812 ± 0.875, paired delta −0.019 ± 1.449.

> **MDE₉₅ = 1.96 × 1.769 = 3.47 AP** (3D Moderate); **2.84 AP** (BEV Moderate).

### Three conclusions

**1. The `+1.22 AP` result was a lucky draw.**

| quantity | value at seed 0 | rank among 16 draws |
|---|---:|---|
| method arm (V1) | 82.3995 | **16 / 16 — the maximum, 100th percentile** |
| baseline arm | 81.1768 | 7 / 16 (44th percentile) |
| paired delta | +1.2227 | 13 / 16 (81st percentile) |

The 16 paired deltas, sorted:

```
-3.51 -2.38 -2.38 -1.82 -1.74 -1.64 -1.37 -0.75
-0.75 +0.56 +1.02 +1.10 +1.22 +1.43 +1.79 +2.23
```

**9 of 16 are negative; median −0.75; mean −0.44.** The historically frozen seed happened to be the method
arm's single best sampling realization. The point estimate of V1's true effect is slightly *negative* and
indistinguishable from zero.

Under the pre-registered reading rule (σ ≳ 1.0 tier), this also invalidates the entire 2.5-AP-wide ranking
of the 8 ablations in that workspace — see
[`results/region_split/detector_aware_v1_ablations_pilot256_seed0.csv`](../results/region_split/detector_aware_v1_ablations_pilot256_seed0.csv),
whose spread is 79.86 – 82.40. That ordering is unreadable.

**2. Pairing on the same seed makes noise worse, not better.**

The two arms correlate at **r = −0.198** — *negative*. Consequently `sd(delta) = 1.769` is **larger** than
either arm's own sd (1.198, 1.086).

The mechanism: under region-split the two arms hold different numbers of real points per region, so they
need different amounts of duplicate padding, so they consume different numbers of RNG steps, so their random
streams desynchronize. The noise is **not common-mode**, and the intuition "same seed, therefore fair" is
simply wrong on this track.

**3. n = 4 is not enough to estimate σ.**

At n=4 the baseline arm's sd measures 0.321 — reassuringly small, and enough to convince someone that paired
comparison is stable. At n=16 the true value is **1.198**, nearly 4× larger. Do not draw noise conclusions
from four seeds.

## Subset size and the frame-count side

The 16-seed probe holds frames fixed and varies sampling. The complementary question — how much noise comes
from *which frames* you evaluate — was measured by resampling subsets from completed full-validation
predictions, 200 repetitions per size.
Data: [`results/variance/subset_size_power_probe.json`](../results/variance/subset_size_power_probe.json).

Car 3D AP_R40 Moderate, MDE₉₅ = 1.96 × sd(paired delta):

| frames | 20 | 50 | 100 | 256 | 512 |
|---|---:|---:|---:|---:|---:|
| single-arm AP sd | 11.91 | 3.97 | 3.02 | 2.07 | 1.39 |
| paired delta sd | 6.02 | 3.71 | 2.87 | 1.75 | 1.26 |
| **MDE₉₅** | **11.80** | 7.27 | 5.63 | 3.44 | 2.46 |

At 20 frames, an input whose true full-set value is **81.99** measures anywhere in **52 – 90** with 90%
probability. The reason is structural: a 20-frame subset contains only about **41 Car Moderate GT objects**
while AP_R40 integrates over **40 recall points**, so a handful of objects moves the whole curve.

Extrapolating the frame-sampling term: 768 frames → ≈1.98, 3769 frames → ≈0.90. But the evaluator-sampling
term σ ≈ 1.09 does **not** shrink with frame count, so **full-validation single-seed MDE₉₅ ≈ 2.1–2.4 AP.**

## Scope of these numbers

> The σ ≈ 1.1–1.8 figures were measured on the **region-split path**, where each region holds ≤16384 points
> and PointRCNN pads by random duplication. That padding *is* the physical noise source.
>
> They do **not** apply to the native E2 path, where the input is exactly 16384 points and only a permutation
> occurs. E2 noise is expected to be much smaller but **has not been measured**. Do not transfer 3.47 AP onto
> the full-validation E2 main table — the main-table deltas are 15–74 AP and are not in dispute, but any
> future small E2 delta needs its own probe.

## Practical rules adopted

1. **No delta under ~3 AP on the region-split track is reportable without a σ estimate.** Check
   `pointrcnn_ap_by_seed_16seed.json` first.
2. **Full-validation single-seed deltas under ~2.4 AP are not reportable as gains** without a multi-seed run.
3. **20–64 frame experiments are screening tools only.** They cannot confirm or refute anything a published
   method claims — most claimed gains in this literature (+1.2 to +8.6 AP) sit below a 20-frame MDE of 11.8.
4. **Fix the noise source before chasing the effect.** Replacing random duplicate padding with deterministic
   fill (`np.resize(np.arange(n), npoints)`) is lossless, is an identity operation on the baseline, and should
   drive σ toward zero on this track. Comparing 0.4-AP effects on a track with 1.77 AP of noise is not
   a measurement.
