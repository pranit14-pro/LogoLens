"""OPTIONAL - Descriptiveness with CLIP (needs internet to download the model; run in Google Colab).

How strongly does the logo alone point to the brand's true industry?
Score = CLIP probability of the true industry among all industries in cats.json,
stretched to 1-7 using the 5th-95th percentile of all logos (as in the framework).

Colab: !pip install open_clip_torch
Then run after step 1, and re-run step 2 with USE_CLIP = True below writing
the result into ai_rater_scores.csv's descriptiveness_raw column (or merge it yourself).
Note: the framework mentions 56 categories; this version uses the project's own
industry list so descriptiveness matches the industry split.
"""
import json, numpy as np, pandas as pd, torch, open_clip
from PIL import Image

brands = pd.read_csv("brands.csv")
industries = sorted(set(json.load(open("cats.json", encoding="utf-8")).values()) - {"Other"})
prompts = [f"a logo of a company in {i.lower()}" for i in industries]

model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
tok = open_clip.get_tokenizer("ViT-B-32")
with torch.no_grad():
    T = model.encode_text(tok(prompts)); T /= T.norm(dim=-1, keepdim=True)

rows = []
for _, r in brands.iterrows():
    if r.industry not in industries:
        continue
    img = preprocess(Image.open(f"logos/{r.brand_id}.png").convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        I = model.encode_image(img); I /= I.norm(dim=-1, keepdim=True)
        p = (100 * I @ T.T).softmax(-1)[0].numpy()
    rows.append(dict(brand_id=r.brand_id, clip_p_true=float(p[industries.index(r.industry)])))

d = pd.DataFrame(rows)
lo, hi = np.percentile(d.clip_p_true, [5, 95])
d["descriptiveness_clip"] = np.clip(1 + 6 * (d.clip_p_true - lo) / (hi - lo), 1, 7)
d.to_csv("descriptiveness_clip.csv", index=False)
print(d.describe())
