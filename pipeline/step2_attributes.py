"""Step 2 - Measure the logo attributes from the images.

Runs on ALL 697 logos so the 1-7 scales (roundness, symmetry, complexity) can be
stretched to the 5th-95th percentile of the full collection, as the framework says.
Descriptiveness is read from ai_rater_scores.csv (see optional_clip_descriptiveness.py
for the CLIP version, which needs internet access to download the model).

Outputs: attributes.csv
"""
import numpy as np, pandas as pd, cv2
from PIL import Image
from skimage.color import rgb2lab, lab2rgb
from sklearn.cluster import KMeans

SIZE = 400                 # longest side after rescaling
WHITE_DE = 10              # Delta-E from white above which a pixel counts as logo ink
CORNER_DEG = 30            # turning above this at a point = sharp corner
MERGE_DE = 20              # colour clusters closer than this are merged
MIN_SHARE = 0.05           # a colour must cover >=5% of the logo to be counted
K = 5


def load(bid):
    im = Image.open(f"logos/{bid}.png").convert("RGB")
    s = SIZE / max(im.size)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    rgb = np.asarray(im).astype(float) / 255
    return rgb, rgb2lab(rgb)


def delta_e_white(lab):
    return np.sqrt((lab[..., 0] - 100) ** 2 + lab[..., 1] ** 2 + lab[..., 2] ** 2)


def logo_mask(lab):
    """Ink = everything that is not white page. A logo on a coloured box keeps its box."""
    m = (delta_e_white(lab) > WHITE_DE).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return m.astype(bool)


def inner_mark(lab, mask, box_lab):
    """For a logo on a box: the mark = pixels that differ from the box colour."""
    d = np.sqrt(((lab - box_lab) ** 2).sum(-1))
    m = ((d > WHITE_DE) & mask).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    return m


