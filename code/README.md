# Code

Stage-by-stage descriptions, prerequisites and operational notes are in
[`../docs/reproduce.md`](../docs/reproduce.md).

> These scripts carry absolute paths and environment assumptions from the machine they ran on. They are
> published as **an exact record of what was executed**, not as a turnkey package. Expect to adjust paths.
> KITTI data, detector checkpoints and upsampler weights are not included.

| Directory | Role |
|---|---|
| [`protocol/`](protocol/) | Build exact-4N clouds (`N` observed + `3N` generated, verified per frame), the deterministic Line B downsample, and the audits that verify point budget and source identity. |
| [`prepare/`](prepare/) | Upsampler adapters (PDANS, PU-GCN, PU-Net) and the detector-input builders for E1 / E2 / E3, region-split, dose–response, and the repaired Line B `c2048` assembly. Also `prepare_detector_aware_pdans_inputs.py` — the one forward-legal detector-aware selector (V1). |
| [`evaluate/`](evaluate/) | Frozen-detector runners for PointRCNN and CenterPoint, region-split inference plus ownership assignment and global NMS merge, offline KITTI AP, and the two variance probes. |
| [`analysis/`](analysis/) | Observed-point retention, generated-point geometry, CenterPoint voxel mechanics, per-GT transition tables, upsampling quality metrics, and the patch-geometry audits. |
| [`visualize/`](visualize/) | Point-cloud comparison views, per-frame evidence sheets, interactive per-object crop pages, and the two slide-deck generators. |

## Two notes worth reading before using anything here

**The V2–V5 preparation scripts are deliberately absent.** They read detector runtime products (RPN
proposals, heatmap top-K, final boxes) and are documented as **violations of the forward-only constraint**,
not as methods. Only V1 is included. See [`../docs/detector-aware.md`](../docs/detector-aware.md).

**Run the protocol audits.** `verify_patch_causal_strict_x4.py` and
`kitti_strict_x4_method_source_identity_audit.py` exist because an earlier round of nominally "4×" outputs
turned out to be 1.008× in one case and silently truncated at 100k points in another. Verifying the point
budget per frame is what makes every downstream comparison meaningful.

## Fastest way to read the narrative

The slide text lives inside the deck generators, so reading
[`visualize/generate_systematic_en_deck.py`](visualize/generate_systematic_en_deck.py) is quicker than
reading the 43-page PDF it produces.
