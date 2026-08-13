from __future__ import annotations

import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = Path("/home/ra87racy/projects/baseline_detectors/PointRCNN")
OUT = ROOT / "results/upsampling_systematic_report_en_20260810"
SLIDES = OUT / "slides"
FODP = OUT / "PointCloud_Upsampling_Systematic_Analysis_EN_20260810.fodp"
BASE_SCRIPT = ROOT / "results/upsampling_failure_research_presentation_english_20260808/generate_english_research_deck.py"
OLD = ROOT / "results/upsampling_failure_research_presentation_detailed_english_20260808/slides"

spec = importlib.util.spec_from_file_location("deckbase_en", BASE_SCRIPT)
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
g.OUT, g.SLIDES, g.FODP = OUT, SLIDES, FODP
W, H = g.W, g.H


def save(im, idx, name):
    SLIDES.mkdir(parents=True, exist_ok=True)
    p = SLIDES / f"{idx:02d}_{name}.png"
    im.save(p)
    return p


def reuse(old_idx, new_idx):
    matches = sorted(OLD.glob(f"{old_idx:02d}_*"))
    if not matches:
        raise FileNotFoundError(old_idx)
    im = Image.open(matches[0]).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle((1740, 1028, 1900, 1078), fill=g.WHITE)
    g.text(d, (1818, 1045), f"{new_idx:02d}", 18, g.MID, True, anchor="ra")
    return save(im, new_idx, f"evidence_{old_idx:02d}")


def base(title, section, page, source=None):
    return g.base(title, section, page, source)


def takeaway(d, value, y=900, fill=g.PALE):
    g.panel(d, (80, y, 1840, y+88), None, fill)
    g.text(d, (115, y+26), value, 25, g.INK, True, 1660, 7)


def evidence_box(d, box, observation, inference, boundary=None):
    x0,y0,x1,y1=box
    g.panel(d,box,None,g.PALE)
    g.text(d,(x0+24,y0+22),"OBSERVATION",19,g.NAVY,True)
    y=g.text(d,(x0+24,y0+58),observation,23,g.INK,False,x1-x0-48,7)+15
    g.text(d,(x0+24,y),"INTERPRETATION",19,g.NAVY,True)
    y=g.text(d,(x0+24,y+34),inference,23,g.INK,True,x1-x0-48,7)+14
    if boundary:
        g.text(d,(x0+24,y),"BOUNDARY",18,g.MID,True)
        g.text(d,(x0+24,y+30),boundary,20,g.MID,False,x1-x0-48,6)


def arrow(d, a, b, color=g.BLUE, width=4):
    import math
    d.line((*a,*b),fill=color,width=width)
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    p1=(b[0]-15*math.cos(ang-.55),b[1]-15*math.sin(ang-.55))
    p2=(b[0]-15*math.cos(ang+.55),b[1]-15*math.sin(ang+.55))
    d.polygon([b,p1,p2],fill=color)


def delta_grid(d, box, row_labels, col_labels, values, vmin=-55, vmax=10):
    x0,y0,x1,y1=box; left=x0+260; top=y0+85
    cw=(x1-left)/len(col_labels); ch=(y1-top)/len(row_labels)
    for j,c in enumerate(col_labels):
        g.text(d,(left+(j+.5)*cw,y0+36),c,19,g.NAVY,True,anchor="mm")
    for i,r in enumerate(row_labels):
        g.text(d,(left-18,top+(i+.5)*ch),r,20,g.INK,i==0,anchor="rm")
        for j,val in enumerate(values[i]):
            if val >= 0:
                strength=min(1,val/max(vmax,1)); fill=(225-int(55*strength),242-int(30*strength),233-int(45*strength))
            else:
                strength=min(1,abs(val)/abs(vmin)); fill=(246-int(45*strength),232-int(95*strength),230-int(105*strength))
            bx=(left+j*cw,top+i*ch,left+(j+1)*cw,top+(i+1)*ch)
            d.rectangle(bx,fill=fill,outline=g.WHITE,width=3)
            g.text(d,((bx[0]+bx[2])/2,(bx[1]+bx[3])/2),f"{val:+.2f}",20,g.RED if val<0 else g.GREEN,True,anchor="mm")


