"""Step 3 - Learn how attributes map to the four parameters, per industry (option B),
predict the test logos, and choose the survey pairs.

Inputs : brands.csv, attributes.csv, ai_rater_scores.csv
Outputs: model_weights.csv, model_fit.csv, predictions.csv, survey_pairs.csv,
         pair_images/<pair_id>.png
"""
import numpy as np, pandas as pd
from itertools import combinations
from sklearn.linear_model import Ridge
from PIL import Image, ImageDraw, ImageFont

PARAMS = ["approachability", "premiumness", "excitement", "trustworthiness"]
# Literature-linked drivers and their expected direction (+1 / -1)
DRIVERS = {
    "approachability": {"roundness": +1, "descriptiveness": +1, "lightness": +1},
    "premiumness":     {"roundness": -1, "lightness": -1, "vividness": -1, "n_colours": -1, "complexity": -1},
    "excitement":      {"symmetry": -1, "vividness": +1, "warm_hue": +1},
    "trustworthiness": {"descriptiveness": +1, "roundness": -1, "blue_hue": +1},
}
ALPHAS = [0.1, 0.3, 1, 3, 10, 30, 100]
PAIRS_PER_INDUSTRY, BACKUP_PAIRS, SEED = 2, 1, 7
SHORT = {"Beverages – non-alcoholic": "BEV", "Automotive": "AUTO",
         "Packaged food & snacks": "FOOD", "Fashion, apparel & footwear": "FASH"}



def hue_features(df):
    h = np.radians(df.hue.fillna(0))
    has = df.hue.notna()
    df["warm_hue"] = np.where(has, np.maximum(0, np.cos(h - np.radians(50))), 0)   # reds-oranges-yellows
    df["blue_hue"] = np.where(has, np.maximum(0, np.cos(h - np.radians(285))), 0)  # blues
    return df


def loo_predict(X, y, alpha):
    p = np.empty_like(y)
    for i in range(len(y)):
        m = np.ones(len(y), bool); m[i] = False
        p[i] = Ridge(alpha=alpha).fit(X[m], y[m]).predict(X[i:i + 1])[0]
    return p


