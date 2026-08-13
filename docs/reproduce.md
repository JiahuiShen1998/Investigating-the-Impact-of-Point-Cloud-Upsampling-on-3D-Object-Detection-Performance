# Reproducing

## What this repository contains, and what it does not

**Contains:** the pipeline source, every result table the analysis is built on, the figures, and the slide
decks.

**Does not contain:** KITTI data, detector checkpoints, upsampler weights, or intermediate point clouds. The
intermediate artifacts alone run to roughly a terabyte — exact-4N Line A produces a median of 478,128 points
per frame across 3769 frames, per method, per line.

The scripts have absolute paths and environment assumptions baked in from the machine they ran on. They are
published as **an exact record of what was executed**, not as a turnkey package. Treat them as reference
implementations of the protocol, and expect to adjust paths.

## Prerequisites

| Component | Notes |
|---|---|
| KITTI 3D Object Detection | Standard `val` split, 3769 frames |
| PointRCNN | `tools/cfgs/default.yaml` + released `PointRCNN.pth` (Car-only) |
| OpenPCDet PointRCNN | `pointrcnn_8369.pth`, SHA256 `46a5a67e…` (three-class experiments) |
| OpenPCDet CenterPoint | `kitti_models/centerpoint.yaml` + `checkpoint_epoch_80.pth` |
| PDANS / PU-GCN / PU-EdgeFormer / PU-Net | Author implementations and pretrained weights |
| KITTI devkit | Official offline AP_R40 evaluation |

Two Python environments were used: a modern one with NumPy/SciPy for protocol, analysis and orchestration,
and per-method legacy environments (PU-Net requires TensorFlow 1.13.1).

## Pipeline stages

### 1. Build exact-4N clouds — [`code/protocol/`](../code/protocol/)

| Script | Purpose |
|---|---|
| `prepare_kitti_downsampled_x4_val.py` | Deterministic 4× downsample producing the Line B input and its baseline |
| `kitti_strict_x4_protocol.py` | Core exact-4N protocol: patch extraction, per-frame budget, provenance |
| `kitti_strict_x4_full_upsampling.py` | Full-validation driver |
| `kitti_strict_x4_method_source_identity_audit.py` | Verifies observed points are byte-identical to their source |
| `verify_patch_causal_strict_x4.py` | Per-frame `N + 3N` verification |

**Do not skip the audits.** They exist because an earlier round of "4×" outputs turned out to be 1.008× in
one case and silently truncated at 100k points in another. Verifying the point budget per frame is what makes
every downstream comparison meaningful.

### 2. Run the upsamplers and build detector inputs — [`code/prepare/`](../code/prepare/)

Method adapters: `pdans_kitti_adapter.py`, `pugcn_kitti_full_frame_reconstruct.py`,
`punet_kitti_adapter.py`, `punet_fullframe_reconstruct.py`, `run_patch_causal_upsampling.py`.

Detector input builders:

| Script | Produces |
|---|---|
| `prepare_pointrcnn_e1_e2_inputs.py` | E1 raw exact-4N and E2 canonical 16384-point inputs |
| `prepare_pointrcnn_e3_real_first_32768.py` | E3 observed-first 32768-point sensitivity inputs |
| `prepare_pointrcnn_split_region_inputs.py` | Region-split partitions, halos and per-region inputs |
| `prepare_pointrcnn_detector_recovery_fine_ratio_inputs.py` | Dose–response insertion-ratio inputs |
| `assemble_lineb_c2048_observed_preserved.py` | Repaired Line B `c2048` assembly |
| `select_consensus_exact4n.py`, `assemble_exact4n_quality_selected.py` | Consensus and quality-ranked candidate selection |
| `prepare_detector_aware_pdans_inputs.py` | **V1** — the one forward-legal detector-aware selector |

`prepare_detector_aware_pdans_inputs.py` reads only the original velodyne directory and the PDANS output; it
records `uses_labels_boxes_detector_outputs_or_ap: False` in its `protocol.json`. The V2–V5 preparation
scripts are deliberately **not** included, because they read detector runtime products and are documented as
violations rather than as methods — see [detector-aware.md](detector-aware.md).

### 3. Run the frozen detectors — [`code/evaluate/`](../code/evaluate/)

