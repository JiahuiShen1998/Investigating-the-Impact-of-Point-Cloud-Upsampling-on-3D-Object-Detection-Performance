#!/usr/bin/env python
"""Academic progress-report deck: point-cloud upsampling x frozen 3D detection."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FIGD = os.path.join(HERE, "fig")


def C(h):
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ------------------------------------------------------------------ palette
INK    = C("0B1F33")
INK2   = C("16324B")
PAPER  = C("FFFFFF")
PANEL  = C("EDF2F7")
PANEL2 = C("E1EAF2")
PANEL3 = C("F2F5F8")
TEAL   = C("1C7293")
NEG    = C("A83A2C")
POS    = C("2C7A5B")
AMBER  = C("B0700F")
MUTED  = C("5C6B7A")
ICE    = C("CADCFC")
GRIDC  = "E4EAF0"

HEAD = "Cambria"
BODY = "Calibri"
MONO = "Courier New"

W, H = 13.333, 7.5
M = 0.62
CW = W - 2 * M

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]

_page = [0]


# ------------------------------------------------------------------ helpers
def new_slide(bg=PAPER):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def txt(s, x, y, w, h, text, size=12, bold=False, color=INK2, font=BODY,
        align="l", anchor="t", ls=None, italic=False, spacing=None, sa=0):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE,
                          "b": MSO_ANCHOR.BOTTOM}[anchor]
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER,
                       "r": PP_ALIGN.RIGHT}[align]
        if ls:
            p.line_spacing = Pt(ls)
        if sa:
            p.space_after = Pt(sa)
        r = p.add_run()
        r.text = ln
        f = r.font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.name = font
        f.color.rgb = color
        if spacing:
            r.font._rPr.set("spc", str(int(spacing * 100)))
    return tb


def rich(s, x, y, w, h, parts, size=11, color=INK2, font=BODY, ls=None,
         anchor="t", align="l"):
    """parts: list of (text, {bold, italic, color, font, size})"""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE}[anchor]
    p = tf.paragraphs[0]
    p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER}[align]
    if ls:
        p.line_spacing = Pt(ls)
    for t, o in parts:
        r = p.add_run()
        r.text = t
        f = r.font
        f.size = Pt(o.get("size", size))
        f.bold = o.get("bold", False)
        f.italic = o.get("italic", False)
        f.name = o.get("font", font)
        f.color.rgb = o.get("color", color)
    return tb


def _set_bullet(p):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", "165100")
    pPr.set("indent", "-165100")
    bf = parse_xml('<a:buFont xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="Arial"/>')
    bc = parse_xml('<a:buChar xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" char="•"/>')
    pPr.append(bf)
    pPr.append(bc)


def bullets(s, x, y, w, h, items, size=11, color=INK2, ls=None, sa=6):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = Pt(ls or size * 1.38)
        p.space_after = Pt(sa)
        r = p.add_run()
        r.text = it
        r.font.size = Pt(size)
        r.font.name = BODY
        r.font.color.rgb = color
        _set_bullet(p)
    return tb


def card(s, x, y, w, h, fill=PANEL, radius=0.035):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                            Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    sh.text_frame.text = ""
    return sh


def chip(s, x, y, label, color=TEAL, d=0.42, fs=None):
    sh = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size = Pt(fs or (15 if d > 0.5 else 12.5))
    r.font.bold = True
    r.font.name = HEAD
    r.font.color.rgb = PAPER
    return sh


def head(s, x, y, w, text, color=INK, size=12.5):
    return txt(s, x, y, w, 0.3, text, size, True, color, BODY, anchor="m")


def stat(s, x, y, w, value, label, color=INK, vsize=36, lsize=10.5, lh=0.66):
    txt(s, x, y, w, 0.66, value, vsize, True, color, HEAD, anchor="m")
    txt(s, x, y + 0.66, w, lh, label, lsize, False, MUTED, BODY, ls=lsize * 1.3)


def code_ref(s, x, y, w, file, note):
    card(s, x, y, w, 0.66, PANEL3)
    txt(s, x + 0.16, y + 0.08, w - 0.32, 0.26, file, 9.5, True, INK, MONO, anchor="m")
    txt(s, x + 0.16, y + 0.36, w - 0.32, 0.24, note, 9, False, MUTED, BODY, anchor="m")


def fit_image(s, name, x, y, maxw, maxh):
    path = os.path.join(FIGD, name)
    iw, ih = Image.open(path).size
    ar = iw / ih
    w, h = maxw, maxw / ar
    if h > maxh:
        h, w = maxh, maxh * ar
    s.shapes.add_picture(path, Inches(x + (maxw - w) / 2), Inches(y + (maxh - h) / 2),
                         Inches(w), Inches(h))


NOSTYLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"


def table(s, x, y, w, colw, rows, rowh=0.36, hdr_h=0.34):
    """rows[0] is header. cell = (text, align, opts)"""
    nrows, ncols = len(rows), len(colw)
    gf = s.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w),
                            Inches(hdr_h + rowh * (nrows - 1)))
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for e in tblPr.findall(qn("a:tableStyleId")):
        tblPr.remove(e)
    el = parse_xml('<a:tableStyleId xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">%s</a:tableStyleId>' % NOSTYLE)
    tblPr.append(el)
    tbl.first_row = False
    tbl.horz_banding = False
    for i, cw in enumerate(colw):
        tbl.columns[i].width = Inches(cw)
    tbl.rows[0].height = Inches(hdr_h)
    for i in range(1, nrows):
        tbl.rows[i].height = Inches(rowh)

    for ri, row in enumerate(rows):
        for ci, cellspec in enumerate(row):
            text, align, o = cellspec
            cell = tbl.cell(ri, ci)
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.07)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = o.get("fill", INK2 if ri == 0 else PAPER)
            tf = cell.text_frame
            tf.word_wrap = True
            for li, ln in enumerate(str(text).split("\n")):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER,
                               "r": PP_ALIGN.RIGHT}[align]
                p.line_spacing = Pt(o.get("size", 10.5) * 1.22)
                r = p.add_run()
                r.text = ln
                r.font.size = Pt(o.get("size", 10.5))
                r.font.bold = o.get("bold", ri == 0)
                r.font.name = o.get("font", BODY)
                r.font.color.rgb = o.get("color", PAPER if ri == 0 else INK2)
            # bottom hairline
            tcPr = cell._tc.get_or_add_tcPr()
            ln_xml = ('<a:lnB xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                      'w="9525" cap="flat"><a:solidFill><a:srgbClr val="D5DEE6"/></a:solidFill></a:lnB>')
            tcPr.append(parse_xml(ln_xml))
    return tbl


def hdr(t, align="l"):
    return (t, align, {"size": 10.5, "bold": True, "color": PAPER, "fill": INK2})


def cel(t, align="l", **o):
    return (t, align, o)


def style_axis(ax, maxv=None, minv=None, grid=True, fsize=9):
    if maxv is not None:
        ax.maximum_scale = maxv
    if minv is not None:
        ax.minimum_scale = minv
    ax.has_major_gridlines = grid
    if grid:
        gl = ax.major_gridlines.format.line
        gl.color.rgb = C(GRIDC)
        gl.width = Pt(0.75)
    ax.tick_labels.font.size = Pt(fsize)
    ax.tick_labels.font.name = BODY
    ax.tick_labels.font.color.rgb = MUTED
    ax.format.line.color.rgb = C("C9D4DE")


def chart_title(ch, text, size=11.5):
    ch.has_title = True
    tf = ch.chart_title.text_frame
    tf.text = text
    r = tf.paragraphs[0].runs[0]
    r.font.size = Pt(size)
    r.font.bold = False
    r.font.name = BODY
    r.font.color.rgb = INK


def legend(ch, on=True, size=10):
    ch.has_legend = on
    if on:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(size)
        ch.legend.font.name = BODY
        ch.legend.font.color.rgb = MUTED


def data_labels(plot, fmt="0.0", size=9, color=INK2, pos=XL_LABEL_POSITION.OUTSIDE_END):
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = fmt
    dl.number_format_is_linked = False
    dl.font.size = Pt(size)
    dl.font.name = BODY
    dl.font.color.rgb = color
    try:
        dl.position = pos
    except Exception:
        pass


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def footer(s, src=None, dark=False):
    _page[0] += 1
    if src:
        txt(s, M, 6.98, CW - 0.8, 0.3, src, 8.5, False,
            C("8595A3") if dark else MUTED, BODY, anchor="m")
    txt(s, W - M - 0.6, 6.98, 0.6, 0.3, str(_page[0]), 9, False,
        C("8595A3") if dark else MUTED, BODY, align="r", anchor="m")


def slide(kicker, title, src=None):
    s = new_slide()
    txt(s, M, 0.34, CW, 0.24, kicker.upper(), 10.5, True, TEAL, BODY,
        anchor="m", spacing=2)
    txt(s, M, 0.60, CW, 0.62, title, 26, True, INK, HEAD, anchor="m")
    footer(s, src)
    return s


def divider(num, title, sub):
    s = new_slide(INK)
    chip(s, M, 2.35, num, TEAL, 0.92, fs=29)
    txt(s, M + 1.28, 2.32, CW - 1.28, 0.98, title, 32, True, PAPER, HEAD, anchor="m")
    txt(s, M + 1.28, 3.44, 9.8, 1.5, sub, 14, False, ICE, BODY, ls=22)
    footer(s, None, dark=True)
    return s


# ================================================================== 1 TITLE
s = new_slide(INK)
txt(s, M, 1.30, CW, 0.3, "MASTER'S THESIS  ·  PROGRESS REPORT", 12, True, TEAL,
    BODY, spacing=2.5)
txt(s, M, 1.78, 11.4, 1.8,
    "Does Learned Point-Cloud Upsampling\nHelp Frozen 3D Object Detectors?",
    38, True, PAPER, HEAD, ls=48)
txt(s, M, 3.70, 10.6, 0.86,
    "A systematic negative result on KITTI under an exact-4N, input-preserving protocol — "
    "with a measurement-noise floor that constrains what any such study can claim",
    14.5, False, ICE, BODY, ls=23)
for i, (v, l) in enumerate([("4", "upsampling networks"), ("2", "frozen detectors"),
                            ("3,769", "KITTI val frames"), ("125", "experiment workspaces")]):
    x = M + i * 2.75
    txt(s, x, 4.88, 2.6, 0.55, v, 27, True, TEAL, HEAD, anchor="m")
    txt(s, x, 5.44, 2.6, 0.32, l, 11, False, ICE, BODY)
txt(s, M, 6.26, CW, 0.3,
    "Reporting period 2026-05 → 2026-08-13   ·   Detectors: PointRCNN and CenterPoint, "
    "both frozen — never retrained, never reconfigured", 10.5, False, C("8595A3"), BODY)
footer(s, None, dark=True)
notes(s, "Progress report on the full upsampling-for-detection study. Headline: the tested "
         "post-hoc upsampling pipeline does not help, and we now know the measurement noise "
         "floor that bounds any claim below roughly 2-3 AP.")

# ================================================================== 2 EXEC
s = slide("Executive summary", "Four findings, in order of importance")
items = [
    ("1", "Complete, exact-4N upsampling never helps.",
     "Across 3,769 validation frames, four upsampling networks, two frozen detectors and two "
     "experimental lines, every configuration lost AP. On the paired region-split protocol, "
     "24 of 24 Moderate 3D and BEV endpoints were negative.", NEG),
    ("2", "The cause is geometric fidelity, not detector budgets.",
     "Generated points reproduce only 17-48 % of the occupied 0.2 m voxels of the real scan. "
     "Detector point and voxel budgets amplify the damage but do not create it: relaxing them "
     "recovers at most +10.6 AP of a 15-74 AP loss.", INK2),
    ("3", "Every rescue attempt was executed, and each failed.",
     "Patch-extraction repair on Line B, detector-aware point selection V1-V5, and "
     "detection-oriented alternatives were all run to completion. None produced a reproducible "
     "gain, and V1's apparent +1.22 AP proved to be a sampling artefact.", INK2),
    ("4", "We measured the noise floor — and it invalidates small claims.",
     "A 16-seed probe gives sd(paired delta) = 1.77 AP, i.e. MDE₉₅ = 3.47 AP on the "
     "development protocol. Any effect below about 2-3 AP in this setting is unreadable from a "
     "single evaluation seed.", AMBER),
]
y = 1.42
for n, t, d, c in items:
    card(s, M, y, CW, 1.24, PANEL)
    chip(s, M + 0.26, y + 0.25, n, c, 0.46)
    txt(s, M + 0.94, y + 0.16, CW - 1.24, 0.34, t, 14, True, c, BODY, anchor="m")
    txt(s, M + 0.94, y + 0.52, CW - 1.24, 0.66, d, 11.5, False, INK2, BODY, ls=15)
    y += 1.34
notes(s, "These four are the spine of the report. 1 and 2 are the scientific result, 3 shows the "
         "result is not for lack of trying, 4 is the methodological contribution.")

# ================================================================== 3 QUESTION
s = slide("Framing", "The research question is not “can we make 4× more points?”")
card(s, M, 1.42, 6.14, 2.3, PANEL)
head(s, M + 0.28, 1.62, 5.6, "THE NAIVE QUESTION (ALREADY SOLVED)", MUTED)
txt(s, M + 0.28, 1.98, 5.6, 1.66,
    "Given a sparse LiDAR sweep, can a network output four times as many points that lie on a "
    "plausible surface?\n\nYes. Every method in this study does this, and reconstruction metrics "
    "(Chamfer distance, Hausdorff distance, point-to-face) confirm it.", 12, False, INK2, BODY, ls=17)
card(s, M + 6.44, 1.42, 6.26, 2.3, INK)
head(s, M + 6.72, 1.62, 5.6, "THE QUESTION WE ASK", ICE)
txt(s, M + 6.72, 1.98, 5.7, 1.66,
    "When the number of output points, the retention of every observed point, and the detector "
    "itself are all held fixed — can learned upsampling restore effective surface evidence "
    "and improve 3D detection?", 12.5, False, PAPER, BODY, ls=18)
head(s, M, 3.96, CW, "WHY THE DISTINCTION MATTERS")
why = [
    ("Reconstruction metrics are surface-agnostic",
     "Chamfer distance rewards points near the surface manifold. A detector needs points on the "
     "correct surface of the correct object, at the correct density."),
    ("Point count is a confound",
     "Simply adding points changes what the detector's fixed sampler selects. Unless output "
     "cardinality is pinned, any AP change is uninterpretable."),
    ("Downstream utility is the actual claim in the literature",
     "Upsampling papers routinely motivate their work with autonomous driving. That motivation "
     "has rarely been tested with a frozen, unmodified detector."),
]
x = M
for t, d in why:
    card(s, x, 4.30, 4.06, 2.32, PANEL)
    txt(s, x + 0.24, 4.48, 3.6, 0.62, t, 12.5, True, TEAL, BODY, ls=16)
    txt(s, x + 0.24, 5.14, 3.6, 1.32, d, 11, False, INK2, BODY, ls=15)
    x += 4.32
notes(s, "Key framing slide. A positive reconstruction result and a negative detection result are "
         "not contradictory - they measure different things.")

# ================================================================== 4 GLOSSARY 1
s = slide("Terminology (1 of 2)", "The upsampling methods under test")
rows = [[hdr("Method"), hdr("Family and mechanism"), hdr("What it optimises"), hdr("Role in this study")]]
for a, b, c, d in [
    ("PU-Net\n(2018)",
     "The original learned upsampler. A PointNet++ encoder extracts multi-scale features, the "
     "point count is expanded by feature replication, and a repulsion loss pushes the duplicated "
     "points apart.",
     "Chamfer distance plus a repulsion term for uniformity",
     "Weakest baseline. Our earlier run also carried a confirmed input-normalisation defect, so "
     "its numbers are a floor, not this method's ceiling."),
    ("PU-GCN\n(2021)",
     "Graph convolutional. An Inception-DenseGCN encoder aggregates over k-nearest-neighbour "
     "graphs, and NodeShuffle expands the point count in feature space rather than by copying.",
     "Chamfer distance and uniformity",
     "Mid-tier, and the best-known general-purpose upsampler in the comparison."),
    ("PU-EdgeFormer\n(2023)",
     "Hybrid of graph convolution and transformer. EdgeConv captures local edge structure while "
     "self-attention captures longer-range context.",
     "Chamfer and Hausdorff distance on patches",
     "Mid-tier; slightly below PU-GCN downstream despite stronger reconstruction claims."),
    ("PDANS\n(2024)",
     "Point diffusion with an anisotropic noise schedule. A denoising-diffusion upsampler: points "
     "are sampled from noise and denoised toward the surface, with the noise shaped anisotropically "
     "along the local surface normal.",
     "A diffusion denoising objective on surface patches",
     "Strongest method at every endpoint, on both detectors. Our best case throughout."),
    ("TULIP\n(2024)",
     "Range-image super-resolution, not a point-domain method. The sweep is treated as a 2D range "
     "image, upsampled by a Swin-Transformer U-Net, then reprojected to 3D.",
     "A range-image reconstruction loss",
     "Tested as an alternative paradigm. Performed worst overall - see the triage section."),
]:
    rows.append([cel(a, "l", size=9.5, bold=True, color=INK), cel(b, "l", size=9),
                 cel(c, "l", size=9), cel(d, "l", size=9)])
table(s, M, 1.38, CW, [1.42, 4.25, 2.06, 4.36], rows, rowh=0.94, hdr_h=0.32)
txt(s, M, 6.52, CW, 0.34,
    "Ranking by downstream detection AP is identical on both detectors:   "
    "PDANS  >  PU-GCN  >  PU-EdgeFormer  >  PU-Net.", 11.5, True, TEAL, BODY, anchor="m")
notes(s, "All four point-domain methods are patch-based: they consume a local patch of a few "
         "thousand points and emit four times as many.")

# ================================================================== 5 GLOSSARY 2
s = slide("Terminology (2 of 2)", "Detectors, metrics and the vocabulary of this report")
card(s, M, 1.38, 6.14, 2.54, PANEL)
head(s, M + 0.26, 1.56, 5.6, "PointRCNN — point-based, two-stage")
txt(s, M + 0.26, 1.90, 5.6, 1.9,
    "Stage 1 segments foreground points with a PointNet++ backbone and generates proposals "
    "directly from points; stage 2 refines them in canonical coordinates.\n\n"
    "Critical property: the network consumes a fixed 16,384 points per frame. If the input holds "
    "more, they are subsampled — so extra points compete for a fixed budget.", 11, False, INK2, BODY, ls=15)
card(s, M + 6.44, 1.38, 6.26, 2.54, PANEL)
head(s, M + 6.70, 1.56, 5.6, "CenterPoint — voxel-based, anchor-free")
txt(s, M + 6.70, 1.90, 5.72, 1.9,
    "The scene is voxelised at 0.05 × 0.05 × 0.1 m, passed through a 3D sparse "
    "convolutional backbone, compressed to a bird's-eye-view map, and object centres are predicted "
    "as heatmap peaks.\n\nCritical property: at most 5 points per voxel and 40,000 voxels per frame "
    "at test time. Extra points are free inside occupied voxels and costly outside them.",
    11, False, INK2, BODY, ls=15)
head(s, M, 4.14, CW, "TERMS AND METRICS USED THROUGHOUT")
gl = [
    ("AP_R40", "Average precision over 40 recall positions — the official KITTI metric since "
               "2019. Reported as BBox / BEV / 3D × Easy / Moderate / Hard. Unless stated "
               "otherwise, every number here is Car, 3D, Moderate."),
    ("IoU threshold", "0.7 for Car, 0.5 for Pedestrian and Cyclist — KITTI standard, unchanged."),
    ("exact-4N", "Our output-cardinality constraint: each frame emits exactly N observed plus 3N "
                 "generated points."),
    ("Line A / B", "The two experimental lines: densification of a complete scan, versus restoration "
                   "of an artificially decimated one."),
    ("E1 / E2 / E3", "Three points in the detector's input pipeline at which we intercept and "
                     "compare the arms."),
    ("MDE₉₅", "Minimum detectable effect at 95 % confidence, = 1.96 × sd(paired delta). "
                        "Below it, an observed AP difference cannot be separated from sampling noise."),
]
for i, (k, v) in enumerate(gl):
    col, row = i % 2, i // 2
    x, y = M + col * 6.36, 4.48 + row * 0.76
    txt(s, x, y, 1.48, 0.68, k, 10, True, TEAL, MONO)
    txt(s, x + 1.52, y, 4.62, 0.68, v, 9.5, False, INK2, BODY, ls=12.5)
notes(s, "Both detectors are frozen: original public checkpoints, no retraining, no fine-tuning, "
         "and no config change except in explicitly labelled sensitivity experiments.")

# ================================================================== 6 DIV I
divider("I", "Protocol",
        "How the comparison was made fair — and what “fair” had to mean\n"
        "when the detector cannot be retrained.")

# ================================================================== 7 exact-4N
s = slide("Protocol", "The exact-4N constraint and the two experimental lines")
txt(s, M, 1.34, CW, 0.42,
    "Every method emits exactly N observed plus 3N generated points per frame. Observed points are "
    "never dropped and carry a provenance flag, so any AP change is attributable to the generated "
    "points alone — not to a different point count, and not to lost measurements.",
    12, False, INK2, BODY, ls=16)
card(s, M, 1.94, 6.14, 2.26, PANEL)
chip(s, M + 0.26, 2.14, "A", TEAL, 0.44)
txt(s, M + 0.86, 2.14, 4.8, 0.44, "Line A — densification", 14, True, INK, BODY, anchor="m")
txt(s, M + 0.26, 2.70, 5.6, 1.3,
    "Keep all N original points and generate 3N more → 4N.\n"
    "Question: when the scan is already complete, does adding points help?\n"
    "Reference baseline: the original scan, 82.26 AP.", 11.5, False, INK2, BODY, ls=16)
txt(s, M + 0.26, 3.82, 5.6, 0.3,
    "No oracle exists: the observed cloud is both the input and the only reference.",
    10.5, False, AMBER, BODY, italic=True, anchor="m")
card(s, M + 6.44, 1.94, 6.26, 2.26, PANEL)
chip(s, M + 6.70, 2.14, "B", TEAL, 0.44)
txt(s, M + 7.30, 2.14, 4.8, 0.44, "Line B — restoration", 14, True, INK, BODY, anchor="m")
txt(s, M + 6.70, 2.70, 5.72, 1.3,
    "Decimate deterministically 4× to M = ⌊N/4⌋, keep M, generate 3M → 4M ≈ N.\n"
    "Question: can we recover the original sensor resolution?\n"
    "Reference baseline: the decimated scan, 65.75 AP.", 11.5, False, INK2, BODY, ls=16)
txt(s, M + 6.70, 3.82, 5.72, 0.3,
    "A free oracle exists — the original cloud. Head-room is +16.51 AP.",
    10.5, False, POS, BODY, italic=True, anchor="m")
head(s, M, 4.42, CW, "WHY BOTH LINES ARE NECESSARY")
rows = [[hdr("Line"), hdr("Information state"), hdr("Quality reference"),
         hdr("Best achievable outcome"), hdr("Best observed", "r")],
        [cel("A", "l", bold=True), cel("Scan already complete — no missing measurement to recover", "l", size=10),
         cel("None — the input is the reference", "l", size=10),
         cel("“Do no harm”. There is no optimisable quality target.", "l", size=10),
         cel("−8.50  (PDANS)", "r", size=10, bold=True, color=NEG)],
        [cel("B", "l", bold=True), cel("75 % of measurements deleted — real information is missing", "l", size=10),
         cel("Exact — the original cloud", "l", size=10),
         cel("Genuine improvement, up to +16.51 AP of head-room", "l", size=10),
         cel("−27.43  (PDANS)", "r", size=10, bold=True, color=NEG)]]
table(s, M, 4.76, CW, [0.62, 3.55, 2.45, 3.62, 1.85], rows, rowh=0.5)
txt(s, M, 6.34, CW, 0.36,
    "The two lines fail for different reasons: Line A has no optimisable objective, whereas Line B "
    "has one but generation quality falls far short of reaching it.", 11.5, True, TEAL, BODY, anchor="m")
notes(s, "The conceptual core of the protocol. Line A isolates whether extra points can ever be "
         "neutral - which already turns out to be false.")

# ================================================================== 8 E1/E2/E3
s = slide("Protocol", "Where we intercept the detector's input: E1, E2 and E3")
txt(s, M, 1.32, CW, 0.3,
    "PointRCNN does not consume raw points, so comparing at the wrong stage confounds the upsampler "
    "with the detector's own preprocessing.", 12, False, INK2, BODY, ls=16)
stages = [
    ("E1", "Raw exact-4N cloud",
     "The 4N cloud handed to the detector unchanged. The detector's native random sampler then "
     "reduces it to 16,384 points.",
     "Confounded: the sampler's behaviour itself changes with point count.", MUTED, PANEL),
    ("E2", "Canonical 16,384-point input",
     "FOV and range filter → 0.1 m voxel representative points → depth-band quota allocation "
     "over [0,20) / [20,40) / [40,60) / [60,70.4] by largest remainder → exactly 16,384 points.",
     "The primary protocol. Deterministic, label-free, AP-free.", TEAL, PANEL2),
    ("E3", "32,768 points, observed-first",
     "A doubled budget with observed points admitted first. A sensitivity probe, not a better "
     "configuration — both baselines are 1.6-1.9 AP lower under E3.",
     "Isolates how much of the loss is a point-budget artefact.", MUTED, PANEL),
]
y = 1.80
for tag, name, desc, role, c, fill in stages:
    card(s, M, y, CW, 1.28, fill)
    chip(s, M + 0.28, y + 0.24, tag, c, 0.5, fs=13)
    txt(s, M + 0.98, y + 0.14, 4.0, 0.36, name, 13.5, True, INK, BODY, anchor="m")
    txt(s, M + 0.98, y + 0.52, 7.4, 0.66, desc, 10.5, False, INK2, BODY, ls=14)
    txt(s, M + 8.62, y + 0.24, 3.4, 0.8, role, 10.5, False, TEAL if c == TEAL else MUTED,
        BODY, italic=True, anchor="m", ls=14)
    y += 1.38
card(s, M, 6.00, CW, 0.74, PANEL3)
txt(s, M + 0.26, 6.08, CW - 0.52, 0.58,
    "E2 is the reportable protocol. It removes the detector's random subsampling entirely — the "
    "input is already exactly 16,384 points — so the only thing that differs between arms is "
    "which points are present.", 11.5, False, INK, BODY, ls=15, anchor="m")
notes(s, "E2 is the fairest possible comparison for a frozen point-based detector. Its construction "
         "uses only public config constants, never labels or detector outputs.")

# ================================================================== 9 fairness
s = slide("Protocol", "Five pre-registered fairness constraints")
rules = [
    ("Identical output cardinality",
     "Every arm emits exactly 4N points, so point count can never explain a difference.",
     "Enforced by the exact-4N writer;\naudited per frame."),
    ("Full observation retention",
     "All N observed points survive to the detector, tagged with provenance. Generated points only "
     "ever occupy the remaining budget.",
     "Measured-row fraction logged\nfor every frame."),
    ("Detector frozen",
     "Public checkpoints, unmodified configs, no retraining or fine-tuning. Only the input file "
     "changes between arms.",
     "PointRCNN.pth / checkpoint_epoch_80.pth,\nSHA-verified."),
    ("Deterministic input construction",
     "Voxelisation, quota allocation and decimation are seed-free and reproducible from the frame id.",
     "No RNG in any input-preparation\nscript."),
    ("No labels, boxes, detector outputs or AP in input construction",
     "Nothing that requires running the detector, or knowing the answer, may influence which points "
     "are written to disk.",
     "protocol.json records\nuses_labels_boxes_detector_outputs_or_ap: False"),
]
y = 1.38
for i, (t, d, e) in enumerate(rules):
    card(s, M, y, CW, 0.90, PANEL2 if i == 4 else PANEL)
    chip(s, M + 0.26, y + 0.23, str(i + 1), AMBER if i == 4 else TEAL, 0.44)
    txt(s, M + 0.86, y + 0.11, 5.4, 0.3, t, 12.5, True, INK, BODY, anchor="m")
    txt(s, M + 0.86, y + 0.42, 6.6, 0.44, d, 10.5, False, INK2, BODY, ls=13.5)
    txt(s, M + 7.62, y + 0.14, 4.4, 0.62, e, 8.5, False, MUTED, MONO, anchor="m", ls=12)
    y += 0.96
card(s, M, 6.24, CW, 0.5, INK)
txt(s, M + 0.26, 6.28, 11.55, 0.42,
    "Constraint 5 is the one that later forced us to discard several of our own positive results "
    "— see sections IV and V.", 11.5, True, PAPER, BODY, anchor="m")
notes(s, "Constraint 5 is stronger than it looks: it also rules out sweeping a hyper-parameter and "
         "reporting the best AP, which is a form of test-set selection.")

# ================================================================== 10 DIV II
divider("II", "Main results",
        "Full KITTI validation set, 3,769 frames, two detectors,\nfour methods, two lines.")

# ================================================================== 11 main table
s = slide("Result", "PointRCNN, full validation set — every configuration loses AP",
          "Source: results/kitti_unified_x4_input_preserving_e1_e2_20260718/reports/"
          "e1_e2_live_ap_summary.csv — E2 rows, 3,769 frames, Car AP_R40")
rows = [[hdr("Input"), hdr("3D Mod", "r"), hdr("Δ vs baseline", "r"),
         hdr("BEV Mod", "r"), hdr("Empty-prediction\nframes", "r")]]
for n, ap, d, bev, ef, base in [
    ("Original scan  — baseline A", "82.26", "—", "88.98", "94", True),
    ("Line A  ·  PDANS", "67.22", "−15.03", "78.02", "81", False),
    ("Line A  ·  PU-GCN", "58.28", "−23.98", "66.79", "244", False),
    ("Line A  ·  PU-EdgeFormer", "44.96", "−37.30", "53.83", "276", False),
    ("Line A  ·  PU-Net", "8.38", "−73.88", "18.74", "621", False),
    ("4× decimated scan  — baseline B", "65.75", "—", "76.40", "143", True),
    ("Line B  ·  PDANS", "44.08", "−21.67", "54.57", "214", False),
    ("Line B  ·  PU-GCN", "28.68", "−37.07", "36.19", "625", False),
    ("Line B  ·  PU-EdgeFormer", "20.57", "−45.18", "27.74", "704", False),
    ("Line B  ·  PU-Net", "8.78", "−56.97", "15.52", "800", False),
]:
    rows.append([
        cel(n, "l", size=10, bold=base, color=INK if base else INK2,
            fill=PANEL2 if base else PAPER),
        cel(ap, "r", size=10, bold=True, color=INK if base else INK2,
            fill=PANEL2 if base else PAPER),
        cel(d, "r", size=10, bold=True, color=MUTED if d == "—" else NEG,
            fill=PANEL2 if base else PAPER),
        cel(bev, "r", size=10, fill=PANEL2 if base else PAPER),
        cel(ef, "r", size=10, color=NEG if int(ef) > 400 else INK2,
            fill=PANEL2 if base else PAPER),
    ])
table(s, M, 1.38, 8.4, [3.06, 1.2, 1.36, 1.2, 1.58], rows, rowh=0.375, hdr_h=0.42)
card(s, M, 5.76, 8.4, 0.98, PANEL2)
txt(s, M + 0.26, 5.90, 7.9, 0.72,
    "Both baselines are evaluated under exactly the same E2 policy as the methods, so each Δ is a "
    "paired comparison against the arm directly above it. Line A and Line B are never differenced "
    "against each other.", 10.5, False, INK2, BODY, ls=14)
card(s, M + 8.68, 1.38, 4.03, 1.72, PANEL)
stat(s, M + 8.94, 1.54, 3.5, "0 / 40",
     "configurations beat their own paired baseline, at any difficulty, class or metric", NEG, 36)
card(s, M + 8.68, 3.22, 4.03, 1.5, PANEL)
head(s, M + 8.94, 3.38, 3.5, "BEST CASE")
txt(s, M + 8.94, 3.68, 3.5, 0.96,
    "PDANS on Line A: −15.03 AP. The strongest published method, on the line where nothing is "
    "missing, still removes a sixth of the detector's accuracy.", 10.5, False, INK2, BODY, ls=14)
card(s, M + 8.68, 4.84, 4.03, 1.9, PANEL)
head(s, M + 8.94, 5.00, 3.5, "CATASTROPHIC FAILURE MODE")
txt(s, M + 8.94, 5.30, 3.5, 1.34,
    "Frames with no prediction at all rise from 94 for the baseline to 800 of 3,769 for PU-Net on "
    "Line B. In 21 % of frames the detector returns nothing — the input no longer resembles a "
    "LiDAR scan to it.", 10.5, False, INK2, BODY, ls=14)
notes(s, "Note the empty-prediction column: this is not graceful degradation, it is the detector "
         "failing to fire. AP under-states how broken these inputs are.")

# ================================================================== 12 CenterPoint
s = slide("Result", "CenterPoint replicates the finding across all three classes",
          "Source: results/centerpoint_exact4n_reconstructed_order_safe_20260729/full_ap_summary.csv "
          "— 3,769 frames, Moderate 3D AP_R40")
cd = CategoryChartData()
cd.categories = ["Car", "Pedestrian", "Cyclist"]
cd.add_series("Original scan (baseline)", (79.28, 50.65, 64.61))
cd.add_series("Line A · PDANS (best method)", (64.36, 45.19, 45.90))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M), Inches(1.42),
                        Inches(7.5), Inches(3.5), cd)
ch = gf.chart
chart_title(ch, "CenterPoint Moderate 3D AP_R40 — original scan versus Line A", 12)
ch.plots[0].gap_width = 60
data_labels(ch.plots[0], "0.0", 10)
for i, col in enumerate([INK2, TEAL]):
    ch.series[i].format.fill.solid()
    ch.series[i].format.fill.fore_color.rgb = col
style_axis(ch.value_axis, 90, 0, True)
style_axis(ch.category_axis, grid=False, fsize=11)
legend(ch, True, 10)
card(s, M + 7.78, 1.42, 4.93, 3.5, PANEL)
head(s, M + 8.02, 1.60, 4.5, "THE ONLY POSITIVE CELLS IN THE MATRIX")
txt(s, M + 8.02, 1.94, 4.46, 2.86,
    "On CenterPoint Line B two small class-level gains appear:\n\n"
    "      Pedestrian 3D   +3.61   (PDANS)\n"
    "      Cyclist BBox    +3.00   (PU-GCN)\n\n"
    "Both occur where the paired baseline is a heavily decimated cloud, that is, against a very weak "
    "reference. Car collapses in the same runs (−17.8 for PDANS).\n\n"
    "These are the only positive endpoints among 24 Moderate comparisons, and both sit below the "
    "noise floor established in section V.", 10.5, False, INK2, BODY, ls=14)
head(s, M, 5.14, CW, "CROSS-DETECTOR CONSISTENCY")
rows = [[hdr("Property"), hdr("PointRCNN"), hdr("CenterPoint"), hdr("Interpretation")],
        [cel("Method ranking", "l", bold=True, size=10),
         cel("PDANS > PU-GCN > PU-EdgeFormer > PU-Net", "l", size=10),
         cel("PDANS > PU-GCN > PU-EdgeFormer > PU-Net", "l", size=10),
         cel("Identical — the ordering is a property of generation quality, not of a detector.", "l", size=10)],
        [cel("Sign of every Car endpoint", "l", bold=True, size=10),
         cel("Negative", "l", size=10, color=NEG), cel("Negative", "l", size=10, color=NEG),
         cel("Not architecture-specific: point-based and voxel-based detectors agree.", "l", size=10)],
        [cel("Dominant bottleneck", "l", bold=True, size=10),
         cel("16,384-point budget", "l", size=10), cel("40,000-voxel cap", "l", size=10),
         cel("Different amplifiers, same underlying cause (section III).", "l", size=10)]]
table(s, M, 5.48, CW, [2.3, 3.0, 3.0, 3.79], rows, rowh=0.37)
notes(s, "The cross-detector agreement is the strongest single argument that this is not an "
         "implementation quirk.")

# ================================================================== 13 delta matrix
s = slide("Evidence", "The complete delta matrix: 24 endpoints, four methods, two detectors",
          "Figure: results/dual_detector_three_frame_root_cause_20260730/figures/"
          "ap_bbox_bev_3d_delta_matrix.png")
fit_image(s, "delta_matrix.png", M, 1.30, 5.6, 5.42)
card(s, M + 5.90, 1.30, 6.81, 2.5, PANEL)
head(s, M + 6.16, 1.48, 6.3, "HOW TO READ THIS FIGURE")
txt(s, M + 6.16, 1.82, 6.3, 1.88,
    "Rows are detector (PO = PointRCNN, CE = CenterPoint) × line (LA / LB) × class "
    "× metric. Columns are the upsampling method. Each cell is the Moderate AP_R40 change "
    "against that row's own paired baseline.\n\n"
    "Blue is loss, red is gain. The colour bar is symmetric about zero, so a genuinely positive "
    "result would stand out immediately.", 10.5, False, INK2, BODY, ls=14)
card(s, M + 5.90, 3.94, 6.81, 2.78, PANEL2)
head(s, M + 6.16, 4.12, 6.3, "WHAT THE FIGURE SHOWS")
bullets(s, M + 6.16, 4.46, 6.3, 2.2, [
    "The matrix is almost uniformly blue. 21 of 24 Moderate cells are negative; the three faintly "
    "red cells are all CenterPoint Line B Pedestrian or Cyclist, with magnitude at most 3.6 AP.",
    "Loss magnitude grows left to right in exactly method-quality order — a dose-response "
    "relationship between generation quality and detector damage.",
    "Car is always the worst-hit class. It carries the strictest IoU threshold (0.7) and therefore "
    "the least tolerance for displaced surface points.",
], 10.5)
notes(s, "This figure uses native full-frame evaluation, not the later region-split protocol. "
         "Numbers are comparable within a row only.")

# ================================================================== 14 qualitative
s = slide("Evidence", "Frame-level failure: one frame, one checkpoint, one E2 policy",
          "Figure: results/unified_e1_e2_detector_selection_visualization_v1/comparison_sheets/"
          "line_A_frame_000152.png — frame 000152, 7 ground-truth cars")
fit_image(s, "frame_compare.png", M, 1.28, 8.3, 5.26)
card(s, M + 8.56, 1.28, 4.15, 2.42, PANEL)
head(s, M + 8.80, 1.46, 3.7, "LEGEND")
txt(s, M + 8.80, 1.80, 3.72, 1.84,
    "yellow — ground-truth car\n"
    "green — matched prediction, 3D IoU ≥ 0.70\n"
    "orange — matched but IoU < 0.70\n"
    "red dashed — spurious extra prediction\n\n"
    "All five panels share axes, frame, checkpoint and E2 policy. Only the input points differ.",
    10.5, False, INK2, BODY, ls=14)
card(s, M + 8.56, 3.86, 4.15, 2.88, PANEL2)
head(s, M + 8.80, 4.04, 3.7, "WHAT DEGRADES, IN ORDER")
bullets(s, M + 8.80, 4.38, 3.72, 2.3, [
    "Localisation first: green boxes turn orange as IoU slips below 0.70 while the object is still "
    "found.",
    "Then recall: 7 of 7 cars associated for the baseline, 6 for PDANS and PU-GCN, 4 for "
    "PU-EdgeFormer and PU-Net — distant cars (GT5, GT6) are lost first.",
    "Precision last: spurious boxes appear far outside the sensor's useful range, at 60-70 m.",
], 10)
notes(s, "Per-frame association is explanatory only; the AP values in the panel titles are the full "
         "3,769-frame results.")

# ================================================================== 15 DIV III
divider("III", "Root-cause analysis",
        "Five candidate mechanisms were separated experimentally.\nOnly one of them is the cause.")

# ================================================================== 16 rc overview
s = slide("Analysis", "Candidate mechanisms, and how each was tested")
rows = [[hdr("Candidate mechanism"), hdr("Test performed"), hdr("Outcome"), hdr("Verdict", "c")]]
for a, b, c, v, col in [
    ("Engineering bug in the pipeline",
     "Per-frame audits of point counts, provenance flags, coordinate frames and intensity handling, "
     "plus a source-identity audit across all methods.",
     "All arms pass the exact-4N and retention audits, and failures reproduce on independently "
     "prepared inputs.", "EXCLUDED", MUTED),
    ("Patch-extraction degeneracy",
     "Three generations of patch extractor; the final configuration reaches 2,048 unique support "
     "points, 0 % duplicate rows and 99.96 % source coverage.",
     "Line B still loses 27.4 AP with a provably clean patch configuration.", "EXCLUDED", MUTED),
    ("PointRCNN 16,384-point budget",
     "E3: the budget doubled to 32,768 points, observed points admitted first.",
     "Line A recovers between +2.84 and +10.55 AP; Line B recovers between −1.30 and −0.04.",
     "AMPLIFIER", AMBER),
    ("CenterPoint 40,000-voxel cap",
     "A per-frame voxel-occupancy census measured against the cap.",
     "Line A saturates the cap for three of four methods; Line B never reaches it and still collapses.",
     "AMPLIFIER", AMBER),
    ("Geometric fidelity of generated points",
     "0.2 m voxel precision of generated points against the real scan, correlated with AP delta "
     "across 16 method × line × detector cells.",
     "A monotone relationship across the whole range. The best method reaches only 46-48 % voxel "
     "precision.", "ROOT CAUSE", NEG),
]:
    rows.append([cel(a, "l", bold=True, size=10.5), cel(b, "l", size=10),
                 cel(c, "l", size=10), cel(v, "c", bold=True, size=10, color=col)])
table(s, M, 1.40, CW, [2.7, 4.2, 3.9, 1.29], rows, rowh=0.86)
card(s, M, 6.02, CW, 0.72, INK)
txt(s, M + 0.26, 6.10, 11.55, 0.58,
    "An amplifier makes the loss larger but cannot make it zero. Removing both amplifiers still "
    "leaves most of the loss in place — which is what identifies fidelity as the root cause "
    "rather than a third amplifier.", 11.5, False, PAPER, BODY, ls=15, anchor="m")
notes(s, "This slide answers 'have you ruled out X'. Every row is an experiment, not an argument.")

# ================================================================== 17 input composition
s = slide("Analysis · mechanism", "What the detector actually receives after E2 selection",
          "Source: results/kitti_unified_x4_input_preserving_e1_e2_20260718/reports/"
          "e1_e2_e3_final_root_cause_report.md")
txt(s, M, 1.32, CW, 0.4,
    "The exact-4N cloud is four times larger, but E2 still selects only 16,384 points. Because "
    "generated points outnumber observed ones three to one and are spatially denser, they win most "
    "of the voxel-representative slots.", 12, False, INK2, BODY, ls=16)
for i, (v, l, c) in enumerate([
    ("23-27 %", "of E2 rows are real measurements\n(Line A, all four methods)", NEG),
    ("21-24 %", "of the distinct original measurements survive into the detector input", NEG),
    ("41.5-64.1 %", "of the original 0.1 m occupied voxels are still represented", AMBER),
]):
    x = M + i * 4.32
    card(s, x, 1.82, 4.06, 1.62, PANEL)
    txt(s, x + 0.26, 1.98, 3.6, 0.6, v, 28, True, c, HEAD, anchor="m")
    txt(s, x + 0.26, 2.62, 3.6, 0.7, l, 10.5, False, INK2, BODY, ls=14)
card(s, M, 3.60, 6.14, 1.5, PANEL2)
head(s, M + 0.26, 3.76, 5.6, "THE PARADOX THIS RESOLVES")
txt(s, M + 0.26, 4.08, 5.6, 0.96,
    "Line A keeps 100 % of the observed points on disk, so constraint 2 is satisfied. But retention "
    "on disk is not retention at the detector: the detector's own selection stage discards three "
    "quarters of them again.", 10.5, False, INK2, BODY, ls=14)
card(s, M + 6.44, 3.60, 6.26, 1.5, PANEL2)
head(s, M + 6.70, 3.76, 5.6, "WHY THIS IS NOT SIMPLY A BUDGET PROBLEM")
txt(s, M + 6.70, 4.08, 5.72, 0.96,
    "If it were, doubling the budget under E3 would restore the baseline. It restores at most "
    "+10.55 AP of a 15-74 AP loss on Line A, and essentially nothing on Line B.",
    10.5, False, INK2, BODY, ls=14)
head(s, M, 5.26, CW, "E3 SENSITIVITY — DOUBLING THE POINT BUDGET, OBSERVED-FIRST")
rows = [[hdr("Line"), hdr("Recovery at E3", "r"), hdr("Loss remaining", "r"), hdr("Reading")],
        [cel("Line A", "l", bold=True), cel("+2.84 to +10.55 AP", "r", color=POS, bold=True),
         cel("still −4.5 to −63 AP", "r", color=NEG),
         cel("The point budget explains a meaningful minority of Line A's loss.", "l", size=10)],
        [cel("Line B", "l", bold=True), cel("−1.30 to −0.04 AP", "r", color=NEG, bold=True),
         cel("essentially unchanged", "r", color=NEG),
         cel("The point budget explains nothing on Line B. Both baselines also drop 1.6-1.9 AP under "
             "E3, so E3 is a probe, not an improvement.", "l", size=10)]]
table(s, M, 5.60, CW, [1.2, 2.5, 2.3, 6.09], rows, rowh=0.46)
notes(s, "E3 lowers both baselines. It is a sensitivity experiment; presenting it as a better "
         "configuration would be wrong.")

# ================================================================== 18 voxel budget
s = slide("Analysis · mechanism", "CenterPoint: the voxel cap is an amplifier, and we can prove it",
          "Source: results/centerpoint_input_mechanism_analysis_20260729/ — 32-frame per-voxel "
          "census, Line A")
cd = CategoryChartData()
cd.categories = ["Original", "PDANS", "PU-GCN", "PU-EdgeFormer", "PU-Net"]
cd.add_series("Median non-empty voxels per frame", (14944, 36913, 45108, 46182, 55384))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M), Inches(1.42),
                        Inches(7.6), Inches(3.35), cd)
ch = gf.chart
chart_title(ch, "Voxel demand against the 40,000-voxel test-time cap (Line A)", 12)
ch.plots[0].gap_width = 55
data_labels(ch.plots[0], "#,##0", 10)
ch.series[0].format.fill.solid()
ch.series[0].format.fill.fore_color.rgb = TEAL
# colour each bar by whether its median demand exceeds the 40,000-voxel cap
for i, above in enumerate([False, False, True, True, True]):
    pt = ch.series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = NEG if above else TEAL
style_axis(ch.value_axis, 62000, 0, True)
style_axis(ch.category_axis, grid=False, fsize=10)
legend(ch, False)
txt(s, M + 0.1, 4.80, 7.4, 0.28,
    "Bars in red exceed the 40,000-voxel test-time cap at the median frame.",
    9.5, False, MUTED, BODY, italic=True, anchor="m")
card(s, M + 7.9, 1.42, 4.81, 3.35, PANEL)
head(s, M + 8.14, 1.60, 4.3, "FRAMES HITTING THE CAP (OF 32)")
rows = [[hdr("Input"), hdr("Cap hits", "r")]]
for a, b in [("Original", "0"), ("PDANS", "6"), ("PU-GCN", "29"),
             ("PU-EdgeFormer", "29"), ("PU-Net", "32")]:
    rows.append([cel(a, "l", size=10.5),
                 cel(b, "r", size=10.5, bold=True, color=POS if b == "0" else NEG)])
table(s, M + 8.14, 1.94, 4.3, [2.9, 1.4], rows, rowh=0.34)
txt(s, M + 8.14, 4.02, 4.32, 0.66,
    "When the cap binds, voxels are truncated in a fixed order — so the detector silently loses "
    "whole regions of the scene.", 10, False, INK2, BODY, ls=13.5)
card(s, M, 5.08, CW, 1.66, PANEL2)
head(s, M + 0.26, 5.24, 11.55, "THE DECISIVE CONTROL")
txt(s, M + 0.26, 5.54, 11.55, 1.14,
    "Line B never approaches the 40,000-voxel cap — it carries roughly a quarter of the points "
    "— and it still collapses by 17.8 to 52.9 AP on CenterPoint. The cap therefore cannot be the "
    "cause; it can only magnify a loss that already exists. The same logic applies to PointRCNN's "
    "point budget, where E3 doubles the budget and recovers only a minority of the loss.\n\n"
    "Open item: the dual experiment on the CenterPoint side — raising the cap above 40,000 to "
    "quantify how much AP returns — has not yet been run.", 11, False, INK2, BODY, ls=15)
notes(s, "Be explicit that the raised-cap experiment is missing. It is the one obvious sensitivity "
         "test we have not completed.")

# ================================================================== 19 fidelity
s = slide("Analysis · root cause",
          "Generated-point fidelity predicts detector loss in every cell",
          "Figure: results/dual_detector_three_frame_root_cause_20260730/figures/"
          "geometry_support_vs_car_ap.png")
fit_image(s, "support_vs_ap.png", M, 1.34, 7.75, 3.3)
card(s, M + 8.06, 1.34, 4.65, 3.3, PANEL)
head(s, M + 8.30, 1.52, 4.1, "THE MEASUREMENT")
txt(s, M + 8.30, 1.86, 4.14, 1.24,
    "Voxelise the original scan at 0.2 m. For each generated point, ask whether it lands in a voxel "
    "the real scan also occupies. The fraction that do is the generated-point precision — a "
    "label-free, detector-free geometric quantity.", 10.5, False, INK2, BODY, ls=14)
head(s, M + 8.30, 3.20, 4.1, "THE RESULT")
txt(s, M + 8.30, 3.54, 4.14, 1.04,
    "Precision spans 17.5 % (PU-Net) to 48 % (PDANS), and the AP delta follows it monotonically on "
    "both detectors and both lines — eight independent points per panel.",
    10.5, False, INK2, BODY, ls=14)
for i, (t, c) in enumerate([
    ("Even the best method places more than half of its generated points in voxels the sensor never "
     "saw. Between 42 and 54 % of the occupied voxels in a generated cloud have no real support.", NEG),
    ("The relationship holds across two detectors with different inductive biases, which is what "
     "makes it causal rather than coincidental: it is a property of the input, measurable before any "
     "detector runs.", INK2),
    ("Practical consequence: this becomes an offline screen. A method that cannot exceed roughly "
     "50 % voxel precision cannot be expected to help a frozen detector, and need not be evaluated "
     "at all.", POS),
]):
    x = M + i * 4.32
    card(s, x, 4.84, 4.06, 1.9, PANEL2)
    txt(s, x + 0.24, 5.02, 3.6, 1.56, t, 10.5, False, c, BODY, ls=14.5)
notes(s, "The single most important analytical slide. The screening use in the third box is a "
         "genuinely reusable contribution.")

# ================================================================== 20 GT transfer
s = slide("Analysis · mechanism",
          "Which objects are lost: per-object transfer and distance stratification",
          "Figures: full_val_lost_vs_recovered_gt.png and full_val_car_loss_by_distance.png "
          "— results/dual_detector_three_frame_root_cause_20260730/figures/")
fit_image(s, "lost_vs_recovered.png", M, 1.30, 5.9, 3.9)
fit_image(s, "loss_by_distance.png", M + 6.16, 1.30, 6.55, 4.16)
txt(s, M, 5.32, 5.9, 0.46,
    "Left: ground-truth cars converted from true positive to false negative (red) versus newly "
    "recovered (teal), across 3,769 frames.", 10, False, MUTED, BODY, italic=True, ls=13)
txt(s, M + 6.16, 5.56, 6.55, 0.46,
    "Right: the same loss stratified by object distance, as a percentage of the baseline's true "
    "positives in that band.", 10, False, MUTED, BODY, italic=True, ls=13)
card(s, M, 5.92, CW, 0.86, PANEL2)
rich(s, M + 0.26, 6.00, CW - 0.52, 0.72, [
    ("Transfer is almost one-way. ", {"bold": True, "color": NEG}),
    ("Between 23.1 % (PDANS) and 80.9 % (PU-Net) of the baseline's true-positive cars become false "
     "negatives on PointRCNN Line A, while recovery is an order of magnitude smaller in every cell.   ", {}),
    ("Loss is strongly distance-dependent: ", {"bold": True, "color": NEG}),
    ("under 10 % at 0-20 m for PDANS, but 64 % beyond 40 m. Upsampling damages precisely the sparse, "
     "distant objects it is meant to help.", {}),
], size=11, ls=15, anchor="m")
notes(s, "The distance result is the most rhetorically useful: the promised benefit of upsampling is "
         "far-range densification, and far range is where it hurts most.")

# ================================================================== 21 dose
s = slide("Analysis · dose", "How many generated points can the detector tolerate?",
          "Source: results/kitti_x4_detector_recovery_combined_analysis_20260725/"
          "combined_analysis_report.md — 256 frames, Original line, paired baseline 82.66")
cd = CategoryChartData()
cd.categories = ["2.5 %", "5 %", "7.5 %", "10 %", "20 %", "30 %", "50 %"]
cd.add_series("PDANS generated-point dose", (85.10, 82.37, 82.25, 82.42, 79.90, 77.60, 74.55))
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(M), Inches(1.42),
                        Inches(7.4), Inches(3.22), cd)
ch = gf.chart
chart_title(ch, "Car 3D AP_R40 Moderate versus generated-point dose (256 frames)", 12)
data_labels(ch.plots[0], "0.00", 9.5, MUTED, XL_LABEL_POSITION.ABOVE)
sr = ch.series[0]
sr.format.line.color.rgb = TEAL
sr.format.line.width = Pt(2.5)
sr.smooth = False
style_axis(ch.value_axis, 88, 72, True)
style_axis(ch.category_axis, grid=False, fsize=10)
legend(ch, False)
card(s, M + 7.7, 1.42, 5.01, 3.22, PANEL)
head(s, M + 7.94, 1.60, 4.5, "READING THE CURVE")
bullets(s, M + 7.94, 1.94, 4.54, 2.6, [
    "Monotone decline once the dose exceeds a few per cent; at 50 % added points AP falls to 74.55.",
    "Below 10 % the curve is flat within noise — small doses are tolerated, not exploited.",
    "Real-point control: injecting the same number of genuine measurements gives 84.42. PDANS beats "
    "an equal-count real-point injection by only +0.68, so almost all of any apparent benefit is "
    "“more points”, not “better points”.",
], 10.5)
card(s, M, 4.84, CW, 1.9, PANEL2)
chip(s, M + 0.26, 5.02, "!", AMBER, 0.44)
head(s, M + 0.88, 5.04, 10.95,
     "A METHODOLOGICAL TRAP WE WALKED INTO, AND HOW WE CORRECTED IT", AMBER)
txt(s, M + 0.88, 5.38, 10.95, 1.24,
    "The 2.5 % point reads +2.44 AP, and we initially reported it as a positive result. It is not "
    "admissible: we swept four dose levels and selected the best by validation AP, which is "
    "hyper-parameter selection on the test set and is prohibited by constraint 5. Two further checks "
    "confirm the concern — the 256-frame subset is optimistic by roughly 2 AP (the 10 % dose "
    "measures −0.24 on 256 frames but −2.30 on the full set), and +2.44 falls below the noise "
    "floor of section V. It is now reported strictly as one observation on a dose curve.\n"
    "The admissible alternative, now adopted: make the dose an inference of the pipeline rather than a "
    "hyper-parameter — admit generated points in surface-consistency order only while they displace "
    "no observed point from the detector's budget, using only public config constants.",
    10.5, False, INK2, BODY, ls=14)
notes(s, "Do not skip the trap box. Being explicit about a corrected mistake is what makes the rest "
         "of the numbers credible.")

# ================================================================== 22 DIV IV
divider("IV", "Rescue attempts",
        "Three independent attempts to overturn the negative result.\n"
        "Each was executed to completion, and each failed.")

# ================================================================== 23 Line B patch
s = slide("Rescue 1", "Was Line B ever tested fairly? Repairing the patch extractor",
          "Source: results/kitti_patch_punet_causal_ablation_v1_20260731/ — c2048_r4_pilot256_v1, "
          "256 frames, paired region-split protocol")
card(s, M, 1.34, CW, 0.92, PANEL2)
rich(s, M + 0.26, 1.42, CW - 0.52, 0.78, [
    ("The hypothesis.  ", {"bold": True, "color": TEAL}),
    ("Patch-based upsamplers need a locally dense patch of a few thousand points. On Line B the cloud "
     "holds only about 30,000 points, and the 2 m-radius extractor could not find 2,048 unique points "
     "anywhere — the densest 2 m ball in an entire frame contains 1,383. Every historical Line B "
     "result therefore ran on patches that were 65.5 % duplicate rows. If patch degeneracy caused the "
     "Line B collapse, repairing it should recover most of the loss.", {}),
], size=11, ls=14.5, anchor="m")
head(s, M, 2.44, 6.14, "THE REPAIR: r = 4 m WITH A 2,048-UNIQUE-POINT FLOOR")
rows = [[hdr("Patch property"), hdr("Old", "r"), hdr("Repaired", "r")]]
for a, b, c in [("Unique support points (p50)", "314", "2,048"),
                ("Unique support points (p10)", "256", "2,048"),
                ("Duplicate-filled rows", "65.5 %", "0 %"),
                ("Source-point coverage", "—", "99.96 %"),
                ("XY diameter (p50)", "15.14 m", "11.10 m")]:
    rows.append([cel(a, "l", size=10), cel(b, "r", size=10, color=MUTED),
                 cel(c, "r", size=10, bold=True, color=POS)])
table(s, M, 2.78, 6.14, [3.34, 1.4, 1.4], rows, rowh=0.33)
txt(s, M, 4.88, 6.14, 0.3,
    "Every stated requirement was met, and locality improved rather than degraded.",
    10, False, MUTED, BODY, italic=True, anchor="m")
head(s, M + 6.44, 2.44, 6.26, "THE RESULT: THE HYPOTHESIS IS FALSIFIED", NEG)
rows = [[hdr("Input (256 frames)"), hdr("3D Mod", "r"), hdr("Δ", "r"), hdr("Empty", "r")]]
for a, b, c, d in [("Paired baseline (decimated)", "64.04", "—", "9"),
                   ("PDANS", "36.62", "−27.43", "14"),
                   ("PU-GCN", "24.96", "−39.08", "58"),
                   ("PU-EdgeFormer", "21.24", "−42.80", "59"),
                   ("PU-Net (fixed)", "2.40", "−61.64", "31")]:
    rows.append([cel(a, "l", size=10, bold=(c == "—")),
                 cel(b, "r", size=10, bold=True),
                 cel(c, "r", size=10, bold=True, color=MUTED if c == "—" else NEG),
                 cel(d, "r", size=10)])
table(s, M + 6.44, 2.78, 5.65, [2.55, 1.05, 1.15, 0.90], rows, rowh=0.33)
txt(s, M + 6.44, 4.88, 5.65, 0.3,
    "Same protocol, Line A: baseline 71.63, PDANS 63.13 (−8.50).",
    10, False, MUTED, BODY, italic=True, anchor="m")
card(s, M, 5.28, CW, 1.46, PANEL)
head(s, M + 0.26, 5.44, 11.55, "AND THE TEST WAS BIASED IN THE METHODS' FAVOUR")
txt(s, M + 0.26, 5.76, 11.55, 0.92,
    "Under the region-split evaluator the baseline suffers far more duplicate padding than the "
    "methods do — each real baseline point is randomly replicated 6.98×, so 85.7 % of its "
    "rows are padding, against 1.75× and 42-44 % for the methods. The methods were handicapped in "
    "their own favour and still lost 27 to 62 AP. Three generations of patch extractor can now be "
    "closed out as a line of investigation.", 11, False, INK2, BODY, ls=15)
notes(s, "Also record the retraction: earlier claims that surface-c32 was physically impossible on "
         "Line B, and that locality and uniqueness were mutually exclusive there, were both wrong. "
         "The repaired configuration achieves both.")

# ================================================================== 24 V1-V5
s = slide("Rescue 2", "Detector-aware point selection: V1 through V5",
          "Source: results/detector_aware_pdans_v{1..5}_20260805/ — selectors operate on PDANS "
          "surface-c32 candidates; observed points are always retained in full")
txt(s, M, 1.32, CW, 0.36,
    "If a full 3N of generated points is too many, can a selector keep only the useful ones? Five "
    "selector generations were built and evaluated on the 256-frame development subset.",
    12, False, INK2, BODY, ls=16)
rows = [[hdr("Ver."), hdr("Gating signal"), hdr("Forward-\nonly?", "c"), hdr("Development-set result")]]
for v, g, ok, r, col in [
    ("V1", "Purely geometric: distance to the nearest real point (≤ 0.75 m), k-NN density scale, "
            "local PCA planarity, ground-height consistency, local consensus, empty-space rejection, "
            "at most 2 candidates per 0.1 m voxel, adaptive 2-12 % ratio.",
     "LEGAL", "PointRCNN Car 3D +1.22, but BEV −1.14. CenterPoint flat. Retracted in section V.", POS),
    ("V2", "V1 plus a voxel gate and a gate on the detector's final predicted boxes.", "VIOLATION",
     "The proposal-only variant loses 5-6 AP on Car for both detectors; the full variant is worse "
     "everywhere.", NEG),
    ("V3", "Final boxes replaced by true internal candidates — PointRCNN pre-RCNN RPN proposals "
            "and CenterPoint pre-NMS heatmap top-K.", "VIOLATION",
     "Indistinguishable from V2, which proves the failure was not incorrect proposal extraction.", NEG),
    ("V4", "V3's internal proposal gate together with a measured-voxel anchor: generated points may "
            "not activate any new voxel.", "VIOLATION",
     "PointRCNN Car 3D +0.31 and BEV +0.21. Unusable as a method, but causally informative.", NEG),
    ("V5", "V4 restricted to CenterPoint pre-NMS candidates classified as Car.", "VIOLATION",
     "Identical to V4; Pedestrian and Cyclist revert to baseline because their proposals receive no "
     "generated points.", NEG),
]:
    rows.append([cel(v, "l", bold=True, size=10.5), cel(g, "l", size=9),
                 cel(ok, "c", bold=True, size=9, color=col), cel(r, "l", size=9)])
table(s, M, 1.76, CW, [0.66, 5.05, 1.3, 5.08], rows, rowh=0.68)
card(s, M, 5.76, 6.14, 0.98, PANEL2)
head(s, M + 0.26, 5.88, 5.6, "THE ONE THING WORTH KEEPING FROM V4", POS)
txt(s, M + 0.26, 6.16, 5.6, 0.52,
    "Forbidding new voxel activation alone repaired V3's large CenterPoint Car regression — so "
    "new voxel occupancy is itself a primary harm channel, not merely point-position error. That "
    "geometric constraint is legal on its own; only V4's binding of it to a proposal gate is not.",
    9.5, False, INK2, BODY, ls=12.5)
card(s, M + 6.44, 5.76, 6.26, 0.98, PANEL)
head(s, M + 6.70, 5.88, 5.6, "WHY “VIOLATION” MATTERS HERE")
txt(s, M + 6.70, 6.16, 5.72, 0.52,
    "V2 to V5 all read artefacts produced by running the detector. That makes the pipeline a two-pass "
    "feedback loop rather than a deployable pre-processing method — the constraint is set out on "
    "the next slide.", 9.5, False, INK2, BODY, ls=12.5)
notes(s, "V1 is the only forward-legal selector. Its +1.22 was later shown to be noise; that is "
         "section V.")

# ================================================================== 25 forward-only
s = slide("Methodology", "The forward-only constraint, and the code audit that enforced it")
card(s, M, 1.34, CW, 0.8, INK)
txt(s, M + 0.26, 1.42, CW - 0.52, 0.64,
    "The pipeline must be strictly  original point cloud → upsampling → detector: one "
    "direction, one pass. Using any artefact produced by running the detector — RPN foreground "
    "scores, pre-NMS proposals, heatmap top-K, final boxes — to select or generate points is "
    "inadmissible, even when it is entirely label-free.", 12, False, PAPER, BODY, ls=16, anchor="m")
head(s, M, 2.32, CW, "THREE DISTINCTIONS THAT MAKE THE RULE OPERATIONAL")
dd = [
    ("Analysis versus input construction",
     "Using ground truth or AP to explain a phenomenon after the fact is fine. Using them to build "
     "the .bin file fed to the detector is not.",
     "Test: does this quantity change\nthe input file?"),
    ("Config constants versus run artefacts",
     "“16,384 points”, “40,000 voxels” and “0.05 m voxel” are published "
     "constants, so designing a budget around them is not feedback. “This frame's proposals” "
     "is a run artefact, so using it is.",
     "Test: does obtaining it require\nrunning the detector?"),
    ("Training gradients versus inference feedback",
     "In end-to-end joint training, detection loss back-propagating into the upsampler is legitimate "
     "because inference stays single-pass. Not applicable here: our detectors are frozen.",
     "Test: is the loop closed at\ntrain time or at test time?"),
]
y = 2.66
for i, (t, x1, x2) in enumerate(dd):
    card(s, M, y, CW, 1.06, PANEL)
    chip(s, M + 0.26, y + 0.3, str(i + 1), TEAL, 0.42)
    txt(s, M + 0.86, y + 0.12, 3.5, 0.32, t, 12, True, INK, BODY, anchor="m")
    txt(s, M + 0.86, y + 0.44, 7.3, 0.54, x1, 10, False, INK2, BODY, ls=13)
    txt(s, M + 8.42, y + 0.22, 3.6, 0.62, x2, 10, False, TEAL, BODY, italic=True, anchor="m", ls=13)
    y += 1.14
head(s, M, 6.08, CW,
     "THE AUDIT THAT CAUGHT V4 — THE REPORT PROSE SAID “MEASURED-VOXEL ANCHORED”; "
     "THE CODE SAID OTHERWISE", NEG, 11.5)
code_ref(s, M, 6.34, 6.14, "scripts/prepare_detector_aware_pdans_v4_inputs.py:65",
         "eligible = ... & (voxels[\"retention_capacity\"] > 0) & (proposal_score > 0)")
code_ref(s, M + 6.44, 6.34, 5.65, "scripts/prepare_detector_aware_pdans_v4_inputs.py:35-36",
         "DEFAULT_POINT / DEFAULT_CENTER read V3's internal_proposals/")
notes(s, "The lesson recorded from this: verify a method's legality by reading the input-preparation "
         "script, never the report text. V4's write-up was accurate about what it added and silent "
         "about what it inherited.")

# ================================================================== 26 triage
s = slide("Rescue 3", "Would a “detection-oriented” upsampler have worked instead?",
          "Source: results/detection_oriented_upsampling_triage_20260812/"
          "DETECTION_ORIENTED_UPSAMPLING_TRIAGE_ZH.md")
txt(s, M, 1.32, CW, 0.3,
    "Five methods reporting KITTI detection gains, triaged on three questions: obtainable? "
    "pre-processing? claimed gain above our noise floor?", 11.5, False, INK2, BODY, ls=15)
rows = [[hdr("Method"), hdr("What it is"), hdr("Code", "c"), hdr("Weights", "c"),
         hdr("Pre-proc.\nupsampler", "c"), hdr("Needs detector\nretraining", "c"), hdr("Verdict")]]
for a, b, c, d, e, f, g, col in [
    ("TULIP", "Range-image super-resolution (Swin U-Net)", "local", "local", "yes", "no",
     "Already run — worst result in the study", NEG),
    ("PDANet", "An IA-SSD-derived detector, not an upsampler. The README ships a literal ***.pth "
               "and there are no releases.", "yes", "none", "no", "yes",
     "Different axis; cannot be compared", MUTED),
    ("PUDet", "Upsampling module jointly trained inside CT3D", "no", "no", "no", "yes",
     "Unobtainable and off-axis", MUTED),
    ("GFAS", "Foreground-aware sampling layer supervised by fg/bg labels", "no", "no", "no", "yes",
     "Unobtainable; claimed gains lack baseline absolutes", MUTED),
    ("DAPU", "Rule-based, non-learned geometric upsampler: ground-point recogniser, "
             "distribution-aware patch k-NN, neighbour interpolation", "no", "n/a", "yes",
     "unclear", "The only candidate worth implementing", POS),
]:
    rows.append([cel(a, "l", bold=True, size=10), cel(b, "l", size=9), cel(c, "c", size=9),
                 cel(d, "c", size=9), cel(e, "c", size=9), cel(f, "c", size=9),
                 cel(g, "l", size=9, bold=True, color=col)])
table(s, M, 1.68, CW, [1.0, 3.45, 0.72, 1.62, 0.96, 1.24, 3.10], rows, rowh=0.56, hdr_h=0.44)
card(s, M, 5.14, 6.14, 1.6, PANEL2)
head(s, M + 0.26, 5.30, 5.6, "THE STRUCTURAL POINT, WORTH WRITING UP", TEAL)
txt(s, M + 0.26, 5.62, 5.6, 1.0,
    "Four of the five require a training signal to enter the upsampling or sampling module. Published "
    "positive results on KITTI are therefore largely gains from retraining with detection supervision, "
    "not from giving a frozen detector better input. That is a defensible framing of our negative "
    "result rather than a contradiction of the literature.", 10, False, INK2, BODY, ls=13.5)
card(s, M + 6.44, 5.14, 6.26, 1.6, PANEL)
head(s, M + 6.70, 5.30, 5.6, "DAPU: THE REMAINING CANDIDATE, WITH A CAVEAT", AMBER)
txt(s, M + 6.70, 5.62, 5.72, 1.0,
    "Non-learned, pure pre-processing, and its three modules fall inside our legal geometric-gating "
    "space. But its claimed gain is +1.2 AP 3D and +1.4 BEV — below our measured per-arm sd of "
    "1.09 AP. Reproducing it would need full-set evaluation with repeated seeds before the result "
    "could be read at all.", 10, False, INK2, BODY, ls=13.5)
notes(s, "The screening rule now applied to any suggested method: obtainable? pre-processing? claimed "
         "gain above our MDE? GFAS fails the third on its own reported numbers.")

# ================================================================== 27 TULIP
s = slide("Rescue 3 · result", "TULIP: the alternative paradigm performs worst of all",
          "Source: results/centerpoint_tulip_native_extended_20260729/ and "
          "results/tulip_{original,line_b}_*_full_validation*/ — 3,769 frames")
cd = CategoryChartData()
cd.categories = ["Car", "Pedestrian", "Cyclist"]
cd.add_series("Original scan (baseline)", (79.28, 50.65, 64.61))
cd.add_series("TULIP Line A", (31.77, 15.98, 4.59))
cd.add_series("TULIP Line B", (17.68, 2.99, 0.08))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M), Inches(1.42),
                        Inches(7.5), Inches(3.6), cd)
ch = gf.chart
chart_title(ch, "CenterPoint Moderate 3D AP_R40, standard config — directly comparable", 12)
ch.plots[0].gap_width = 55
data_labels(ch.plots[0], "0.0", 9.5)
for i, col in enumerate([INK2, TEAL, C("8FB3C7")]):
    ch.series[i].format.fill.solid()
    ch.series[i].format.fill.fore_color.rgb = col
style_axis(ch.value_axis, 90, 0, True)
style_axis(ch.category_axis, grid=False, fsize=11)
legend(ch, True, 10)
card(s, M + 7.78, 1.42, 4.93, 1.9, PANEL)
stat(s, M + 8.02, 1.58, 4.4, "−47.5 AP",
     "CenterPoint Car Moderate 3D, TULIP Line A against the original scan — on a par with our "
     "weakest point-domain method", NEG, 34, 10, 1.0)
card(s, M + 7.78, 3.44, 4.93, 1.58, PANEL2)
head(s, M + 8.02, 3.60, 4.4, "WHY IT FAILS DIFFERENTLY")
txt(s, M + 8.02, 3.92, 4.44, 1.0,
    "Range-image super-resolution interpolates in spherical projection. Sub-pixel range errors become "
    "large Cartesian displacements at distance, and occlusion boundaries are smeared into surfaces "
    "that do not exist.", 10, False, INK2, BODY, ls=13.5)
card(s, M, 5.24, CW, 1.5, PANEL)
chip(s, M + 0.26, 5.42, "!", AMBER, 0.42)
head(s, M + 0.86, 5.42, 10.97, "A REPORTING CAVEAT WE MUST CARRY", AMBER)
txt(s, M + 0.86, 5.74, 10.97, 0.92,
    "The PointRCNN TULIP runs (Car 3D Moderate: Line A 35.02, Line B 16.97) used a non-standard "
    "configuration — RPN.NUM_POINTS = 4096 and TEST.RPN_DISTANCE_BASED_PROPOSE = False, without "
    "which the run crashes. There is no paired baseline at that configuration, so those two numbers "
    "must not be differenced against 82.26. Only the CenterPoint figures above are directly comparable.",
    10.5, False, INK2, BODY, ls=14)
notes(s, "Flag this caveat proactively: it is exactly the kind of mismatched-baseline comparison the "
         "thesis criticises elsewhere.")

# ================================================================== 28 DIV V
divider("V", "Measurement",
        "The result that changed how we read every other number in\nthis project — including our "
        "own positive ones.")

# ================================================================== 29 16-seed
s = slide("Measurement", "A 16-seed probe destroys our only surviving positive result",
          "Source: results/pointrcnn_sampling_variance_probe_20260810/{ap_by_seed.json, "
          "SIGMA_16SEED_VERDICT_ZH.md} · script: scripts/run_pointrcnn_sampling_variance_probe.py")
txt(s, M, 1.30, CW, 0.38,
    "Inputs, checkpoint, splits and merge rules were all frozen. The only thing varied was the "
    "evaluator's random sampling realisation, through an added POINTRCNN_EVAL_SEED offset. Seed 0 "
    "reproduces the historical run bit for bit.", 11.5, False, INK2, BODY, ls=15)
deltas = [-3.51, -2.38, -2.38, -1.82, -1.74, -1.64, -1.37, -0.75, -0.75,
          0.56, 1.02, 1.10, 1.22, 1.43, 1.79, 2.23]
cd = CategoryChartData()
cd.categories = [str(i + 1) for i in range(16)]
cd.add_series("Paired Δ (V1 − baseline)", tuple(deltas))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(M), Inches(1.74),
                        Inches(7.5), Inches(3.0), cd)
ch = gf.chart
chart_title(ch, "16 paired deltas, sorted — identical input and weights, different sampling draw", 11.5)
ch.plots[0].gap_width = 35
data_labels(ch.plots[0], "0.00", 8, MUTED)
ch.series[0].format.fill.solid()
ch.series[0].format.fill.fore_color.rgb = TEAL
style_axis(ch.value_axis, 3, -4, True)
style_axis(ch.category_axis, grid=False, fsize=8)
legend(ch, False)
card(s, M + 7.78, 1.74, 4.93, 3.0, PANEL)
head(s, M + 8.02, 1.90, 4.5, "THE HISTORICAL SEED WAS THE BEST DRAW")
rows = [[hdr("Arm"), hdr("Rank of seed 0", "r")]]
for i, (a, b) in enumerate([("V1 (method arm)", "16 / 16  — 100th pct"),
                            ("Original baseline", "7 / 16  — 44th pct"),
                            ("Paired delta", "13 / 16  — 81st pct")]):
    rows.append([cel(a, "l", size=10),
                 cel(b, "r", size=10, bold=(i == 0), color=NEG if i == 0 else INK2)])
table(s, M + 8.02, 2.22, 4.4, [2.0, 2.4], rows, rowh=0.32, hdr_h=0.32)
txt(s, M + 8.02, 3.62, 4.44, 1.1,
    "The frozen seed happened to be the single best of sixteen draws for the method arm, and merely "
    "median for the baseline. 9 of 16 paired deltas are negative, with median −0.75 and mean "
    "−0.44 — the true effect of V1 is slightly negative and indistinguishable from zero.",
    10, False, INK2, BODY, ls=13.5)
for i, (v, l, c) in enumerate([
    ("80.998 ± 1.198", "original baseline, Car 3D Moderate", INK2),
    ("80.560 ± 1.086", "V1 method arm", INK2),
    ("−0.438 ± 1.769", "paired delta — sd larger than either arm alone", NEG),
    ("3.47 AP", "MDE₉₅ on this protocol (2.84 for BEV)", NEG),
]):
    x = M + i * 3.19
    card(s, x, 5.00, 3.04, 1.44, PANEL2)
    txt(s, x + 0.2, 5.14, 2.66, 0.5, v, 18, True, c, HEAD, anchor="m")
    txt(s, x + 0.2, 5.68, 2.66, 0.68, l, 10, False, MUTED, BODY, ls=13)
notes(s, "Emphasise: nothing about the method changed between these 16 runs, only the evaluator's "
         "random draw. That is the whole finding.")

# ================================================================== 30 noise source
s = slide("Measurement", "Where the noise comes from — located in code")
card(s, M, 1.32, CW, 0.74, PANEL2)
rich(s, M + 0.26, 1.40, CW - 0.52, 0.58, [
    ("Reproducible is not the same as comparable.  ", {"bold": True, "color": TEAL}),
    ("PointRCNN's evaluator seeds NumPy at fixed values and runs the loader unshuffled, so a run is "
     "bit-for-bit reproducible. But that only fixes ", {}),
    ("one draw", {"italic": True, "bold": True}),
    (" from the sampling distribution. The spread of that distribution had never been measured — "
     "by us, or as far as we can find, anywhere in this literature.", {}),
], size=11.5, ls=15, anchor="m")
head(s, M, 2.22, CW, "THE THREE SAMPLING REGIMES, AND WHICH ONE IS NOISY")
rows = [[hdr("Input size"), hdr("Code path"), hdr("What happens"), hdr("Noise", "c")]]
for a, b, c, d, col in [
    ("more than 16,384 points\n(native path)", "lib/datasets/kitti_rcnn_dataset.py:291-316",
     "A stratified near/far np.random.choice draws a proper subset — different points on every "
     "draw.", "HIGH", NEG),
    ("fewer than 16,384 points\n(region-split path)", "lib/datasets/kitti_rcnn_dataset.py:317-323",
     "np.random.choice(choice, extra_count, replace=...) randomly duplicates existing points to pad, "
     "then shuffles. This is the path our development protocol runs on.", "HIGH", NEG),
    ("exactly 16,384 points\n(E2 path)", "lib/datasets/kitti_rcnn_dataset.py:318 (identity)",
     "Permutation only — the point set is unchanged; it affects only the FPS starting index "
     "inside PointNet++.", "LOW\n(unmeasured)", AMBER),
]:
    rows.append([cel(a, "l", size=10, bold=True), cel(b, "l", size=8.5, font=MONO),
                 cel(c, "l", size=10), cel(d, "c", size=10, bold=True, color=col)])
table(s, M, 2.56, CW, [2.2, 3.3, 5.9, 1.69], rows, rowh=0.68)
card(s, M, 5.16, 6.14, 1.58, PANEL)
head(s, M + 0.26, 5.30, 5.6, "WHY PAIRING ON THE SAME SEED DOES NOT HELP", NEG)
txt(s, M + 0.26, 5.60, 5.6, 1.08,
    "The two arms hold different real point counts per region, so they pad by different amounts, "
    "consume different numbers of RNG steps, and desynchronise the random stream. The measured "
    "correlation between arms is r = −0.198 — negative. Consequently sd(delta) = 1.769 "
    "exceeds either arm's own sd. The intuition “same seed, therefore fair” is simply false "
    "on this path.", 10, False, INK2, BODY, ls=13.5)
card(s, M + 6.44, 5.16, 6.26, 1.58, PANEL2)
head(s, M + 6.70, 5.30, 5.6, "THE FIX, AND TWO CAVEATS", TEAL)
txt(s, M + 6.70, 5.60, 5.72, 1.08,
    "Fix: replace random duplicate padding with a deterministic np.resize(np.arange(n), npoints) "
    "— zero information loss, an identity operation on the baseline, and σ should collapse. "
    "Caveat 1: at n = 4 seeds the baseline sd is only 0.32 and looks reassuring; n = 16 reveals 1.198. "
    "Caveat 2: this σ belongs to the region-split path. The E2 main table's noise is expected to be "
    "far smaller but has not been measured, so 3.47 must not be transferred to it.",
    9.5, False, INK2, BODY, ls=13)
notes(s, "The seed-offset patch keeps default behaviour bit-identical at offset 0, so no historical "
         "result was invalidated by the instrumentation itself.")

# ================================================================== 31 power
s = slide("Measurement", "How many frames does a claim of this size need?",
          "Source: results/detection_oriented_upsampling_triage_20260812/ — subset_size_power_probe.py, "
          "200 resamples per size, Car 3D AP_R40 Moderate")
cd = CategoryChartData()
cd.categories = ["20", "50", "100", "256", "512"]
cd.add_series("MDE₉₅ (AP points)", (11.80, 7.27, 5.63, 3.44, 2.46))
cd.add_series("sd of paired Δ", (6.02, 3.71, 2.87, 1.75, 1.26))
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(M), Inches(1.42),
                        Inches(7.5), Inches(3.34), cd)
ch = gf.chart
chart_title(ch, "Detectable effect size versus number of evaluation frames", 12)
data_labels(ch.plots[0], "0.0", 9, MUTED, XL_LABEL_POSITION.ABOVE)
for i, col in enumerate([NEG, TEAL]):
    ch.series[i].format.line.color.rgb = col
    ch.series[i].format.line.width = Pt(2.5)
    ch.series[i].smooth = False
style_axis(ch.value_axis, 13, 0, True)
style_axis(ch.category_axis, grid=False, fsize=10)
legend(ch, True, 10)
card(s, M + 7.78, 1.42, 4.93, 1.66, PANEL2)
head(s, M + 8.02, 1.58, 4.4, "A CONCRETE ILLUSTRATION")
txt(s, M + 8.02, 1.90, 4.44, 1.1,
    "On 20 frames, an input whose true AP is 81.99 measures anywhere between 52 and 90 with 90 % "
    "probability. Such a subset holds about 41 Moderate Car ground truths, while AP_R40 itself is "
    "defined over 40 recall points.", 10, False, INK2, BODY, ls=13.5)
card(s, M + 7.78, 3.20, 4.93, 1.56, PANEL)
head(s, M + 8.02, 3.36, 4.4, "EXTRAPOLATION TO THE FULL SET")
txt(s, M + 8.02, 3.68, 4.44, 1.0,
    "Frame-sampling noise alone gives MDE ≈ 1.98 at 768 frames and ≈ 0.90 at 3,769. But the "
    "sampling-realisation σ ≈ 1.09 does not shrink with frame count, so a single-seed "
    "full-set comparison still carries MDE₉₅ ≈ 2.1-2.4 AP.", 10, False, INK2, BODY, ls=13.5)
card(s, M, 4.98, CW, 1.76, INK)
head(s, M + 0.26, 5.16, 11.55, "WHAT THIS COSTS US, AND WHAT IT BUYS", ICE)
rich(s, M + 0.26, 5.48, 11.55, 1.16, [
    ("Cost:  ", {"bold": True, "color": PAPER}),
    ("V1's +1.22 AP, the entire 2.5 AP-wide ablation ranking in the V1 workspace, V4's +0.31, the dose "
     "curve's +2.44, and both small CenterPoint Line B class gains all fall inside the noise band. "
     "None may be reported as improvements.    ", {"color": ICE}),
    ("Buy:  ", {"bold": True, "color": PAPER}),
    ("a general, configuration-independent result. Almost every contested claim in the "
     "upsampling-for-detection literature is smaller than 3 AP, and error bars are essentially never "
     "reported. The measurement protocol — seed probe, power curve, pre-registered readability "
     "threshold — transfers to any study in this area, independently of whether upsampling works.",
     {"color": ICE}),
], size=11, ls=15.5)
notes(s, "The slide to spend time on with the advisor: the negative result plus the measurement "
         "contribution is a more defensible thesis than either alone.")

# ================================================================== 32 DIV VI
divider("VI", "Problems, boundary and next steps",
        "Engineering failures worth recording, the claim boundary,\nand the remaining work.")

# ================================================================== 33 problems
s = slide("Problem log", "Engineering failures that cost time, and the rule adopted after each")
rows = [[hdr("Problem"), hdr("How it manifested"), hdr("Root cause and location"), hdr("Rule now applied")]]
for a, b, c, d in [
    ("Two evaluation scripts",
     "A patch to the evaluator had no effect at all; results were unchanged and no error was raised.",
     "The harness runs tools/eval_rcnn_official.py (untracked), not the tracked tools/eval_rcnn.py",
     "Confirm which file the harness executes before changing evaluation behaviour."),
    ("Working-directory drift",
     "Background jobs launched with relative paths produced empty logs and no outputs.",
     "The tool shell's cwd is not stable across calls",
     "Absolute paths for every background job, without exception."),
    ("Intermittent CUDA segfaults",
     "returncode = −11 with an empty log on a random slot; rerunning the same slot passes.",
     "Repeated start/stop of CUDA subprocesses; 6 occurrences during the 16-seed probe alone",
     "Build slot-level retry and caching into any long sequential script."),
    ("An environment misdiagnosed as broken",
     "A reproducible-looking TensorFlow segfault led to the puedgeformer environment being written "
     "off for two days.",
     "Retested on 2026-08-13: TF 1.13.1 imports cleanly, and both a GPU session and a matmul pass",
     "Distinguish intermittent from reproducible with three or more clean retests before declaring "
     "an environment broken."),
    ("Cross-workspace baseline comparison",
     "The same 256 frames gave a baseline of 81.18 in one workspace and 71.63 in another — a "
     "9.5 AP gap.",
     "Region-split partition granularity depends on the densest source in the same workspace",
     "Never difference numbers from different workspaces; always use the paired baseline."),
]:
    rows.append([cel(a, "l", bold=True, size=10), cel(b, "l", size=9.5),
                 cel(c, "l", size=8.5, font=MONO), cel(d, "l", size=9.5)])
table(s, M, 1.40, CW, [2.3, 3.35, 3.6, 2.84], rows, rowh=0.9)
card(s, M, 6.14, CW, 0.6, PANEL2)
txt(s, M + 0.26, 6.20, CW - 0.52, 0.48,
    "Every row above caused at least one wrong conclusion or one wasted day. They are recorded in the "
    "project memory precisely so that the same failure is not paid for twice.",
    11, False, INK2, BODY, italic=True, anchor="m")
notes(s, "Advisors generally value this slide: it shows the failure modes were diagnosed rather than "
         "worked around.")

# ================================================================== 34 boundary
s = slide("Conclusion", "The precise boundary of what we may claim")
card(s, M, 1.36, 6.14, 2.6, PANEL)
head(s, M + 0.26, 1.54, 5.6, "WHAT THE EVIDENCE SUPPORTS", POS)
bullets(s, M + 0.26, 1.90, 5.6, 2.0, [
    "Post-hoc, exact-4N upsampling of a full KITTI sweep improves neither detector, at any difficulty, "
    "class or metric.",
    "The dominant cause is the geometric fidelity of generated points, measurable offline without "
    "running a detector.",
    "Detector input budgets amplify but cannot explain the loss; two independent controls establish this.",
    "On the development protocol, effects below 3.47 AP are not measurable from a single evaluation seed.",
], 10.5)
card(s, M + 6.44, 1.36, 6.26, 2.6, PANEL2)
head(s, M + 6.70, 1.54, 5.6, "WHAT THE EVIDENCE DOES NOT SUPPORT", NEG)
bullets(s, M + 6.70, 1.90, 5.72, 2.0, [
    "That upsampling is useless in principle. We reject a specific tested pipeline, not a research "
    "direction.",
    "That jointly trained or detection-supervised upsampling fails — we never tested it, and the "
    "literature suggests otherwise.",
    "That PU-Net's numbers represent that method's ceiling; a confirmed normalisation defect affected "
    "the earlier run.",
    "Any of our own sub-3 AP positive observations (V1, V4, the 2.5 % dose, CenterPoint Line B Ped/Cyc).",
], 10.5)
head(s, M, 4.14, CW, "THE SENTENCE THE THESIS SHOULD DEFEND")
card(s, M, 4.48, CW, 1.16, INK)
txt(s, M + 0.32, 4.58, CW - 0.64, 0.96,
    "“Under a strictly input-preserving, output-cardinality-matched protocol with frozen "
    "detectors, four state-of-the-art point-cloud upsamplers reduce KITTI 3D detection accuracy in "
    "every configuration tested; the loss is predicted by the geometric fidelity of the generated "
    "points; and the measurement noise floor of this evaluation setting is large enough that most "
    "previously reported sub-3 AP effects in this area are not readable.”",
    12.5, False, PAPER, HEAD, italic=True, ls=18)
for i, (t, d) in enumerate([
    ("Negative result",
     "Complete, dual-detector and full-set, with every alternative explanation experimentally excluded."),
    ("Causal mechanism",
     "A label-free offline metric that predicts downstream damage and can screen methods before "
     "evaluation."),
    ("Measurement contribution",
     "The first noise-floor and power characterisation of this evaluation setting, transferable to "
     "any similar study."),
]):
    x = M + i * 4.32
    card(s, x, 5.80, 4.06, 0.94, PANEL)
    chip(s, x + 0.22, 5.98, str(i + 1), TEAL, 0.4, fs=12)
    txt(s, x + 0.74, 5.94, 3.1, 0.28, t, 11.5, True, INK, BODY, anchor="m")
    txt(s, x + 0.74, 6.22, 3.12, 0.46, d, 9, False, INK2, BODY, ls=11.5)
notes(s, "Three contributions, in the order they should appear in the thesis abstract.")

# ================================================================== 35 next steps
s = slide("Next steps", "Remaining work, ordered by value per unit of compute")
txt(s, M, 1.32, CW, 0.34,
    "Items 1 and 2 are prerequisites, not experiments: until the noise floor is reduced, or at least "
    "quantified on the reporting path, no further method comparison at this effect size can be "
    "interpreted.", 11.5, True, INK, BODY, ls=15)
rows = [[hdr("#", "c"), hdr("Action"), hdr("Why it matters"), hdr("Cost", "c"), hdr("Status", "c")]]
for n, a, b, c, d, col in [
    ("1", "Make region-split padding deterministic",
     "Replaces random duplicate padding with np.resize: an identity operation on the baseline, zero "
     "information loss, and σ should collapse. Every development-protocol comparison becomes "
     "readable again.", "hours", "specified", AMBER),
    ("2", "Measure σ on the E2 path",
     "The full-set main table is E2, whose noise has never been measured. This is required before any "
     "sub-3 AP delta in the main table can be interpreted, and it reuses the existing probe with a "
     "different workspace.", "~1 day", "specified", AMBER),
    ("3", "Raise the CenterPoint 40,000-voxel cap",
     "The missing dual of the E3 experiment. It quantifies how much of CenterPoint's Line A loss is "
     "cap truncation, completing the amplifier argument symmetrically across both detectors.",
     "~1 day", "not started", NEG),
    ("4", "Separate the measured-voxel constraint from V4",
     "V4's causal insight — that new voxel activation is itself a harm channel — is legal on "
     "its own. Re-implementing it without the proposal gate yields a forward-only method worth one "
     "clean test.", "~2 days", "not started", NEG),
    ("5", "Re-implement DAPU",
     "The only obtainable, non-learned, pre-processing candidate left. It must be judged on the full "
     "set with repeated seeds, since its claimed +1.2 AP sits below our per-arm σ.",
     "~1 week", "optional", MUTED),
    ("6", "Quality-ranked selection from merged_raw",
     "The 2.3× oversampled candidate pool is halved by a uniform random draw at "
     "scripts/wrappers/strict_x4_from_merged_raw.py:123. Ranking by surface consistency instead needs "
     "no network rerun.", "~2 days", "low prior", MUTED),
]:
    rows.append([cel(n, "c", bold=True, size=10.5), cel(a, "l", size=10, bold=True),
                 cel(b, "l", size=9.5), cel(c, "c", size=9.5),
                 cel(d, "c", size=9.5, bold=True, color=col)])
table(s, M, 1.88, CW, [0.5, 3.05, 6.55, 1.0, 0.99], rows, rowh=0.72)
notes(s, "If time is short, items 1 and 2 alone are enough to close the thesis credibly. Items 3-6 "
         "are enrichment. Item 6 would have to cross a 27 AP gap from a candidate pool whose overall "
         "precision is only 23-46 %, so the ceiling is doubtful.")

# ================================================================== 36 sources
s = slide("Appendix", "Reproducibility: where every number in this deck comes from")
groups = [
    ("Main results", [
        "results/kitti_unified_x4_input_preserving_e1_e2_20260718/reports/e1_e2_live_ap_summary.csv",
        "results/dual_detector_three_frame_root_cause_20260730/analysis/all_detector_ap_r40_bbox_bev_3d.csv",
        "results/centerpoint_exact4n_reconstructed_order_safe_20260729/full_ap_summary.csv",
    ]),
    ("Root cause", [
        "results/dual_detector_three_frame_root_cause_20260730/THESIS_ROOT_CAUSE_REPORT_ZH.md",
        "results/kitti_unified_x4_input_preserving_e1_e2_20260718/reports/e1_e2_e3_final_root_cause_report.md",
        "results/kitti_x4_detector_recovery_combined_analysis_20260725/combined_analysis_report.md",
    ]),
    ("Rescue attempts", [
        "results/kitti_patch_punet_causal_ablation_v1_20260731/   (surface-c32, c2048_r4)",
        "results/detector_aware_pdans_v{1..5}_20260805/reports/*decision_report.md",
        "results/openpcdet_pointrcnn_three_class_region_split_{pilot256,holdout64}_20260808/",
    ]),
    ("Measurement", [
        "results/pointrcnn_sampling_variance_probe_20260810/{ap_by_seed.json, SIGMA_16SEED_VERDICT_ZH.md}",
        "results/detection_oriented_upsampling_triage_20260812/{subset_size_power_probe.py, .json}",
        "results/detection_oriented_upsampling_triage_20260812/DETECTION_ORIENTED_UPSAMPLING_TRIAGE_ZH.md",
    ]),
]
y = 1.40
for t, items in groups:
    card(s, M, y, CW, 1.16, PANEL)
    txt(s, M + 0.26, y + 0.14, 2.2, 0.9, t, 12, True, TEAL, BODY)
    txt(s, M + 2.5, y + 0.16, 9.5, 0.9, "\n".join(items), 8.5, False, INK2, MONO, ls=13)
    y += 1.24
card(s, M, 6.10, CW, 0.66, INK)
txt(s, M + 0.26, 6.16, CW - 0.52, 0.54,
    "Repository root: /home/ra87racy/projects/baseline_detectors/PointRCNN/   ·   "
    "Checkpoints: tools/PointRCNN.pth, pointrcnn_8369.pth (SHA-256 46a5a67e…), "
    "checkpoint_epoch_80.pth   ·   All AP figures are offline KITTI AP_R40.",
    9.5, False, ICE, BODY, anchor="m")
notes(s, "Note for the advisor: the 2026-08-04 master inventory is superseded. Work from 08-05 to "
         "08-13 - detector-aware V1-V5, region-split, the 16-seed probe and the method triage - is "
         "not in it.")

# ==================================================================
OUT = os.path.join(HERE, "Upsampling_Detection_Progress_Report.pptx")
prs.save(OUT)
print("written:", OUT, os.path.getsize(OUT) // 1024, "KB,", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
