# Detector-aware point selection: V1–V5

After full-cloud upsampling failed, the obvious next question was whether the *generated points themselves*
were fine but the *selection* of which ones to insert was wrong. Five selectors were built on top of the
same PDANS surface-c32 candidate pool. None of them survives — four for methodological reasons and the fifth
for a statistical one.

All five share a common frame: PDANS weights are untouched, **every real measurement is preserved**, and
generated points only compete for leftover budget.
Workspaces: `results/detector_aware_pdans_v{1..5}_20260805/` and `centerpoint_detector_aware_pdans_v*`.

---

## The forward-only constraint

The governing rule, fixed before these experiments and reaffirmed during them:

> The pipeline must be strictly `raw point cloud → upsampler → detector`. **Single direction, single pass.**
> Using the detector's *runtime products* — RPN foreground scores, pre-NMS proposals, heatmap top-K, final
> boxes — to select or generate points is **not accepted, even when entirely GT-free.**

Two reasons. First, a two-pass design folds the first pass's bias into the input, so the experiment stops
being interpretable — you can no longer tell whether a gain reflects better geometry or just agreement with
the detector's existing errors. Second, it is not deployable: a method that needs to run the detector in
order to build the detector's input is not a pre-processing upsampler.

Three distinctions make the rule operational:

| | Allowed | Not allowed |
|---|---|---|
| **Analysis vs input construction** | using GT/AP to *explain* a result after the fact | using them to build the `.bin` files fed to the detector. *Test: does this quantity change the input file?* |
| **Config constants vs runtime output** | `16384` points, `40000` voxels, `0.05 m` voxel size — public, fixed, published config | *this frame's* proposals — a runtime product |
| **Training gradients vs inference feedback** | detection loss backpropagating in genuine end-to-end joint training (inference is still one pass) | anything that requires a detector pass at inference time |

Legal alternatives that use only the raw cloud: local PCA planarity / linearity / scattering, kNN density and
neighbourhood scale, height-band filtering (do not densify ground), connected-component size. A filter
applied *after* generation is part of the upsampling module and does not create a loop.

---

## The five versions

| Version | Gating signal | Forward-legal? | pilot256 result |
|---|---|---|---|
| **V1** | Pure geometry: distance to nearest real point (≤0.75 m), kNN density scale, local PCA planarity, ground-height consistency, local consensus, anomalous-void rejection, ≤2 candidates per 0.1 m voxel, adaptive 2–12% ratio | ✅ **Legal** (code-verified) | PointRCNN Car 3D **+1.22**, but BEV −1.14 |
| **V2** | V1 + voxel gate + **final detection box** proposal gate | ❌ Violation | proposal-only drops Car 5–6 AP on *both* detectors |
| **V3** | V2's final boxes replaced by true internal candidates (PointRCNN pre-RCNN RPN proposals / CenterPoint pre-NMS heatmap top-K) | ❌ Violation | essentially identical to V2 |
| **V4** | V3's internal proposal gate **+** measured-voxel anchor (generated points may not activate new voxels) | ❌ Violation | Car 3D +0.31 / BEV +0.21 |
| **V5** | V4 restricted to CenterPoint pre-NMS candidates predicted as Car | ❌ Violation | ≈ V4; Ped/Cyc return to baseline |

**V1's legality was verified in code, not inferred from prose.** `prepare_detector_aware_pdans_inputs.py`
reads only `velodyne_original_val` and the PDANS surface-c32 output — no proposals, no detector pickles — and
its `protocol.json` records `uses_labels_boxes_detector_outputs_or_ap: False`.

**V4's violation was found the same way, and is instructive.** Its report describes it as "measured-voxel
anchored," which sounds purely geometric. But `prepare_detector_aware_pdans_v4_inputs.py:35-36` loads V3's
internal proposals directly, and the gate at line 65 reads `... & (proposal_score > 0)`. The voxel anchor is
layered **on top of** the proposal gate, not substituted for it — the method still requires a full baseline
detector pass before it can build its own input. A description can be honest and still be misleading; the
prep script's inputs are the only reliable check.