| Script | Runs |
|---|---|
| `run_pointrcnn_e1_e2_evals.py` | PointRCNN over E1 and E2, full validation |
| `run_pointrcnn_e3_real_first_32768_evals.py` | PointRCNN over E3 |
| `run_pointrcnn_split_region_eval.py` | Region-split inference, ownership assignment, global NMS merge |
| `run_openpcdet_pointrcnn_three_class_region_split_eval.py` | Three-class region-split variant |
| `run_centerpoint_exact4n_matrix.py`, `run_centerpoint_exact4n_observed_first.py` | CenterPoint, both tracks |
| `run_pointrcnn_detector_recovery_fine_ratio_matrix.py` | Dose–response sweep |
| `run_pointrcnn_sampling_variance_probe.py` | **16-seed variance probe** |
| `subset_size_power_probe.py` | Frame-count power curve from completed predictions |

The detector is never retrained. Everything here is inference plus offline KITTI AP.

#### The seed probe

The probe requires one patch to `eval_rcnn.py`:

```python
EVAL_SEED_OFFSET = int(os.environ.get('POINTRCNN_EVAL_SEED', '0'))
```

with the four seed sites changed to `1024 + EVAL_SEED_OFFSET` and `666 + EVAL_SEED_OFFSET`. **At offset 0 the
behaviour is bit-identical to unpatched**, verified by reproducing 82.3995 / 88.3782 exactly, so historical
results are unaffected.

Each seed gets its own workspace: `protocol.json` and `splits` copied, `inputs` symlinked, `detector/`
freshly created. The only thing that varies is the evaluator's sampling realization.

Cost: on the split-region path, 14 slots × 2067 regions per source, about 13 minutes.

### 4. Analysis — [`code/analysis/`](../code/analysis/)

| Script | Produces |
|---|---|
| `analyze_e2_observed_retention_v2.py` | Observed-row fraction, unique-measurement retention, voxel coverage |
| `analyze_e1_geometry_root_causes.py` | Generated-point geometry against real surfaces |
| `analyze_centerpoint_input_mechanism.py` | Voxel counts, cap-hit rates, generated-voxel precision |
| `analyze_dual_detector_frame_transitions.py` | Per-GT TP→FN / FN→TP transitions |
| `summarize_dual_detector_evidence.py` | Cross-detector evidence tables |
| `evaluate_upsampling_quality.py` | Chamfer / Hausdorff / uniformity against reference |
| `audit_kitti_unified_x4_point_counts.py` | Point-count audit across all variants |
| `audit_patch_surface_candidates20.py`, `summarize_lineb_patch_dilemma.py` | Patch geometry and the Line B repair |

### 5. Figures and decks — [`code/visualize/`](../code/visualize/)

`visualization_comparison.py` and `visualize_pugcn_full_frame_comparison.py` build point-cloud comparison
views; `generate_dual_detector_three_frame_evidence.py` builds the per-frame evidence sheets;
`export_interactive_object_crop_visualization_improved_v6.py` builds interactive per-object crop pages;
`build_progress_report_deck.py` and `generate_systematic_en_deck.py` regenerate the decks in
[`reports/`](../reports/).

> The deck generators are the fastest way to read the narrative — the slide text lives in the scripts, so
> reading `generate_systematic_en_deck.py` is quicker than reading the 43-page PDF.

## Operational notes

Recorded because each of these cost real debugging time:

**Sporadic CUDA segfaults.** Repeatedly starting and stopping CUDA subprocesses occasionally yields
`returncode=-11` with an empty log. Rerunning the same slot succeeds. Long sequential scripts should build in
retries — the variance probe retries up to 4 times and its slot-level cache makes retries cheap. The 16-seed
run absorbed 6 such retries.

**Distinguish sporadic from reproducible.** A crash that clears on rerun is sporadic; an environment fault
fails every time. One conda environment was written off as "broken" on the strength of two crashes and was
found to be entirely healthy on retest. **Retest 3+ times before diagnosing an environment.**

**Two eval scripts exist.** The harness executes `tools/eval_rcnn_official.py`, which is untracked — not the
tracked `tools/eval_rcnn.py`. Patching the wrong one fails silently.

**Working directory drifts.** Background jobs launched with relative paths can execute elsewhere and fail
silently with empty logs. **Always use absolute paths for background jobs.**

**Region-split baselines are not portable.** Partition granularity depends on the densest source in the same
workspace, so the baseline itself changes: 81.18 in one workspace, 71.63 in another, for the same 256 frames.
Always recompute the paired baseline inside the workspace you are reporting.
