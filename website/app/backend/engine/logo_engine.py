"""
logo_engine.py  -  Reference implementation of the LogoLens scoring engine.

This is the EXACT method used in the IIMA Project Course logo-positioning study
(step2_attributes.py + step3_model.py), packaged so a web backend can call it.

    from logo_engine import LogoEngine
    eng = LogoEngine("data/model_config.json", "data/reference_brands.csv")
    result = eng.analyse(image_bytes, industry="Beauty & personal care",
                         descriptiveness=None, target=None)

Dependencies: numpy, pandas, pillow, opencv-python-headless, scikit-image, scikit-learn
(optional: cairosvg for .svg uploads)

Do NOT change the constants or the maths below: the model weights in model_config.json
were fitted on attributes produced by exactly this code. Changing them breaks the scores.
"""
import io, json, math
import numpy as np, pandas as pd, cv2
from PIL import Image, ImageOps
from skimage.color import rgb2lab, lab2rgb
from sklearn.cluster import KMeans

SIZE = 400          # longest side after rescaling
WHITE_DE = 10       # Delta-E from white above which a pixel counts as logo ink
CORNER_DEG = 30     # turning above this at a point = sharp corner
MERGE_DE = 20       # colour clusters closer than this are merged
MIN_SHARE = 0.05    # a colour must cover >=5% of the logo to be counted
K = 5
TRIM_MARGIN = 0.02  # study logos were tightly cropped: trim uploads to the ink + 2% margin
MAX_ASPECT = 3.5    # ...but very wide/tall study logos sat on a padded canvas (median aspect ~3-3.6):
                    # pad trimmed uploads with white so the canvas is never wider/taller than 3.5:1

PARAMS = ["approachability", "premiumness", "excitement"]
INDUSTRIES = ["Beauty & personal care", "Beverages – non-alcoholic",
              "Fashion, apparel & footwear", "Packaged food & snacks"]
GENERAL = "General (average of the four industries)"


# ============================================================ 1. PRE-PROCESSING
class LogoInputError(ValueError):
    pass


