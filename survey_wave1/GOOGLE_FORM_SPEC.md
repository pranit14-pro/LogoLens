# Google Form – Logo perception survey (about 2 minutes)

**Form title:** Which logo looks more...? (2-minute logo survey)

**Description (top of form):**
You will see 8 pairs of brand logos from the same industry. For each pair, answer 3 short questions about how the LOGOS look (not how you feel about the company). Go with your first impression. If you really cannot decide, choose "Cannot say". Please do not look anything up.

**Settings:** do not collect emails; require all questions; shuffle section order if available (keep the 3 questions inside a section in the same order); one response per person is fine.

## Sections (one per pair; upload the image in `pair_images/`; image title = industry only, NOT the pair code)
Pair images: BEAU-1, BEAU-2, BEV-1, BEV-2, FASH-1, FASH-2, FOOD-1, FOOD-2
(Backups, use only if a pair is dropped after the pilot: BEAU-3, BEV-3, FASH-3, FOOD-3)

Under each image, ask these 3 multiple-choice (single answer) questions, options **Logo A / Logo B / Cannot say**:

1. Which logo looks more **approachable** – friendly, warm and easy to relate to?
2. Which logo looks more **premium** – luxurious, upscale or prestigious?
3. Which logo looks more **exciting** – energetic, bold or youthful?

Name each question in the form like `BEAU-1 approachability` so the exported sheet maps straight to the pair and parameter (for example "BEAU-1 approachability").

Total: 8 pairs x 3 questions = 24 questions.

## Pilot first (3-4 people)
Time it (target about 2 minutes) and ask: any wording unclear? any logo they could not see properly? Drop or swap a pair for its backup if people find it unanswerable.

## Turning the export into the analysis file
Google Forms exports one row per respondent and one column per question. Convert to long format (respondent_id, pair_id, parameter, choice with Logo A -> A, Logo B -> B, Cannot say -> C) and save as `human_responses.csv` (see `human_responses_TEMPLATE.csv`). Ask me and I will do the conversion and run the comparison.

Never share `survey_pairs_PRIVATE_with_AI_predictions.csv` with respondents.
