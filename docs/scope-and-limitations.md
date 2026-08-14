# Scope and limitations

A negative result is only useful if its boundary is stated precisely. This document says exactly what is and
is not established, and lists the known weaknesses of the study.

---

## What is established

**1. The tested post-hoc upsampling pipelines do not improve either frozen detector on KITTI val.**
Four upsamplers × two lines × two detectors, 3769 frames, exact-4N with full observation preservation.
Every full-validation Car endpoint is negative. Under paired region-split, 24 of 24 three-class Moderate
endpoints are negative.

**2. The failure is not caused by the detectors' input budgets.**
Three independent tests: E3 at 32768 points recovers nothing on Line B; CenterPoint's Line B never reaches
its 40000-voxel cap and still collapses; region-split with zero point loss inside the detection domain is
still negative everywhere. Truncation is an amplifier, confined to Line A.

**3. The failure is not caused by degenerate patch extraction.**
The repaired `c2048` r=4 m configuration achieves 2048 unique support points per patch, 0% duplicate fill and
99.96% source coverage. Line B's deficit is still three times Line A's.

**4. Generated geometry is measurably wrong, not merely redundant.**
Generated-point voxel precision at 0.2 m is 47.5% (PDANS) down to 17.2% (PU-Net); 45–68% of occupied voxels
in the upsampled clouds have no real support.

**5. New voxel occupancy is itself a harm channel for voxel-based detectors.**
Forbidding generated points from activating new voxels repairs a large CenterPoint Car regression on its own.

**6. Measurement noise in this setting is large enough to invalidate most small results.**
On the region-split track, paired-delta σ = 1.77 AP and MDE₉₅ = 3.47 AP with *only* the evaluator's sampling
realization varying. At full validation with a single seed, MDE₉₅ ≈ 2.1–2.4 AP.

**7. Method capability ordering is consistent across both detectors:** PDANS > PU-GCN > PU-EdgeFormer > PU-Net.

---

## What is NOT established

**This study does not show that upsampling can never improve 3D detection.** It rejects *the tested
pipelines*, under *this protocol*, with *these detectors frozen*. The following are all untested here and
remain open:

- **Joint or end-to-end training** of the upsampler with the detector. Gradients flowing from a detection
  loss during *training* do not violate the forward-only rule, since inference is still a single pass. Most
  published positive results on KITTI are of this kind — see [related-work.md](related-work.md).
- **Retraining or fine-tuning the *detector* on upsampled distributions.** The KITTI line holds the detector
  frozen by design. Note this loophole is *partly* closed from the other side: on ModelNet40, PointNet++ **is**
  retrained at every point count and the result is still negative on Line A ([modelnet40.md](modelnet40.md)).
  That is a different task and model, so it constrains the explanation without settling the KITTI case.
- **Non-uniform, sparse, geometrically constrained insertion.** The best evidence in this project points here
  — the dose–response curve is least bad at the smallest doses, and the voxel-anchoring constraint
  demonstrably prevents a specific harm. A standalone, forward-legal implementation of "insert few points,
  only inside already-occupied voxels, ranked by surface consistency" has **not been tested**.
- **Rule-based geometric upsamplers** such as DAPU, which require no learned weights and are legal under this
  protocol.
- **Other datasets and sensors.** Everything here is 64-beam KITTI. A sensor whose sparsity is the actual
  bottleneck may behave differently — KITTI Line A explicitly is *not* such a case.

**The wording that the evidence supports** is: *"The experiments reject the tested post-hoc, full-cloud
upsampling pipelines, not the concept of upsampling for detection."*

---

## Known limitations

### Methodological

**PU-Net results are contaminated by a wrapper defect.** The wrapper omits the per-patch normalization and
inverse transform the pretrained network expects. All PU-Net numbers marked † are pipeline-defect results.
`PU-Net-fixed` corrects this and performs better but still finishes last. PU-Net's published capability is
not fairly represented anywhere in this study.

