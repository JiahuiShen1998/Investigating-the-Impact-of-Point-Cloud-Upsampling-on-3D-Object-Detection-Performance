# Results index

Every table in [`../docs/`](../docs/) is derived from a file here. Commentary lives in
[`../docs/results.md`](../docs/results.md); this page says only what each file contains.

**Before differencing any two numbers, read the three rules at the top of
[`../docs/results.md`](../docs/results.md).** In short: state the scale and the denominator, never mix
region-split with native, and never mix region-split across workspaces.

## `main_tables/` — full validation set, 3769 frames

| File | Contents |
|---|---|
| `pointrcnn_full_val_e1_e2_ap_r40.csv` | PointRCNN Car, E1 (raw exact-4N) and E2 (canonical 16384-point). BBox/BEV/3D × Easy/Mod/Hard, plus per-variant runtime and empty-prediction counts. **The primary table.** |
| `pointrcnn_full_val_e3_32768_ap_r40.csv` | E3 observed-first 32768-point sensitivity. A sensitivity experiment, not a recommended configuration. |
| `both_detectors_full_val_ap_r40_all_classes.csv` | Tidy long-form join of both detectors, all classes, all metrics, with deltas. Convenient starting point for plotting. |
| `centerpoint_full_val_exact4n_ap_r40.csv` | CenterPoint exact-4N, all three classes, both `reconstructed_e1` and `observed_first` tracks. |
| `centerpoint_full_val_baselines_e1_ap_r40.csv` | CenterPoint original and downsampled baselines — the denominators for the file above. |
| `centerpoint_input_audit.csv` | Per-variant input provenance: source directory, frame counts, point-count range. |

## `region_split/` — paired region-split protocol

| File | Contents |
|---|---|
| `paired_region_split_pilot256_all_methods.csv` | Three-class × four-method × 3D/BEV × Easy/Mod/Hard, with the paired baseline and delta in each row. **All 24 Moderate endpoints negative.** |
| `paired_region_split_holdout64_v4.csv` | V4 on the disjoint holdout64. Positive on all six endpoints — but V4 is not forward-legal and the direction is unstable. See [`../docs/detector-aware.md`](../docs/detector-aware.md). |
| `detector_aware_v1_ablations_pilot256_seed0.csv` | Eight V1 ablations at seed 0, spanning 79.86–82.40. **This ordering is unreadable** — the spread is inside the 3.47 AP noise floor. |

## `line_b_patch/` — Line A vs Line B under repaired patch extraction

| File | Contents |
|---|---|
| `split_region_line_a_vs_line_b_pilot256_car.csv` | Car AP across four workspaces: Line A `surface-c32` r=2 m, and three Line B variants (`c2048` r=4 m repaired, raw E1, consensus-selected). Each carries its own paired baseline row. |

The four workspaces are **not** mutually comparable — each row's `workspace` column identifies which
baseline row it must be differenced against.

## `dose_response/` — insertion-ratio sweeps, 256 frames

| File | Contents |
|---|---|
| `combined_ratio_results.csv` | The main dose table: ratio, AP, delta vs baseline, **and `observed_fill_control_ap` — the matched real-point control.** The control column is the honest comparison. |
| `all_methods_all_ratios_all_metrics_comparison.csv` | Same sweep across all metrics and difficulties. |
| `original_line_vs_original_baseline.csv`, `downsampled_line_vs_original_baseline.csv` | Per-line breakdowns. |

## `variance/` — measurement noise

| File | Contents |
|---|---|
| `pointrcnn_ap_by_seed_16seed.json` | Raw 16-seed probe output, 32 entries (16 seeds × 2 arms) with all metrics, runtimes and retry counts. |
| `pointrcnn_16seed_paired_delta.csv` | Tidy per-seed paired deltas derived from the JSON. σ(delta) = 1.769, MDE₉₅ = 3.47 AP. |
| `subset_size_power_probe.json` | Frame-count power curve: 200 resamples at sizes 20/50/100/256/512, with per-size sd, percentiles, sign-flip rates and MDE₉₅. |

See [`../docs/measurement-noise.md`](../docs/measurement-noise.md) for the applicability boundary — these
σ values are measured on the region-split path only.

## `mechanism/` — why it fails

| File | Contents |
|---|---|
| `centerpoint_voxel_summary.csv` | Per-variant pre-cap voxel counts, cap-hit frames, points-per-voxel, **generated-point 0.2 m voxel precision**, extra-voxel fraction, reference voxel recall. The source for mechanisms 2–4. |
| `point_count_summary.csv` | Per-variant point-count distributions across 3769 frames and the exact-4× frame count. Verifies the protocol held. |
| `detector_behavior_summary.csv` | Per-variant detector-side behaviour summary. |
| `gt_transition_summary_full_val.csv` | Per-GT TP→FN and FN→TP transition counts and fractions, both detectors, both lines. |
| `gt_transition_summary_by_distance.csv` | The same, split by distance band. |

The full per-object transition table (41 MB) is not included; regenerate it with
[`../code/analysis/analyze_dual_detector_frame_transitions.py`](../code/analysis/analyze_dual_detector_frame_transitions.py).

## `tulip/` — range-image super-resolution baseline

| File | Contents |
|---|---|
| `centerpoint_tulip_full_val_ap_r40.csv` | CenterPoint standard-config TULIP results, full validation, all classes. **Comparable to the main tables.** |
| `tulip_input_audit.csv` | Point counts and frame coverage. Confirms TULIP does not satisfy exact-4N (0.41× on Line A, 1.51× on Line B). |

PointRCNN TULIP runs are excluded — they required a non-standard config and have no paired baseline.
