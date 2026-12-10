Write a single Google Apps Script function, createLogoWave2Form(), that builds a Google Form for an academic logo survey. Give me the complete code in one block, ready to paste into script.google.com and run. Follow this spec exactly.

IMAGES
- 24 logo images are in a Google Drive folder named "logo_wave2_images", named L01.png to L24.png (white background, 800x500).
- Look the folder up by name. If a file name appears more than once, use the most recently updated one. If the folder or any image is missing, stop with a clear error naming it.

FORM SETTINGS
- Title: "Logo Check!"
- Do not collect emails. Show a progress bar. No "submit another response" link. Confirmation message: "Thank you! Your answers have been recorded."
- Description (use as written):
"Thank you for taking part! This short survey is part of a marketing research project at IIM Ahmedabad about how people perceive brand logos. It takes about 2-3 minutes.

HOW IT WORKS
You will see 12 logos, one at a time. Each logo comes with its industry. For each logo, rate three things on a scale from 1 to 7.

PLEASE KEEP IN MIND
Go with your first impression. Judge only how the LOGO looks, not how you feel about the company, its products or its prices. There are no right or wrong answers.

YOUR PRIVACY
Your answers are anonymous. We do not collect your name or email, and the answers are used only for this academic project. By continuing, you agree to take part."

PAGE 1 (first section, no page break before it)
- Required multiple-choice question: "In which month were you born?" with the 12 months January to December as choices. This only decides which set of logos the person sees.
- Odd months (January, March, May, July, September, November) go to the first page of VERSION 1. Even months go to the first page of VERSION 2. Use createChoice(value, pageBreakItem) for this navigation.

DEFINITIONS (no separate page: put this text in the help text of the FIRST logo page of each version, under the industry line)
"APPROACHABLE: friendly, warm and easy to relate to. The opposite is cold, distant or formal.
PREMIUM: luxurious, upscale and prestigious, worth paying extra for. The opposite is basic, budget or everyday.
EXCITING: energetic, bold and lively. The opposite is calm, quiet or subdued.
A logo can be high on one and low on another, so judge each on its own."

LOGO PAGES (one page per logo; 12 pages per version)
- Each logo page = a page break titled "Logo N of 12" (N = position), with help text "Industry: <industry>" (on position 1, put the industry line first and then the definitions text above).
- Then an image item with that logo, centred.
- Then ONE required grid question (addGridItem):
  - Title: "Logo N of 12 (<code>)", e.g. "Logo 3 of 12 (L03)". Keep the code in the title exactly like this: it is used to match answers to logos in the analysis.
  - Help text: "1 = not at all, 7 = very much"
  - Rows: "Approachable", "Premium", "Exciting"
  - Columns: "1", "2", "3", "4", "5", "6", "7"
  - setRequired(true) so every row must be answered.
- ATTENTION CHECK: on position 6 of BOTH versions only, add a fourth row: "For this row, please select 4". Keep it in the same grid.

The logos, in order:
| version | position | code | file | industry | brand (do NOT show to respondents) |
|---|---|---|---|---|---|
| 1 | 1 | L01 | L01.png | Beauty & personal care | Natura Siberica |
| 1 | 2 | L02 | L02.png | Fashion, apparel & footwear | hummel |
| 1 | 3 | L03 | L03.png | Non-alcoholic beverages | Lurisia |
| 1 | 4 | L04 | L04.png | Packaged food & snacks | Amedei |
| 1 | 5 | L05 | L05.png | Fashion, apparel & footwear | PayLess |
| 1 | 6 | L06 | L06.png | Non-alcoholic beverages | Coca-Cola Zero |
| 1 | 7 | L07 | L07.png | Packaged food & snacks | Quaker Oats |
| 1 | 8 | L08 | L08.png | Beauty & personal care | Colgate |
| 1 | 9 | L09 | L09.png | Non-alcoholic beverages | Kofola |
| 1 | 10 | L10 | L10.png | Packaged food & snacks | Taffel |
| 1 | 11 | L11 | L11.png | Beauty & personal care | Omorovicza |
| 1 | 12 | L12 | L12.png | Fashion, apparel & footwear | Rodd & Gunn |
| 2 | 1 | L13 | L13.png | Fashion, apparel & footwear | Faguo |
| 2 | 2 | L14 | L14.png | Beauty & personal care | Urtekram |
| 2 | 3 | L15 | L15.png | Packaged food & snacks | Kraš |
| 2 | 4 | L16 | L16.png | Non-alcoholic beverages | Fructal |
| 2 | 5 | L17 | L17.png | Non-alcoholic beverages | 7UP |
| 2 | 6 | L18 | L18.png | Fashion, apparel & footwear | Reebok |
| 2 | 7 | L19 | L19.png | Beauty & personal care | CoverGirl |
| 2 | 8 | L20 | L20.png | Packaged food & snacks | Heinz |
| 2 | 9 | L21 | L21.png | Packaged food & snacks | Maison Dandoy |
| 2 | 10 | L22 | L22.png | Non-alcoholic beverages | Radenska |
| 2 | 11 | L23 | L23.png | Fashion, apparel & footwear | Mammut |
| 2 | 12 | L24 | L24.png | Beauty & personal care | Magrada |

END OF EACH VERSION
- After the 12 logo pages of a version, add one page titled "Almost done" with a required checkbox question: "Which of these brands did you know before today? Tick all that apply." Choices = the 12 brand names of THAT version in the table order, plus a final choice "None of these". Use the brand names exactly as in the table.

FINAL SHARED PAGE (both versions end here)
- Page titled "About you" with two required multiple-choice questions:
  1. "Your age group": "Under 22", "22-25", "26-30", "31-40", "Above 40"
  2. "Are you currently a student at IIM Ahmedabad?": "Yes", "No"

NAVIGATION (important)
- Order of items in the form: page 1 -> Version 1 (12 logo pages + its "Almost done" page) -> Version 2 (12 logo pages + its "Almost done" page) -> "About you".
- Version 1's "Almost done" page must jump to "About you", skipping Version 2. In Apps Script, the jump after a page is set on the page break that starts the NEXT page: so call setGoToPage(aboutYouPageBreak) on the page break that starts Version 2's first logo page (position 1 of Version 2). That page break is still reachable directly from the month question, because navigation from a choice goes straight to it.
- Create the "About you" page break early enough to reference it, or set the navigation after all pages exist (preferred: build everything first, then set navigation).

OUTPUT
- After building, Logger.log the form's edit URL and published URL.
- Also link the form to a new response spreadsheet named "Logo Check responses".
- Add short comments in the code. Do not add any questions beyond this spec.
