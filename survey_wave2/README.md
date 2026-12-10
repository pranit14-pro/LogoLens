# Wave 2: 16 unseen logos (4 per industry), 26 Nov 2026

Logos: ~/Downloads/Logos (European brands, unfamiliar to most Indian respondents). IDs FOOD-N1..BEAU-N4.

## Frozen predictions (made BEFORE any wave-2 human data)
- FROZEN_predictions_wave2.csv: model A (literature), model B (ridge), AI-rater direct score, 1-7, plus all attributes.
- Engine = LogoLens v1.0 package (exact study code and weights). Descriptiveness + AI direct ratings in ai_descriptiveness_and_direct_ratings.csv (rated blind to human data).
- Do NOT re-run or edit these after responses start.

## Survey design (final, 28 Nov 2026)
- One Google Form, two versions chosen by birth month (odd -> V1, even -> V2). Each person rates 12 logos: 8 new (2 per industry) + 4 wave-1 logos (1 per industry). Across both versions: all 16 new + 8 wave-1 logos (both logos of BEAU-1, BEV-1, FASH-2, FOOD-1).
- 3 sections of 4 logos per version, each logo = image + grid of 3 rows (Approachable / Premium / Exciting), 1-7. Attention row on position 6 ("select 4"). Familiarity tick-box per version, then submit with a thank-you message (no profile questions). Script: Create_Wave2_Form.gs.
- FORM_LOGO_MAP.csv = code L01-L24 -> version, position, brand. drive_upload/ = the 24 images to put in Drive folder "logo_wave2_images". FORM_PROMPT.md = prompt that generates the Apps Script.
- Target 100-150 responses (each logo 50-75 ratings).

## Analysis plan (fix before data)
1. Validation (headline): frozen predictions (A, B, AI-direct) vs human logo means for the 16 new logos, per parameter, overall and within industry; Alignment Index from implied within-industry pairs (comparable to wave 1).
2. Conjoint-style: rating ~ pre-specified drivers + industry + familiarity + new/old + (1|respondent) + (1|logo) on the 24 logos.
3. Bridge: rated differences of the 4 wave-1 pairs vs wave-1 pair preferences (n = 152).
4. Wave 1 results stay as reported; no retraining before step 1.
