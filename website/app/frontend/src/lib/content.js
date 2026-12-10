export const GENERAL = "General (average of the four industries)";
export const INDUSTRIES = [
  "Beauty & personal care",
  "Beverages – non-alcoholic",
  "Fashion, apparel & footwear",
  "Packaged food & snacks",
  GENERAL,
];
export const shortIndustry = (i) => (i === GENERAL ? "General" : i);

export const PARAMS = ["approachability", "premiumness", "excitement"];

export const PARAM_META = {
  approachability: {
    label: "Approachable",
    adj: "approachable",
    color: "#14B8A6",
    ink: "#0F766E",
    soft: "#F0FDFA",
    def: "Friendly, warm and easy to relate to. Opposite: cold, distant, formal.",
    short: "friendly, warm, easy to relate to (vs cold, distant, formal)",
  },
  premiumness: {
    label: "Premium",
    adj: "premium",
    color: "#4338CA",
    ink: "#3730A3",
    soft: "#EEF2FF",
    def: "Luxurious, upscale, high-end. Opposite: basic, budget, everyday.",
    short: "luxurious, upscale, high-end (vs basic, budget, everyday)",
  },
  excitement: {
    label: "Exciting",
    adj: "exciting",
    color: "#F97316",
    ink: "#C2410C",
    soft: "#FFF7ED",
    def: "Energetic, bold, lively, youthful. Opposite: calm, quiet, subdued.",
    short: "energetic, bold, lively (vs calm, quiet, subdued)",
  },
};

export const CONFIDENCE_TIP = {
  High: "In a survey of 152 people, the study’s predictions matched the human majority on 8 of 8 logo pairs. On 16 brand-new logos, the AI rating tracked people’s premium ratings closely (r = 0.79), even with brand names hidden.",
  Medium: "People agreed with the prediction on 5 of 8 logo pairs, but agreement on brand-new logos was weak. Brand familiarity can override design.",
  Experimental: "Excitement was the hardest dimension for both the AI and people to judge from a static logo. Treat this score as indicative.",
};

export const STUDY_TITLE = "Assessing Positioning Signals in Brand Logos: An AI–Human Comparative Study";
export const POSITIONING_NOTE = "LogoLens rates what the logo signals on its own. It does not know your brand's intended positioning, prices or market. Compare the scores with the position you are aiming for.";
export const FAMILIARITY_NOTE = "Well-known brands get a boost: in our survey, knowing a brand raised approachability by about 0.5 and premiumness by about 0.4 points. Scores here assume the viewer does not know the brand.";
export const GAP_NOTE = "The overall impression differs from the design-attribute estimate. This usually happens when cues such as gold, heritage marks or lettering style carry the meaning.";

export const GLOSSARY = {
  roundness: { label: "Roundness", tip: "Soft curves vs sharp corners. Rounder logos tend to feel friendlier; angular ones more premium." },
  lightness: { label: "Lightness", tip: "How light the main colour is (0 = black, 100 = white). Darker colours tend to feel more premium." },
  vividness: { label: "Vividness", tip: "How saturated the main colour is. Vivid colours feel energetic; muted ones more upscale." },
  n_colours: { label: "Number of colours", tip: "Colours covering at least 5% of the logo. Fewer colours tend to look more premium." },
  complexity: { label: "Complexity", tip: "Amount of visual detail. Simpler logos tend to look more premium." },
  symmetry: { label: "Symmetry", tip: "Left-right mirror balance. Asymmetric logos tend to feel more dynamic and exciting." },
  warm_hue: { label: "Warmth", tip: "Red, orange and yellow are warm; blue, green and neutrals are cool. Warm colours tend to feel more exciting." },
  descriptiveness: { label: "Descriptiveness", tip: "Does the logo show what the brand does? Descriptive logos tend to feel more approachable." },
  dominance: { label: "Main-colour share", tip: "Share of the logo covered by its main colour." },
  contrast: { label: "Contrast", tip: "Contrast of the main colour against a white background (WCAG ratio)." },
};