def corner_box(lab):
    """Is the logo sitting on a coloured box that reaches the image edges?
    Looks at a thin frame around the image; returns (True, box colour) if most of it is coloured."""
    h, w = lab.shape[:2]
    p = max(2, min(h, w) // 30)
    frame = np.concatenate([lab[:p].reshape(-1, 3), lab[-p:].reshape(-1, 3),
                            lab[:, :p].reshape(-1, 3), lab[:, -p:].reshape(-1, 3)])
    coloured = delta_e_white(frame) > WHITE_DE
    if coloured.mean() > 0.6:
        return True, np.median(frame[coloured], axis=0)
    return False, None


# ---------------- colour ----------------
def colour_items(lab, mask):
    # drop anti-aliased edge pixels so blends between colours are not counted as colours
    core = cv2.erode(mask.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    px = lab[core] if core.sum() >= 0.2 * mask.sum() else lab[mask]
    if len(px) < 50:
        return dict(hue=np.nan, lightness=np.nan, vividness=np.nan, dominance=np.nan,
                    n_colours=0, contrast=np.nan, main_rgb="")
    rng = np.random.default_rng(0)
    if len(px) > 20000:
        px = px[rng.choice(len(px), 20000, replace=False)]
    km = KMeans(n_clusters=min(K, len(px)), n_init=4, random_state=0).fit(px)
    cents = km.cluster_centers_
    shares = np.bincount(km.labels_, minlength=len(cents)) / len(px)
    # merge near-identical clusters (gradients, anti-aliasing)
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
    return dict(hue=hue, lightness=float(L), vividness=C, dominance=float(g_share[main]),
                n_colours=int((g_share >= MIN_SHARE).sum()), contrast=float(1.05 / (lum + 0.05)),
                main_rgb="#%02x%02x%02x" % tuple((rgb * 255).round().astype(int)))


# ---------------- shape: roundness ----------------
def corner_share(mask, mark=None):
    """Share of the outline's total turning that happens at sharp corners.
    For a logo on a box, the box outline and the mark's outline are pooled."""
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
        # light smoothing removes the pixel staircase
        k = cv2.getGaussianKernel(7, 1.5)[:, 0]
        x = np.convolve(np.r_[x[-3:], x, x[:3]], k, "valid")
        y = np.convolve(np.r_[y[-3:], y, y[:3]], k, "valid")
        d_in = np.stack([x - np.roll(x, 2), y - np.roll(y, 2)], 1)
        d_out = np.stack([np.roll(x, -2) - x, np.roll(y, -2) - y], 1)
        cross = d_in[:, 0] * d_out[:, 1] - d_in[:, 1] * d_out[:, 0]
        ang = np.abs(np.degrees(np.arctan2(cross, (d_in * d_out).sum(1))))
        # windows overlap, so every turn is counted twice: halve the sums
        total += ang.sum() / 2
        sharp += ang[ang > CORNER_DEG].sum() / 2
    return sharp / total if total > 0 else np.nan


# ---------------- symmetry ----------------
def symmetry_raw(lab, mask, ref_lab=None):
    """ref_lab: colour treated as 'empty' (white page, or the box colour for boxed logos)."""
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


# ---------------- visual complexity ----------------
def complexity_parts(rgb, mask):
    """Two standard proxies: compressed (JPEG) size of the logo per pixel, and the
    number of separate shapes. Both rise with the amount of visual information."""
    import io
    buf = io.BytesIO()
    Image.fromarray((rgb * 255).astype(np.uint8)).save(buf, "JPEG", quality=75)
    jpeg_bpp = buf.tell() * 8 / (rgb.shape[0] * rgb.shape[1])
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    parts = int((stats[1:, cv2.CC_STAT_AREA] >= 20).sum())
    return jpeg_bpp, np.log1p(parts)


def stretch(x, ref):
    lo, hi = np.nanpercentile(ref, [5, 95])
    return np.clip(1 + 6 * (x - lo) / (hi - lo), 1, 7)


if __name__ == "__main__":
    brands = pd.read_csv("brands.csv")
    rows = []
    for bid in brands.brand_id:
        rgb, lab = load(bid)
        mask = logo_mask(lab)
        has_box, box_lab = corner_box(lab)
        col = colour_items(lab, mask)
        light_on_dark = bool(has_box and box_lab[0] < 50)
        if has_box:
            # box reaches the image edge: measure the mark inside it
            mark = inner_mark(lab, mask, box_lab)
            full = np.ones_like(mask)
            # white cut-outs in the box are part of the mark too
            mark = mark | (full & ~mask & (delta_e_white(lab) <= WHITE_DE))
            sym = symmetry_raw(lab, full, box_lab)
            ed, lp = complexity_parts(rgb, mark)
            cs = corner_share(mask, mark)
        else:
            sym = symmetry_raw(lab, mask)
            ed, lp = complexity_parts(rgb, mask)
            cs = corner_share(mask)
        rows.append(dict(brand_id=bid, corner_share=cs,
                         symmetry_raw=sym, jpeg_bpp=ed,
                         log_parts=lp, on_box=has_box, light_on_dark=light_on_dark, **col))
    a = pd.DataFrame(rows)
    # 1-7 scales stretched to the 5th-95th percentile of all 697 logos
    a["roundness"] = stretch(1 - a.corner_share, 1 - a.corner_share)
    a["symmetry"] = stretch(a.symmetry_raw, a.symmetry_raw)
    z = lambda s: (s - s.mean()) / s.std()
    cx = (z(a.jpeg_bpp) + z(a.log_parts)) / 2
    a["complexity"] = stretch(cx, cx)
    # descriptiveness from the rater file (1-7)
    r = pd.read_csv("ai_rater_scores.csv")[["brand_id", "descriptiveness_raw"]]
    a = a.merge(r, on="brand_id", how="left").rename(columns={"descriptiveness_raw": "descriptiveness"})
    a.to_csv("attributes.csv", index=False)
    print(a.describe().T[["mean", "min", "max"]].round(2))