def build():
    P=[]
    im=Image.new("RGB",(W,H),g.WHITE);d=ImageDraw.Draw(im)
    d.rectangle((0,0,26,H),fill=g.NAVY)
    g.text(d,(110,82),"SYSTEMATIC EXPERIMENTAL REPORT · UPDATED 10 AUGUST 2026",22,g.NAVY,True)
    g.text(d,(110,185),"Why Full Point-Cloud Upsampling\nStill Underperforms the Baseline",60,g.INK,True,1500,14)
    g.text(d,(110,430),"And why selective, low-budget V4 insertion can show positive signals\nwithout yet establishing a robust detector-wide improvement",31,g.MID,False,1530,10)
    d.line((110,610,1780,610),fill=g.LINE,width=2)
    g.text(d,(110,670),"Primary conclusion",22,g.NAVY,True)
    g.text(d,(110,715),"Full exact-4N generation does not add enough detector-usable evidence;\nconstrained selective insertion is more promising but not yet stable.",39,g.INK,True,1600,12)
    g.text(d,(110,975),"KITTI · PointRCNN + CenterPoint · AP_R40 · Car / Pedestrian / Cyclist",22,g.MID)
    P.append(save(im,1,"title"))

    im,d=base("Executive answer: what is established and what remains open","SUMMARY",2)
    cards=[
      ("Established","Four full exact-4N methods are below the paired baseline in all 24 Moderate 3D/BEV comparisons under shared region splitting.",g.PALE_BLUE),
      ("Positive signal","V4 adds only about 447.5 points per frame (about 2.4%) and exceeds baseline for some classes and protocols.","#EEF6F1"),
      ("Not robust yet","V4 gains do not reproduce consistently across native sampling, pilot256, holdout64, classes, and metrics.","#FBF1EF")]
    for i,(h,b,c) in enumerate(cards):
        x=80+i*590;g.panel(d,(x,245,x+530,820),h,c)
        g.text(d,(x+35,345),b,30,g.INK,True,460,12)
    takeaway(d,"Correct claim: full high-density upsampling fails; selective low-budget insertion is promising but requires larger, deterministic validation.",890)
    P.append(save(im,2,"executive"))

    im,d=base("Claim boundary: five questions that must not be conflated","SUMMARY",3)
    rows=[
      ["Do full exact-4N methods beat baseline?","No, for the tested primary comparisons","Strong: 24/24 Moderate deltas are negative"],
      ["Is PointRCNN truncation the sole cause?","No","Strong: loss remains with zero core-point loss"],
      ["Are all generated points necessarily harmful?","No","V4 and isolated Easy/Hard gains are counterexamples"],
      ["Has V4 established a stable improvement?","No","Direction varies by split, class, metric, and sampler"],
      ["Can upsampling never improve detection?","Not supported","The experiments reject the tested pipelines, not the concept"],
    ]
    g.table(d,(70,225,1850,735),["Question","Current answer","Evidence and boundary"],rows,[.34,.25,.41],row_h=85,size=21,highlights={0:g.PALE_BLUE,1:g.PALE_BLUE})
    takeaway(d,"Point count is not equivalent to independent observation or detector-effective evidence.",835)
    P.append(save(im,3,"claim_boundary"))

    # Reuse the fully developed English evidence chain: definitions through region-split result.
    page=4
    for old_idx in range(3,30):
        P.append(reuse(old_idx,page));page+=1

    im,d=base("Original no-split three-class baseline","BASELINE",31,"pilot256; OpenPCDet PointRCNN; AP_R40 Moderate")
    rows=[["Car","80.1083","88.6768"],["Pedestrian","53.6988","57.6748"],["Cyclist","76.3841","80.8693"]]
    g.table(d,(120,280,1050,590),["Class","3D","BEV"],rows,[.44,.28,.28],row_h=72,size=27,align_right={1,2},highlights={0:g.PALE_BLUE})
    evidence_box(d,(1130,280,1810,785),"This is the native full-frame baseline with PointRCNN sampling 16,384 points.","It is the denominator for native full-frame V4 comparisons.","It must not be subtracted from region-split results because inference and merging have changed.")
    takeaway(d,"Every region-split method must be compared with the paired region-split baseline; no-split is contextual only.",865)
    P.append(save(im,31,"no_split_baseline"))

    im,d=base("Region splitting changes the baseline: paired denominators are mandatory","BASELINE",32,"pilot256; Region baseline minus no-split baseline; AP_R40 Moderate")
    rows=[
      ["Car","80.1083 → 77.8161","-2.2922","88.6768 → 89.0814","+0.4046"],
      ["Pedestrian","53.6988 → 58.2090","+4.5102","57.6748 → 61.0663","+3.3915"],
      ["Cyclist","76.3841 → 78.2919","+1.9078","80.8693 → 82.6307","+1.7614"]]
    g.table(d,(70,250,1850,570),["Class","3D","Delta","BEV","Delta"],rows,[.18,.27,.14,.27,.14],row_h=72,size=23,align_right={2,4})
    evidence_box(d,(120,650,1800,870),"Partition context, repeated sampling, and prediction merging move class baselines in different directions.","Fair comparison requires method minus the baseline under the same region-split protocol.")
    P.append(save(im,32,"baseline_shift"))

    im,d=base("Completeness audit: strict exact-4N with zero core-point loss","PROTOCOL CONTROL",33)
    rows=[["Baseline","256/256","1.00x","PASS"],["PU-GCN","256/256","4.00x","PASS"],["PU-EdgeFormer","256/256","4.00x","PASS"],["PDANS","256/256","4.00x","PASS"],["PU-Net","256/256","4.00x","PASS"]]
    g.table(d,(90,260,1060,670),["Input","Frames passed","Final count","Core retention"],rows,[.32,.22,.22,.24],row_h=68,size=22,highlights={0:g.PALE_BLUE})
    evidence_box(d,(1130,260,1810,785),"Five inputs share 2,067 core regions across 256 frames; every detector region stays at or below 16,384 points.","Poor performance can no longer be attributed to the full generated cloud failing to enter PointRCNN.","Completeness proves point usage, not geometric correctness.")
    P.append(save(im,33,"audit"))

    im,d=base("Full exact-4N: all methods and classes on the primary Moderate metrics","MAIN RESULT",34,"pilot256; shared region split; AP_R40")
    rows=[
      ["Baseline","77.82","89.08","58.21","61.07","78.29","82.63"],
      ["PDANS","68.87","81.80","58.07","58.84","71.58","81.18"],
      ["PU-GCN","61.51","72.65","55.47","57.83","57.48","57.41"],
      ["PU-EdgeFormer","61.28","70.64","56.14","56.86","56.18","57.20"],
      ["PU-Net","26.18","34.43","25.02","27.90","28.92","31.37"]]
    g.table(d,(45,235,1875,665),["Method","Car 3D","Car BEV","Ped 3D","Ped BEV","Cyc 3D","Cyc BEV"],rows,[.20,.13,.14,.13,.14,.13,.13],row_h=72,size=20,align_right={1,2,3,4,5,6},highlights={0:g.PALE_BLUE})
    takeaway(d,"PDANS is closest to baseline, but all six of its Moderate endpoints remain negative.",785)
    P.append(save(im,34,"exact_table"))

    im,d=base("Full exact-4N delta matrix: 24 of 24 Moderate comparisons are negative","MAIN RESULT",35,"Method minus the paired region-split baseline")
    delta_grid(d,(70,220,1840,805),["PDANS","PU-GCN","PU-EdgeFormer","PU-Net"],["Car 3D","Car BEV","Ped 3D","Ped BEV","Cyc 3D","Cyc BEV"],[
      [-8.9435,-7.2797,-0.1418,-2.2266,-6.7124,-1.4514],[-16.3080,-16.4273,-2.7423,-3.2335,-20.8160,-25.2222],[-16.5371,-18.4446,-2.0659,-4.2048,-22.1139,-25.4300],[-51.6387,-54.6534,-33.1926,-33.1636,-49.3698,-51.2635]])
    takeaway(d,"The closest result is PDANS Pedestrian 3D at -0.1418 AP; it still does not exceed baseline.",860)
    P.append(save(im,35,"exact_heatmap"))

    im,d=base("Exact-4N conclusion: truncation is not dominant, generated distribution still matters","MAIN RESULT",36)
    rows=[
      ["Ruled out","Native 16,384-point truncation is the sole cause","24/24 losses remain with zero core-point loss"],
      ["Supported","Full generated geometry is mismatched to the detector","Best method remains negative on all six endpoints"],
      ["Still possible","A small constrained subset of points can help","V4 is a different protocol and a counterexample"],
      ["Not supported","Upsampling can never improve detection","The evidence covers the tested pipelines only"]]
    g.table(d,(75,255,1845,660),["Decision","Statement","Evidence"],rows,[.18,.40,.42],row_h=82,size=22,highlights={1:g.PALE_BLUE,2:"#EEF6F1"})
    takeaway(d,"The scientific claim must specify full exact-4N, frozen detectors, tested methods, and the evaluation protocol.",770)
    P.append(save(im,36,"exact_conclusion"))

    im,d=base("What V4 does: detector-aware insertion inside existing voxels","V4 METHOD",37)
    stages=[("Candidate points","Start from upsampler candidates"),("Existing voxel","Create no new active voxels"),("Detector constraints","Control occupancy and geometry"),("Low budget","Median ~447.5 points/frame"),("Merge","Preserve all observed points")]
    for i,(a,b) in enumerate(stages):
        x=42+i*375;g.panel(d,(x,290,x+300,545),None,g.WHITE)
        g.text(d,(x+22,325),a,23,g.NAVY,True,255,7);g.text(d,(x+22,420),b,20,g.INK,False,255,7)
        if i<4:arrow(d,(x+310,415),(x+360,415))
    g.panel(d,(100,675,1820,875),None,"#EEF6F1")
    g.text(d,(135,720),"Essential distinction from full exact-4N",22,g.GREEN,True)
    g.text(d,(135,765),"V4 adds only about 2.4% points. It does not pursue fourfold density; it tries to improve sparse local evidence while limiting detector-side competition.",30,g.INK,True,1580,9)
    P.append(save(im,37,"v4_method"))

    im,d=base("V4 native full-frame evaluation: pilot small-object gains do not transfer by class","V4 RESULT",38,"Deterministic workers=0; delta is V4 minus the same-split baseline")
    rows=[
      ["pilot256","Car","+0.2622","-1.5391"],["pilot256","Pedestrian","+2.7426","+1.6718"],["pilot256","Cyclist","+1.5200","+4.2256"],
      ["holdout64","Car","+4.0651","+2.7020"],["holdout64","Pedestrian","-0.8332","-3.0571"],["holdout64","Cyclist","-3.9286","+0.0000"]]
    g.table(d,(80,235,1200,735),["Split","Class","3D delta","BEV delta"],rows,[.25,.32,.21,.22],row_h=70,size=23,align_right={2,3},highlights={0:g.PALE_BLUE,3:"#EEF6F1"})
    evidence_box(d,(1250,235,1830,855),"Pedestrian and Cyclist are positive on the pilot; the holdout instead favors Car.","There are class-specific signals, but no consistent detector-wide improvement across classes and splits.","Pedestrian/Cyclist counts on holdout64 are small and the AP grid is coarse.")
    P.append(save(im,38,"v4_native"))

    im,d=base("V4 paired region split: more positive endpoints, but protocol matters","V4 RESULT",39,"Identical cores, 3 m halo, detector, and merge rule")
    rows=[
      ["pilot256","Car","-0.7896","+0.1435"],["pilot256","Pedestrian","+5.2444","+7.1583"],["pilot256","Cyclist","+1.4961","-2.7801"],
      ["holdout64","Car","+1.7510","+3.4756"],["holdout64","Pedestrian","+7.7495","+10.1684"],["holdout64","Cyclist","+2.2222","+2.2222"]]
    g.table(d,(80,235,1200,735),["Split","Class","3D delta","BEV delta"],rows,[.25,.32,.21,.22],row_h=70,size=23,align_right={2,3},highlights={0:g.PALE_BLUE,3:"#EEF6F1"})
    evidence_box(d,(1250,235,1830,855),"All six holdout64 paired endpoints are positive; the pilot Pedestrian gain is also substantial.","Selective insertion may help sparse targets even after full-frame truncation is removed.","Region-split values cannot be cross-subtracted from native full-frame values.")
    P.append(save(im,39,"v4_region"))

    im,d=base("V4 stability matrix: a real signal, not yet a stable claim","V4 DECISION",40)
    rows=[
      ["Native pilot256 w0","Car","3D positive / BEV negative","Mixed"],["Native pilot256 w0","Ped/Cyc","Mostly positive","Supports signal"],
      ["Native holdout64 w0","Car","Both positive","Supports signal"],["Native holdout64 w0","Ped/Cyc","Negative or zero","Not reproduced"],
      ["Native holdout64 w2","All classes","Directions change again","Sampling-sensitive"],["Paired region holdout64","All classes","6/6 positive","Strongest positive evidence"],
      ["Legacy Car-only V5","Car","3D -0.4111 / BEV -0.8501","Reversal"]]
    g.table(d,(70,220,1850,790),["Protocol","Class","Pattern","Decision"],rows,[.32,.18,.31,.19],row_h=72,size=21,highlights={5:"#EEF6F1",6:"#FBF1EF"})
    takeaway(d,"Current claim: V4 deserves expanded validation; it has not yet established a stable improvement over baseline.",855)
    P.append(save(im,40,"v4_stability"))

    im,d=base("Unified causal model: why full exact-4N fails and low-budget V4 can help locally","SYNTHESIS",41)
    nodes=[("Non-local patches","Train/test support shift"),("Weak geometry","Redundant or displaced points"),("Budget competition","16,384 points / 40k voxels"),("Object evidence loss","TP-to-FN exceeds recovery"),("Negative exact-4N","24/24 Moderate deltas")]
    for i,(a,b) in enumerate(nodes):
        x=42+i*375;g.panel(d,(x,280,x+300,545),None,g.WHITE)
        g.text(d,(x+22,320),a,22,g.NAVY,True,255,7);g.text(d,(x+22,420),b,20,g.INK,True,255,7)
        if i<4:arrow(d,(x+310,410),(x+360,410))
    g.panel(d,(100,670,1820,900),None,"#EEF6F1")
    g.text(d,(135,710),"Why V4 is different",22,g.GREEN,True)
    g.text(d,(135,755),"Existing-voxel filtering and a low insertion dose limit new spatial occupancy and budget competition. This can yield local gains, but the result remains sensitive to candidate quality, class sample size, and sampling realization.",29,g.INK,True,1580,9)
    P.append(save(im,41,"causal_synthesis"))

    im,d=base("Final conclusions and recommended report wording","CONCLUSION",42)
    points=[
      ("Main result","Under frozen detectors and shared region splitting, four full exact-4N methods fail to beat baseline; all 24 Moderate 3D/BEV comparisons are negative."),
      ("Mechanism","Generated geometry/distribution mismatch is primary; PointRCNN sampling and CenterPoint voxel limits amplify it. Native truncation is not the sole cause."),
      ("V4","Low-budget existing-voxel V4 beats baseline for some small-object and paired-region endpoints, but does not reproduce consistently across protocols."),
      ("Next step","Fix point-sampling seeds; enlarge the independent holdout; pre-register a 3D+BEV, three-class, two-detector gate; then expand to all 3,769 frames."),
      ("Boundary","These results reject the tested post-hoc full-upsampling pipelines; they do not prove that point-cloud upsampling is intrinsically useless.")]
    y=220
    for h,b in points:
        g.text(d,(90,y),h,23,g.NAVY,True);g.text(d,(315,y),b,27,g.INK,h in ("Main result","V4"),1480,8)
        d.line((90,y+100,1820,y+100),fill=g.LINE,width=1);y+=145
    P.append(save(im,42,"final"))

    im,d=base("Evidence sources and reproducibility index","APPENDIX",43)
    sources=[
      ("Original 35-slide evidence deck","results/upsampling_failure_research_presentation_detailed_english_20260808/"),
      ("Full exact-4N three-class results","results/openpcdet_pointrcnn_three_class_region_split_exact4n_all_methods_pilot256_20260808/"),
      ("V4 native pilot and holdout","results/openpcdet_pointrcnn_three_class_holdout64_20260808/"),
      ("V4 paired region pilot256","results/openpcdet_pointrcnn_three_class_region_split_pilot256_20260808/"),
      ("V4 paired region holdout64","results/openpcdet_pointrcnn_three_class_region_split_holdout64_20260808/"),
      ("Object and cross-detector figures","results/current_task_visualization_analysis_portable_20260731/reports/dual_detector_three_frame_root_cause_20260730/"),
      ("This deck generator","results/upsampling_systematic_report_en_20260810/generate_systematic_en_deck.py")]
    y=220
    for h,p in sources:
        g.text(d,(80,y),h,21,g.NAVY,True,410,6);g.text(d,(510,y),p,18,g.INK,False,1270,6)
        d.line((80,y+78,1830,y+78),fill=g.LINE,width=1);y+=105
    takeaway(d,"All tables identify experiment scale and denominator; qualitative frames explain mechanisms but do not replace full-set statistics.",930)
    P.append(save(im,43,"sources"))
    return P


if __name__ == "__main__":
    paths=build()
    g.assemble_fodp(paths)
    print(f"generated {len(paths)} slides")
    print(FODP)
