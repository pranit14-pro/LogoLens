# Synthetic persona panel – method and sources

**What this is:** 120 AI-generated respondents ("synthetic personas") who answered the wave-2 logo form. Their answers are **not human responses**. Keep them in a separate file, label them as synthetic in the report, and do not merge them into the human data. The panel was built independently of (a) the study's models and saved predictions and (b) the real human responses.

## 1. Population frame (agreed with the user, 1 Dec 2026)
| Item | Value | Source |
|---|---|---|
| Tier-1 cities | Delhi NCR, Mumbai, Kolkata, Chennai, Bengaluru, Hyderabad, Ahmedabad, Pune | Govt. of India HRA "X-class" cities (Dept. of Expenditure; 2015 upgrade of Pune and Ahmedabad) |
| City counts (n = 120) | Mumbai 26, Delhi 23, Kolkata 20, Chennai 12, Bengaluru 12, Hyderabad 11, Ahmedabad 9, Pune 7 | Census 2011 urban-agglomeration populations (MoHUA): 18.4, 16.3, 14.1, 8.7, 8.5, 7.8, 6.4, 5.1 million |
| Gender | 60 women, 60 men | User choice (Census 2011 ratio would give 56/64) |
| Age | 21–24: 40, 25–29: 36, 30–34: 26, 35–40: 18 | User choice (online samples skew young) |
| Occupation | 48 students, 54 salaried, 18 founders/freelancers | Agreed frame; PLFS 2023-24: urban workers more often salaried (47–49%) than self-employed (40–42%); AISHE 2021-22: 4.33 crore in higher education, GER 28.4% (women ≥ men) |
| Form version | 60 odd birth months (version 1), 60 even (version 2) | Balanced within gender × occupation |

## 2. Persona attributes and their sources
- **Pay:** Indeed PayMap 2025 metro anchors (~₹28k/month at 0–2 yrs, ~₹46k at 2–5 yrs, ~₹67k at 5–8 yrs), multiplied by a role factor (0.7 for school teachers to 3.0 for investment banking analysts); +8%/yr beyond 8 years (assumption). PLFS 2023-24 urban salaried average ₹24.4k used as a lower bound. Student allowances ₹6–25k (assumption); stipends for articleship, internship and PhD ₹15–37k.
- **Fitness:** Gympik survey of 1.06 M people aged 20–35 in Delhi, Bengaluru, Mumbai and Hyderabad found 30% with a gym membership; Time Use Survey 2024 found 19.5% of urban men and 8.1% of urban women exercise on a given day. Used: 30% of men and 18% of women exercise regularly (×1.2 at 30 and under, ×0.85 above).
- **Trekking:** about 8% (assumption), higher for travel-business founders.
- **Foreign travel:** Ministry of Tourism, 27.9 M departures (2023) to 32.7 M (2025); Europe is about 13% of departures. Used: 8% of students, 12–57% of workers (rising with income) have travelled abroad; 28% of travellers have visited Europe.
- **Shopping apps:** BofA quick-commerce survey (Nov 2025): Blinkit 31%, Swiggy Instamart 19%, Flipkart Minutes 14%, Zepto 12%; Blinkit strongest in North and East, Instamart in the South, Zepto and Blinkit in the West. Gen Z is about half of Myntra's and Amazon Fashion's shoppers; beauty is about 1 in 5 units on Myntra (Myntra, Amazon via trade press).
- **Gig and freelance work:** NITI Aayog (2022): 7.7 M gig workers, 22% in high-skill work.
- **Taste traits (0–1 scores):** luxury orientation (from income rank and role), design savvy (from role: designers, architects and marketers high), traditional taste (rises with age), nature affinity, beauty involvement (women higher; skincare and fashion roles higher), foodie. Each has a stated rule plus a small person-level spread.
- **Survey style:** extreme 30%, moderate 45%, middle 13%, agreeable 12%, plus 5 careless respondents (about 4%). Basis: Harzing (2006, International Journal of Cross Cultural Management) finds Indian respondents show more agreeing and extreme responding than East Asian ones.
- **Names:** fictional, chosen to fit each persona's family region and language. Family regions are weighted by each city's known migrant mix (assumption).

