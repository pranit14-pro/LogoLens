# LogoLens: Build Specification

**What you are building:** a website where someone drags and drops a logo, picks an industry, and gets a detailed, research-backed analysis. The analysis covers how the logo is likely to be perceived on **Approachability, Premiumness and Excitement**, which design attributes drive those scores, how it compares with real brands in the same industry, and concrete design suggestions.

**Origin:** this is the tool output of an IIM Ahmedabad Project Course study, *"Assessing Brand Logo-Positioning Alignment: An AI-Human Comparative Study"* (Marketing, 2026). The scoring model already exists and is validated. **Your job is to wrap it in a clean, trustworthy web app. Do not invent a new scoring method.**

---

## 0. Instructions for the builder (read first)

1. **The scoring engine is supplied and must be used as-is.** `engine/logo_engine.py` (also in Appendix A) is the exact measurement and scoring code from the study. The weights in `data/model_config.json` were fitted on attributes produced by this exact code. If any constant or formula is changed, the scores become meaningless.
2. **Recommended stack:** React frontend + Python FastAPI backend. The engine needs Python (numpy, pandas, pillow, opencv-python-headless, scikit-image, scikit-learn). See `engine/requirements.txt`.
3. **A working backend skeleton is provided:** `engine/server_example.py` (Appendix B). It has the three endpoints the frontend needs, and it is tested. Extend it rather than rewriting it.
4. **Two features use an LLM (vision + text).** Use the platform's built-in LLM integration:
   - (a) rating the logo's **descriptiveness**;
   - (b) writing a short **plain-English narrative** from the computed numbers.

   The exact prompts are in section 8. The LLM must never produce or change the scores. Numbers come only from the engine.
5. **No login and no database are required.** Do not store uploaded logos after the response is sent, unless the user explicitly saves a report (optional).
6. **Verify with `data/test_cases.json`** (section 12) before shipping. Your backend must reproduce those numbers within ±0.05.

### Files supplied

| File | What it is |
|---|---|
| `BUILD_SPEC.md` | This document |
| `engine/logo_engine.py` | Scoring engine: image pre-processing, 9 attribute measurements, model scores, suggestions, similar brands |
| `engine/server_example.py` | FastAPI backend with `/api/meta`, `/api/analyse`, `/api/compare` |
| `engine/requirements.txt` | Python dependencies |
| `data/model_config.json` | Model parameters: scaling constants, per-industry training means/SDs, calibration, ridge weights, percentiles, validation stats |
| `data/reference_brands.csv` | The 193 study brands with their measured attributes and model scores (used for "similar brands" and benchmarks) |
| `data/test_cases.json` | Expected outputs for the sample logos |
| `sample_logos/*.png` | 4 study logos + 1 synthetic transparent logo for testing |
| `engine/test_engine.py` | Runs the engine against `data/test_cases.json` (`python engine/test_engine.py` should print ALL PASSED) |

If you only received this document, everything except the sample images is reproduced in the appendices. Recreate the files from them exactly.

---

## 1. Product overview

### 1.1 Who it is for

- **The faculty evaluating the project.** They should be able to try the model on any logo in under a minute.
- **Marketing students and brand managers** who want a quick, evidence-based read on a logo or a redesign.
- **Designers** comparing two logo options.

### 1.2 Core user journeys

1. **Analyse one logo.** Upload → choose industry → (optional) say what you want the logo to communicate → get the full report.
2. **Compare two logos.** Upload A and B → choose industry → see which one reads as more approachable, premium or exciting, and by how much. This mirrors the study's human survey, "Logo Race".
3. **Learn about the research.** A methodology page explaining how the model was built and validated, with its limits stated honestly.

### 1.3 Scope: non-goals

- No logo generation or editing.
- No accounts or payments.
- No industries beyond the four studied, plus a "General" average option.
- No claims of certainty. The tool gives model estimates with stated confidence.

---

## 2. Information architecture

| Route | Page | Purpose |
|---|---|---|
| `/` | Home / Analyse | Hero, drag-and-drop uploader, industry picker, optional goals, "Analyse" button |
| `/results` (or an in-page state) | Results report | Full analysis of one logo |
| `/compare` | Compare two logos | Two drop zones, side-by-side verdict |
| `/method` | How it works | Research method, validation, limitations, team credits |
| `/faq` | FAQ | Short answers (section 10.4) |

Top nav: **Analyse · Compare · How it works · FAQ**.
Footer: "Built from an IIM Ahmedabad Project Course study (2026). Scores are model estimates, not guarantees."

---

## 3. Page 1: Home / Analyse

### 3.1 Layout (desktop)

- **Hero (left):**
  - Title: **"How does your logo come across?"**
  - Subtitle: "Drop a logo and get a research-backed read on how approachable, premium and exciting it looks, what drives it, and how to shift it."
  - Three small chips: `Approachable` `Premium` `Exciting`.
- **Upload card (right):**
  1. **Drop zone.** Large dashed area that says "Drag & drop your logo here, or click to browse". Accept `.png .jpg .jpeg .webp .svg`, max 10 MB. After a drop, show a thumbnail preview on a light checkerboard (so transparency is visible), plus the file name and a "Replace" link.
  2. **Industry** (required). Segmented buttons or a dropdown:
     - Beauty & personal care
     - Beverages – non-alcoholic
     - Fashion, apparel & footwear
     - Packaged food & snacks
     - General (average of the four industries)

     Helper text: "Logos are judged against brands in the same industry. A bright colour reads differently for a soft drink than for a fashion label."
  3. **Brand name** (optional, text). Used only in the narrative.
  4. **"What should your logo say?"** (optional, collapsible). For each of the three parameters, a 3-way toggle: `Less` · `Keep` · `More` (default `Keep`). If the user leaves all on Keep, the engine suggests ways to raise the two weakest parameters. Maps to `targets = {"premiumness": "increase", ...}` with values `increase` / `decrease` / `keep`.
  5. **Primary button: "Analyse logo".** Disabled until a file and industry are chosen.
- **Below the fold:** three "what you'll get" tiles (Scores & benchmarks · What drives them · Design suggestions), then a one-line credibility strip: "Validated against 152 people in a blind survey · AI rater checked against 10 human raters".

### 3.2 Mobile

Stack everything vertically. The drop zone becomes a "Choose file" button with the same preview.

### 3.3 Loading state

Analysis takes about 1–5 s, plus LLM time. Show a progress panel with steps that tick off:

1. "Cleaning up the image"
2. "Measuring colour, shape and complexity"
3. "Scoring against [industry] brands"
4. "Writing suggestions"

If the LLM is slow (over 8 s), show the numeric report first and stream or fill in the narrative when ready.

---

## 4. Page 2: Results report

Call `POST /api/analyse`. The response JSON is described in section 7.2. Lay the report out in this order.

### 4.1 Header card

- Logo preview (left).
- Industry, brand name if given, and the date.
- **Colour palette strip.** Show swatches from `colour.palette` (hex + % share). Label the main colour with `colour.main_name`, e.g. "Main colour: red #e91627".
- Small tags when true:
  - "On a solid background" (`colour.on_box`).
  - "Light on dark" (`colour.light_on_dark`).
- Buttons: **Download PDF report**, **Analyse another**, **Compare with another logo**.

### 4.2 The three scores (hero section)

Show three cards side by side, one per parameter.

- **Dial or semicircle gauge** from 1 to 7 showing `scores[p].score`, rounded to 1 decimal.
- **Band label** `scores[p].band`: Low / Below average / Average / Above average / High.
- **Benchmark line:**
  - For an industry: "Higher than {industry_percentile}% of {industry} logos in our study."
  - For General: "…of the 193 logos in our study."
- **Confidence badge** from `scores[p].confidence`, with a tooltip:
  - **High** (Premiumness): "In a blind survey of 152 people, humans agreed with the model's direction on 8 of 8 logo pairs; the model matched a typical person's accuracy."
  - **Medium** (Approachability): "Humans agreed on most pairs, but less strongly; brand familiarity can override design."
  - **Experimental** (Excitement): "Our design attributes did not predict human excitement ratings reliably. Treat this score as indicative only."
- **One-line definition under each title:**
  - **Approachable:** friendly, warm, easy to relate to (vs cold, distant, formal).
  - **Premium:** luxurious, upscale, high-end (vs basic, budget, everyday).
  - **Exciting:** energetic, bold, lively (vs calm, quiet, subdued).

Show `score_model_B` only in an expandable "Advanced: second model" note: "A trained regression model gives {score_model_B}. In our study the simpler literature-based model was more accurate, so it is the headline score."

### 4.3 "Why these scores?" (driver breakdown)

For each parameter, draw a **horizontal diverging bar chart** of `scores[p].contributions`. Each attribute's push is up (right, positive) or down (left, negative).

- Labels come from the attribute glossary (section 10.2). Example: "Roundness +0.40 → makes it more approachable".
- Sort by absolute size.
- Colour positive bars and negative bars differently, and keep the labels readable without relying on colour.
- Caption: "Bars show how far each feature moves the score compared with an average logo in this industry."

These drivers are fixed by the research literature:

| Parameter | Drivers (direction) |
|---|---|
| Approachability | roundness ↑, descriptiveness ↑, lightness ↑ |
| Premiumness | roundness ↓, lightness ↓, vividness ↓, number of colours ↓, complexity ↓ |
| Excitement | symmetry ↓, vividness ↑, warm hue ↑ |

### 4.4 Design attribute profile

A table or grid of the measured attributes. Each row has: plain-language name, value, a small range bar showing where the logo sits within its industry (10th–90th percentile band from `model_config.json → industries[ind].attribute_percentiles`, or `pooled_attribute_percentiles` for General), and a one-line meaning.

| Attribute (key) | Display | Shown as |
|---|---|---|
| roundness | Roundness | x / 7 (1 = angular, 7 = rounded) |
| symmetry | Symmetry | x / 7 |
| complexity | Visual complexity | x / 7 |
| descriptiveness | Descriptiveness | x / 7, with source: "rated by AI", "set by you" or "default" |
| lightness | Lightness of main colour | 0–100 |
| vividness | Colour vividness | 0–~130 (0 = grey; 60+ = very vivid) |
| n_colours | Number of colours | integer |
| warm_hue | Colour warmth | 0–1 |
| dominance | Main colour share | % |
| contrast | Contrast vs white background | ratio (1–21) |

If `descriptiveness_source` is not an AI or user rating, show an inline **slider (1–7)**: "How literally does the logo show what the brand does? 1 = abstract, 7 = shows the product." Changing it re-runs `/api/analyse` with `descriptiveness` set, debounced by 500 ms.

### 4.5 Suggestions

These come from `suggestions[]`, generated by the engine.

**Group them by the parameter and goal they serve**, for example "To look more premium". Each suggestion card shows:

- The attribute: "Vividness: 76 → aim for about 40".
- The advice text.
- The **expected change**: "+0.35 on Premium".
- **Side effects** from `side_effects`, which list the effect on the other parameters. Example: "Also: −0.37 Exciting". Show trade-offs clearly; this is what makes the advice credible.
- For Excitement suggestions, show the `caution` text.

Below the cards, the **AI narrative** (section 8.2) goes in a soft panel titled "In plain words". Label it "AI-written summary of the numbers above".

If there are no suggestions, show: "Your logo already sits at the strong end of the industry on the drivers we measure for this goal."

### 4.6 Similar brands in our dataset

Show three cards from `similar_brands[]`: brand name, industry, similarity (as a percentage), and that brand's three scores as small bars. Caption: "Brands from our 2009 US logo dataset with the most similar design profile."

Do **not** show other companies' logo images. Brand names only.

### 4.7 Warnings

Show any strings in `warnings[]` as a dismissible yellow note at the top of the report.

### 4.8 PDF report

"Download PDF" produces a 2–3 page A4 PDF:

1. **Page 1:** header (with the logo image), the three scores with bands, confidence and benchmarks, and the palette.
2. **Page 2:** driver charts and the attribute table.
3. **Page 3:** suggestions, narrative, similar brands, and a method note with the disclaimer.

Generate it client-side (e.g. html2canvas + jsPDF, or react-pdf) or server-side (WeasyPrint). Either is fine.

---

## 5. Page 3: Compare two logos

- Two drop zones labelled **Logo A** and **Logo B**, one shared industry picker, and a "Compare" button. Call `POST /api/compare`.
- **Result:**
  - For each parameter, a horizontal "tug-of-war" bar from A to B with a marker at the gap.
  - The verdict text from `verdict[p].winner`: "A looks more premium", "B looks more exciting", or "About equal" (|gap| ≤ 0.25).
  - The gap value and the confidence badge.
