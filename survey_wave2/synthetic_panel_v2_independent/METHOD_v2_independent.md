# Synthetic persona panel v2: independent per-persona answers (1 Dec 2026)

**What changed from v1:** v1 ratings came from rules and weights I wrote. In v2, each persona **looked at the actual logo images and answered the form in role**. There were no rules, no numeric trait weights and no earlier answers. v2 replaces v1 (v1 is kept in ../synthetic_panel for the record only).

## Procedure
1. **Same 120 personas** as v1: same frame and sources (see ../synthetic_panel/METHOD_synthetic_panel.md, sections 1–3). Each persona was written up as a plain profile card (persona_cards/) covering life, work, money, city, shopping, hobbies, travel, taste and survey habits. No numeric scores.
2. **What respondents saw:** FORM_SPEC.md gives the form exactly as respondents see it (wording, definitions, scale, industry per logo, attention row, tick list), plus factual notes on each brand's presence in India.
3. **12 separate AI agents,** 6 per form version, each answering for 10 personas. Each agent could open only FORM_SPEC.md, its own 10 persona cards and the 12 real form images for its version. It could not see v1 answers, the study model or its predictions, other personas, or the human responses. Each agent viewed every logo, then answered persona by persona: three 1–7 ratings per logo with a reason in the persona's voice, the attention row, and the brands known.
4. **Checks:** all 120 personas present; 12 logos each; whole numbers 1–7; birth months and versions match; brand names match the tick list. No problems found. raw_agent_outputs/ holds the untouched agent files.

## Panel summary
- **Ratings used:** 1: 3%, 2: 11%, 3: 22%, 4: 24%, 5: 23%, 6: 12%, 7: 5%.
- **Attention row:** 4 personas failed it (SP044, SP062, SP067, SP096). All are the careless respondents on their cards; the fifth careless persona (SP087, all 4s) passes by chance.
- **Batch effect:** the agent that answered a persona explains about 11% of the person-to-person spread within each logo.

## Quality checks against the 26 attentive human respondents
| Check | Humans | v2 panel |
|---|---|---|
| Average spread of ratings within a logo (SD) | 1.48 | 0.85 |
| Share of answers at 1 or 7 | 15% | 8% |
| Correlation of logo means with humans: Approachable / Premium / Exciting | – | 0.52 / 0.86 / 0.19 |
| Correlation of logo means with v1 rule-based panel | – | 0.87 / 0.93 / 0.94 |

## Limitations (state in the report)
- **Too much agreement:** personas agree with each other far more than real people do (SD 0.85 vs 1.48). The panel's averages may be usable, but its spread, and so any p-values computed from it, overstate certainty.
- **Same AI as the rater:** v1, v2 and the study's AI rater all come from the same AI, so v2 correlates highly with v1 (0.87–0.94). The panel reflects one AI's view of logos, varied by persona, not independent human judgement.
- **Uneven match with people:** the panel matches people well on Premium (0.86), moderately on Approachable (0.52) and poorly on Exciting (0.19).
- **Label it:** report the panel as AI-generated, never as human respondents.
