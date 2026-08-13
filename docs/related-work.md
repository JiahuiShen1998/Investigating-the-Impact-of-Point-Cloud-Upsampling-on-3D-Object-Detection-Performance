# Related work and method triage

Two parts: the references used by this study, and a triage of five "detection-oriented" upsamplers that were
proposed as an answer to the negative result.

---

## References

### Dataset and detectors

1. **A. Geiger, P. Lenz, R. Urtasun.** *Are We Ready for Autonomous Driving? The KITTI Vision Benchmark Suite.* CVPR 2012.
   [PDF](https://www.cvlibs.net/projects/autonomous_vision_survey/literature/Geiger2012CVPR.pdf)
   — Source of the dataset and the 3D detection benchmark.

2. **S. Shi, X. Wang, H. Li.** *PointRCNN: 3D Object Proposal Generation and Detection From Point Cloud.* CVPR 2019.
   [CVF](https://openaccess.thecvf.com/content_CVPR_2019/html/Shi_PointRCNN_3D_Object_Proposal_Generation_and_Detection_From_Point_Cloud_CVPR_2019_paper.html)
   — Stage 1 does foreground segmentation and bottom-up proposals directly on raw points; stage 2 refines
   boxes in canonical coordinates. **Role here:** primary point-based detector. Its 16384-point budget and
   PointNet++ local aggregation are what generated points compete inside.

3. **T. Yin, X. Zhou, P. Krähenbühl.** *Center-Based 3D Object Detection and Tracking.* CVPR 2021.
   [CVF](https://openaccess.thecvf.com/content/CVPR2021/html/Yin_Center-Based_3D_Object_Detection_and_Tracking_CVPR_2021_paper.html)
   — Represents objects as center points, detecting them with a BEV keypoint head. **Role here:** the
   voxel/BEV detector, used to test whether the root cause holds across detector architectures. It does.

4. **C. R. Qi, L. Yi, H. Su, L. J. Guibas.** *PointNet++: Deep Hierarchical Feature Learning on Point Sets in a Metric Space.* NeurIPS 2017.
   [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2017/hash/d8bf84be3800d12f74d8b05e9b89836f-Abstract.html)
   — PointRCNN's backbone; the local aggregation whose neighbourhoods generated points perturb.

5. **OpenPCDet Development Team.** *OpenPCDet: An Open-source Toolbox for 3D Object Detection from Point Clouds.* 2020.
   [GitHub](https://github.com/open-mmlab/OpenPCDet)
   — Framework for the CenterPoint and three-class PointRCNN runs.

### Upsampling methods evaluated

6. **B. Zhang, S. Yang, H. Chen, C. Yang, J. Jia, G. Jiang.** *Point Cloud Upsampling Using Conditional Diffusion Module with Adaptive Noise Suppression* (**PDANS**). CVPR 2025.
   [CVF](https://openaccess.thecvf.com/content/CVPR2025/html/Zhang_Point_Cloud_Upsampling_Using_Conditional_Diffusion_Module_with_Adaptive_Noise_CVPR_2025_paper.html)
   — Conditional diffusion generates dense points; Adaptive Noise Suppression modulates noise using each
   point's relationship to its neighbourhood; TreeTrans fuses cross-layer features. **Best method in this
   study on both detectors**, and still −15.03 AP.

7. **G. Qian, A. Abualshour, G. Li, A. Thabet, B. Ghanem.** *PU-GCN: Point Cloud Upsampling Using Graph Convolutional Networks.* CVPR 2021.
   [CVF PDF](https://openaccess.thecvf.com/content/CVPR2021/papers/Qian_PU-GCN_Point_Cloud_Upsampling_Using_Graph_Convolutional_Networks_CVPR_2021_paper.pdf)
   — Inception DenseGCN for multi-scale features; NodeShuffle expands points using graph-convolution
   neighbourhood information. Second best throughout.

8. **D. Kim, M. Shin, J. Paik.** *PU-EdgeFormer: Edge Transformer for Dense Prediction in Point Cloud Upsampling.* ICASSP 2023.
   [arXiv:2305.01148](https://arxiv.org/abs/2305.01148)
   — Combines EdgeConv graph convolution with multi-head self-attention to model local geometry and global
   structure together. Third.

9. **L. Yu, X. Li, C.-W. Fu, D. Cohen-Or, P.-A. Heng.** *PU-Net: Point Cloud Upsampling Network.* CVPR 2018.
   [CVF](https://openaccess.thecvf.com/content_cvpr_2018/html/Yu_PU-Net_Point_Cloud_CVPR_2018_paper.html)
   — The original learned upsampler: multi-level per-point features, multi-branch expansion, joint
   reconstruction + uniformity loss, trained at patch level. **Its numbers here are contaminated by a wrapper
   defect** (missing normalization / inverse transform) and are not a fair representation of the method.
   Its patch-level and normalization assumptions are precisely what full-scene adaptation exposes.

10. **B. Yang, P. Pfreundschuh, R. Siegwart, M. Hutter, P. Moghadam, V. Patil.** *TULIP: Transformer for Upsampling of LiDAR Point Clouds.* CVPR 2024.
    [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Yang_TULIP_Transformer_for_Upsampling_of_LiDAR_Point_Clouds_CVPR_2024_paper.html)
    — Projects LiDAR to a range image and adapts Swin Transformer patch/window geometry to range-image
    characteristics. Included as a structurally different family. **Worst method tested** (−47.5 AP on
    CenterPoint Car Moderate 3D). Does not satisfy exact-4N, so it sits outside the main four-method table.

### Feasibility-checked, not in the main tables

11. **Y. Liu, R. Chen, Y. Li, Y. Li, X. Tan.** *SPU-PMD: Self-Supervised Point Cloud Upsampling via Progressive Mesh Deformation.* CVPR 2024.
    [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Liu_SPU-PMD_Self-Supervised_Point_Cloud_Upsampling_via_Progressive_Mesh_Deformation_CVPR_2024_paper.html)
    — Treats upsampling as densification on a deformable topology via coarse mesh interpolation and staged
    deformation. Smoke-tested only.

12. **H. Huang, S. Wu, M. Gong, D. Cohen-Or, U. Ascher, H. Zhang.** *Edge-Aware Point Set Resampling* (**EAR**). ACM TOG 2013.
    — Classical non-learned resampling. Its measured expansion ratio of **1.008×** (against a nominal 4×) was
    one of the findings that motivated the exact-4N protocol.

---

## Triage: five "detection-oriented" upsamplers

After the general upsamplers failed, an obvious hypothesis was that a method *designed for detection* would
succeed. Five candidates were triaged in August 2026. The conclusion is that only one is worth pursuing, and
that three of them do not answer this study's question at all.

| Method | Type | Code | Weights | Needs detector retraining | Pre-processing upsampler? |
|---|---|---|---|---|---|
| **TULIP** | Range-image SR (CVPR 2024) | ✅ | ✅ | No | ✅ | 
| **PDANet** (PDA-SSD) | IA-SSD-derived detector (TGRS 2024) | ✅ `Geo3DSmart/PDANet` | ❌ README lists a literal `***.pth`; 0 releases | **Yes** (from scratch) | ❌ it is a detector |
| **PUDet** | Generative upsampling embedded in CT3D | ❌ not found | ❌ | **Yes** (joint training) | ❌ in-detector module |
| **GFAS** | Graph-feature-enhanced sampling layer | ❌ not found | ❌ | **Yes** (foreground/background label supervision) | ❌ in-detector sampling layer |
| **DAPU** | Rule-based geometric upsampling (Neurocomputing 2026-01) | ❌ not found | **not needed** (non-learned) | not stated | ✅ |

Search method: GitHub repository and code search across multiple keyword sets, the GitHub releases API, web
search, and journal pages. PUDet and GFAS were published in Chinese-language journals whose pages provide no
code link.

### 1. TULIP — already done, and it is the worst

TULIP was fully evaluated: 3769 frames × two detectors. CenterPoint Car Moderate 3D **31.77** vs 79.28
original, i.e. **−47.5 AP**. There is no need to retry it at small scale.

### 2. PUDet, GFAS and PDANet ask a different question

All three obtain their gains by **retraining a detector with an extra module**, not by **giving a frozen
detector a better input**. PUDet embeds LDEM/DDAM inside CT3D; GFAS replaces the detector's sampling layer
and supervises it with foreground/background labels; PDANet is an IA-SSD derivative.

Consequently:

- Reproducing them **would not answer** whether upsampling helps a frozen detector;
- Their success **does not refute** this study's negative result — the two measure different things;
- Conversely, they support a claim this study can make: **essentially every published positive result on
  KITTI requires a training signal to reach the upsampling or sampling module.** That is a substantive
  finding about the field, not a limitation of this work.

### 3. GFAS's reported numbers need scrutiny before anyone invests

GFAS reports Car +6.2 / +6.89 / +8.58 (Easy/Mod/Hard) but **gives no baseline absolute value**, and does not
state 3D vs BEV, IoU threshold, or val vs test. If the baseline were a standard PointRCNN (Car Moderate 3D
≈ 78–82), +6.89 would land at 85–89 — well above any known level for that metric on KITTI val. The more
likely reading is that the baseline is a weakened sampling variant. **Obtain the baseline absolute value
before attempting reproduction.**

### 4. DAPU is the only candidate worth pursuing

DAPU (Neurocomputing, January 2026) is a **rule-based geometric** method — no checkpoint needed, so it can be
reimplemented from the paper. Three modules:

1. **Ground Points Recognizer** — identifies ground using the height-difference distribution of coplanar vs
   non-coplanar points within a patch;
2. **Distribution-Aware Patch KNN** — adapts the sampling radius to local distribution;
3. **Neighbors Upsampling** — linear interpolation between neighbour pairs.

All three fall squarely inside the geometric gating that this study's forward-only rule already permits
(see [detector-aware.md](detector-aware.md)), and it is genuinely pre-processing.

> ⚠️ **But its claimed gain is +1.2 AP 3D / +1.4 BEV, which is *below* this study's measured evaluator
> sampling noise (σ ≈ 1.09 AP) and well below full-validation single-seed MDE₉₅ ≈ 2.1–2.4 AP.** Evaluating it
> honestly requires full validation with multiple seeds. Reproducing it on 20 frames — where MDE₉₅ is
> **11.8 AP** — would be meaningless.

### The general screening rule this produced

Before investing in any "upsampling method that improves KITTI detection", ask three questions:

1. **Is there code and are there weights?** (Or is it non-learned and reimplementable?)
2. **Is it pre-processing**, or is it a module inside a retrained detector?
3. **Does the claimed gain exceed the measurement floor?** For this setup: ~2.1–2.4 AP at full validation with
   a single seed, ~3.4 AP at 256 frames, ~11.8 AP at 20 frames.

Of the five candidates, only DAPU passes all three, and it passes the third only conditionally.