## 3. Brand awareness ("Which brands did you know before today?")
Base probabilities from India market-presence research, adjusted by persona traits:
Colgate 97% (Kantar Brand Footprint India 2024); 7UP 92%; Reebok 86% (+8% if exercises; 210+ stores via ABFRL); Quaker 78% (+10% if exercises; in India since 2006); Coca-Cola Zero 62–77% (younger = higher; launched 2014, relaunched 2022); Heinz 50–70% (ketchup since 2000, ~6% share per Outlook Business); CoverGirl women 6–41% depending on beauty involvement, men 3% (no official India launch found); hummel 6% (+15% if exercises; online since 2018); Payless 5–27% (Reliance franchise stores 2014; higher for 28+ and stores' cities); Mammut 1% (+25% for trekkers); Natura Siberica, Amedei and Omorovicza 0.5–9% (niche importers); all other European brands 0.3–0.5%, up to ~10% for those who have been to Europe.

## 4. How each rating was produced
1. **Logo first-impression profile:** a base 1–7 score per parameter for an Indian 21–40 viewer, set by viewing each logo (table below).
2. **Trait shifts** (c(x) = 2·(x − 0.5), so −1 to +1):
   - Approachable += 0.5·knew brand + 0.5·nature cue·c(nature affinity) + 0.4·ornate cue·c(traditional) + 0.4·bold cue·c(youth) + 0.3·luxury cue·c(luxury orientation)
   - Premium += brand-image shift·knew brand + 0.8·luxury cue·c(luxury) + 0.4·luxury cue·c(design savvy) + 0.6·minimal cue·c(design savvy) − 0.5·bold cue·c(design savvy) + 0.5·ornate cue·c(traditional) + 0.3·gold cue·c(traditional)
   - Exciting += brand shift·knew brand + 0.8·bold cue·c(youth) + sport cue·(+0.42 if exercises, −0.21 if not) − 0.25·(ornate + luxury cue)·c(youth)
   - Brand-image shifts if known: Reebok premium +0.6, Heinz +0.3 (costlier than Indian ketchups), CoverGirl +0.3, Coca-Cola Zero +0.2 premium and +0.3 exciting, 7UP −0.2 premium and +0.2 exciting, Colgate −0.3, Payless −0.3.
   - Youth = (40 − age)/19.
3. **Beauty logos:** distance from 4 scaled by 0.8 + 0.4·beauty involvement (involved shoppers tell beauty logos apart more).
4. **Scale style:** 4 + (x − 4)·stretch (+0.45 for agreeable), with stretch 1.55 (extreme), 1.1 (moderate), 0.55 (middle), 1.0 (agreeable).
5. **Person-level deviation:** a fixed, seeded deviation (normal, sd 0.45, capped at ±1) per rating, so similar personas don't answer identically. Rounded and clipped to 1–7.
6. **Careless respondents:** two straight-liners (all 5s, all 4s), one who repeats one number per logo, and two random clickers. Only the all-4s straight-liner passes the attention row by chance.

Seeds: personas 20261201, ratings 777, write-up 99. The scripts are in this folder (gen.py, fill.py, write.py) and reproduce every file exactly.

## 5. Logo first-impression profiles (base, before trait shifts)
| Code | Brand | Industry | Approachable | Premium | Exciting | First impression |
|---|---|---|---|---|---|---|
| L01 | Natura Siberica | beauty | 3.6 | 4.6 | 2.6 | Monochrome ornate seal with fine text: looks artisanal and organic but busy and hard to read |
| L02 | hummel | fashion | 4.6 | 3.4 | 4.4 | Chunky rounded black wordmark with a bee mark: friendly, sporty, a bit cartoonish |
| L03 | Lurisia | beverages | 3.8 | 4.8 | 3.2 | Black line-art figure at a spring with quirky letters; the words "PREMIUM BEVERAGES" are printed under it |
| L04 | Amedei | food | 3.0 | 6.2 | 3.0 | Black square with gold border and gold monogram: reads like luxury chocolate or mithai-box packaging |
| L05 | Payless | fashion | 5.0 | 2.0 | 3.6 | Orange rounded wordmark; the name itself says "pay less", which reads as cheap |
| L06 | Coca-Cola Zero | beverages | 4.8 | 4.6 | 5.3 | Black box with the red Coca-Cola script: familiar, sleek and energetic |
| L07 | Quaker Oats | food | 5.2 | 3.4 | 2.6 | Smiling old man in a hat (two versions): wholesome, trustworthy, a bit old-fashioned |
| L08 | Colgate | beauty | 5.5 | 3.0 | 4.0 | Red slanted box with white italic text: the everyday toothpaste everyone has at home |
| L09 | Kofola | beverages | 5.1 | 3.0 | 4.6 | Orange leaf-heart icon and chunky brown italic wordmark: playful, casual |
| L10 | Taffel | food | 4.6 | 2.2 | 5.8 | Yellow-red lightning burst with "THE ORIGINAL SNACKS": loud chips-packet energy |
| L11 | Omorovicza | beauty | 4.4 | 5.6 | 3.0 | Soft teal circle with fine sunburst lines and thin serif text: calm spa-like luxury |
| L12 | Rodd & Gunn | fashion | 3.4 | 5.4 | 2.6 | Black serif capitals with a hunting dog and "NEW ZEALAND": old-money, formal |
| L13 | Faguo | fashion | 4.8 | 4.2 | 3.0 | Dark green box, white tree, clean sans-serif: calm, eco, modern |
| L14 | Urtekram | beauty | 4.2 | 4.4 | 3.4 | Black arched letters around a botanical sketch with "NORDIC BEAUTY": herbal, craft |
| L15 | Kraš | food | 4.2 | 3.8 | 4.2 | Red ornate crest with "1911": heritage badge, festive red |
| L16 | Fructal | beverages | 4.8 | 2.6 | 3.8 | Apple tree illustration over red outlined letters: fruity but dated, like an old juice label |
| L17 | 7UP | beverages | 5.4 | 3.0 | 5.4 | Green 7 with red "up" dot: fun, fizzy, familiar |
| L18 | Reebok | fashion | 4.4 | 4.6 | 5.0 | Bold black wordmark with red delta: sporty, confident, known sportswear |
| L19 | CoverGirl | beauty | 4.0 | 4.8 | 3.2 | Two small thin black wordmarks: minimal fashion-magazine look, low energy |
| L20 | Heinz | food | 5.2 | 4.0 | 4.4 | Red keystone with white script: classic, a bit premium for ketchup in India |
| L21 | Maison Dandoy | food | 3.6 | 5.4 | 2.4 | Black circular text, windmill, "Depuis 1829" in French: European patisserie heritage |
| L22 | Radenska | beverages | 5.2 | 3.4 | 3.8 | Green box, white script and three red hearts: cheerful, warm, slightly retro |
| L23 | Mammut | fashion | 4.2 | 3.6 | 5.0 | Red circle with a black mammoth over a black bar: rugged, bold, outdoorsy |
| L24 | Magrada | beauty | 4.8 | 5.8 | 3.6 | Gold lotus and gold gradient capitals: lotus and gold read as auspicious and premium in India |

Cue weights per logo (luxury, ornate, nature, bold, minimal, gold, sport) are in logo_profiles.json.

## 6. Limitations (state these in the report)
- **Not real data:** the panel shows what one AI expects people to say, not what people said.
- **Same AI as the rater:** the AI that wrote these profiles also made the study's AI ratings. The panel did not use the model or its predictions, but it shares the AI's view of logos, so agreement between the panel and the model is not independent evidence.
- **Assumed weights:** the trait weights are assumptions (stated above), not estimated from data.
- **Built from aggregates:** sources describe whole populations, not this exact group (e.g., Gympik covers 20–35 only, and fresher pay is not split by role).
- **Old census:** Census 2011 is the latest official count; Bengaluru and Hyderabad have grown faster since.
- **Separate from humans:** use the panel only as a labelled comparison ("does an AI panel reproduce human judgements?"), never as extra respondents.