V3's near-identity to V2 is itself informative: it rules out "we extracted the proposals wrongly" as the
reason proposal gating fails. The approach fails on its merits.

---

## V1's `+1.22` was falsified

V1 was, for a period, the only configuration that was both forward-legal and positive. A 16-seed variance
probe on the same workspace — changing **nothing but the evaluator's sampling realization** — settled it:

| | mean | sd |
|---|---:|---:|
| `original_baseline` 3D Mod | 80.998 | 1.198 |
| `full` (V1) 3D Mod | 80.560 | 1.086 |
| **paired delta** | **−0.438** | **1.769** |

The frozen seed 0 turned out to be the **maximum of 16 draws** for the method arm (100th percentile), while
the baseline's seed 0 sat at the 44th. 9 of the 16 paired deltas are negative, median −0.75.
**MDE₉₅ = 3.47 AP**, so the `+1.22` was never distinguishable from zero. Full analysis:
[measurement-noise.md](measurement-noise.md).

An earlier suspicion is thereby confirmed: the fact that V1's 3D (+1.22) and BEV (−1.14) moved in *opposite*
directions was a symptom of noise dominance, not a subtle geometric trade-off. Metrics that should move
together moving apart is a warning sign worth taking seriously.

The same probe invalidates the ranking of the 8 ablations in that workspace, which span 79.86 – 82.40 — a
2.5 AP spread inside a 3.47 AP noise floor
([`results/region_split/detector_aware_v1_ablations_pilot256_seed0.csv`](../results/region_split/detector_aware_v1_ablations_pilot256_seed0.csv)).

**Current status: the detector-aware line has no surviving positive result.**

---

## What survives

**As mechanism, not as method:** V4's voxel-anchoring constraint. Removing generated-only voxel activation
repairs V3's large CenterPoint Car regression, which establishes that **new voxel occupancy is itself a
primary harm channel**, separate from coordinate error. The constraint is purely geometric and forward-legal
on its own — it is only V4's *implementation* that entangles it with a proposal gate. Implementing it
standalone is a legitimate untested direction.

**As a caution about holdouts:** V4's gains did not reproduce on the disjoint `holdout64` and were highly
sensitive to PointRCNN's sampling realization — the sign flips between `workers=0` and `workers=2`.

The wording used for reporting this, from `openpcdet_pointrcnn_three_class_holdout64_20260808/`:

> "Class-specific gains were observed on the development subset, especially for Pedestrian and Cyclist, but
> they did not generalize to the disjoint holdout and were sensitive to PointRCNN's native point-sampling
> realization."

**A note on generality:** V1's selector is hardwired to PDANS input (`DEFAULT_PDANS`), but every quantity it
computes is geometric and method-agnostic. The surface-c32 outputs for PU-GCN, PU-EdgeFormer and PU-Net-fixed
already exist locally at 256 frames with exact-4N verified, so applying the same selector across methods
would cost almost nothing. That was the intended step to upgrade "one lucky configuration" into a
method-independent selector — it is moot while the effect size itself is −0.44 ± 1.77.

---

## What would need to happen next

Not a better gate. The gate design space has been explored to exhaustion; what has *not* been fixed is the
measurement.

1. **Remove the noise source.** Replace region-split's random duplicate padding with deterministic fill
   (`np.resize(np.arange(n), npoints)`). Lossless, an identity operation on the baseline, and σ should drop
   sharply. Comparing 0.4 AP effects against 1.77 AP of noise is not a measurement.
2. **Measure σ on the native E2 path separately.** It is expected to be far smaller, and it is the
   prerequisite for reading any small delta in the full-validation main table.
3. **Only then** re-test, on an enlarged holdout, with the decision threshold pre-registered.

Expanding the holdout or scaling V1 to full validation is *not* worth doing: the effect size is
−0.44 ± 1.77, so more data on the same noisy track buys nothing.