export const ATTR_ROWS = [
  { key: "roundness", name: "Roundness", fmt: (v) => `${v.toFixed(1)} / 7`, domain: [1, 7], note: "1 = angular, 7 = rounded" },
  { key: "symmetry", name: "Symmetry", fmt: (v) => `${v.toFixed(1)} / 7`, domain: [1, 7], note: "1 = asymmetric, 7 = mirror-symmetric" },
  { key: "complexity", name: "Visual complexity", fmt: (v) => `${v.toFixed(1)} / 7`, domain: [1, 7], note: "1 = very simple, 7 = very detailed" },
  { key: "descriptiveness", name: "Descriptiveness", fmt: (v) => `${v.toFixed(1)} / 7`, domain: [1, 7], note: "1 = abstract, 7 = shows the product" },
  { key: "lightness", name: "Lightness of main colour", fmt: (v) => v.toFixed(0), domain: [0, 100], note: "0 = black, 100 = white" },
  { key: "vividness", name: "Colour vividness", fmt: (v) => v.toFixed(0), domain: [0, 130], note: "0 = grey; 60+ = very vivid" },
  { key: "n_colours", name: "Number of colours", fmt: (v) => `${v}`, domain: [1, 6], note: "colours covering ≥ 5% of the logo" },
  { key: "warm_hue", name: "Colour warmth", fmt: (v) => v.toFixed(2), domain: [0, 1], note: "0 = cool/neutral, 1 = red/orange/yellow" },
  { key: "dominance", name: "Main colour share", fmt: (v) => `${Math.round(v * 100)}%`, domain: [0, 1], note: "share covered by the main colour" },
  { key: "contrast", name: "Contrast vs white background", fmt: (v) => `${v.toFixed(1)} : 1`, domain: [1, 21], note: "WCAG ratio, 1–21" },
];

export const DISCLAIMER =
  "LogoLens gives estimates based on a 2026 academic study of 193 brand logos in four industries and two waves of human surveys. Headline scores are holistic AI ratings; design-based estimates explain them. Scores show tendencies, not guarantees; real perception also depends on brand familiarity, context and audience. Excitement is experimental.";

export const FAQ = [
  { q: "Is this AI?", a: "Yes, in two ways. The headline score is a holistic rating of the whole logo by a vision AI. The design-based estimate comes from measured design features and a research-based model; an AI also rates descriptiveness and writes the summary." },
  { q: "Why are there two scores?", a: "The headline is a holistic AI rating, which predicted people best in our tests. The design-based estimate explains which features drive the reading." },
  { q: "Why does the industry matter?", a: "The same design reads differently by category. We compare your logo with brands in the same industry." },
  { q: "Why is Excitement 'experimental'?", a: "Excitement was the hardest dimension for both the AI and people to judge from a static logo. Treat it as indicative." },
  { q: "Does knowing the brand change things?", a: "Yes. Familiar brands look more approachable and premium. The tool scores the logo as a stranger would see it." },
  { q: "Which logos work best?", a: "See Upload guidelines.", link: "/guidelines" },
  { q: "Do you keep my logo?", a: "No. It is analysed and discarded. Nothing is stored unless you download the report." },
  { q: "My score looks off?", a: "Upload the logo on a plain white or transparent background, cropped to the logo, without mock-ups or photos." },
];

export const EXAMPLES = [
  { id: "coca-cola-zero", file: "coca_cola_zero.png", label: "Coca-Cola Zero", industry: "Beverages – non-alcoholic" },
  { id: "7up", file: "7up.png", label: "7UP", industry: "Beverages – non-alcoholic" },
  { id: "heinz", file: "heinz.png", label: "Heinz", industry: "Packaged food & snacks" },
  { id: "omorovicza", file: "omorovicza.png", label: "Omorovicza", industry: "Beauty & personal care" },
  { id: "magrada", file: "magrada.png", label: "Magrada", industry: "Beauty & personal care" },
  { id: "mammut", file: "mammut.png", label: "Mammut", industry: "Fashion, apparel & footwear" },
];
