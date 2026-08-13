# Figures

Generators are in [`../code/visualize/`](../code/visualize/). Full slide decks are in [`../reports/`](../reports/).

## `mechanism/`

### `delta_matrix.png` — the headline result
Moderate AP_R40 delta against **each line's own baseline**, for all 24 detector × line × class × metric
endpoints × 4 methods. Row prefixes: `PO` = PointRCNN, `CE` = CenterPoint; `LA` = Line A, `LB` = Line B.

Every Car cell is deeply negative on both detectors and both lines. The only warm cells in the entire matrix
are the bottom six — CenterPoint Line B Pedestrian and Cyclist against the *downsampled* baseline — where
PDANS reaches +3.6 (Ped 3D) and PU-GCN +1.4 (Cyc 3D). The severity gradient left-to-right is the consistent
method ordering PDANS > PU-GCN > PU-EdgeFormer > PU-Net.

### `support_vs_ap.png` — geometric support predicts detector loss
Car Moderate 3D AP_R40 delta against **generated-point 0.2 m voxel precision** (the share of generated points
landing in a voxel that contains a real measurement), for both detectors and both lines.

The relationship is close to monotone: PU-Net at ~18% precision loses ~70 AP; PDANS at ~47% loses ~15.
This is the single clearest statement that **the failure is driven by generation quality**, not by the
detector or by point count. Line B (right panel) sits on the same trend at systematically worse precision.

### `lost_vs_recovered.png` — the loss is destruction, not exchange
Per-GT transitions across all 3769 frames: objects the baseline detected that the method loses (red) versus
objects the baseline missed that the method recovers (teal), for both detectors and both lines.

The asymmetry is the point. Red bars run to 6,000–9,000 objects; teal bars are a few hundred at most.
Upsampling is not trading detections — it removes detections the baseline already had.

### `loss_by_distance.png` — loss concentrates at range
The same transitions broken down by distance, showing that damage grows where observed support is sparsest
and generated geometry is least constrained.

### `frame_compare.png` — per-frame evidence
Side-by-side frames showing baseline versus upsampled input with detections overlaid.

### `dose_response_ratio_ap.png` — the dose curve
Car Moderate 3D AP_R40 versus generated-point insertion ratio, all four methods, both protocols
(fine nested E2 replacement and coarse independent sampling), against the 256-frame baseline of 82.66.
The decline is monotone past the smallest doses. Read alongside the matched real-point control in
[`../results/dose_response/combined_ratio_results.csv`](../results/dose_response/combined_ratio_results.csv) —
that control is what reduces PDANS's apparent +2.43 at 2.5% to +0.68.

## `qualitative/`

`line_{A,B}_frame_{000002,000152}.png` — unified E1/E2 detector-selection comparison sheets for two frames
on both lines. Each sheet shows the observed cloud, the exact-4N cloud, and what actually survives into the
detector's 16384-point input, which is where the crowding-out effect in
[`../docs/mechanism.md`](../docs/mechanism.md) becomes visible rather than statistical.

Interactive per-object crop views and 3D HTML comparison sheets exist in the source project but are not
included here for size reasons; regenerate them with
[`../code/visualize/export_interactive_object_crop_visualization_improved_v6.py`](../code/visualize/export_interactive_object_crop_visualization_improved_v6.py).
