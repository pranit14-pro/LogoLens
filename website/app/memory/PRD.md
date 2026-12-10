# LogoLens — PRD

## Original problem statement
"Build a landing page: Added two files which define what website is needed, please build it"
Files: LogoLens_Build_Spec_FULL.md (full build spec) + LogoLens_Emergent_Package.zip (engine, data, sample logos). The spec: a website where someone drags and drops a logo, picks an industry and gets a research-backed analysis (Approachability, Premiumness, Excitement), drivers, industry benchmarks, similar brands and design suggestions. From an IIM Ahmedabad Project Course study (2026). Scoring engine must be used as-is.

## User choices
- LLM: Claude (claude-sonnet-5-5 via Emergent Universal Key)
- Extras (defaulted): Try-an-example buttons, local-browser history
- Credits: placeholders "[Team member names]", "[Faculty guide name]"

## Architecture
- Backend: FastAPI `/app/backend/server.py`; engine copied verbatim to `/app/backend/engine/logo_engine.py`; data in `/app/backend/data`. No database. Endpoints: GET /api/meta, POST /api/analyse, POST /api/narrative, POST /api/compare.
- LLM: descriptiveness rating (vision, prompt 8.1) inside /api/analyse; narrative (prompt 8.2) via separate /api/narrative so numeric report shows first. 15 s timeout, failures → None.
- Frontend: React + framer-motion + lenis + jsPDF/html2canvas. Routes /, /compare, /method, /faq.

## Implemented (2026-11-23)
- Engine fidelity: `python engine/test_engine.py` → ALL PASSED; synthetic → #f0781e orange; compare colgate vs covergirl (Beauty) → Premium B (−3.2), Approachable A, Exciting About equal.
- Home: masked-line hero, 3D tilt title, parallax lens rings, upload card (drag/drop, checkerboard preview, examples, industry, brand, goals Less/Keep/More), progress steps, editorial marquee, bento "what you'll get", credibility strip, industry photo section, history (localStorage).
- Report: header (palette, tags, industry re-score w/o re-upload), gauges + bands + benchmark + confidence popovers + model B note, diverging driver bars, attribute profile with percentile bands, descriptiveness slider (debounced re-score) when not AI-rated, grouped suggestions with side effects/caution, AI narrative panel, similar brands, warnings, disclaimer, 3-page PDF.
- Compare (Logo Race) with tug-of-war bars, verdicts, mini cards, "See full report".
- Method page (all spec facts) and FAQ.

## v1.1 update (2026-12-06) — per UPDATE_SPEC.md
- data/model_config.json replaced (wave2_validation, survey_evidence); data/design_cues.json + example_logos/ added; engine untouched, tests ALL PASSED.
- Holistic AI rating (`rate_logo_holistic`, 3 calls @ temp 0, averaged, cues ≥2/3, warm_main_colour from warm_hue ≥ 0.6) is the headline on results + compare; design-based estimate shown below; fallback note when unavailable; gap note when |diff| > 1.5.
- Design cues panel, familiarity note, updated confidence tooltips, driver caption, narrative rule, PDF includes all.
- New pages /guidelines and /team (initials until photos at frontend/public/team/{tanvi_gupta,apurva_bardia,pranit_rastogi}.jpg); How it works rewritten (6 sections); FAQ additions; footer/nav/study title; six example thumbnails; privacy line; tips box.
- LLM model switched to claude-sonnet-4-6 (supports temperature 0 / 0.3). Calls queued through a semaphore (2) with retry on 429 because the Universal Key limits parallel requests.

## Next tasks
- 2026-12-06: Applied revised v1.1 package: new model_config (human_validation excitement −0.7, human-only wave-2 numbers), updated confidence tooltips, How it works wave 1 (7-point scale) / wave 2 (26 people, r = 0.79 premium human-only; pooled AI-simulated numbers removed). Fixed Method page phone overflow.
- 2026-12-07: Text/label update: design_cues.json texts, "AI rating (checked against people in our study)" gauge label + design-estimate tooltip (results + compare), High tooltip wording, positioning note under score cards, How it works wave-2 wording, cues footnote.

## Backlog
- P1: Shareable result link (7-day stored JSON), batch mode CSV
- P2: Fill team/faculty names; per-industry descriptiveness re-rating on industry switch