- Below that, both logos' mini score cards side by side, and a "See full report" link for each.
- Fun touch, optional: title the result "Logo Race" with a small chequered-flag icon on the winner of each parameter. This is the name of the human survey in the study.

---

## 6. Page 4: How it works

This page is required, because the faculty want the tool tied to the research. Use these sections, with short paragraphs, simple diagrams and small tables. The facts are fixed: use these numbers.

1. **The question.** Can measurable logo design attributes predict how a logo is perceived, and do AI-based predictions agree with real people?
2. **Data.** 697 logos of US brands (around 2009) from the course dataset, sorted into 21 industries. The study used four industries with varied logos: Beauty & personal care (55 brands), Beverages – non-alcoholic (45), Packaged food & snacks (50), Fashion, apparel & footwear (43). That gives **193 brands: 134 for training and 59 held out for testing**, about 70/30 per industry, with a fixed random seed.
3. **Nine design attributes, measured by code.**
   - **Colour:** hue, lightness, vividness, dominance and contrast. Measured by clustering the logo's pixels in the perceptual CIELAB colour space.
   - **Shape and design:**
     - Roundness: the share of the outline's turning that happens at sharp corners.
     - Symmetry: the logo compared with its mirror image.
     - Complexity: compressed file size and the number of separate shapes.
     - Descriptiveness: how literally the logo shows the business, rated 1–7.
4. **Three perception parameters.** Approachability, Premiumness and Excitement, chosen from the brand-logo literature. Trustworthiness, Modernity and Ruggedness were tested and dropped, because they were weak or overlapped with the others.
5. **Why industry by industry.** The same cue means different things in different categories. A vivid red feels fun for a soft drink but cheap for a beauty brand. Each industry has its own reference points.
6. **Two models.**
   - **(A) Literature model:** each driver pushes the score in the direction prior research predicts, with equal weights. This is the headline score.
   - **(B) Trained model:** a ridge regression per industry, fitted to ratings of the 134 training logos.

   The simple model A was more accurate (average correlation 0.45 vs 0.22). With only 30–38 logos per industry, learned weights are noisy.
7. **Checking the AI rater with people.** The training ratings came from an AI rater. Ten human raters scored 20 of the same logos. The AI agreed with the human average at r = 0.74 (approachability), 0.80 (premiumness) and 0.69 (excitement).
8. **Blind human test ("Logo Race").** 8 pairs of held-out logos (2 per industry). 152 people rated which logo looked more approachable, premium or exciting on a 7-point scale. Results:

   | Parameter | Alignment with model (−100 to +100) | Pairs in predicted direction | Verdict |
   |---|---|---|---|
   | Premiumness | **39** (95% CI 34–44); equal to a typical person's accuracy | 8 / 8 | Strong |
   | Approachability | 13 (CI 8–18) | 5 / 8 | Partial |
   | Excitement | −1 (CI −5–3) | 2 / 8 | Not predicted |

   Plain-language note: "+100 would mean every respondent strongly agreed with the model; 0 means no better than chance."
9. **Limitations, stated honestly.**
   - Only 8 survey pairs.
   - Logos are from about 2009 and US brands, and people know some of them (brand familiarity can override design; e.g. Reebok beat PayLess on everything).
   - The AI rater was also part of building the model.
   - Excitement is not well captured by these attributes.
   - Web uploads are cropped automatically, which shifts scores slightly compared with the study images. Correlation with the study scores is 0.96–1.00.
10. **Team and credits:** "Project Course, IIM Ahmedabad, 2026" (the team will fill in names and the faculty guide).

---

## 7. Backend API (already implemented in `server_example.py`)

### 7.1 `GET /api/meta`

Returns industries, parameter definitions, the attribute glossary, drivers and validation stats. Use it to populate the UI text.

### 7.2 `POST /api/analyse` (multipart/form-data)

| Field | Type | Required | Notes |
|---|---|---|---|
| `file` | file | yes | png/jpg/jpeg/webp/svg, ≤ 10 MB |
| `industry` | string | yes | One of the 4 industry names exactly, or `General (average of the four industries)` |
| `descriptiveness` | float 1–7 | no | If missing, the backend asks the vision LLM (8.1). If that fails, it uses the default 2.0 |
| `targets` | JSON string | no | e.g. `{"premiumness":"increase","excitement":"keep"}` |
| `brand_name` | string | no | Used only in the narrative |

**Response (200):**

```json
{
  "industry": "Packaged food & snacks",
  "attributes": {"roundness": 6.37, "symmetry": 1.65, "complexity": 1.15, "lightness": 63.39,
                 "vividness": 76.61, "hue": 57.36, "n_colours": 2, "dominance": 0.73,
                 "contrast": 2.83, "warm_hue": 0.99, "descriptiveness": 2.0},
  "colour": {"main_hex": "#f0781e", "main_name": "orange",
             "palette": [{"hex": "#f0781e", "share": 0.729}, {"hex": "#282828", "share": 0.26}],
             "contrast_vs_white": 2.83, "on_box": false, "light_on_dark": false},
  "descriptiveness_source": "user/AI",
  "scores": {
    "approachability": {"score": 6.03, "score_model_B": 5.93, "baseline": 0.618,
                        "industry_percentile": 91, "band": "High", "confidence": "Medium",
                        "contributions": {"roundness": 0.4, "descriptiveness": -0.09, "lightness": 0.307},
                        "z": {"roundness": 1.2, "descriptiveness": -0.27, "lightness": 0.92}},
    "premiumness": {"...": "..."},
    "excitement": {"...": "..."}
  },
  "suggestions": [
    {"parameter": "premiumness", "goal": "increase", "attribute": "roundness",
     "attribute_label": "Roundness", "current": 6.37, "suggested": 2.98, "expected_change": 0.53,
     "advice": "Sharpen the shapes: use straight cuts, crisp corners or a geometric/serif typeface.",
     "side_effects": {"approachability": -0.6}, "caution": null}
  ],
  "similar_brands": [{"brand": "Sara Lee", "industry": "Packaged food & snacks", "similarity": 0.32,
                      "scores": {"approachability": 5.7, "premiumness": 2.2, "excitement": 4.1}}],
  "warnings": [],
  "narrative": "markdown text or null"
}
```

**Errors (422)** have the shape `{"detail": "<human-readable message>"}`. Show the message in the drop zone. Possible messages:

- not an image;
- blank image;
- too small;
- no logo found;
- unknown industry.

A file over 10 MB returns **413**.

### 7.3 `POST /api/compare` (multipart)

Fields: `file_a`, `file_b`, `industry`. Response: `{logo_a: <analyse result>, logo_b: <analyse result>, verdict: {param: {winner: "A"|"B"|"About equal", gap, confidence}}}`.

### 7.4 Performance and safety

- One analysis takes about 0.1–0.5 s of CPU (k-means on up to 20k pixels). That is fine synchronously.
- Run the engine in a thread pool (`run_in_threadpool`) so the event loop isn't blocked.
- Validate the MIME type and size.
- Never execute uploaded SVG scripts. Convert with cairosvg only.
- Do not log image bytes.

---

## 8. LLM features (exact prompts)

The LLM is used for two things only. Never let the LLM change or invent scores.

### 8.1 Descriptiveness rating (vision model)

Called by `rate_descriptiveness_with_llm()` when the user did not set descriptiveness. Send the logo image with this prompt:

```
You are rating a brand logo for an academic study on logo design.

Rate the logo's DESCRIPTIVENESS on a 1-7 scale:
1 = completely abstract: an abstract mark or a plain wordmark that gives no visual hint of the product or category
4 = partly descriptive: some element hints at the category (e.g. a leaf for a natural brand, a drop for a drinks brand)
7 = clearly descriptive: the logo directly shows the product or what the business does

Industry of the brand: {industry}
{if brand_name: Brand name (for context only, do not judge the name's meaning): {brand_name}}

Judge only what is visible in the logo image. Text that literally names the product type
(e.g. the word "Coffee") counts as partly descriptive (3-4).

Reply with JSON only: {"descriptiveness": <integer 1-7>, "reason": "<max 20 words>"}
```

- Parse the JSON. If it fails or the value is outside 1–7, return `None`.
- Show the `reason` as a tooltip next to the descriptiveness value.
- Use temperature 0.

### 8.2 Narrative summary (text model)

Called after the engine result exists. Input: the analyse JSON without the base64 image. Prompt:

```
You are a brand-design analyst writing a short, plain-English summary of a logo analysis for a
marketing audience. Use ONLY the numbers in the JSON below; do not invent any new numbers, brands
or claims. Scores are on a 1-7 scale and are model estimates.

Write 120-180 words in markdown with three short parts:
1. "Overall read": one or two sentences on how the logo is likely to come across, naming the
   strongest and weakest of approachability / premiumness / excitement and the industry benchmark.
2. "What drives it": the two or three biggest drivers (from scores.*.contributions), in everyday
   design language (e.g. "the rounded shapes", "the bright orange").
3. "If you want to shift it": summarise the top suggestions, and mention any trade-off listed in
   side_effects.

Rules: mention that the Excitement score is experimental if you discuss it. Be specific and
neutral, no hype, no emojis. Brand name (may be empty): {brand_name}

JSON:
{result_json}
```

- Temperature 0.3.
- If the call fails or takes more than 15 s, return `None`. The UI then hides the panel.

---

## 9. How the engine works

This section is for understanding and the report appendix. **Do not re-implement.**

1. **Pre-processing.**
   - Read the file (SVG is rasterised) and apply EXIF rotation.
   - Composite transparency onto white.
   - **Trim to the logo with a 2% margin.** If the result is wider or taller than 3.5:1, pad it with white to 3.5:1. This matches how the study logos were cropped.
   - Resize so the longest side is 400 px, then convert to CIELAB.
2. **Logo mask.** Pixels with ΔE > 10 from white count as "ink". If more than 60% of the image border is coloured, the logo sits on a box: the box colour is treated as background for symmetry, and the mark inside is measured for complexity.
3. **Colour.**
   - k-means (k = 5) on the ink pixels, excluding anti-aliased edges, in CIELAB.
   - Clusters closer than ΔE 20 are merged.
   - The main colour is the largest cluster. It gives lightness (L\*), vividness (chroma) and hue angle (only if chroma ≥ 10).
   - Number of colours = clusters covering ≥ 5% of the ink.
   - Contrast = WCAG ratio of the main colour vs white.
4. **Roundness.** The outline is traced and smoothed. Roundness is 1 minus the share of total turning that happens at points turning more than 30°, then stretched to 1–7 using the 5th–95th percentile of all 697 study logos.
5. **Symmetry.** Ink vs its mirror image (raw and blurred), averaged, then stretched to 1–7.
6. **Complexity.** The average of the z-scores of JPEG bits per pixel and log(number of shapes), stretched to 1–7.
7. **Warm hue.** max(0, cos(hue − 50°)), giving 1 for red/orange/yellow and 0 for cool colours.
8. **Model A score** for each industry and parameter:
   - Standardise each driver with that industry's training mean and SD.
   - Multiply by its literature direction (+1/−1) and average. That gives the "baseline".
   - Convert to the 1–7 scale with the industry's linear calibration (`intercept + slope × baseline`, clipped to 1–7).
   - The percentile is the baseline's position among that industry's brands in the study.
9. **Model B score.** Ridge intercept + Σ weight × z, clipped to 1–7.
10. **Suggestions.**
    - For each targeted parameter and driver, the engine moves that one attribute to the industry's 75th percentile (or 25th, depending on the needed direction) and re-scores.
    - It keeps changes of more than 0.05 and reports the top 3 by gain.
    - Side effects are the resulting changes in the other two parameters.
11. **Similar brands.** Euclidean distance on standardised roundness, lightness, vividness, complexity, symmetry and number of colours, within the industry (or across all four for General).

---

## 10. Content and copy

### 10.1 Parameter definitions (use verbatim)

- **Approachable:** friendly, warm and easy to relate to. Opposite: cold, distant, formal.
- **Premium:** luxurious, upscale, high-end. Opposite: basic, budget, everyday.
- **Exciting:** energetic, bold, lively, youthful. Opposite: calm, quiet, subdued.

### 10.2 Attribute glossary (tooltips)