**`pilot256` is a development set and was used as one.** V1–V5 selectors and their thresholds were designed
against it. Any claim resting on pilot256 alone is a screening result. The disjoint `holdout64` is small
enough (MDE₉₅ > 5 AP) that it can refute strong claims but cannot confirm weak ones.

**The dose–response curve is a curve, not a chosen operating point.** Reporting the 2.5% dose's `+2.43 AP` as
"the method's result" would be hyperparameter selection on the evaluation set. It is reported only as one
observation on a curve, and the matched real-point control reduces the honest figure to `+0.68`.

**Region-split carries an internal confound that favours the methods.** Because every region holds ≤16384
points, PointRCNN pads by random duplication, and the two arms receive unequal amounts of it (baseline 85.7%
padded vs methods 42–44% in the surface-c32 workspace). The methods lose 27–62 AP while holding this
advantage — so the confound does not threaten the conclusion, but it does mean region-split magnitudes are
not clean effect sizes.

**Region-split baselines are workspace-dependent.** The same 256 frames score 81.18 in one workspace and
71.63 in another, because partition granularity depends on the densest source present. Cross-workspace
comparison is invalid.

### Statistical

**σ has been measured on only one path.** The 16-seed probe covers the region-split path, where random
duplicate padding is the noise source. The native E2 path (exactly 16384 points, permutation only) is expected
to be much quieter but **has not been measured**. The 3.47 AP MDE must not be transferred to the E2 main
table. The main-table deltas (15–74 AP) are not in dispute, but any future small E2 delta needs its own probe.

**Single-seed history.** Most experiments in this project predate the seed probe and were run at seed 0 only.
Since seed 0 turned out to be the method arm's maximum in the one case that was checked, **any small
historical delta should be treated as unverified.** Large deltas are unaffected.

**No confidence intervals on the main tables.** The full-validation results are single-seed point estimates.
Their magnitudes are far outside the noise floor, so this does not change any conclusion, but the tables
should not be read as if the third decimal place means anything.

### Coverage

**CenterPoint's dual to E3 was never run.** The question "how much AP returns if the 40000-voxel cap is
raised?" is unanswered. Line B's behaviour makes it very unlikely that the answer changes the conclusion,
but the experiment is missing.

**TULIP's PointRCNN runs have no paired baseline.** They required a non-standard config to avoid crashing.
Only the CenterPoint TULIP numbers are comparable.

**Only four upsamplers were fully evaluated**, all patch-based (plus TULIP as a range-image contrast). Five
further "detection-oriented" methods were triaged and rejected as unavailable or structurally different —
see [related-work.md](related-work.md).

**A second axis — ModelNet40 × PointNet++ with the classifier retrained — is included and is complete**
(6 methods × 2 lines, 2468 test samples). It removes the "you never let the network adapt" objection and
is still negative on Line A, with a single +0.42 pp win on Line B. It is a *different* task and reference
(shape classification, synthetic surfaces), so it corroborates rather than replicates the KITTI result.
Its own caveats — no validation split, single training runs, no variance estimate — are in
[modelnet40.md](modelnet40.md).

---

## Threats to validity that were checked and cleared

| Threat | Check |
|---|---|
| Outputs were not actually 4× | Per-frame exact-4N verification; an earlier audit had found a real 1.008× expansion and a silent 100k-point truncation, which is why this protocol exists |
| Observed points were silently dropped | Per-point provenance recorded; observed retention measured directly |
| Baseline was mis-reproduced | PointRCNN baseline reproduction audited against the published CVPR 2019 numbers |
| Results differ between eval scripts | Two eval scripts exist in the tree; the harness path was identified and pinned |
| The seed patch changed historical results | `EVAL_SEED_OFFSET` at 0 verified bit-identical (82.3995 / 88.3782 reproduced exactly) |
| Sporadic crashes silently dropped frames | `rc=-11` CUDA segfaults are sporadic, absorbed by slot-level retry; prediction file counts verified per run |
| Frame counts mismatched between conditions | Prediction file counts audited per run (3769 / 256 / 64 as applicable) |
