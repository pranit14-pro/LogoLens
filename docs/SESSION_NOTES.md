# Logo Positioning Study – Session Record
Saved 16 November 2026. This file records everything decided and produced in the working session.

## 1. Final attribute framework (5 attributes, 9 scored items)
| # | Attribute | Item | Scale | In human survey? |
|---|---|---|---|---|
| 1 | Shape | Roundness | 1 = very angular, 7 = very round | Yes (framework) |
| 2 | Colour | Hue | 0–360° (blank for black/grey) | No |
| 3 | Colour | Lightness | 0 = black, 100 = white | Yes, 1–7 (framework) |
| 4 | Colour | Vividness | 0 = grey, ~110 = most vivid | Yes, 1–7 (framework) |
| 5 | Colour | Dominance | Share 0–1 + colour count | No |
| 6 | Colour | Contrast | Ratio 1–21 + light-on-dark flag | No |
| 7 | Symmetry | Left-right symmetry | 1 = asymmetric, 7 = symmetric | Yes (framework) |
| 8 | Descriptiveness | Descriptiveness | 1 = abstract, 7 = clearly descriptive | Yes (framework) |
| 9 | Complexity (added) | Visual complexity | 1 = very simple, 7 = very complex | Yes (framework) |

Descriptors only (not scored): colour placement, logo type, logo direction.
Complexity was added based on *Breaking Through Complexity* (project paper); its link to the parameters is a project assumption.
Note: the short survey actually used asks only the four parameter questions, not the attribute ratings.

### How each item is measured (code: step2_attributes.py)
- Roundness: share of outline turning at sharp corners (>30°); box outline and mark pooled for boxed logos.
- Hue/lightness/vividness: main colour by k-means in CIELAB (edge pixels excluded, similar clusters merged).
- Dominance: main colour's share of logo area + count of colours covering ≥5%.
- Contrast: WCAG ratio of main colour vs white; light-on-dark flag for dark boxes.
- Symmetry: ink vs mirror image, pixel level and blurred, averaged.
- Complexity: JPEG compressed size per pixel + number of separate shapes.
- Descriptiveness: scored by the AI rater (1–7). CLIP version in optional_clip_descriptiveness.py (needs Colab).
- Roundness, symmetry, complexity stretched to 1–7 over the 5th–95th percentile of all 697 logos.

## 2. Parameters (what the logos are judged on)
| Parameter | Meaning | Drivers (direction) |
|---|---|---|
| Approachability | Friendly, warm, easy to relate to | roundness +, descriptiveness +, lightness + |
| Premiumness | Luxurious, upscale, prestigious | roundness −, lightness −, vividness −, colour count −, complexity − |
| Excitement | Energetic, bold, youthful | symmetry −, vividness +, warm hue + |
| Trustworthiness | Dependable, competent | descriptiveness +, roundness −, blue hue + |

Modernity was tested as a replacement for Excitement and was not better (average baseline r 0.26 vs 0.29), so Excitement was kept.

## 3. Data and industries
- Source: Logo_images.docx – 697 rows, 695 named brands (IDs 13 and 14 are Aéropostale and Aetna), US brands from about 2009. LOGO1 used.
- All brands sorted into 21 broad industries (brands.csv / Industries sheet).
- Studied: Beverages non-alcoholic 45 (31 train / 14 test), Automotive 45 (31/14), Packaged food & snacks 50 (35/15), Fashion, apparel & footwear 43 (30/13). Split seed 42.

## 4. Model
- AI rater (Claude) rated the 127 training logos 1–7 on the four parameters, seeing only logo + industry, before attributes were computed.
- Option B (trained): ridge regression per industry and parameter on the drivers above; strength chosen by leave-one-out error.
- Option A (baseline): equal literature-based weights, no fitting.