| Key | Label | Tooltip |
|---|---|---|
| roundness | Roundness | Soft curves vs sharp corners. Rounder logos tend to feel friendlier; angular ones more premium. |
| lightness | Lightness | How light the main colour is (0 = black, 100 = white). Darker colours tend to feel more premium. |
| vividness | Vividness | How saturated the main colour is. Vivid colours feel energetic; muted ones more upscale. |
| n_colours | Number of colours | Colours covering at least 5% of the logo. Fewer colours tend to look more premium. |
| complexity | Complexity | Amount of visual detail. Simpler logos tend to look more premium. |
| symmetry | Symmetry | Left-right mirror balance. Asymmetric logos tend to feel more dynamic and exciting. |
| warm_hue | Warmth | Red, orange and yellow are warm; blue, green and neutrals are cool. Warm colours tend to feel more exciting. |
| descriptiveness | Descriptiveness | Does the logo show what the brand does? Descriptive logos tend to feel more approachable. |
| dominance | Main-colour share | Share of the logo covered by its main colour. |
| contrast | Contrast | Contrast of the main colour against a white background (WCAG ratio). |

### 10.3 Disclaimer (results page footer and PDF)

"LogoLens gives model estimates based on a 2026 academic study of 193 US brand logos in four industries. Scores show tendencies, not guarantees; real perception also depends on brand familiarity, context and audience. Premiumness is the most reliable score; Excitement is experimental."

### 10.4 FAQ

- **Is this AI?** "Partly. The scores come from measured design features and a model built from research. An AI only rates descriptiveness and writes the summary."
- **Why does the industry matter?** "The same design reads differently by category. We compare your logo with brands in the same industry."
- **Why is Excitement 'experimental'?** "In our blind survey, people's sense of excitement didn't line up with the design features we measure. It likely depends on things beyond the logo."
- **Do you keep my logo?** "No. It is analysed and discarded. Nothing is stored unless you download the report."
- **My score looks off?** "Upload the logo on a plain white or transparent background, cropped to the logo, without mock-ups or photos."

---

## 11. Visual design