def prepare_image(data: bytes, filename: str = "") -> Image.Image:
    """Bytes of PNG/JPG/WEBP/SVG -> RGB PIL image of the logo on a white page,
    trimmed to the logo with a 2% margin (to match how the study logos were cropped)."""
    if filename.lower().endswith(".svg") or data[:5] in (b"<?xml", b"<svg "):
        try:
            import cairosvg
            data = cairosvg.svg2png(bytestring=data, output_width=1000)
        except Exception as e:
            raise LogoInputError(f"Could not read the SVG file ({e}). Please upload PNG or JPG.")
    try:
        im = Image.open(io.BytesIO(data))
        im = ImageOps.exif_transpose(im)
    except Exception:
        raise LogoInputError("This file is not a readable image. Please upload PNG, JPG, WEBP or SVG.")
    if min(im.size) < 32:
        raise LogoInputError("Image is too small (min 32 px on each side).")
    # transparency -> composite on white
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    im = im.convert("RGB")
    # trim white border
    lab = rgb2lab(np.asarray(im.resize((min(im.width, 800), max(1, round(im.height * min(im.width, 800) / im.width))))).astype(float) / 255)
    ink = delta_e_white(lab) > WHITE_DE
    if ink.mean() < 0.002:
        raise LogoInputError("The image looks blank (almost entirely white).")
    sx = im.width / ink.shape[1]; sy = im.height / ink.shape[0]
    ys, xs = np.where(ink)
    x0, x1, y0, y1 = xs.min() * sx, (xs.max() + 1) * sx, ys.min() * sy, (ys.max() + 1) * sy
    mx, my = TRIM_MARGIN * (x1 - x0), TRIM_MARGIN * (y1 - y0)
    box = (max(0, int(x0 - mx)), max(0, int(y0 - my)), min(im.width, int(x1 + mx)), min(im.height, int(y1 + my)))
    im = im.crop(box)
    w, h = im.size
    if w / h > MAX_ASPECT:
        canvas = Image.new("RGB", (w, round(w / MAX_ASPECT)), (255, 255, 255))
        canvas.paste(im, (0, (canvas.height - h) // 2)); im = canvas
    elif h / w > MAX_ASPECT:
        canvas = Image.new("RGB", (round(h / MAX_ASPECT), h), (255, 255, 255))
        canvas.paste(im, ((canvas.width - w) // 2, 0)); im = canvas
    return im


def to_arrays(im: Image.Image):
    s = SIZE / max(im.size)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    rgb = np.asarray(im).astype(float) / 255
    return rgb, rgb2lab(rgb)


# ============================================================ 2. ATTRIBUTES (verbatim from step2)
def delta_e_white(lab):
    return np.sqrt((lab[..., 0] - 100) ** 2 + lab[..., 1] ** 2 + lab[..., 2] ** 2)


def logo_mask(lab):
    m = (delta_e_white(lab) > WHITE_DE).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return m.astype(bool)


def inner_mark(lab, mask, box_lab):
    d = np.sqrt(((lab - box_lab) ** 2).sum(-1))
    m = ((d > WHITE_DE) & mask).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)


def corner_box(lab):
    h, w = lab.shape[:2]
    p = max(2, min(h, w) // 30)
    frame = np.concatenate([lab[:p].reshape(-1, 3), lab[-p:].reshape(-1, 3),
                            lab[:, :p].reshape(-1, 3), lab[:, -p:].reshape(-1, 3)])
    coloured = delta_e_white(frame) > WHITE_DE
    if coloured.mean() > 0.6:
        return True, np.median(frame[coloured], axis=0)
    return False, None


def colour_items(lab, mask):
    core = cv2.erode(mask.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    px = lab[core] if core.sum() >= 0.2 * mask.sum() else lab[mask]
    if len(px) < 50:
        return dict(hue=np.nan, lightness=np.nan, vividness=np.nan, dominance=np.nan,
                    n_colours=0, contrast=np.nan, main_rgb="", palette=[])
    rng = np.random.default_rng(0)
    if len(px) > 20000:
        px = px[rng.choice(len(px), 20000, replace=False)]
    km = KMeans(n_clusters=min(K, len(px)), n_init=4, random_state=0).fit(px)
    cents = km.cluster_centers_
    shares = np.bincount(km.labels_, minlength=len(cents)) / len(px)
    groups = []
    for i in np.argsort(-shares):
        for g in groups:
            if np.linalg.norm(cents[i] - cents[g[0]]) < MERGE_DE:
                g.append(i); break
        else:
            groups.append([i])
    g_share = np.array([shares[g].sum() for g in groups])
    g_cent = np.array([np.average(cents[g], axis=0, weights=shares[g]) for g in groups])
    main = int(np.argmax(g_share))
    L, a, b = g_cent[main]
    C = float(np.hypot(a, b))
    hue = float(np.degrees(np.arctan2(b, a)) % 360) if C >= 10 else np.nan
    rgb = np.clip(lab2rgb(g_cent[main][None, None, :])[0, 0], 0, 1)
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    lum = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    to_hex = lambda c: "#%02x%02x%02x" % tuple((np.clip(lab2rgb(c[None, None, :])[0, 0], 0, 1) * 255).round().astype(int))
    palette = [dict(hex=to_hex(g_cent[i]), share=round(float(g_share[i]), 3))
               for i in np.argsort(-g_share) if g_share[i] >= MIN_SHARE]
    return dict(hue=hue, lightness=float(L), vividness=C, dominance=float(g_share[main]),
                n_colours=int((g_share >= MIN_SHARE).sum()), contrast=float(1.05 / (lum + 0.05)),
                main_rgb="#%02x%02x%02x" % tuple((rgb * 255).round().astype(int)), palette=palette)


def corner_share(mask, mark=None):
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if mark is not None:
        c2, _ = cv2.findContours(mark.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        cnts = list(cnts) + list(c2)
    total = sharp = 0.0
    for c in cnts:
        c = c[:, 0, :].astype(float)
        if len(c) < 30:
            continue
        seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T))]
        n = int(seg[-1] // 3)
        if n < 10:
            continue
        t = np.linspace(0, seg[-1], n, endpoint=False)
        cc = np.vstack([c, c[:1]])
        x, y = np.interp(t, seg, cc[:, 0]), np.interp(t, seg, cc[:, 1])
        k = cv2.getGaussianKernel(7, 1.5)[:, 0]
        x = np.convolve(np.r_[x[-3:], x, x[:3]], k, "valid")
        y = np.convolve(np.r_[y[-3:], y, y[:3]], k, "valid")
        d_in = np.stack([x - np.roll(x, 2), y - np.roll(y, 2)], 1)
        d_out = np.stack([np.roll(x, -2) - x, np.roll(y, -2) - y], 1)
        cross = d_in[:, 0] * d_out[:, 1] - d_in[:, 1] * d_out[:, 0]
        ang = np.abs(np.degrees(np.arctan2(cross, (d_in * d_out).sum(1))))
        total += ang.sum() / 2
        sharp += ang[ang > CORNER_DEG].sum() / 2
    return sharp / total if total > 0 else np.nan


def symmetry_raw(lab, mask, ref_lab=None):
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return np.nan
    ref = np.array([100.0, 0, 0]) if ref_lab is None else ref_lab
    de = np.sqrt(((lab - ref) ** 2).sum(-1))
    ink = np.clip(de / 100, 0, 1) * mask
    ink = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    scores = []
    for sigma in (0, 0.03 * max(ink.shape)):
        I = cv2.GaussianBlur(ink, (0, 0), sigma) if sigma else ink
        F = I[:, ::-1]
        scores.append(1 - np.abs(I - F).sum() / (I + F).sum())
    return float(np.mean(scores))


def complexity_parts(rgb, mask):
    buf = io.BytesIO()
    Image.fromarray((rgb * 255).astype(np.uint8)).save(buf, "JPEG", quality=75)
    jpeg_bpp = buf.tell() * 8 / (rgb.shape[0] * rgb.shape[1])
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    parts = int((stats[1:, cv2.CC_STAT_AREA] >= 20).sum())
    return jpeg_bpp, np.log1p(parts)


def raw_attributes(rgb, lab):
    mask = logo_mask(lab)
    has_box, box_lab = corner_box(lab)
    col = colour_items(lab, mask)
    if has_box:
        mark = inner_mark(lab, mask, box_lab)
        full = np.ones_like(mask)
        mark = mark | (full & ~mask & (delta_e_white(lab) <= WHITE_DE))
        sym = symmetry_raw(lab, full, box_lab)
        jb, lp = complexity_parts(rgb, mark)
        cs = corner_share(mask, mark)
    else:
        sym = symmetry_raw(lab, mask)
        jb, lp = complexity_parts(rgb, mask)
        cs = corner_share(mask)
    return dict(corner_share=cs, symmetry_raw=sym, jpeg_bpp=jb, log_parts=lp,
                on_box=bool(has_box), light_on_dark=bool(has_box and box_lab[0] < 50), **col)


# ============================================================ 3. ENGINE
def _stretch(x, lo, hi):
    return float(np.clip(1 + 6 * (x - lo) / (hi - lo), 1, 7))


def warm_hue(h):
    return 0.0 if h is None or (isinstance(h, float) and math.isnan(h)) else max(0.0, math.cos(math.radians(h - 50)))


# CIELAB hue angles (not HSV!): red ~40, orange ~60, yellow ~95, green ~135, blue ~290
HUE_NAMES = [(48, "red"), (75, "orange"), (110, "yellow"), (170, "green"), (225, "teal"),
             (290, "blue"), (325, "purple"), (355, "pink"), (360, "red")]


def hue_name(h, L, C):
    if h is None or (isinstance(h, float) and math.isnan(h)) or C < 10:
        return "black" if L < 25 else ("white" if L > 90 else "grey")
    for lim, name in HUE_NAMES:
        if h < lim:
            return name
    return "red"


ATTR_INFO = {
    "roundness": ("Roundness", "1 = sharp, angular corners; 7 = soft, rounded curves"),
    "lightness": ("Lightness of main colour", "0 = black, 100 = white (CIELAB L*)"),
    "vividness": ("Vividness (saturation)", "0 = grey/black; 60+ = very saturated colour (CIELAB chroma)"),
    "n_colours": ("Number of colours", "colours that each cover at least 5% of the logo"),
    "complexity": ("Visual complexity", "1 = very simple; 7 = very detailed"),
    "symmetry": ("Symmetry", "1 = asymmetric; 7 = mirror-symmetric left/right"),
    "warm_hue": ("Warmth of main colour", "0 = cool or neutral; 1 = red/orange/yellow"),
    "descriptiveness": ("Descriptiveness", "1 = abstract; 7 = clearly shows what the brand does"),
}

# Plain-language advice for moving each attribute in each direction
ADVICE = {
    ("roundness", +1): "Soften the shapes: round off corners, use curved strokes or a rounded/humanist typeface.",
    ("roundness", -1): "Sharpen the shapes: use straight cuts, crisp corners or a geometric/serif typeface.",
    ("lightness", +1): "Use a lighter, brighter main colour (lighter tints rather than deep shades).",
    ("lightness", -1): "Use a deeper, darker main colour (black, navy, deep burgundy or forest green).",
    ("vividness", +1): "Use a more saturated, punchier colour.",
    ("vividness", -1): "Mute the colour: move towards black, grey, metallics or desaturated tones.",
    ("n_colours", -1): "Reduce the palette to one or two colours.",
    ("n_colours", +1): "Add a second accent colour.",
    ("complexity", -1): "Simplify: remove small details, outlines, gradients and secondary elements.",
    ("complexity", +1): "Add a distinctive detail or secondary element.",
    ("symmetry", -1): "Break the symmetry: offset an element, add a dynamic slant or swoosh.",
    ("symmetry", +1): "Balance the layout around a vertical centre line.",
    ("warm_hue", +1): "Shift the main colour towards red, orange or yellow.",
    ("warm_hue", -1): "Shift the main colour towards blue, green or neutral tones.",
    ("descriptiveness", +1): "Add a visual cue of what the brand offers (a product shape, ingredient or icon).",
    ("descriptiveness", -1): "Make the mark more abstract and less literal.",
}


class LogoEngine:
    def __init__(self, config_path, reference_csv):
        self.cfg = json.load(open(config_path))
        self.ref = pd.read_csv(reference_csv)

    # ---------- scaled attributes ----------
    def scale(self, raw, descriptiveness):
        sc = self.cfg["scaling"]
        cx_raw = ((raw["jpeg_bpp"] - sc["complexity"]["jpeg_bpp_mean"]) / sc["complexity"]["jpeg_bpp_sd"]
                  + (raw["log_parts"] - sc["complexity"]["log_parts_mean"]) / sc["complexity"]["log_parts_sd"]) / 2
        return dict(
            roundness=_stretch(1 - raw["corner_share"], sc["roundness"]["p5"], sc["roundness"]["p95"]) if not math.isnan(raw["corner_share"]) else 4.0,
            symmetry=_stretch(raw["symmetry_raw"], sc["symmetry"]["p5"], sc["symmetry"]["p95"]),
            complexity=_stretch(cx_raw, sc["complexity"]["p5"], sc["complexity"]["p95"]),
            lightness=raw["lightness"], vividness=raw["vividness"], hue=raw["hue"],
            n_colours=raw["n_colours"], dominance=raw["dominance"], contrast=raw["contrast"],
            warm_hue=warm_hue(raw["hue"]), descriptiveness=float(descriptiveness),
        )

    # ---------- one industry ----------
    def score_industry(self, att, industry):
        I = self.cfg["industries"][industry]
        out = {}
        for p in PARAMS:
            P = I["params"][p]; drv = self.cfg["drivers"][p]
            z = {f: (att[f] - P["train_mean"][f]) / P["train_sd"][f] for f in drv}
            contrib = {f: drv[f] * z[f] / len(drv) for f in drv}           # model A pieces
            base = sum(contrib.values())
            cal = P["model_A_calibration"]
            scoreA = float(np.clip(cal["intercept"] + cal["slope"] * base, 1, 7))
            B = P["model_B"]
            scoreB = float(np.clip(B["intercept"] + sum(B["weights_per_sd"][f] * z[f] for f in drv), 1, 7))
            pct = float(np.interp(base, P["model_A_baseline_percentiles_in_industry"], [0, 10, 25, 50, 75, 90, 100]))
            out[p] = dict(score=round(scoreA, 2), score_model_B=round(scoreB, 2), baseline=round(base, 3),
                          industry_percentile=round(pct), contributions={f: round(v, 3) for f, v in contrib.items()},
                          z={f: round(v, 2) for f, v in z.items()})
        return out

    # ---------- suggestions ----------
    def suggestions(self, att, scores, industry, target):
        """target: dict param -> 'increase' | 'decrease' | 'keep' (None = increase the weakest two)."""
        pct_table = (self.cfg["industries"][industry]["attribute_percentiles"] if industry in self.cfg["industries"]
                     else self.cfg["pooled_attribute_percentiles"])
        if not target:
            order = sorted(PARAMS, key=lambda p: scores[p]["score"])
            target = {order[0]: "increase", order[1]: "increase"}
        tips = []
        for p, want in target.items():
            if want == "keep":
                continue
            sgn = +1 if want == "increase" else -1
            drv = self.cfg["drivers"][p]
            cands = []
            for f, d in drv.items():
                move = sgn * d                   # direction the attribute must move
                pct = pct_table.get(f)
                if pct is None:
                    continue
                goal = pct[3] if move > 0 else pct[1]             # 75th or 25th percentile of the industry
                if (move > 0 and att[f] >= goal) or (move < 0 and att[f] <= goal):
                    continue                                       # already there
                new = dict(att); new[f] = goal
                gain = self._score_one(new, industry, p) - scores[p]["score"]
                if sgn * gain > 0.05:
                    side = {q: round(self._score_one(new, industry, q) - scores[q]["score"], 2)
                            for q in PARAMS if q != p}
                    cands.append((abs(gain), f, move, goal, side))
            cands.sort(key=lambda c: -c[0])
            for gain, f, move, goal, side in cands[:3]:
                tips.append(dict(parameter=p, goal=want, attribute=f, attribute_label=ATTR_INFO[f][0],
                                 current=round(att[f], 2), suggested=round(goal, 2),
                                 expected_change=round(sgn * gain, 2), advice=ADVICE[(f, move)],
                                 side_effects={q: v for q, v in side.items() if abs(v) >= 0.05},
                                 caution=("Excitement predictions are experimental (humans did not agree with the model in our survey)."
                                          if p == "excitement" else None)))
        return tips

    def _score_one(self, att, industry, p):
        if industry == GENERAL:
            return float(np.mean([self.score_industry(att, i)[p]["score"] for i in INDUSTRIES]))
        return self.score_industry(att, industry)[p]["score"]

    # ---------- similar brands ----------
    def similar(self, att, industry, n=3):
        ref = self.ref if industry == GENERAL else self.ref[self.ref.industry == industry]
        keys = ["roundness", "lightness", "vividness", "complexity", "symmetry", "n_colours"]
        X = ref[keys].astype(float)
        mu, sd = self.ref[keys].mean(), self.ref[keys].std()
        d = (((X - mu) / sd - (pd.Series({k: att[k] for k in keys}) - mu) / sd) ** 2).sum(1) ** 0.5
        top = ref.assign(distance=d).nsmallest(n, "distance")
        return [dict(brand=r.brand, industry=r.industry, similarity=round(float(1 / (1 + r.distance)), 2),
                     scores={p: round(float(r[f"scoreA_{p}"]), 1) for p in PARAMS}) for _, r in top.iterrows()]

    # ---------- main entry ----------
    def analyse(self, data: bytes, industry: str, descriptiveness=None, filename="", target=None):
        if industry not in INDUSTRIES and industry != GENERAL:
            raise LogoInputError(f"Unknown industry '{industry}'.")
        im = prepare_image(data, filename)
        rgb, lab = to_arrays(im)
        raw = raw_attributes(rgb, lab)
        if raw["n_colours"] == 0:
            raise LogoInputError("Could not find a logo in the image (too little ink).")
        desc_source = "user/AI"
        if descriptiveness is None:
            descriptiveness, desc_source = 2.0, "default (median of the study logos; not rated)"
        att = self.scale(raw, descriptiveness)
        if industry == GENERAL:
            per = {i: self.score_industry(att, i) for i in INDUSTRIES}
            scores = {p: dict(score=round(float(np.mean([per[i][p]["score"] for i in INDUSTRIES])), 2),
                              score_model_B=round(float(np.mean([per[i][p]["score_model_B"] for i in INDUSTRIES])), 2),
                              industry_percentile=None,
                              contributions={f: round(float(np.mean([per[i][p]["contributions"][f] for i in INDUSTRIES])), 3)
                                             for f in self.cfg["drivers"][p]}) for p in PARAMS}
        else:
            scores = self.score_industry(att, industry)
        hv = self.cfg["human_validation"]
        for p in PARAMS:
            scores[p]["confidence"] = hv["confidence_label"][p]
            if scores[p].get("industry_percentile") is None:     # General: rank among all 193 study logos
                ref_scores = self.ref[f"scoreA_{p}"].dropna().to_numpy()
                scores[p]["industry_percentile"] = int(round(100 * (ref_scores < scores[p]["score"]).mean()))
            pc = scores[p]["industry_percentile"]
            scores[p]["band"] = ("Low" if pc < 20 else "Below average" if pc < 40 else "Average" if pc < 60
                                 else "Above average" if pc < 80 else "High")
        warnings = []
        if raw["on_box"]:
            warnings.append("Logo sits on a solid background box; the box colour was treated as part of the logo (as in the study).")
        if raw["n_colours"] >= 4 or att["complexity"] >= 6.5:
            warnings.append("Very detailed or multi-colour image. If this is a photo or illustration rather than a logo, results are unreliable.")
        return dict(
            industry=industry,
            attributes={k: (None if isinstance(v, float) and math.isnan(v) else (round(v, 2) if isinstance(v, float) else v))
                        for k, v in att.items()},
            colour=dict(main_hex=raw["main_rgb"], main_name=hue_name(raw["hue"], raw["lightness"], raw["vividness"]),
                        palette=raw["palette"], contrast_vs_white=round(raw["contrast"], 2),
                        on_box=raw["on_box"], light_on_dark=raw["light_on_dark"]),
            descriptiveness_source=desc_source,
            scores=scores,
            suggestions=self.suggestions(att, scores, industry, target),
            similar_brands=self.similar(att, industry),
            warnings=warnings,
        )


if __name__ == "__main__":
    import sys
    eng = LogoEngine("data/model_config.json", "data/reference_brands.csv")
    res = eng.analyse(open(sys.argv[1], "rb").read(), sys.argv[2] if len(sys.argv) > 2 else INDUSTRIES[0],
                      descriptiveness=float(sys.argv[3]) if len(sys.argv) > 3 else None, filename=sys.argv[1])
    print(json.dumps(res, indent=1, default=str))