### Model results
| industry | parameter | loo_r_model_B | r_baseline_A | model_B_signal |
|---|---|---|---|---|
| Automotive | approachability | -0.57 | -0.16 | none |
| Automotive | premiumness | 0.42 | 0.43 | usable |
| Automotive | excitement | -0.20 | 0.30 | none |
| Automotive | trustworthiness | -0.38 | 0.17 | none |
| Beverages – non-alcoholic | approachability | 0.43 | 0.60 | usable |
| Beverages – non-alcoholic | premiumness | 0.21 | 0.50 | weak |
| Beverages – non-alcoholic | excitement | -0.06 | 0.26 | none |
| Beverages – non-alcoholic | trustworthiness | -0.54 | 0.12 | none |
| Fashion, apparel & footwear | approachability | 0.36 | 0.53 | usable |
| Fashion, apparel & footwear | premiumness | 0.53 | 0.59 | usable |
| Fashion, apparel & footwear | excitement | -0.37 | 0.18 | none |
| Fashion, apparel & footwear | trustworthiness | -0.76 | -0.01 | none |
| Packaged food & snacks | approachability | 0.37 | 0.55 | usable |
| Packaged food & snacks | premiumness | 0.39 | 0.54 | usable |
| Packaged food & snacks | excitement | 0.29 | 0.42 | weak |
| Packaged food & snacks | trustworthiness | 0.39 | 0.54 | usable |

'usable' = LOO r ≥ 0.30, 'weak' = 0–0.30, 'none' ≤ 0.

## 5. Survey
- 8 pairs (2 per industry) × 4 questions = 32 questions, about 2–3 minutes, one version.
- Answers: Logo A / Logo B / Cannot say. Industry shown with each pair.
- Pairs chosen where models A and B agree on at least 3 of 4 parameters, with the clearest predicted differences.

| pair_id | use | logo_A | logo_B |
|---|---|---|---|
| AUTO-1 | survey | Firestone | Mini Cooper |
| AUTO-2 | survey | Mitsubishi | Nissan |
| AUTO-3 | backup | Cadillac | Honda |
| BEV-1 | survey | Coca-Cola Zero | 7UP |
| BEV-2 | survey | Vitamin Water | Maxwell House |
| BEV-3 | backup | Diet Mountain Dew | Fanta |
| FASH-1 | survey | New Balance | Coach |
| FASH-2 | survey | PayLess | Reebok |
| FASH-3 | backup | Abercrombie & Fitch | Carters |
| FOOD-1 | survey | Quaker Oats | Heinz |
| FOOD-2 | survey | Hot/Lean Pockets | Del Monte |
| FOOD-3 | backup | Stouffers | Slim Fast |

Question wording:
- Approachability: Which logo looks more approachable – friendly, warm and easy to relate to?
- Premiumness: Which logo looks more premium – luxurious, upscale or prestigious?
- Excitement: Which logo looks more exciting – energetic, bold or youthful?
- Trustworthiness: Which logo looks more trustworthy – dependable and competent?

## 6. Findings so far
1. Premiumness is the easiest parameter to predict from a logo: angular, darker, simpler logos look more premium (all four industries).
2. Approachability works in beverages, food and fashion, not automotive: rounder, lighter, more descriptive logos look friendlier.
3. Excitement and Trustworthiness are hard to predict from these attributes, except in food.
4. The simple literature rule (A) beat the trained model (B): average r 0.35 vs 0.03. With ~31 logos per industry, learned weights are too noisy.
5. Automotive is weakest overall because car badges look alike (chrome, round emblems).
6. Modernity did not do better than Excitement.

## 7. Next steps
1. Pilot the survey with 3–4 people and time it.
2. Build the Google Form from pair_images/ and the question wording above.
3. Collect at least 30 responses.
4. Independent check of the AI rater: 3–5 classmates rate ~20 training logos (5 per industry, not survey logos) on the four parameters, 1–7; average them and correlate with the AI rater's scores per parameter. r ≈ 0.6+ = AI rater is sound for that parameter.
5. Enter responses (respondent_id, pair_id, parameter, choice A/B/C) and run step4_compare_with_humans.py.
6. Report agreement for model B and baseline A, and the Cannot say share per parameter.