- **Feel:** clean, credible, slightly playful. Think a research lab meets a design tool. White background, generous spacing, rounded cards (12–16 px radius), soft shadows.
- **Type:** Inter or similar for UI. A geometric display face for the hero title.
- **Colours:**
  - Neutral base (#0F172A text, #F8FAFC background).
  - One accent per parameter, used consistently in dials and charts: Approachable teal #14B8A6, Premium deep indigo #4338CA, Exciting coral #F97316.
  - Confidence badges: High green, Medium amber, Experimental grey with a flask icon.
- **Charts:** use a lightweight library (Recharts or Chart.js). Diverging bars with clear zero lines and value labels. The meaning must not rely on colour alone.
- **Accessibility:**
  - All controls keyboard-reachable; the drop zone has a visible focus ring and is also a button.
  - Alt text on the uploaded preview: "Your uploaded logo".
  - Contrast AA or better.
- **Empty and error states** are friendly and specific, e.g. "That file doesn't look like an image. Try PNG, JPG, WEBP or SVG."

---

## 12. Acceptance criteria and tests

1. **Engine fidelity.**
   - For every case in `data/test_cases.json`, calling `/api/analyse` with that file, industry and descriptiveness returns `scores[p].score` and `score_model_B` within ±0.05, and the attributes within ±0.05 (n_colours exact).
   - The synthetic file must return main colour `#f0781e` with main_name "orange".
2. **Uploads.** PNG with transparency, JPG, WEBP and SVG all work. Files over 10 MB are rejected (413). Non-images and blank images give a 422 with a friendly message in the UI.
3. **Industry switch.** Changing the industry on the results page re-scores without re-uploading. Keep the file in memory on the client and resend it.
4. **Targets.** Setting Premium = More returns only suggestions with `parameter: "premiumness"` and `goal: "increase"`, each with `expected_change > 0`.
5. **Compare.** colgate_154.png vs covergirl_166.png in Beauty gives the verdict: Premium → B (gap ≈ −3.2), Approachable → A, Exciting → About equal.
6. **LLM off.** With the LLM disabled, the report still renders fully: descriptiveness uses the default with the slider shown, and the narrative panel is hidden.
7. **Responsive.** Works at 375 px width and on desktop.
8. **PDF.** The download contains the logo, scores, charts, suggestions and the disclaimer.

---

## 13. Nice-to-haves (only after everything above works)

- **Shareable result link.** Store the JSON result (not the image) for 7 days under a random ID.
- **"Try an example" buttons.** Use the synthetic logo, or let users draw a quick test shape.
- **Batch mode.** Upload up to 10 logos and get a CSV of scores.
- **History.** Recent analyses in localStorage on the user's own browser.

---

## Appendices

The full contents of the supplied files are reproduced below so this document is self-contained. If you have the files, use them directly.

- **Appendix A:** `engine/logo_engine.py`
- **Appendix B:** `engine/server_example.py`
- **Appendix C:** `engine/requirements.txt`
- **Appendix D:** `data/model_config.json`
- **Appendix E:** `data/reference_brands.csv`
- **Appendix F:** `data/test_cases.json`


---

## Appendix A: `engine/logo_engine.py`

```python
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
```

## Appendix B: `engine/server_example.py`

```python
"""
server_example.py - Minimal FastAPI backend for LogoLens (reference implementation).

Run:  uvicorn server_example:app --reload --port 8001
(working directory = the folder that contains logo_engine.py and data/)

Endpoints
  GET  /api/meta      -> industries, parameter definitions, attribute glossary, validation stats
  POST /api/analyse   -> multipart: file, industry, [descriptiveness], [targets JSON], [brand_name]
  POST /api/compare   -> multipart: file_a, file_b, industry
The two LLM helpers at the bottom are stubs: wire them to the LLM integration of your platform
(prompts are given in the build spec, sections 8.1 and 8.2).
"""
import json, os
from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from logo_engine import LogoEngine, LogoInputError, INDUSTRIES, GENERAL, PARAMS, ATTR_INFO

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data") if os.path.isdir(os.path.join(HERE, "data")) else os.path.join(HERE, "..", "data")
engine = LogoEngine(os.path.join(DATA, "model_config.json"), os.path.join(DATA, "reference_brands.csv"))
MAX_BYTES = 10 * 1024 * 1024

app = FastAPI(title="LogoLens API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

PARAM_TEXT = {
    "approachability": "Friendly, warm and easy to relate to. Opposite: cold, distant, formal.",
    "premiumness": "Luxurious, upscale, high-end. Opposite: basic, budget, everyday.",
    "excitement": "Energetic, bold, lively, youthful. Opposite: calm, quiet, subdued.",
}


@app.get("/api/meta")
def meta():
    return dict(industries=INDUSTRIES + [GENERAL], parameters=PARAM_TEXT,
                attributes={k: dict(label=v[0], scale=v[1]) for k, v in ATTR_INFO.items()},
                drivers=engine.cfg["drivers"], human_validation=engine.cfg["human_validation"],
                classmate_check=engine.cfg["classmate_check"])


async def _read(upload: UploadFile) -> bytes:
    data = await upload.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 10 MB.")
    return data


@app.post("/api/analyse")
async def analyse(file: UploadFile = File(...), industry: str = Form(...),
                  descriptiveness: float | None = Form(None), targets: str | None = Form(None),
                  brand_name: str | None = Form(None)):
    data = await _read(file)
    target = json.loads(targets) if targets else None
    try:
        if descriptiveness is None:
            descriptiveness = rate_descriptiveness_with_llm(data, industry, brand_name)   # may return None
        res = engine.analyse(data, industry, descriptiveness=descriptiveness,
                             filename=file.filename or "", target=target)
    except LogoInputError as e:
        raise HTTPException(422, str(e))
    res["narrative"] = write_narrative_with_llm(res, brand_name)                         # may return None
    return res


@app.post("/api/compare")
async def compare(file_a: UploadFile = File(...), file_b: UploadFile = File(...), industry: str = Form(...)):
    try:
        a = engine.analyse(await _read(file_a), industry, filename=file_a.filename or "")
        b = engine.analyse(await _read(file_b), industry, filename=file_b.filename or "")
    except LogoInputError as e:
        raise HTTPException(422, str(e))
    verdict = {}
    for p in PARAMS:
        gap = round(a["scores"][p]["score"] - b["scores"][p]["score"], 2)
        verdict[p] = dict(winner="A" if gap > 0.25 else "B" if gap < -0.25 else "About equal", gap=gap,
                          confidence=a["scores"][p]["confidence"])
    return dict(logo_a=a, logo_b=b, verdict=verdict)


# ------------------------------------------------------------------ LLM stubs
def rate_descriptiveness_with_llm(image_bytes: bytes, industry: str, brand_name: str | None):
    """Send the image + prompt 8.1 to a vision LLM; return a float 1-7, or None on any failure
    (the engine then uses the default 2.0 and the UI shows the manual slider)."""
    return None


def write_narrative_with_llm(result: dict, brand_name: str | None):
    """Send the JSON result + prompt 8.2 to an LLM; return markdown text, or None on failure."""
    return None
```

## Appendix C: `engine/requirements.txt`

```text
numpy>=1.26
pandas>=2.0
pillow>=10.0
opencv-python-headless>=4.8
scikit-image>=0.22
scikit-learn>=1.3
cairosvg>=2.7        # optional, only for .svg uploads
fastapi>=0.110
uvicorn>=0.29
python-multipart>=0.0.9
```

## Appendix D: `data/model_config.json`

```json
{
 "version": "1.0",
 "source": "IIMA Project Course - Logo positioning study (Nov 2026)",
 "scaling": {
  "roundness": {
   "raw": "1 - corner_share",
   "p5": 0.207305,
   "p95": 0.562999
  },
  "symmetry": {
   "raw": "symmetry_raw",
   "p5": 0.406853,
   "p95": 0.923285
  },
  "complexity": {
   "raw": "mean of z(jpeg_bpp) and z(log_parts)",
   "jpeg_bpp_mean": 1.154316,
   "jpeg_bpp_sd": 0.487727,
   "log_parts_mean": 2.180601,
   "log_parts_sd": 0.680601,
   "p5": -1.203258,
   "p95": 1.313382
  }
 },
 "drivers": {
  "approachability": {
   "roundness": 1,
   "descriptiveness": 1,
   "lightness": 1
  },
  "premiumness": {
   "roundness": -1,
   "lightness": -1,
   "vividness": -1,
   "n_colours": -1,
   "complexity": -1
  },
  "excitement": {
   "symmetry": -1,
   "vividness": 1,
   "warm_hue": 1
  }
 },
 "industries": {
  "Beauty & personal care": {
   "n_train": 38,
   "n_test": 17,
   "params": {
    "approachability": {
     "train_mean": {
      "roundness": 4.331483,
      "descriptiveness": 1.815789,
      "lightness": 28.466803
     },
     "train_sd": {
      "roundness": 1.495223,
      "descriptiveness": 1.061749,
      "lightness": 21.399389
     },
     "model_A_calibration": {
      "intercept": 4.0,
      "slope": 0.823184,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.426577,
      -1.093622,
      -0.808336,
      -0.170106,
      0.566285,
      0.843269,
      1.226708
     ],
     "model_B": {
      "intercept": 4.0,
      "weights_per_sd": {
       "roundness": 0.085034,
       "descriptiveness": 0.174301,
       "lightness": 0.452202
      },
      "alpha": 10.0
     },
     "fit": {
      "r_baseline_A": 0.530194,
      "loo_r_model_B": 0.458161
     }
    },
    "premiumness": {
     "train_mean": {
      "roundness": 4.331483,
      "lightness": 28.466803,
      "vividness": 31.74321,
      "n_colours": 2.842105,
      "complexity": 3.26088
     },
     "train_sd": {
      "roundness": 1.495223,
      "lightness": 21.399389,
      "vividness": 28.597011,
      "n_colours": 1.241758,
      "complexity": 1.484136
     },
     "model_A_calibration": {
      "intercept": 3.052632,
      "slope": 2.254622,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.127091,
      -0.670284,
      -0.323765,
      0.039998,
      0.566105,
      0.696719,
      0.933869
     ],
     "model_B": {
      "intercept": 3.052632,
      "weights_per_sd": {
       "roundness": -0.418717,
       "lightness": -0.399216,
       "vividness": -0.469081,
       "n_colours": -0.1149,
       "complexity": -0.338267
      },
      "alpha": 10.0
     },
     "fit": {
      "r_baseline_A": 0.645922,
      "loo_r_model_B": 0.519002
     }
    },
    "excitement": {
     "train_mean": {
      "symmetry": 3.261875,
      "vividness": 31.74321,
      "warm_hue": 0.088093
     },
     "train_sd": {
      "symmetry": 1.433859,
      "vividness": 28.597011,
      "warm_hue": 0.249623
     },
     "model_A_calibration": {
      "intercept": 3.131579,
      "slope": 0.066122,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.326821,
      -0.876803,
      -0.494095,
      -0.170341,
      0.232095,
      0.702823,
      2.025428
     ],
     "model_B": {
      "intercept": 3.131579,
      "weights_per_sd": {
       "symmetry": 0.044892,
       "vividness": 0.042551,
       "warm_hue": 0.016663
      },
      "alpha": 100.0
     },
     "fit": {
      "r_baseline_A": 0.034051,
      "loo_r_model_B": -0.541846
     }
    }
   },
   "attribute_percentiles": {
    "roundness": [
     1.775221,
     2.604689,
     4.017302,
     5.436365,
     6.015769
    ],
    "lightness": [
     1.083361,
     6.448363,
     22.807753,
     39.646176,
     54.050322
    ],
    "vividness": [
     0.00014,
     0.431248,
     37.449447,
     51.769798,
     74.334385
    ],
    "n_colours": [
     1.0,
     2.0,
     3.0,
     4.0,
     4.0
    ],
    "complexity": [
     1.422126,
     2.062545,
     3.641324,
     4.565948,
     5.341295
    ],
    "symmetry": [
     1.788932,
     2.086409,
     3.100146,
     5.025193,
     6.072798
    ],
    "warm_hue": [
     0.0,
     0.0,
     0.0,
     0.0,
     0.438347
    ],
    "descriptiveness": [
     1.0,
     1.0,
     1.0,
     2.0,
     3.0
    ],
    "dominance": [
     0.527907,
     0.662297,
     0.811,
     0.889254,
     0.943636
    ],
    "contrast": [
     3.893891,
     6.547028,
     12.006524,
     18.37754,
     20.508165
    ]
   }
  },
  "Beverages \u2013 non-alcoholic": {
   "n_train": 31,
   "n_test": 14,
   "params": {
    "approachability": {
     "train_mean": {
      "roundness": 4.057571,
      "descriptiveness": 2.967742,
      "lightness": 37.732208
     },
     "train_sd": {
      "roundness": 1.535365,
      "descriptiveness": 1.663007,
      "lightness": 22.178057
     },
     "model_A_calibration": {
      "intercept": 5.064516,
      "slope": 1.219773,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.367317,
      -0.67745,
      -0.31227,
      0.104161,
      0.37443,
      0.666412,
      1.556686
     ],
     "model_B": {
      "intercept": 5.064516,
      "weights_per_sd": {
       "roundness": 0.306066,
       "descriptiveness": 0.344472,
       "lightness": 0.323713
      },
      "alpha": 10.0
     },
     "fit": {
      "r_baseline_A": 0.602541,
      "loo_r_model_B": 0.42989
     }
    },
    "premiumness": {
     "train_mean": {
      "roundness": 4.057571,
      "lightness": 37.732208,
      "vividness": 44.142845,
      "n_colours": 3.129032,
      "complexity": 3.851628
     },
     "train_sd": {
      "roundness": 1.535365,
      "lightness": 22.178057,
      "vividness": 28.372431,
      "n_colours": 1.477429,
      "complexity": 1.476409
     },
     "model_A_calibration": {
      "intercept": 3.064516,
      "slope": 0.933415,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.074428,
      -0.631244,
      -0.391243,
      0.001288,
      0.279707,
      0.753754,
      1.040586
     ],
     "model_B": {
      "intercept": 3.064516,
      "weights_per_sd": {
       "roundness": -0.118449,
       "lightness": -0.122857,
       "vividness": -0.130407,
       "n_colours": -0.068756,
       "complexity": -0.090103
      },
      "alpha": 30.0
     },
     "fit": {
      "r_baseline_A": 0.495383,
      "loo_r_model_B": 0.205606
     }
    },
    "excitement": {
     "train_mean": {
      "symmetry": 3.379602,
      "vividness": 44.142845,
      "warm_hue": 0.229346
     },
     "train_sd": {
      "symmetry": 1.837248,
      "vividness": 28.372431,
      "warm_hue": 0.399382
     },
     "model_A_calibration": {
      "intercept": 4.548387,
      "slope": 0.536043,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.045931,
      -0.764054,
      -0.529314,
      0.007013,
      0.446727,
      1.04496,
      1.539066
     ],
     "model_B": {
      "intercept": 4.548387,
      "weights_per_sd": {
       "symmetry": -0.189316,
       "vividness": -0.021569,
       "warm_hue": 0.163431
      },
      "alpha": 30.0
     },
     "fit": {
      "r_baseline_A": 0.257663,
      "loo_r_model_B": -0.063404
     }
    }
   },
   "attribute_percentiles": {
    "roundness": [
     2.159331,
     2.994779,
     4.338387,
     5.419848,
     6.264128
    ],
    "lightness": [
     9.679485,
     21.848106,
     37.033474,
     48.247947,
     64.398022
    ],
    "vividness": [
     1.139223,
     22.919518,
     45.484337,
     60.914574,
     83.110381
    ],
    "n_colours": [
     1.4,
     2.0,
     3.0,
     4.0,
     5.0
    ],
    "complexity": [
     2.045692,
     3.212826,
     3.856095,
     4.505063,
     5.577564
    ],
    "symmetry": [
     1.007696,
     2.050426,
     3.219152,
     5.019794,
     6.123032
    ],
    "warm_hue": [
     0.0,
     0.0,
     0.0,
     0.856943,
     0.956296
    ],
    "descriptiveness": [
     1.0,
     2.0,
     2.0,
     4.0,
     5.0
    ],
    "dominance": [
     0.35845,
     0.50175,
     0.59955,
     0.821,
     0.91241
    ],
    "contrast": [
     2.816164,
     4.775983,
     7.214863,
     12.391678,
     17.240141
    ]
   }
  },
  "Fashion, apparel & footwear": {
   "n_train": 30,
   "n_test": 13,
   "params": {
    "approachability": {
     "train_mean": {
      "roundness": 3.539755,
      "descriptiveness": 1.4,
      "lightness": 18.013633
     },
     "train_sd": {
      "roundness": 1.753348,
      "descriptiveness": 0.813676,
      "lightness": 22.402098
     },
     "model_A_calibration": {
      "intercept": 4.1,
      "slope": 1.355406,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -0.895153,
      -0.6119,
      -0.466496,
      -0.197131,
      0.281538,
      0.734349,
      1.469216
     ],
     "model_B": {
      "intercept": 4.1,
      "weights_per_sd": {
       "roundness": 0.163639,
       "descriptiveness": 0.196919,
       "lightness": 0.574601
      },
      "alpha": 10.0
     },
     "fit": {
      "r_baseline_A": 0.526159,
      "loo_r_model_B": 0.363101
     }
    },
    "premiumness": {
     "train_mean": {
      "roundness": 3.539755,
      "lightness": 18.013633,
      "vividness": 17.490404,
      "n_colours": 2.066667,
      "complexity": 3.660382
     },
     "train_sd": {
      "roundness": 1.753348,
      "lightness": 22.402098,
      "vividness": 28.592278,
      "n_colours": 1.172481,
      "complexity": 1.552184
     },
     "model_A_calibration": {
      "intercept": 4.366667,
      "slope": 2.355173,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.037924,
      -0.807373,
      -0.262432,
      0.062487,
      0.32812,
      0.528187,
      0.692475
     ],
     "model_B": {
      "intercept": 4.366667,
      "weights_per_sd": {
       "roundness": -0.176424,
       "lightness": -0.358726,
       "vividness": -0.468861,
       "n_colours": 0.145903,
       "complexity": -0.439561
      },
      "alpha": 10.0
     },
     "fit": {
      "r_baseline_A": 0.590587,
      "loo_r_model_B": 0.527491
     }
    },
    "excitement": {
     "train_mean": {
      "symmetry": 3.984413,
      "vividness": 17.490404,
      "warm_hue": 0.126254
     },
     "train_sd": {
      "symmetry": 1.821185,
      "vividness": 28.592278,
      "warm_hue": 0.327431
     },
     "model_A_calibration": {
      "intercept": 3.833333,
      "slope": 0.35358,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -0.884381,
      -0.656157,
      -0.370492,
      -0.160114,
      0.202255,
      1.333755,
      1.924097
     ],
     "model_B": {
      "intercept": 3.833333,
      "weights_per_sd": {
       "symmetry": 0.027892,
       "vividness": 0.039461,
       "warm_hue": 0.074227
      },
      "alpha": 100.0
     },
     "fit": {
      "r_baseline_A": 0.175464,
      "loo_r_model_B": -0.372943
     }
    }
   },
   "attribute_percentiles": {
    "roundness": [
     1.838706,
     2.239824,
     3.21452,
     4.130588,
     5.649397
    ],
    "lightness": [
     0.761514,
     1.696239,
     10.628963,
     31.040252,
     60.789961
    ],
    "vividness": [
     0.000104,
     0.000266,
     1.968541,
     35.101791,
     70.803549
    ],
    "n_colours": [
     1.0,
     1.0,
     2.0,
     3.0,
     4.0
    ],
    "complexity": [
     2.138919,
     2.44039,
     3.75417,
     4.933829,
     5.695267
    ],
    "symmetry": [
     2.171294,
     2.980334,
     4.029438,
     4.899442,
     6.899278
    ],
    "warm_hue": [
     0.0,
     0.0,
     0.0,
     0.0,
     0.931691
    ],
    "descriptiveness": [
     1.0,
     1.0,
     1.0,
     1.0,
     2.8
    ],
    "dominance": [
     0.649975,
     0.753101,
     0.8883,
     0.942288,
     0.97182
    ],
    "contrast": [
     3.147493,
     9.037104,
     16.908984,
     20.2399,
     20.651827
    ]
   }
  },
  "Packaged food & snacks": {
   "n_train": 35,
   "n_test": 15,
   "params": {
    "approachability": {
     "train_mean": {
      "roundness": 4.257138,
      "descriptiveness": 2.428571,
      "lightness": 42.225468
     },
     "train_sd": {
      "roundness": 1.75915,
      "descriptiveness": 1.595687,
      "lightness": 22.954282
     },
     "model_A_calibration": {
      "intercept": 5.457143,
      "slope": 0.923406,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.50441,
      -0.676424,
      -0.473201,
      -0.057993,
      0.26642,
      0.563706,
      1.175548
     ],
     "model_B": {
      "intercept": 5.457143,
      "weights_per_sd": {
       "roundness": 0.308871,
       "descriptiveness": 0.239623,
       "lightness": 0.181236
      },
      "alpha": 10.0
     },
     "fit": {
      "r_baseline_A": 0.547995,
      "loo_r_model_B": 0.370427
     }
    },
    "premiumness": {
     "train_mean": {
      "roundness": 4.257138,
      "lightness": 42.225468,
      "vividness": 56.967632,
      "n_colours": 3.285714,
      "complexity": 3.39315
     },
     "train_sd": {
      "roundness": 1.75915,
      "lightness": 22.954282,
      "vividness": 28.837643,
      "n_colours": 1.426048,
      "complexity": 1.564241
     },
     "model_A_calibration": {
      "intercept": 3.0,
      "slope": 1.363325,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -0.757204,
      -0.561418,
      -0.2722,
      -0.013479,
      0.226769,
      0.547698,
      1.64378
     ],
     "model_B": {
      "intercept": 3.0,
      "weights_per_sd": {
       "roundness": -0.278,
       "lightness": -0.159282,
       "vividness": -0.143853,
       "n_colours": -0.095774,
       "complexity": 0.023706
      },
      "alpha": 30.0
     },
     "fit": {
      "r_baseline_A": 0.538903,
      "loo_r_model_B": 0.394893
     }
    },
    "excitement": {
     "train_mean": {
      "symmetry": 3.957408,
      "vividness": 56.967632,
      "warm_hue": 0.489056
     },
     "train_sd": {
      "symmetry": 1.847393,
      "vividness": 28.837643,
      "warm_hue": 0.462403
     },
     "model_A_calibration": {
      "intercept": 3.285714,
      "slope": 0.870237,
      "note": "score_1to7 = clip(intercept + slope*baseline, 1, 7)"
     },
     "model_A_baseline_percentiles_in_industry": [
      -1.510091,
      -0.797532,
      -0.598148,
      0.070246,
      0.531204,
      0.915664,
      1.006416
     ],
     "model_B": {
      "intercept": 3.285714,
      "weights_per_sd": {
       "symmetry": 0.008516,
       "vividness": 0.199493,
       "warm_hue": 0.265766
      },
      "alpha": 30.0
     },
     "fit": {
      "r_baseline_A": 0.424411,
      "loo_r_model_B": 0.293009
     }
    }
   },
   "attribute_percentiles": {
    "roundness": [
     1.972159,
     2.978055,
     4.189129,
     5.402617,
     6.126158
    ],
    "lightness": [
     12.315969,
     26.521446,
     44.4816,
     49.839497,
     53.452505
    ],
    "vividness": [
     2.656715,
     39.901209,
     66.465791,
     81.056177,
     89.538773
    ],
    "n_colours": [
     1.0,
     2.0,
     3.0,
     4.0,
     5.0
    ],
    "complexity": [
     1.483501,
     2.40082,
     3.790028,
     4.617738,
     5.796045
    ],
    "symmetry": [
     2.074159,
     2.822979,
     3.904614,
     6.247257,
     6.817407
    ],
    "warm_hue": [
     0.0,
     0.0,
     0.836157,
     0.961882,
     0.970737
    ],
    "descriptiveness": [
     1.0,
     1.0,
     2.0,
     3.0,
     4.1
    ],
    "dominance": [
     0.40466,
     0.509069,
     0.679373,
     0.830775,
     0.931473
    ],
    "contrast": [
     3.975634,
     4.511114,
     5.47761,
     10.578179,
     16.26734
    ]
   }
  }
 },
 "pooled_attribute_percentiles": {
  "roundness": [
   1.968909,
   2.674706,
   3.993565,
   5.258955,
   6.149345
  ],
  "lightness": [
   1.332473,
   10.773348,
   29.071918,
   47.358504,
   56.634411
  ],
  "vividness": [
   0.000173,
   1.229172,
   41.948381,
   66.209268,
   82.943351
  ],
  "n_colours": [
   1.0,
   2.0,
   3.0,
   4.0,
   5.0
  ],
  "complexity": [
   1.577941,
   2.491793,
   3.7735,
   4.754879,
   5.642203
  ],
  "symmetry": [
   1.579349,
   2.385944,
   3.495592,
   5.12901,
   6.462725
  ],
  "warm_hue": [
   0.0,
   0.0,
   0.0,
   0.813444,
   0.961371
  ],
  "descriptiveness": [
   1.0,
   1.0,
   2.0,
   3.0,
   4.0
  ],
  "dominance": [
   0.464626,
   0.5795,
   0.757861,
   0.90037,
   0.946272
  ],
  "contrast": [
   3.555304,
   4.932094,
   9.66223,
   16.855287,
   20.39821
  ]
 },
 "web_preprocessing_check": {
  "note": "Uploads are trimmed to the logo (+2% margin) and padded to max 3.5:1 aspect. Re-running all 193 study logos through this pre-processing gives scores that correlate with the study scores at r = 0.994 (approachability), 0.957 (premiumness), 0.999 (excitement); mean absolute difference 0.04 / 0.17 / 0.00 points on the 1-7 scale."
 },
 "human_validation": {
  "n_respondents": 152,
  "n_pairs": 8,
  "alignment_index": {
   "premiumness": 39.2,
   "approachability": 13.2,
   "excitement": -0.7,
   "overall": 17.2
  },
  "typical_human_index": {
   "premiumness": 39.2,
   "approachability": 14.7,
   "excitement": 11.5
  },
  "pairs_in_predicted_direction": {
   "premiumness": "8/8",
   "approachability": "5/8",
   "excitement": "2/8"
  },
  "confidence_label": {
   "premiumness": "High",
   "approachability": "Medium",
   "excitement": "Experimental"
  }
 },
 "classmate_check": {
  "n_raters": 10,
  "n_logos": 20,
  "r_ai_vs_humans": {
   "approachability": 0.74,
   "premiumness": 0.8,
   "excitement": 0.69
  }
 }
}
```

## Appendix E: `data/reference_brands.csv`

```csv
brand_id,brand,industry,split,roundness,lightness,vividness,hue,n_colours,dominance,contrast,complexity,symmetry,descriptiveness,main_rgb,on_box,scoreA_approachability,scoreA_premiumness,scoreA_excitement,ai_rater_approachability,ai_rater_premiumness,ai_rater_excitement
4,7UP,Beverages – non-alcoholic,test,7.0,46.853,86.625,33.355,2,0.526,5.023,1.3,1.0,2.0,#df0523,False,5.774,2.816,5.373,,,
5,A and W Root Beer,Beverages – non-alcoholic,test,4.338,19.643,32.483,55.011,3,0.489,13.29,5.382,3.231,5.0,#4f2305,False,5.304,3.082,4.833,,,
7,Abercrombie & Fitch,"Fashion, apparel & footwear",test,2.9,3.227,0.0,,3,0.795,19.599,3.757,3.725,1.0,#0c0c0c,False,3.415,4.733,3.733,,,
11,Adidas,"Fashion, apparel & footwear",train,7.0,6.388,2.023,,1,0.923,18.398,4.238,6.871,1.0,#141417,False,4.535,4.19,3.537,4.0,4.0,5.0
13,Aéropostale,"Fashion, apparel & footwear",test,2.125,45.713,62.345,20.723,1,0.9,5.236,6.262,4.25,1.0,#c7344b,False,4.072,3.064,4.27,,,
23,Always,Beauty & personal care,test,5.76,40.797,41.754,274.468,2,0.875,6.272,3.96,2.754,2.0,#1c62a4,False,4.468,2.298,3.139,,,
29,American Eagle,"Fashion, apparel & footwear",train,1.029,11.037,1.975,,1,0.888,16.756,4.81,4.704,3.0,#201d1e,False,4.201,5.523,3.677,4.0,4.0,4.0
36,Ann Taylor,"Fashion, apparel & footwear",train,1.741,10.629,1.789,,3,0.662,16.909,2.847,2.205,1.0,#1f1c1d,False,3.265,5.136,3.838,4.0,6.0,2.0
40,Aquafina,Beverages – non-alcoholic,test,3.37,40.829,53.579,281.604,1,0.965,6.265,3.14,5.115,4.0,#0160b7,True,5.192,3.419,4.336,,,
42,Arizona Beverage,Beverages – non-alcoholic,train,2.093,69.572,40.005,178.485,3,0.617,2.326,6.853,5.457,2.0,#3dbda7,False,4.891,2.699,4.218,6.0,2.0,5.0
44,Armani,"Fashion, apparel & footwear",test,2.562,1.43,0.0,,2,0.855,20.355,5.355,6.253,1.0,#050505,False,3.292,4.779,3.569,,,
49,Aussie Conditioner,Beauty & personal care,test,3.959,40.084,51.492,310.748,1,0.941,6.441,2.681,5.95,2.0,#734c9f,True,4.128,3.454,3.098,,,
51,Aveda,Beauty & personal care,test,2.336,2.592,0.546,,3,0.821,19.86,2.007,2.64,1.0,#0a090a,False,3.091,5.015,3.109,,,
52,AVEENO,Beauty & personal care,train,2.218,0.81,0.0,,3,0.708,20.63,3.968,3.211,2.0,#030303,False,3.305,4.501,3.1,4.0,5.0,2.0
54,AVON,Beauty & personal care,train,2.675,51.303,80.314,352.558,1,0.992,4.281,2.818,6.23,1.0,#e8108e,True,3.778,3.109,3.163,4.0,4.0,4.0
55,AXE,Beauty & personal care,train,4.886,7.072,1.301,,3,0.891,18.157,4.32,4.673,1.0,#171516,False,3.617,3.437,3.079,2.0,3.0,6.0
57,Baby Phat,"Fashion, apparel & footwear",train,2.329,72.764,0.004,,3,0.601,2.108,2.24,1.011,1.0,#b3b3b3,False,4.67,3.885,3.908,3.0,5.0,5.0
60,Banana Republic,"Fashion, apparel & footwear",train,4.13,7.338,1.212,,4,0.631,18.065,4.062,2.343,1.0,#181616,False,3.815,3.802,3.827,4.0,6.0,2.0
61,Band Aid,Beauty & personal care,test,3.223,51.598,83.388,34.651,2,0.776,4.237,5.839,5.08,2.0,#ea302e,False,4.141,1.608,3.221,,,
63,Banquet,Packaged food & snacks,train,4.208,44.747,78.679,34.363,5,0.439,5.424,3.654,1.974,2.0,#cf1f23,False,5.4,2.399,4.113,6.0,3.0,4.0
65,Bath & Body Works,Beauty & personal care,train,5.538,51.986,81.298,354.778,1,0.922,4.179,4.314,5.182,2.0,#ed0a8b,False,4.571,1.761,3.183,5.0,3.0,5.0
73,Bertolli,Packaged food & snacks,test,1.884,47.359,90.234,35.894,2,0.838,4.932,5.001,6.816,1.0,#e2031a,False,4.835,2.958,3.473,,,
77,Betty Crocker,Packaged food & snacks,train,2.208,48.283,81.112,28.694,4,0.692,4.77,3.692,2.529,6.0,#e11a36,False,5.869,2.829,4.031,6.0,3.0,3.0
95,Breyers Ice Cream,Packaged food & snacks,train,5.785,11.464,1.229,,3,0.592,16.595,2.975,2.118,3.0,#201e1f,False,5.422,3.783,2.707,5.0,5.0,3.0
104,Butterball,Packaged food & snacks,train,6.001,91.603,90.171,97.492,4,0.644,1.238,1.816,7.0,2.0,#feea0d,False,6.342,1.968,3.259,6.0,2.0,3.0
107,Campbell,Packaged food & snacks,test,2.715,41.118,77.018,35.404,3,0.728,6.2,3.825,6.828,1.0,#c1151a,False,4.897,3.042,3.337,,,
108,Canada Dry,Beverages – non-alcoholic,train,2.036,38.056,47.192,147.163,4,0.685,6.944,3.308,6.344,2.0,#05682e,True,4.299,3.246,4.177,4.0,4.0,4.0
112,Caress,Beauty & personal care,test,6.296,1.567,0.0,,2,0.888,20.296,3.173,2.534,1.0,#060606,False,3.805,3.86,3.111,,,
115,Carters,"Fashion, apparel & footwear",test,4.725,63.32,44.025,254.022,1,0.961,2.84,4.78,3.067,1.0,#08a3e4,False,5.097,2.747,3.957,,,
120,Chanel,"Fashion, apparel & footwear",train,3.583,4.81,8.362,,1,0.907,18.979,2.273,6.462,1.0,#021409,False,3.623,5.633,3.59,2.0,7.0,3.0
122,Charmin,Beauty & personal care,train,5.854,22.53,42.685,295.684,4,0.639,12.118,3.21,1.0,2.0,#272f70,False,4.251,2.141,3.167,6.0,1.0,4.0
125,Cheerios,Packaged food & snacks,train,6.084,0.299,0.0,,1,0.908,20.862,4.318,3.193,4.0,#010101,False,5.518,4.029,2.526,5.0,3.0,2.0
127,Cheetos,Packaged food & snacks,train,7.0,93.552,78.29,102.294,4,0.447,1.177,1.0,3.935,2.0,#f8f24c,False,6.543,2.044,3.581,5.0,1.0,6.0
128,Cherry Coke,Beverages – non-alcoholic,train,2.666,26.619,52.702,33.483,1,0.93,10.544,4.023,3.151,5.0,#7e1315,True,4.989,3.518,4.951,5.0,3.0,5.0
132,Chicos,"Fashion, apparel & footwear",train,4.761,1.766,0.0,,4,0.822,20.21,2.492,4.164,1.0,#060606,False,3.865,4.246,3.704,5.0,3.0,3.0
133,Children's Place,"Fashion, apparel & footwear",train,2.163,67.138,44.186,251.638,2,0.917,2.511,6.42,2.461,3.0,#18aeee,False,5.624,2.453,3.997,6.0,2.0,3.0
141,Claires,"Fashion, apparel & footwear",train,7.0,33.847,56.581,306.354,1,0.957,8.117,4.897,4.476,1.0,#5a3e99,False,5.089,2.513,3.917,6.0,2.0,4.0
142,Clairol,Beauty & personal care,train,3.356,9.274,0.167,,3,0.588,17.4,1.471,1.963,1.0,#1a1a1a,False,3.364,4.736,3.119,4.0,5.0,2.0
144,Clean & Clear,Beauty & personal care,test,6.732,13.38,76.829,306.905,1,0.943,15.848,4.106,6.335,2.0,#13017c,False,4.295,2.348,3.111,,,
145,Clinique,Beauty & personal care,test,4.106,0.458,0.0,,2,0.853,20.789,3.577,6.368,1.0,#020202,True,3.389,4.421,3.052,,,
150,Coach,"Fashion, apparel & footwear",test,3.397,1.627,0.0,,4,0.785,20.27,1.954,4.156,2.0,#060606,False,4.066,4.779,3.705,,,
151,Coca-Cola,Beverages – non-alcoholic,train,2.995,48.818,85.077,33.67,4,0.809,4.679,3.006,2.558,2.0,#e31d28,False,4.75,2.828,5.213,6.0,4.0,5.0
152,Coca-Cola Diet,Beverages – non-alcoholic,train,5.288,84.483,1.125,,2,0.829,1.5,2.15,1.064,2.0,#d2d3d5,True,6.011,3.162,4.4,5.0,3.0,4.0
153,Coca-Cola Zero,Beverages – non-alcoholic,test,3.148,0.495,0.129,,3,0.821,20.772,3.628,2.392,2.0,#020202,True,3.904,3.823,4.265,,,
154,Colgate,Beauty & personal care,test,3.787,50.326,87.151,32.2,2,0.887,4.433,6.828,3.185,1.0,#ec192d,True,3.97,1.105,3.252,,,
160,Converse,"Fashion, apparel & footwear",train,2.019,0.876,0.0,,3,0.865,20.601,2.983,4.221,1.0,#030303,False,3.14,5.254,3.7,5.0,3.0,5.0
166,CoverGirl,Beauty & personal care,test,1.0,1.005,0.0,,4,0.521,20.543,3.871,1.778,1.0,#040404,False,2.826,4.531,3.122,,,
170,Crest,Beauty & personal care,train,5.095,55.426,37.769,256.809,4,0.587,3.704,1.0,3.558,1.0,#2b8cc4,False,4.275,2.426,3.124,4.0,2.0,3.0
173,Crystal Light,Beverages – non-alcoholic,train,4.52,24.237,27.805,293.938,3,0.76,11.446,2.527,1.0,1.0,#333660,False,4.459,3.413,4.574,5.0,4.0,3.0
179,Dannon,Packaged food & snacks,train,4.338,26.429,39.219,288.286,4,0.725,10.613,3.916,5.123,1.0,#233c78,False,4.984,3.115,2.617,6.0,3.0,3.0
180,Dasani Water,Beverages – non-alcoholic,train,3.224,29.072,54.623,292.346,1,0.956,9.662,4.051,2.252,3.0,#1c3e94,False,4.693,3.414,4.621,4.0,5.0,2.0
184,Degree,Beauty & personal care,train,5.186,1.607,0.0,,2,0.908,20.278,3.942,3.46,2.0,#060606,False,3.86,3.96,3.096,3.0,2.0,5.0
185,Del Monte,Packaged food & snacks,test,4.984,50.088,89.169,35.453,5,0.406,4.471,4.12,7.0,2.0,#ea1c22,False,5.607,2.035,3.432,,,
190,Dial Soap,Beauty & personal care,train,7.0,59.976,34.651,274.031,4,0.342,3.172,2.012,2.696,2.0,#6a92cd,False,4.941,1.497,3.135,4.0,2.0,3.0
192,Diet Mountain Dew,Beverages – non-alcoholic,test,3.526,54.46,76.938,30.883,4,0.394,3.831,4.265,1.565,1.0,#ef4042,False,4.749,2.61,5.252,,,
193,Diet Pepsi,Beverages – non-alcoholic,test,5.42,69.519,2.21,,2,0.909,2.33,3.213,1.0,1.0,#a9aaae,True,5.527,3.131,4.413,,,
194,Digiorno,Packaged food & snacks,train,3.095,39.984,82.072,38.166,1,0.928,6.467,3.855,6.77,1.0,#c0020a,False,4.948,3.326,3.404,3.0,5.0,3.0
202,Dolce & Gabbana,"Fashion, apparel & footwear",train,2.821,0.978,0.0,,2,0.887,20.555,2.283,2.893,1.0,#040404,False,3.349,5.651,3.786,2.0,7.0,4.0
203,Dole,Packaged food & snacks,train,5.242,50.757,89.507,35.25,3,0.666,4.365,2.494,4.802,3.0,#ed1e24,False,5.854,2.65,3.78,6.0,2.0,5.0
205,Doritos,Packaged food & snacks,test,4.554,1.816,2.661,,5,0.612,20.188,2.685,2.898,3.0,#0d0507,False,5.077,3.743,2.599,,,
206,Dove (Personal Care),Beauty & personal care,train,7.0,25.005,43.406,288.601,3,0.555,11.149,1.497,2.02,4.0,#16387a,False,5.01,2.616,3.152,6.0,5.0,2.0
209,Dr Pepper,Beverages – non-alcoholic,test,6.336,37.033,60.915,18.975,4,0.568,7.215,3.534,3.488,2.0,#ab173b,False,5.419,2.613,4.924,,,
210,Dr Pepper Diet,Beverages – non-alcoholic,test,4.968,26.05,55.174,32.477,5,0.325,10.756,3.505,3.955,2.0,#7f0913,False,4.855,2.787,4.886,,,
214,Eddie Bauer,"Fashion, apparel & footwear",train,2.724,10.773,1.969,,4,0.812,16.855,4.607,2.082,1.0,#201c1d,False,3.522,3.93,3.847,5.0,5.0,3.0
217,Enfamil,Packaged food & snacks,train,3.707,23.838,41.948,291.674,4,0.693,11.601,3.618,6.279,1.0,#203474,False,4.839,3.27,2.463,5.0,5.0,2.0
222,Estee Lauder,Beauty & personal care,test,2.204,1.201,0.741,,4,0.685,20.456,3.417,5.819,1.0,#050405,False,3.049,4.29,3.061,,,
230,Fanta,Beverages – non-alcoholic,test,7.0,18.604,32.13,284.137,2,0.495,13.717,3.447,5.18,4.0,#0c2c5b,False,5.745,3.141,4.195,,,
237,Folgers Coffee,Beverages – non-alcoholic,train,5.587,39.698,65.993,25.103,5,0.522,6.535,4.033,5.605,2.0,#b71b34,False,5.269,2.459,4.773,5.0,3.0,4.0
239,Foot Locker,"Fashion, apparel & footwear",train,3.109,50.67,86.223,30.867,2,0.467,4.379,4.621,4.864,4.0,#ed1a32,False,6.091,2.399,4.354,6.0,2.0,5.0
241,Forever 21,"Fashion, apparel & footwear",train,2.192,14.513,0.807,,3,0.85,15.396,2.208,3.094,1.0,#262425,False,3.46,5.143,3.777,5.0,3.0,3.0
245,Fresca,Beverages – non-alcoholic,train,3.533,21.848,0.046,,5,0.542,12.392,3.774,1.0,5.0,#343434,False,5.131,3.326,4.399,5.0,5.0,4.0
248,Frito Lay,Packaged food & snacks,test,3.154,45.302,80.139,32.771,3,0.692,5.315,4.167,4.102,2.0,#d41927,False,5.223,2.835,3.789,,,
252,GAP,"Fashion, apparel & footwear",test,3.389,17.702,36.831,286.557,1,0.987,14.088,3.754,4.372,1.0,#002a5f,True,3.833,4.495,3.843,,,
253,GAP Baby,"Fashion, apparel & footwear",train,2.562,28.233,33.372,279.22,1,0.955,9.957,1.506,7.0,2.0,#1d4375,False,4.387,5.235,3.658,5.0,4.0,2.0
255,Garnier Fructis,Beauty & personal care,train,4.619,19.66,12.883,156.572,3,0.744,13.282,5.153,3.01,5.0,#1f3428,False,4.763,2.817,3.113,4.0,3.0,3.0
257,Gatorade,Beverages – non-alcoholic,train,3.475,38.705,40.023,154.836,5,0.268,6.779,3.926,1.373,2.0,#0b693e,False,4.692,2.908,4.615,3.0,2.0,7.0
261,General Mills,Packaged food & snacks,train,2.686,36.475,50.045,282.899,4,0.81,7.364,5.086,1.0,5.0,#0d55a5,False,5.601,2.946,3.374,7.0,3.0,3.0
262,Gerber,Packaged food & snacks,train,2.972,27.379,35.653,277.937,3,0.524,10.264,4.477,3.496,6.0,#0a4177,False,5.722,3.443,2.837,7.0,3.0,2.0
265,Gillette,Beauty & personal care,train,3.538,0.304,0.0,,1,0.964,20.859,4.661,5.154,1.0,#010101,False,3.282,4.63,3.07,2.0,3.0,5.0
274,Great Value,Packaged food & snacks,train,6.064,21.101,53.798,299.902,4,0.714,12.693,2.107,2.765,2.0,#252879,False,5.407,3.088,3.134,6.0,1.0,2.0
277,Gucci,"Fashion, apparel & footwear",train,6.996,1.133,0.047,,2,0.916,20.486,2.18,4.831,1.0,#040404,False,4.428,4.556,3.661,2.0,7.0,3.0
280,Gymboree,"Fashion, apparel & footwear",train,4.091,70.147,76.44,66.93,1,0.943,2.285,5.708,4.934,1.0,#f7941d,False,5.071,1.958,4.314,7.0,2.0,4.0
281,H&M,"Fashion, apparel & footwear",train,6.244,42.881,81.314,34.112,1,0.955,5.809,2.389,2.185,1.0,#cc081d,False,5.076,2.88,4.514,5.0,3.0,6.0
290,Head & Shoulders,Beauty & personal care,test,4.692,35.664,52.047,285.545,4,0.698,7.589,5.512,1.219,3.0,#1552a5,False,4.464,1.368,3.171,,,
291,Healthy Choice,Packaged food & snacks,train,5.59,51.701,56.204,148.137,1,0.976,4.22,3.755,2.813,5.0,#168e46,True,6.313,3.062,3.151,6.0,3.0,2.0
294,Heinz,Packaged food & snacks,test,6.041,48.362,95.919,40.324,1,0.954,4.756,2.277,6.292,2.0,#e60c01,False,5.769,2.914,3.622,,,
296,Herbal Essence,Beauty & personal care,train,3.446,71.758,0.599,,3,0.494,2.174,5.207,1.0,3.0,#b0b0af,False,4.699,2.25,3.135,4.0,3.0,3.0
298,Hershey,Packaged food & snacks,train,3.58,11.289,20.368,19.19,1,0.939,16.662,5.785,4.872,2.0,#371216,False,4.841,3.839,3.006,4.0,4.0,2.0
302,Hollister,"Fashion, apparel & footwear",train,1.915,16.691,19.655,288.849,1,0.98,14.506,5.644,4.952,2.0,#222844,True,3.988,4.622,3.734,5.0,4.0,4.0
306,Hostess,Packaged food & snacks,test,4.937,21.641,54.026,298.449,2,0.599,12.474,5.473,3.493,1.0,#202a7c,False,5.025,3.05,3.022,,,
307,Hot Topic,"Fashion, apparel & footwear",train,3.952,0.197,0.0,,2,0.919,20.909,6.473,3.706,1.0,#010101,False,3.625,4.092,3.734,3.0,2.0,6.0
308,Hot/Lean Pockets,Packaged food & snacks,test,1.585,33.325,33.907,158.504,3,0.852,8.275,4.718,6.55,4.0,#075a3a,False,5.173,3.562,2.34,,,
312,Huggies,Beauty & personal care,train,2.428,36.337,48.665,281.505,3,0.841,7.402,4.984,2.851,2.0,#0655a3,False,3.799,2.613,3.143,6.0,1.0,4.0
314,Hunts,Packaged food & snacks,train,4.149,39.173,66.209,30.38,5,0.561,6.664,1.394,6.586,5.0,#b32029,False,5.893,2.986,3.25,5.0,3.0,3.0
329,Irish Spring,Beauty & personal care,train,5.615,23.239,39.014,140.463,4,0.797,11.836,1.724,1.756,3.0,#05410e,False,4.474,2.708,3.153,3.0,2.0,4.0
332,Ivory,Beauty & personal care,train,5.675,27.888,55.279,291.139,5,0.476,10.08,3.569,3.1,3.0,#083c92,False,4.545,1.411,3.144,5.0,2.0,2.0
337,JCrew,"Fashion, apparel & footwear",train,4.131,5.139,0.0,,4,0.691,18.855,1.605,1.115,1.0,#111111,False,3.771,4.614,3.901,4.0,5.0,2.0
339,Jello,Packaged food & snacks,train,6.629,50.599,86.242,34.341,5,0.611,4.39,1.0,2.63,1.0,#ea2429,False,5.709,2.345,4.086,7.0,1.0,6.0
341,Jergens,Beauty & personal care,train,3.954,6.868,0.01,,3,0.792,18.228,3.641,1.893,1.0,#151515,False,3.443,3.949,3.12,4.0,6.0,2.0
345,Johnson & Johnson,Beauty & personal care,train,1.0,45.611,87.675,40.268,4,0.81,5.256,4.015,2.509,1.0,#d51b08,False,3.398,2.165,3.266,5.0,3.0,1.0
348,Juicy Juice,Beverages – non-alcoholic,test,4.582,28.57,22.92,153.3,5,0.5,9.838,5.451,3.653,6.0,#244b33,False,5.777,2.779,4.286,,,
351,Kelloggs,Packaged food & snacks,train,4.437,45.115,73.022,24.799,1,0.937,5.352,4.152,2.996,1.0,#d01d3c,False,5.252,3.091,3.859,6.0,3.0,4.0
356,Kleenex,Beauty & personal care,train,4.467,38.711,49.227,281.558,2,0.905,6.777,1.063,3.248,1.0,#155baa,False,3.945,3.494,3.137,5.0,1.0,3.0
360,KoolAid,Beverages – non-alcoholic,train,5.561,37.762,47.613,279.705,2,0.845,7.02,3.528,1.687,1.0,#0659a5,False,4.982,3.042,4.632,7.0,1.0,6.0
361,Kotex,Beauty & personal care,train,5.836,13.723,3.578,,3,0.805,15.713,1.571,2.151,1.0,#262226,False,3.876,3.81,3.119,4.0,3.0,2.0
362,Kraft,Packaged food & snacks,test,5.451,52.918,78.381,27.11,2,0.681,4.044,4.021,6.463,1.0,#ee3346,False,5.534,2.622,3.379,,,
366,Lancome,Beauty & personal care,train,4.017,6.029,0.317,,3,0.607,18.527,1.794,3.791,1.0,#141314,False,3.444,4.504,3.091,3.0,7.0,2.0
368,Lane Bryant,"Fashion, apparel & footwear",test,2.288,3.328,0.0,,3,0.722,19.559,5.935,2.279,1.0,#0c0c0c,False,3.259,4.235,3.826,,,
370,Lays Chips,Packaged food & snacks,train,6.646,47.777,85.366,35.219,5,0.297,4.858,1.836,5.36,4.0,#df1c22,False,6.253,2.239,3.651,6.0,2.0,5.0
372,Lean Cuisine,Packaged food & snacks,train,1.982,58.265,75.894,43.302,3,0.77,3.362,2.668,2.876,4.0,#f05b32,False,5.577,3.164,3.962,5.0,5.0,2.0
375,Levis,"Fashion, apparel & footwear",train,4.104,41.805,72.918,27.576,1,0.98,6.045,2.129,6.906,3.0,#c41230,False,5.614,3.695,4.16,5.0,3.0,4.0
382,Lipton,Beverages – non-alcoholic,train,4.808,93.835,82.566,100.561,4,0.391,1.168,1.502,6.048,3.0,#fdf23f,False,6.3,2.435,4.712,6.0,3.0,4.0
383,Listerine,Beauty & personal care,train,2.2,12.061,2.134,,1,0.934,16.366,5.649,5.264,1.0,#231f20,False,3.188,4.451,3.07,2.0,2.0,4.0
386,Loreal,Beauty & personal care,test,2.174,19.484,1.797,,3,0.826,13.355,3.955,2.43,1.0,#322e30,False,3.278,4.096,3.114,,,
388,Louis Vuitton,"Fashion, apparel & footwear",train,4.567,0.568,0.0,,1,0.942,20.739,3.728,3.79,1.0,#020202,False,3.791,5.154,3.728,1.0,7.0,3.0
390,Luvs,Beauty & personal care,train,5.648,72.475,62.527,123.223,5,0.345,2.127,3.089,2.022,2.0,#90c04c,False,4.854,1.0,3.192,6.0,1.0,5.0
392,M&M,Packaged food & snacks,test,5.074,22.155,31.106,55.04,2,0.722,12.269,6.444,3.874,2.0,#55290f,False,5.248,3.07,3.357,,,
394,Marie Callender,Packaged food & snacks,train,1.0,47.49,53.344,149.142,5,0.39,4.907,2.37,5.096,2.0,#068240,False,4.875,3.327,2.764,5.0,5.0,2.0
397,Mary Kay,Beauty & personal care,test,1.383,22.153,1.017,,3,0.854,12.269,4.875,2.208,1.0,#363535,False,3.167,4.012,3.116,,,
400,Maxwell House,Beverages – non-alcoholic,test,4.276,54.958,42.092,261.17,4,0.548,3.765,3.723,6.573,4.0,#1a8bcb,False,5.691,2.813,4.122,,,
401,Maybelline,Beauty & personal care,test,1.0,8.726,0.672,,4,0.492,17.592,3.026,2.239,1.0,#181919,False,2.925,4.614,3.116,,,
419,Minute Maid,Beverages – non-alcoholic,train,1.734,8.393,0.109,,2,0.868,17.707,5.634,5.238,2.0,#181818,True,3.675,3.801,3.988,5.0,5.0,3.0
423,Monster Energy Drink,Beverages – non-alcoholic,train,2.143,0.664,1.16,,2,0.866,20.696,3.844,4.274,1.0,#050203,True,3.397,4.036,4.088,2.0,3.0,7.0
428,Mountain Dew,Beverages – non-alcoholic,train,2.755,48.248,85.672,31.609,5,0.337,4.776,5.492,1.019,1.0,#e40f2b,False,4.431,2.417,5.361,4.0,2.0,7.0
433,Mug Root Beer,Beverages – non-alcoholic,train,2.509,44.348,75.458,34.656,5,0.235,5.504,4.863,6.326,6.0,#ca2625,False,5.517,2.627,4.788,6.0,2.0,5.0
435,Nabisco,Packaged food & snacks,train,1.07,0.768,0.0,,1,0.931,20.649,1.793,1.637,1.0,#030303,False,4.068,5.241,2.77,3.0,4.0,2.0
443,Nestea,Beverages – non-alcoholic,train,3.447,35.9,48.77,286.417,5,0.505,7.523,2.032,2.586,5.0,#2752a0,False,5.366,3.117,4.552,6.0,3.0,4.0
444,Nestle,Packaged food & snacks,train,4.818,34.81,43.7,279.708,3,0.89,7.833,6.356,3.599,2.0,#105297,False,5.373,2.665,2.902,6.0,3.0,2.0
446,Neutrogena,Beauty & personal care,train,2.996,0.367,0.0,,2,0.811,20.831,4.859,5.724,1.0,#010101,True,3.184,4.368,3.061,3.0,4.0,2.0
447,New Balance,"Fashion, apparel & footwear",test,4.741,48.306,81.943,28.99,1,0.932,4.766,4.985,3.311,1.0,#e21735,False,4.798,2.372,4.433,,,
452,Nike,"Fashion, apparel & footwear",train,2.816,0.399,0.0,,1,0.947,20.816,2.509,2.168,1.0,#010101,False,3.336,5.998,3.833,4.0,5.0,7.0
457,Nivea,Beauty & personal care,test,1.966,23.391,58.232,298.689,1,0.987,11.776,1.0,7.0,1.0,#222d86,False,3.29,4.811,3.087,,,
461,Noxzema,Beauty & personal care,train,2.953,19.506,49.803,298.279,4,0.705,13.345,1.385,6.155,1.0,#1e2670,False,3.421,3.522,3.093,4.0,3.0,2.0
466,Ocean Spray,Beverages – non-alcoholic,train,3.994,31.965,45.272,282.658,2,0.734,8.699,4.993,6.173,3.0,#0b4a91,False,4.95,3.112,4.181,6.0,3.0,4.0
468,Oil of Olay,Beauty & personal care,train,1.648,11.152,2.018,,2,0.861,16.713,5.854,1.0,1.0,#211d1e,False,3.075,4.213,3.136,3.0,6.0,2.0
469,Old Navy,"Fashion, apparel & footwear",test,3.733,25.604,29.346,275.569,1,0.983,10.921,3.238,6.917,1.0,#163e69,False,4.081,4.516,3.647,,,
470,Old Spice,Beauty & personal care,train,4.357,37.69,70.593,34.741,4,0.833,7.041,4.399,1.858,4.0,#b0161b,False,4.687,1.472,3.261,3.0,3.0,4.0
475,Oreos,Packaged food & snacks,train,7.0,31.426,50.764,293.987,4,0.493,8.872,3.177,1.0,3.0,#334393,False,5.902,2.663,3.381,6.0,2.0,4.0
476,Oscar Mayer,Packaged food & snacks,train,5.2,50.764,89.827,35.601,2,0.58,4.364,4.026,3.061,1.0,#ed1e23,False,5.461,2.577,4.058,7.0,1.0,5.0
477,OshKosh,"Fashion, apparel & footwear",train,4.842,16.202,30.369,282.252,1,0.91,14.706,5.617,4.002,1.0,#022853,False,4.177,3.677,3.84,7.0,2.0,4.0
482,Pac Sun (Pacific Sunwear),"Fashion, apparel & footwear",train,5.851,12.239,2.097,,1,0.974,16.297,4.173,6.237,1.0,#231f20,False,4.357,4.393,3.579,4.0,3.0,4.0
485,Pampers,Beauty & personal care,train,5.19,62.565,37.449,191.967,2,0.696,2.911,4.185,3.365,3.0,#06a9a4,False,4.901,2.01,3.127,6.0,1.0,5.0
489,Pantene,Beauty & personal care,test,2.872,1.852,0.0,,4,0.538,20.173,4.471,1.897,4.0,#070707,False,3.955,3.766,3.12,,,
493,PayLess,"Fashion, apparel & footwear",test,4.031,64.833,56.637,63.352,4,0.685,2.704,3.352,3.224,3.0,#dd8a41,False,6.059,1.922,4.349,,,
497,Pepsi,Beverages – non-alcoholic,train,6.677,49.759,80.101,31.261,2,0.507,4.523,4.505,1.0,1.0,#e32934,False,5.497,2.468,5.327,6.0,3.0,5.0
498,Perdue Chicken,Packaged food & snacks,train,2.997,47.225,42.992,267.615,2,0.842,4.954,5.899,6.475,1.0,#0675b8,False,5.028,3.077,2.443,5.0,3.0,3.0
504,Pillsbury,Packaged food & snacks,train,4.17,34.708,66.722,292.588,1,0.956,7.862,2.269,7.0,1.0,#114ab6,False,5.066,3.643,2.599,6.0,3.0,2.0
513,Playtex,Beauty & personal care,train,4.881,39.209,48.115,279.12,1,0.955,6.653,4.265,3.018,1.0,#075daa,False,4.028,2.766,3.14,5.0,2.0,2.0
515,Poland Spring,Beverages – non-alcoholic,train,3.742,33.183,38.563,149.051,3,0.762,8.319,4.911,6.439,6.0,#105a2d,False,5.639,3.06,4.113,5.0,4.0,2.0
516,Polo,"Fashion, apparel & footwear",train,2.584,1.915,0.0,,3,0.817,20.146,5.161,3.605,1.0,#070707,False,3.307,4.42,3.74,3.0,7.0,4.0
520,Post Cereal,Packaged food & snacks,train,5.259,49.093,78.518,33.396,5,0.372,4.633,2.988,6.152,1.0,#de2e2f,False,5.449,2.302,3.452,6.0,2.0,4.0
522,Powerade,Beverages – non-alcoholic,train,2.185,7.104,3.131,,2,0.6,18.146,3.981,2.386,1.0,#1a1512,True,3.526,3.946,4.284,3.0,3.0,6.0
523,Prada,"Fashion, apparel & footwear",train,1.82,7.782,3.369,,3,0.835,17.914,1.178,4.106,1.0,#1b1613,False,3.228,5.655,3.722,2.0,7.0,2.0
524,Prego,Packaged food & snacks,train,4.144,15.932,1.029,,3,0.678,14.818,4.563,2.528,1.0,#272829,False,4.809,3.71,2.641,4.0,5.0,2.0
529,ProActiv,Beauty & personal care,train,5.74,36.888,1.472,,1,0.944,7.253,4.755,3.073,1.0,#555759,False,4.156,3.143,3.103,3.0,3.0,3.0
530,Propel Fitness Water,Beverages – non-alcoholic,train,2.62,49.284,83.985,291.61,4,0.758,4.599,6.098,2.861,5.0,#136cfc,False,5.392,2.486,4.747,4.0,2.0,5.0
536,Quaker Oats,Packaged food & snacks,test,2.868,14.684,18.328,283.815,5,0.327,15.326,4.872,2.852,2.0,#1a243e,False,4.762,3.322,2.764,,,
540,Ragu,Packaged food & snacks,train,2.646,80.299,59.166,91.703,5,0.378,1.688,1.0,4.808,1.0,#e4c554,False,5.41,2.866,3.336,5.0,3.0,3.0
541,Ralph Lauren,"Fashion, apparel & footwear",train,1.0,1.316,0.0,,4,0.585,20.405,4.971,1.144,1.0,#050505,False,2.887,4.514,3.9,3.0,7.0,3.0
544,Red Bull,Beverages – non-alcoholic,test,4.917,56.717,83.474,29.185,2,0.693,3.546,4.103,5.02,2.0,#ff3946,False,5.404,2.652,4.952,,,
547,Reebok,"Fashion, apparel & footwear",test,3.331,0.733,0.265,,2,0.647,20.665,2.521,3.775,1.0,#030303,False,3.475,5.443,3.73,,,
549,Revlon,Beauty & personal care,train,4.359,1.397,0.0,,2,0.847,20.37,1.39,3.622,1.0,#050505,False,3.447,4.99,3.094,3.0,6.0,2.0
563,Sara Lee,Packaged food & snacks,train,6.507,50.467,99.532,39.897,3,0.464,4.411,3.144,3.591,1.0,#f10502,False,5.686,2.249,4.082,5.0,4.0,3.0
564,1Scott Tissue,Beauty & personal care,train,6.211,44.309,46.63,273.799,4,0.599,5.51,2.301,3.677,2.0,#046cb6,False,4.596,1.788,3.129,4.0,1.0,3.0
568,Secret,Beauty & personal care,train,4.037,56.306,42.691,259.261,4,0.554,3.593,1.0,4.97,3.0,#0d8fd0,False,4.609,2.649,3.106,5.0,3.0,3.0
569,Sephora,Beauty & personal care,train,2.535,1.422,0.0,,4,0.809,20.359,2.073,3.463,1.0,#050505,False,3.113,4.605,3.096,3.0,7.0,2.0
577,Sierra Mist,Beverages – non-alcoholic,train,5.305,40.61,35.004,164.598,5,0.523,6.316,4.245,3.219,5.0,#0c6d50,False,5.945,2.663,4.404,6.0,3.0,4.0
580,Slim Fast,Packaged food & snacks,test,6.016,47.593,80.888,29.731,1,0.924,4.89,5.512,2.085,3.0,#de1a32,False,5.947,2.505,4.102,,,
584,Snapple,Beverages – non-alcoholic,train,6.019,30.007,44.491,286.896,3,0.537,9.342,3.856,3.121,3.0,#1f4489,False,5.45,2.905,4.473,7.0,2.0,5.0
585,Snickers,Packaged food & snacks,train,2.031,26.8,54.563,294.143,3,0.706,10.475,7.0,5.139,1.0,#1e388d,False,4.585,2.977,2.769,5.0,2.0,5.0
587,Sobe,Beverages – non-alcoholic,test,5.757,2.082,0.32,,4,0.549,20.075,4.027,2.05,1.0,#070807,False,4.38,3.314,4.299,,,
598,Sprite,Beverages – non-alcoholic,train,5.079,34.117,48.469,285.7,5,0.423,8.036,1.005,1.323,4.0,#1d4e9b,False,5.521,3.066,4.673,6.0,3.0,5.0
599,St. Ives,Beauty & personal care,train,5.334,31.538,43.469,280.856,2,0.819,8.836,3.494,2.01,3.0,#044a8e,False,4.529,2.736,3.152,4.0,3.0,2.0
604,Stouffers,Packaged food & snacks,test,4.161,12.411,2.62,,4,0.612,16.231,3.207,6.891,1.0,#241f21,False,4.765,3.779,1.972,,,
605,Suave,Beauty & personal care,train,6.124,32.186,54.964,290.432,2,0.829,8.628,2.052,5.129,1.0,#1d479e,False,4.166,2.741,3.113,4.0,2.0,3.0
608,Sunkist,Beverages – non-alcoholic,train,6.698,40.5,45.484,276.209,2,0.502,6.342,3.408,2.321,5.0,#0b61aa,False,6.311,2.91,4.557,7.0,2.0,6.0
609,Sunny Delight,Beverages – non-alcoholic,train,6.156,83.894,80.107,87.933,5,0.302,1.525,2.951,4.255,5.0,#fccc23,False,6.963,2.062,4.94,6.0,2.0,5.0
614,Swansons,Packaged food & snacks,test,3.41,44.216,71.478,27.445,5,0.504,5.531,1.493,4.599,1.0,#ca2236,False,5.06,2.974,3.604,,,
617,Tampax,Beauty & personal care,train,3.664,24.742,66.555,296.992,1,0.932,11.25,4.877,3.34,1.0,#023097,False,3.619,2.961,3.149,3.0,2.0,2.0
630,Tommy Hilfiger,"Fashion, apparel & footwear",test,1.136,15.479,32.335,290.643,2,0.702,15.003,3.624,7.0,2.0,#132452,True,3.763,4.859,3.654,,,
632,Tostitos,Packaged food & snacks,train,3.822,93.88,15.595,85.566,4,0.558,1.167,1.383,5.929,4.0,#fcecd0,True,6.377,3.059,2.763,6.0,2.0,6.0
640,Tresemme,Beauty & personal care,test,1.0,0.438,0.0,,1,0.954,20.798,5.431,6.872,2.0,#020202,False,3.077,5.158,3.044,,,
641,Tropicana,Beverages – non-alcoholic,train,5.129,38.197,46.485,148.494,1,0.92,6.908,4.09,4.071,3.0,#026830,False,5.365,3.154,4.393,5.0,4.0,3.0
646,Tyson,Packaged food & snacks,train,1.0,43.811,68.571,33.511,5,0.408,5.614,4.636,1.0,3.0,#c22f2c,False,5.019,2.832,4.162,4.0,3.0,2.0
648,Under Armour,"Fashion, apparel & footwear",train,2.117,0.234,0.0,,1,0.934,20.892,3.858,7.0,2.0,#010101,False,3.708,5.78,3.521,2.0,4.0,6.0
656,V-8 Juice,Beverages – non-alcoholic,train,5.316,11.688,2.072,,2,0.742,16.51,2.066,3.557,2.0,#221e1f,False,4.684,3.776,4.164,4.0,4.0,4.0
658,Vault Energy Drink,Beverages – non-alcoholic,train,5.797,11.908,2.099,,2,0.603,16.425,1.744,4.043,1.0,#221e1f,False,4.571,3.756,4.116,2.0,3.0,6.0
659,Velveeta,Packaged food & snacks,test,3.887,47.063,83.038,28.914,4,0.737,4.985,7.0,3.741,2.0,#df0631,False,5.375,1.988,3.86,,,
662,Victorias Secret,"Fashion, apparel & footwear",test,3.215,5.751,0.426,,3,0.668,18.628,3.73,4.029,1.0,#131313,False,3.547,4.597,3.715,,,
665,Vitamin Water,Beverages – non-alcoholic,test,1.641,11.609,2.073,,2,0.879,16.54,7.0,3.475,4.0,#221e1f,False,4.198,3.6,4.172,,,
677,Welch,Beverages – non-alcoholic,train,2.694,17.223,57.228,302.864,1,0.915,14.286,7.0,3.016,3.0,#211c71,False,4.335,3.188,4.564,6.0,3.0,2.0
695,Yoplait,Packaged food & snacks,train,4.932,50.588,84.518,28.487,4,0.504,4.392,4.561,2.375,2.0,#ed1939,False,5.605,2.195,4.088,6.0,3.0,5.0
697,Zest,Beauty & personal care,train,3.315,22.808,58.986,295.753,5,0.702,12.007,2.354,1.805,2.0,#062e88,False,3.789,2.541,3.167,4.0,1.0,6.0
```

## Appendix F: `data/test_cases.json`

```json
[
 {
  "file": "colgate_154.png",
  "industry": "Beauty & personal care",
  "descriptiveness": 1.0,
  "tolerance": 0.05,
  "expected": {
   "scores": {
    "approachability": {
     "score": 4.31,
     "score_model_B": 4.4
    },
    "premiumness": {
     "score": 1.11,
     "score_model_B": 1.06
    },
    "excitement": {
     "score": 3.21,
     "score_model_B": 3.35
    }
   },
   "attributes": {
    "roundness": 5.66,
    "symmetry": 5.86,
    "complexity": 4.95,
    "lightness": 50.33,
    "vividness": 87.13,
    "hue": 32.19,
    "n_colours": 2,
    "dominance": 0.9,
    "contrast": 4.43,
    "warm_hue": 0.95,
    "descriptiveness": 1.0
   },
   "main_colour": "#ec192d"
  }
 },
 {
  "file": "covergirl_166.png",
  "industry": "Beauty & personal care",
  "descriptiveness": 1.0,
  "tolerance": 0.05,
  "expected": {
   "scores": {
    "approachability": {
     "score": 2.83,
     "score_model_B": 3.1
    },
    "premiumness": {
     "score": 4.31,
     "score_model_B": 4.6
    },
    "excitement": {
     "score": 3.12,
     "score_model_B": 3.04
    }
   },
   "attributes": {
    "roundness": 1.0,
    "symmetry": 1.88,
    "complexity": 4.6,
    "lightness": 1.23,
    "vividness": 0.0,
    "hue": null,
    "n_colours": 4,
    "dominance": 0.53,
    "contrast": 20.44,
    "warm_hue": 0.0,
    "descriptiveness": 1.0
   },
   "main_colour": "#040404"
  }
 },
 {
  "file": "sample_452.png",
  "industry": "Fashion, apparel & footwear",
  "descriptiveness": 1.0,
  "tolerance": 0.05,
  "expected": {
   "scores": {
    "approachability": {
     "score": 3.34,
     "score_model_B": 3.48
    },
    "premiumness": {
     "score": 6.0,
     "score_model_B": 5.2
    },
    "excitement": {
     "score": 3.83,
     "score_model_B": 3.75
    }
   },
   "attributes": {
    "roundness": 2.82,
    "symmetry": 2.17,
    "complexity": 2.51,
    "lightness": 0.4,
    "vividness": 0.0,
    "hue": null,
    "n_colours": 1,
    "dominance": 0.95,
    "contrast": 20.82,
    "warm_hue": 0.0,
    "descriptiveness": 1.0
   },
   "main_colour": "#010101"
  }
 },
 {
  "file": "sample_77.png",
  "industry": "Packaged food & snacks",
  "descriptiveness": 6.0,
  "tolerance": 0.05,
  "expected": {
   "scores": {
    "approachability": {
     "score": 5.87,
     "score_model_B": 5.69
    },
    "premiumness": {
     "score": 2.82,
     "score_model_B": 3.11
    },
    "excitement": {
     "score": 4.03,
     "score_model_B": 3.7
    }
   },
   "attributes": {
    "roundness": 2.24,
    "symmetry": 2.53,
    "complexity": 3.69,
    "lightness": 48.27,
    "vividness": 81.13,
    "hue": 28.7,
    "n_colours": 4,
    "dominance": 0.69,
    "contrast": 4.77,
    "warm_hue": 0.93,
    "descriptiveness": 6.0
   },
   "main_colour": "#e11a36"
  }
 },
 {
  "file": "synthetic_transparent.png",
  "industry": "Packaged food & snacks",
  "descriptiveness": 2.0,
  "tolerance": 0.05,
  "expected": {
   "scores": {
    "approachability": {
     "score": 6.03,
     "score_model_B": 5.93
    },
    "premiumness": {
     "score": 2.87,
     "score_model_B": 2.47
    },
    "excitement": {
     "score": 4.16,
     "score_model_B": 3.7
    }
   },
   "attributes": {
    "roundness": 6.37,
    "symmetry": 1.65,
    "complexity": 1.15,
    "lightness": 63.39,
    "vividness": 76.61,
    "hue": 57.36,
    "n_colours": 2,
    "dominance": 0.73,
    "contrast": 2.83,
    "warm_hue": 0.99,
    "descriptiveness": 2.0
   },
   "main_colour": "#f0781e"
  }
 }
]
```
