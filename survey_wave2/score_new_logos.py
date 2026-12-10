"""Wave 2: score the 16 unseen logos with the frozen study engine (LogoLens v1.0 = study models A and B).
Run once, BEFORE any human responses on these logos. Output = frozen predictions."""
import sys, os, json, glob, re, datetime
import pandas as pd
ENG = sys.argv[1]   # folder of unzipped LogoLens package
sys.path.insert(0, os.path.join(ENG, "engine"))
from logo_engine import LogoEngine, PARAMS
eng = LogoEngine(os.path.join(ENG, "data/model_config.json"), os.path.join(ENG, "data/reference_brands.csv"))
LOGOS = sys.argv[2]
IND = {"food": "Packaged food & snacks", "beverages": "Beverages – non-alcoholic",
       "fashion": "Fashion, apparel & footwear", "beauty": "Beauty & personal care"}
CODE = {"food": "FOOD", "beverages": "BEV", "fashion": "FASH", "beauty": "BEAU"}
inp = pd.read_csv("ai_descriptiveness_and_direct_ratings.csv")
rows = []
for f in sorted(glob.glob(os.path.join(LOGOS, "*.png"))):
    name = os.path.basename(f)
    m = re.match(r"\s*\d\s*(.+?)\s*-\s*(\w+)\.png", name)
    brand, ind = m.group(1).strip(), m.group(2).lower()
    r_in = inp[inp.brand.str.lower() == brand.lower()].iloc[0]
    res = eng.analyse(open(f, "rb").read(), IND[ind], descriptiveness=float(r_in.descriptiveness), filename=name)
    row = dict(logo_id=r_in.logo_id, brand=brand, industry=IND[ind], file=name)
    row.update({k: res["attributes"][k] for k in ["roundness", "lightness", "vividness", "n_colours", "complexity",
                                                    "symmetry", "warm_hue", "hue", "dominance", "contrast", "descriptiveness"]})
    row["main_colour"] = res["colour"]["main_name"]; row["on_box"] = res["colour"]["on_box"]
    for p in PARAMS:
        s = res["scores"][p]
        row[f"modelA_{p}"] = s["score"]; row[f"modelB_{p}"] = s["score_model_B"]
        row[f"pctile_in_industry_{p}"] = s["industry_percentile"]
        row[f"ai_direct_{p}"] = r_in[f"ai_{p}"]
    row["warnings"] = " | ".join(res["warnings"])
    rows.append(row)
df = pd.DataFrame(rows).sort_values("logo_id")
df.to_csv("FROZEN_predictions_wave2.csv", index=False)
open("FROZEN_timestamp.txt", "w").write(f"Predictions frozen {datetime.datetime.now().isoformat()} before any wave-2 human data.\n")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50)
print(df[["logo_id", "brand"] + [c for c in df if c.startswith(("modelA", "modelB", "ai_direct"))]].to_string(index=False))
print(df[["logo_id", "roundness", "lightness", "vividness", "n_colours", "complexity", "symmetry", "warm_hue", "descriptiveness", "main_colour", "on_box", "warnings"]].to_string(index=False))