def main():
    b = pd.read_csv("brands.csv")
    a = pd.read_csv("attributes.csv")
    r = pd.read_csv("ai_rater_scores.csv").drop(columns="descriptiveness_raw")
    df = hue_features(b[b.in_study].merge(a, on="brand_id").merge(r, on="brand_id", how="left"))

    weights, fits, preds = [], [], []
    for ind, g in df.groupby("industry"):
        tr, te = g[g.split == "train"], g[g.split == "test"]
        out = te[["brand_id", "brand", "industry"]].copy()
        for p in PARAMS:
            feats = list(DRIVERS[p]); signs = np.array([DRIVERS[p][f] for f in feats])
            mu, sd = tr[feats].mean(), tr[feats].std().replace(0, 1)
            Xtr, Xte = ((tr[feats] - mu) / sd).to_numpy(), ((te[feats] - mu) / sd).to_numpy()
            y = tr[f"rater_{p}"].to_numpy(float)
            # choose ridge strength by leave-one-out error
            best = min(ALPHAS, key=lambda al: np.mean((loo_predict(Xtr, y, al) - y) ** 2))
            loo = loo_predict(Xtr, y, best)
            model = Ridge(alpha=best).fit(Xtr, y)
            # option A baseline: equal literature weights on the z-scores
            base_tr = Xtr @ signs / len(signs)
            base_te = Xte @ signs / len(signs)
            fits.append(dict(industry=ind, parameter=p, n_train=len(tr), alpha=best,
                             loo_r_model_B=np.corrcoef(loo, y)[0, 1],
                             loo_mae_model_B=np.mean(np.abs(loo - y)),
                             r_baseline_A=np.corrcoef(base_tr, y)[0, 1]))
            lr = fits[-1]["loo_r_model_B"]
            fits[-1]["model_B_signal"] = "usable" if lr >= 0.3 else ("weak" if lr > 0 else "none")
            for f, s, w in zip(feats, signs, model.coef_):
                weights.append(dict(industry=ind, parameter=p, attribute=f, expected_sign=s,
                                    weight_per_sd=w, sign_matches=np.sign(w) == s or abs(w) < 1e-9))
            weights.append(dict(industry=ind, parameter=p, attribute="(intercept)",
                                expected_sign=0, weight_per_sd=model.intercept_, sign_matches=True))
            out[f"pred_{p}"] = np.clip(model.predict(Xte), 1, 7)
            out[f"baseline_{p}"] = base_te
        preds.append(out)

    W, F, P = pd.DataFrame(weights), pd.DataFrame(fits), pd.concat(preds)
    W.to_csv("model_weights.csv", index=False); F.to_csv("model_fit.csv", index=False)
    P.to_csv("predictions.csv", index=False)

    # ---------- survey pairs ----------
    # Short survey: per industry, the pairs with the clearest predicted differences on which
    # the trained model (B) and the literature baseline (A) agree on at least 3 of 4 parameters.
    rng = np.random.default_rng(SEED)
    sd_rater = df[df.split == "train"].groupby("industry")[[f"rater_{p}" for p in PARAMS]].std()
    rows = []
    for ind, g in P.groupby("industry"):
        g = g.set_index("brand_id")
        cand = []
        for i, j in combinations(g.index, 2):
            gaps = [abs(g.at[i, f"pred_{p}"] - g.at[j, f"pred_{p}"]) / sd_rater.at[ind, f"rater_{p}"] for p in PARAMS]
            agree = sum(np.sign(g.at[i, f"pred_{p}"] - g.at[j, f"pred_{p}"]) ==
                        np.sign(g.at[i, f"baseline_{p}"] - g.at[j, f"baseline_{p}"]) for p in PARAMS)
            if agree >= 3:
                cand.append((np.mean(gaps), i, j))
        cand.sort(reverse=True)
        used, chosen = set(), []
        for gap, i, j in cand:
            if len(chosen) == PAIRS_PER_INDUSTRY + BACKUP_PAIRS: break
            if i in used or j in used: continue
            chosen.append((i, j)); used |= {i, j}
        for n, (i, j) in enumerate(chosen, 1):
            if rng.random() < 0.5: i, j = j, i          # random left/right placement
            row = dict(pair_id=f"{SHORT[ind]}-{n}", use="survey" if n <= PAIRS_PER_INDUSTRY else "backup",
                       industry=ind, logo_A_id=i, logo_A=g.at[i, "brand"], logo_B_id=j, logo_B=g.at[j, "brand"])
            for p in PARAMS:
                d = g.at[i, f"pred_{p}"] - g.at[j, f"pred_{p}"]
                row[f"AI_B_{p}"] = "A" if d > 0 else "B"
                row[f"gap_B_{p}"] = round(d, 2)
                dA = g.at[i, f"baseline_{p}"] - g.at[j, f"baseline_{p}"]
                row[f"AI_A_{p}"] = "A" if dA > 0 else "B"
            rows.append(row)
    S = pd.DataFrame(rows); S.to_csv("survey_pairs.csv", index=False)
    make_pair_images(S)
    print(F.round(2).to_string(index=False))


def make_pair_images(S):
    import os
    os.makedirs("pair_images", exist_ok=True)
    try:
        f_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
        f_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    except OSError:
        f_big = f_sm = ImageFont.load_default()
    for _, r in S.iterrows():
        W, H = 1200, 560
        im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
        d.text((30, 20), f"Industry: {r.industry}", fill="black", font=f_sm)
        for k, (lab, bid) in enumerate((("Logo A", r.logo_A_id), ("Logo B", r.logo_B_id))):
            x0 = 30 + k * 600
            d.rectangle([x0, 80, x0 + 540, 480], outline=(190, 190, 190), width=2)
            lg = Image.open(f"logos/{bid}.png"); lg.thumbnail((480, 340))
            im.paste(lg, (x0 + (540 - lg.width) // 2, 80 + (400 - lg.height) // 2))
            d.text((x0 + 220, 495), lab, fill="black", font=f_big)
        im.save(f"pair_images/{r.pair_id}.png")


if __name__ == "__main__":
    main()
