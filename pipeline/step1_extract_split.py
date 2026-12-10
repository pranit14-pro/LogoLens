"""Step 1 - Extract logos from the Word file, attach industries, split 70/30 per industry.

Usage: python step1_extract_split.py Logo_images.docx
Outputs: logos/<brand_id>.png (LOGO1 of every brand, flattened on white)
         brands.csv  (brand_id, brand, industry, in_study, split)
"""
import sys, os, io, json
import numpy as np, pandas as pd
import docx
from docx.oxml.ns import qn
from PIL import Image

DOCX = sys.argv[1] if len(sys.argv) > 1 else "Logo_images.docx"
STUDY = ["Beverages – non-alcoholic", "Automotive",
         "Packaged food & snacks", "Fashion, apparel & footwear"]
SEED, TRAIN_SHARE = 42, 0.70
os.makedirs("logos", exist_ok=True)

cats = json.load(open("cats.json", encoding="utf-8"))
fill_names = {"13": "Aéropostale", "14": "Aetna"}  # rows with blank names in the file

d = docx.Document(DOCX)
rels = d.part.rels
rows = []
for r in d.tables[0].rows[1:]:
    c = r.cells
    bid = c[1].text.strip()
    name = c[0].text.strip() or fill_names.get(bid, "")
    blips = c[2]._tc.findall(".//" + qn("a:blip")) or c[3]._tc.findall(".//" + qn("a:blip"))
    if not blips:
        continue
    blob = rels[blips[0].get(qn("r:embed"))].target_part.blob
    im = Image.open(io.BytesIO(blob)).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    Image.alpha_composite(bg, im).convert("RGB").save(f"logos/{bid}.png")
    rows.append({"brand_id": int(bid), "brand": name, "industry": cats.get(name, "Other")})

df = pd.DataFrame(rows)
df["in_study"] = df.industry.isin(STUDY)
df["split"] = ""
rng = np.random.default_rng(SEED)
for ind in STUDY:
    idx = df.index[df.industry == ind].to_numpy()
    idx = rng.permutation(idx)
    n_train = int(round(len(idx) * TRAIN_SHARE))
    df.loc[idx[:n_train], "split"] = "train"
    df.loc[idx[n_train:], "split"] = "test"
df.to_csv("brands.csv", index=False)
print(df[df.in_study].groupby(["industry", "split"]).size())
print("total logos extracted:", len(df))
