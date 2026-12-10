# LogoLens: Predicting How Consumers Perceive Brand Logos

**Project Course, IIM Ahmedabad (PGP, 2026)**
Pranit Rastogi and Apurva Bardia, under the guidance of **Prof. Tanvi Gupta**

Live tool: **[iima-logo-analyser.com](https://iima-logo-analyser.com/)**

Can you tell how consumers will see a brand just from its logo? This project turns academic research on logo design into a framework that links measurable visual elements of a logo to three brand perceptions:

- **Approachability**: warm, friendly, easy to connect with
- **Premiumness**: high-end, luxurious, worth paying more for
- **Excitement**: energetic, bold, youthful

It uses AI to measure these elements and predict perception at scale. It then validates the predictions with real consumers and packages the model as a public web tool.

## How the study works

1. **Literature review.** We read research on logo shape (round vs angular), colour, symmetry, complexity, descriptiveness and visual asymmetry, and their effects on brand perception and equity.
2. **Attribute framework.** That research became 9 measurable attributes: roundness, hue, lightness, vividness, colour dominance, contrast, symmetry, complexity and descriptiveness.
3. **Data.** 697 real brand logos, with 193 studied in depth across 4 consumer industries: Beauty & personal care, Beverages, Packaged food and Fashion.
4. **Measurement.** Attributes are computed in code (descriptiveness is rated by AI). An AI rater scores each logo on the three perceptions.
5. **Models.** Model A is a literature-based baseline with equal weights. Model B is a ridge regression fitted per industry.
6. **Validation:**
   - a classmate panel that checked the AI rater
   - **Wave 1** "Logo Race" survey (head-to-head logo pairs)
   - **Wave 2** survey on logos the model had never seen, with predictions frozen in advance, plus a conjoint-style analysis
   - an AI **synthetic consumer panel** of 120 personas built from Indian census and labour-survey data
7. **LogoLens.** A web app where anyone can upload a logo and get perception scores, drivers, industry benchmarks and design suggestions.

The full write-up is in [`report/`](report/), and the detailed research log is in [`docs/SESSION_NOTES.md`](docs/SESSION_NOTES.md).

## Repository map

| Folder | Contents |
|---|---|
| `report/` | Final research report |
| `docs/` | Full research log (methods, decisions, results by stage) and protocol notes |
| `logos/` | The 697 brand logos (`<brand_id>.png`) |
| `pipeline/` | Main analysis code: step 1 extract/split → step 2 attributes → step 3 models → step 4/5 comparison with humans, plus helper scripts |
| `pipeline/data/` | Brands, industry categories, attributes, AI-rater scores, model weights and fit, predictions, survey pairs |
| `pipeline/rating_contact_sheets/` | Contact sheets used for AI rating |
| `results/` | Results workbooks (start at the README sheet) |
| `classmate_check/` | Classmate validation of the AI rater (form script, logos, aggregated comparison) |
| `survey_wave1/` | Wave 1 survey: form script, pair images, analysis outputs (anonymised) |
| `survey_wave2/` | Wave 2 survey of unseen logos: frozen predictions, conjoint, combined model, synthetic consumer panel (v1 and v2) |
| `website/app/` | LogoLens web app (FastAPI backend + React frontend) |
| `website/engine_study/` | Scoring engine as used in the study, build spec, and trimming checks |
| `archive/revision1/` | First version of the pipeline (four earlier parameters/industries), kept for reference |

## Running the pipeline

Python 3.10+ with `pandas`, `numpy`, `scikit-learn`, `Pillow` and `openpyxl`.

The scripts read and write files in the **current directory**. To re-run them:

1. Copy `pipeline/*.py` and `pipeline/data/*` into one working folder, and put `logos/` next to them.
2. Run `python step2_attributes.py`. It measures the 9 design attributes of every logo and writes `attributes.csv`.
3. Run `python step3_model.py`. It fits Models A and B and writes `model_weights.csv`, `model_fit.csv`, `predictions.csv` and `survey_pairs.csv`.

You can skip `step1_extract_split.py`. It extracts the logos from the original source document, which is not included here because of its size. Its outputs (`brands.csv` and the 697 logos in `logos/`) are already in the repository. See `archive/revision1/code/README.txt` for more detail.

**Where the data is:** the main study data (brands, attributes, AI-rater scores, model weights and fit, predictions, survey pairs) is in `pipeline/data/`. The results workbooks are in `results/`. Survey data and results are in `survey_wave1/`, `survey_wave2/` and `classmate_check/`.

`survey_wave2/conjoint_n29/run.py` and `survey_wave2/combined_model/run.py` need the raw wave-2 survey export. That file is not published (see Privacy), so they are included to show the method, and their outputs are in the same folders.

## Running the web app

```bash
# backend
cd website/app/backend
pip install -r requirements.txt
export EMERGENT_LLM_KEY=...   # LLM key, used for the AI descriptiveness rating and narrative
uvicorn server:app --reload

# frontend
cd website/app/frontend
yarn install
REACT_APP_BACKEND_URL=http://localhost:8000 yarn start
```

The scoring engine test: `python website/app/backend/engine/test_engine.py`.

## Privacy

No personal data is published. Raw survey exports (with respondent emails) and the classmate form responses (with names) have been removed. Only anonymised respondent-level data (random IDs) and aggregated results are included.

## Licence and logos

Code is released under the [MIT Licence](LICENSE). Text, data and analysis outputs are under CC BY 4.0.

All brand names and logos are trademarks of their respective owners. They are included only for non-commercial academic research and are **not** covered by this repository's licence. The study is not affiliated with or endorsed by any of these brands.