## 8. Limitations
- One AI rater, which is also the model builder (not independent).
- Small training sets (30–35 logos per industry).
- Older US logos; some respondents will recognise brands.
- Dominance, contrast and complexity links are project assumptions.

## 9. Files in this folder
- logo_positioning_model_results.xlsx – all results in one workbook (start with README sheet)
- code/ – step1–step4 scripts, optional CLIP script, workbook builder, README.txt
- data/ – brands.csv, attributes.csv, ai_rater_scores.csv, ratings_raw.txt, model_fit.csv, model_weights.csv, predictions.csv, survey_pairs.csv, parameter_test.csv, cats.json, brand_industry_categories.csv
- survey_pair_images/ – the 12 pair images (8 survey + 4 backup)
- logos/ – all 697 extracted logos (LOGO1), named by brand ID
- rating_contact_sheets/ – the sheets used for the AI-rater scoring
- source/Logo_images.docx – the original file

---
## 10. Revision 2 (16 Nov 2026) - supersedes sections 2, 3, 5 and 7 where they differ
Everything for this revision is in `revision2/` (original files above are untouched).

### Changes and why
1. **Trustworthiness replaced by Ruggedness** (tough, sturdy, strong; 1 = delicate, 7 = very tough). Trustworthiness was weak under both models outside food (baseline A r 0.17 / 0.12 / -0.01 / 0.54, avg 0.21) and overlaps with Premiumness for a rater.
   - Drivers fixed BEFORE rating (see `revision2/PROTOCOL_ruggedness_and_beauty.md`): roundness (-), lightness (-), symmetry (+). Symmetry (+) is supported by the Visual Asymmetry paper (asymmetric logos get fewer ruggedness adjectives).
   - Decision rule fixed in advance: keep if baseline-A average r >= 0.25 and above Trustworthiness.
   - Result on the old 127 training logos: A r = 0.29 Auto, 0.36 Bev, 0.44 Fash, 0.16 Food (avg 0.31). Final four industries (with Beauty): avg 0.29. Rule met. Model B (trained) is no use for Ruggedness (avg LOO r -0.13).
   - Caution: AI ratings of Ruggedness correlate 0.49 with Excitement (overlap). Individual drivers: symmetry r 0.34, lightness 0.20, roundness 0.09 (roundness barely works for ruggedness).
2. **Automotive replaced by Beauty & personal care** (55 brands: 38 train / 17 test, seed 42, split drawn separately so the other industries' splits did not change). Reason: car badges look alike; Beauty has wide logo variety.
   - AI rater scored the 38 Beauty training logos on Approachability, Premiumness, Excitement, Ruggedness; descriptiveness scored for all 55. (Trustworthiness not rated for Beauty.)
   - Attributes recomputed for all 697 logos; old brands' values unchanged (max diff 0).
3. **Excitement kept** (literature-backed) but is now weak in Beauty (baseline r 0.03); average baseline r 0.22.

### Final parameters (4): Approachability, Premiumness, Excitement, Ruggedness
### Final industries (4): Beverages non-alcoholic, Beauty & personal care, Packaged food & snacks, Fashion/apparel/footwear

### Model fit (final set), baseline A r / LOO r model B
| industry | approach. | premium. | excite. | rugged. |
|---|---|---|---|---|
| Beauty | 0.53 / 0.46 | 0.65 / 0.52 | 0.03 / -0.54 | 0.21 / 0.01 |
| Beverages | 0.60 / 0.43 | 0.50 / 0.21 | 0.26 / -0.06 | 0.36 / -0.20 |
| Fashion | 0.53 / 0.36 | 0.59 / 0.53 | 0.18 / -0.37 | 0.44 / 0.28 |
| Food | 0.55 / 0.37 | 0.54 / 0.39 | 0.42 / 0.29 | 0.16 / -0.62 |
Average by parameter (A / B): Approachability 0.55 / 0.41, Premiumness 0.57 / 0.41, Excitement 0.22 / -0.17, Ruggedness 0.29 / -0.13. Overall A 0.41 vs B 0.13: the simple literature rule again beats the trained model.

### Survey (8 pairs x 4 questions = 32; 4 backups)
BEAU-1 Colgate vs Tresemme; BEAU-2 Aveda vs Band Aid; BEAU-3 (backup) Estee Lauder vs Head & Shoulders; BEV-1 Coca-Cola Zero vs 7UP; BEV-2 Vitamin Water vs Dr Pepper; BEV-3 (backup) Maxwell House vs Sobe; FASH-1 PayLess vs Armani; FASH-2 Coach vs New Balance; FASH-3 (backup) Carters vs Reebok; FOOD-1 Quaker Oats vs Heinz; FOOD-2 Stouffers vs Slim Fast; FOOD-3 (backup) Hot/Lean Pockets vs Del Monte.
Design weakness: in nearly every pair the predicted answers line up on one axis (Premiumness and Ruggedness opposite to Approachability and Excitement), so the four questions are not independent tests.
Materials: `revision2/survey/` (pair images, GOOGLE_FORM_SPEC.md, response template, PRIVATE predictions file - do not share).

### Classmate check of the AI rater
`revision2/classmate_check/Classmate_rating_sheet.xlsx` (20 training logos, 5 per industry, none from survey pairs, spread across the AI's scores). `PRIVATE_ai_key.csv` holds the AI scores: do not share. When 3-5 sheets come back, run `python compare_classmates.py <folder of returned files>` from `revision2/work/` (Pearson and Spearman vs AI, reliability among classmates, bias). r >= 0.6 = sound, 0.4-0.6 moderate, < 0.4 weak.

### Disclosure for the report
Modernity, Trustworthiness and Automotive were dropped/changed after seeing results. Ruggedness was pre-specified (drivers and rule) before rating. The AI rater is still also the model builder.

### Next steps (replaces section 7)
1. Send the classmate sheet to 3-5 classmates; run compare_classmates.py; decide per parameter whether the AI scores are sound.
2. Pilot the Google Form with 3-4 people (target 2-3 min), then collect >= 30 responses.
3. Convert responses to human_responses.csv, run step4_compare_with_humans.py (in revision2/work/, already updated to the four parameters).
4. Report agreement for A and B, Cannot-say share, and AI-vs-classmate reliability.

---
## 11. Revision 3 (16 Nov 2026): three parameters only - supersedes section 10 where it differs
Ruggedness was dropped by choice (it passed its test, avg baseline r 0.29, but overlapped Excitement at 0.49 and the user preferred a leaner set). No substitute added.
- **Final parameters (3): Approachability, Premiumness, Excitement.** Industries unchanged: Beverages, Beauty & personal care, Packaged food & snacks, Fashion.
- Average baseline A r / LOO r model B: Approachability 0.55 / 0.41, Premiumness 0.57 / 0.41, Excitement 0.22 / -0.17. Overall A 0.45 vs B 0.22. Per-industry values are the first three columns of the section 10 table (unchanged).
- Survey: 8 pairs x 3 questions = 24 questions (about 2 min), 4 backups. Pairs re-picked on three parameters (models A and B must agree on at least 2 of 3): BEAU-1 Colgate/CoverGirl; BEAU-2 Aveda/Band Aid; BEV-1 Coca-Cola Zero/7UP; BEV-2 Vitamin Water/Maxwell House; FASH-1 New Balance/Coach; FASH-2 PayLess/Reebok; FOOD-1 Quaker Oats/Heinz; FOOD-2 Stouffers/Slim Fast. Backups: BEAU-3 Head & Shoulders/Maybelline; BEV-3 Diet Mountain Dew/Fanta; FASH-3 Abercrombie & Fitch/Carters; FOOD-3 Hot/Lean Pockets/Del Monte. (Old four-parameter pairs kept in revision2/work/survey_pairs_4param_old.csv.)
- Classmate sheet regenerated: 20 logos, 3 ratings each, none from the new survey pairs. compare_classmates.py and step4 updated to three parameters.
- Workbook rebuilt: revision2/logo_positioning_model_results_v2.xlsx.
- Disclosure for the report: Modernity, Trustworthiness, Ruggedness and Automotive were tested or changed after seeing results.

---
## 12. Classmate check of the AI rater (17 Nov 2026)
10 classmates rated the 20 check logos (3 parameters, 1-7) via the Google Form (responses: revision2/classmate_check/classmate_form_responses.csv; results: classmate_vs_AI_summary.csv and classmate_vs_AI_by_logo.csv).
| parameter | r (AI vs classmate mean) | Spearman | mean pairwise r between classmates | reliability of classmate mean | AI minus classmates (mean) |
|---|---|---|---|---|---|
| Approachability | 0.74 | 0.74 | 0.27 | 0.79 | -0.13 |
| Premiumness | 0.80 | 0.81 | 0.25 | 0.77 | -0.97 |
| Excitement | 0.69 | 0.64 | 0.29 | 0.81 | -0.35 |
Verdict: AI rater is sound (r >= 0.6) on all three parameters. Excluding one rater who knew the study: 0.79 / 0.76 / 0.63.
Caveats: individual classmates agree with each other only modestly (pairwise r about 0.25-0.29), so the mean of 10 is what carries the result; the AI uses the scale more extremely than classmates (they cluster near the middle; Premiumness is about 1 point higher in class for mass-market logos); within-industry Excitement is weaker in Beverages (r 0.45) and Food (0.51), and Premiumness in Food (0.60).
Implication: weak model fit for Excitement is not due to a noisy AI rater; the design attributes simply do not capture it well.

---
## 13. Survey form build (17 Nov 2026)
Designed Google Form via Apps Script: `revision2/survey/Create_Survey_Form.gs`; images to upload to a Drive folder named `logo_survey_images`: `revision2/survey/drive_upload/` (00_banner, 01_guide, pair_1..pair_8 side-by-side cards; built by work/make_survey_assets.py).
Form name "Which Logo Looks More?". Structure: banner + detailed paragraph description, a definitions page (Approachable, Premium, Exciting, each with its opposite pole: cold/distant/formal, basic/budget/everyday, calm/quiet/subdued), then 8 pair pages x 3 multiple-choice questions (Logo A / Logo B / Cannot say). Question titles are "N. Which logo looks more APPROACHABLE/PREMIUM/EXCITING?".
Pair order shown to respondents (revision2/survey/PAIR_ORDER.csv): 1 BEAU-1, 2 FASH-1, 3 BEV-1, 4 FOOD-1, 5 BEAU-2, 6 FASH-2, 7 BEV-2, 8 FOOD-2.
After responses: download the CSV, then `python convert_survey_export.py <export.csv> human_responses.csv` (in revision2/work/), then step4_compare_with_humans.py. Converter tested on synthetic data only.

---
## 14. Survey form revised (17 Nov 2026): "Logo Race!" with 7-point scales, no Cannot say
Suggested by a colleague (concern that many would pick Cannot say; asked about a linear scale). Each question is now a 7-point scale: 1 = Logo A much more, 4 = both about equal, 7 = Logo B much more. Form name "Logo Race!". New banner and guide images (revision2/survey/drive_upload/), script revision2/survey/Create_Survey_Form.gs (picks the newest file if a Drive image name is duplicated).
Analysis: convert_survey_export.py maps 1-3 -> A, 4 -> C (about equal), 5-7 -> B for the existing step4 agreement comparison and also writes the raw scores (<out>_with_scores.csv) so strength of preference can be tested against the predicted gaps (gap_B_* in survey_pairs). Share of 4s per parameter replaces the old Cannot-say share as the judgeability measure. Converter tested on synthetic data only.

## 15. Survey analysis plan (fixed 18 Nov 2026, with ~80 of ~200 planned responses in, before any look at results)

Scoring: each 1-7 answer x becomes a preference score P = 4 - x (+3 = much more Logo A, 0 = about equal, -3 = much more Logo B). The A / equal / B rule (1-3 / 4 / 5-7) is kept only as a secondary view for step4.

Primary metric: Alignment Index (AI-x) = 100 x mean(P x s) / 3, where s = +1 if the model predicts Logo A, -1 if Logo B. Range -100..+100: +100 means everyone strongly agrees with the model, 0 means indifferent or split, negative means humans lean the other way. Reported for model A (baseline) and model B (ridge), per parameter, per industry and overall, with 95% CIs from bootstrapping respondents.

Secondary: (1) pair-level human mean P with 95% CI, and % leaning A / equal / B; (2) directional verdict per pair: match / mismatch if the CI excludes 0, otherwise "humans undecided"; (3) calibration: Spearman of predicted gap vs human mean P across pairs (descriptive, n = 8 per parameter); (4) human benchmark: leave-one-out alignment of each respondent with the rest of the crowd, as a "typical human" reference for the model; (5) split-half reliability of pair means (Spearman-Brown); (6) mixed model (P x s) ~ 1 + (1|respondent) + (1|pair) per parameter, with an ordinal model as a robustness check.

Data rules: drop exact duplicates, test or pilot rows dated before launch, and straight-liners (all 24 answers identical). Report results with and without exclusions. Analysis runs once on the final sample (target ~200 or the collection deadline, whichever comes first). The interim run on 80 is only a pipeline check, and no rules change after it.
Known limitation: Logo A is always on the left, so position bias can't be separated from true preference.

## 16. Interim survey check (18 Nov 2026, n = 102 of ~200; this was a check only, and no analysis rules were changed)
Script: revision2/work/step5_survey_analysis.py. Outputs: revision2/survey/interim_n102/ (raw export with emails kept here only, plus anonymised long file, pair_level.csv, alignment.csv and full_output.txt).
Data quality: no duplicates and no straight-liners. 35% of answers were 1 or 7, 12% were 4. 5 people gave identical answers to all 3 questions on at least 6 of 8 pairs. Results don't change when these are excluded.
Alignment Index: overall 18.8 [15.5, 22.1]. Premiumness 39.1 (8/8 pairs right direction, calibration r .93 for B and .99 for A). Approachability 16.3 (6/8; FASH-2 PayLess vs Reebok reversed, FOOD pairs undecided). Excitement 1.1 (about chance).
Model A and B predict the same direction on all 24 items, so they differ only in calibration: pooled r .60 for A vs .54 for B.
Human benchmark (leave-one-out): 27.3 overall. Model / human ratio: premium 1.00, approachability 0.66, excitement 0.06. Split-half reliability .94-.99. First vs second half r = .95.
With a pair random effect (8 pairs), only Premiumness is significant. More respondents will narrow the respondent-level CIs but not the pair-level uncertainty.

## 17. Professor meeting (21 Nov 2026) and website package (23 Nov 2026)
Professor asked for: (1) conjoint-style analysis of the survey data (add logo attribute columns to the rating data, regress, include industry as a control); (2) a comprehensive final report with the AI prompts in an appendix; (3) testing new or unseen logos with people; (4) a bare-bones tool or website (upload a logo, get scores). Timeline: draft report in the first week of December, final around 14-15 Dec, one feedback round, and a second faculty reader.
Caveat noted: with only 8 pairs, the conjoint weights are not estimable. A second wave with 20-24 pairs would fix this.
Website: revision2/website/LogoLens_Emergent_Package.zip (spec + engine + data + tests) and LogoLens_Build_Spec_FULL.md (single self-contained file) for building on Emergent. The engine is the exact study code and study model (v1.0 config). Uploads are trimmed to the logo (+2%) and padded to max 3.5:1. On the 193 study logos this agrees with the study scores at r 0.994 / 0.957 / 0.999 (A/P/E). Refitting on trimmed logos was tested, fitted worse, and was not used. engine/test_engine.py passes.
