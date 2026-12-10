import { Link } from "react-router-dom";
import { Check, X, Info, ArrowRight, ImageOff, Type, Droplets } from "lucide-react";
import { MaskedLines, Reveal } from "@/components/motion/Reveal";
import { EXAMPLES } from "@/lib/content";

const DO = [
  "Upload the logo on its own: the symbol, wordmark or both, as the brand uses it.",
  "Use PNG with a transparent background, or a plain white background. SVG converted to PNG works well.",
  "Use at least 300 × 300 pixels. Crop close to the logo with a little empty space around it.",
  "Use the official colours. If the brand has several versions, analyse the primary one.",
  "Pick the industry the brand actually sells in. Scores are benchmarked within the industry.",
];
const AVOID = [
  "Photos of signs, packaging, shirts or storefronts, and screenshots with other content around the logo.",
  "Logos with taglines, URLs or long text blocks attached, unless that is how the logo is always shown.",
  "Very small, blurry or heavily compressed images, and logos with drop shadows or mock-up effects.",
  "Animated or multi-frame files; only the first frame is analysed.",
];
const KNOW = [
  "The model was built on consumer brands in four industries: Beauty & personal care, Non-alcoholic beverages, Packaged food & snacks, and Fashion, apparel & footwear. Other industries can use \"General\", with lower confidence.",
  "Scores describe how the logo looks to someone who does not know the brand.",
  "Your logo is analysed and then discarded; nothing is stored.",
];
const BAD = [
  { l: "photo of a sign", Icon: ImageOff },
  { l: "logo with tagline", Icon: Type },
  { l: "blurry image", Icon: Droplets },
];

const List = ({ title, items, Icon, tone, testId }) => (
  <Reveal className="card p-6 sm:p-7 h-full" data-testid={testId}>
    <h2 className={`font-display text-xl font-medium flex items-center gap-2 ${tone}`}><Icon size={20} /> {title}</h2>
    <ul className="mt-5 space-y-3.5">
      {items.map((t) => <li key={t} className="text-[15px] text-slate-700 leading-relaxed flex gap-3"><span className="mt-2 w-1.5 h-1.5 rounded-full bg-slate-400 shrink-0" />{t}</li>)}
    </ul>
  </Reveal>
);

export default function Guidelines() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 pt-14 sm:pt-20" data-testid="guidelines-page">
      <p className="eyebrow">Upload guidelines</p>
      <MaskedLines as="h1" lines={["Getting the most", "accurate results"]} className="font-display text-4xl sm:text-5xl lg:text-6xl font-medium mt-4 leading-[1.05]" testId="guidelines-title" />

      <Reveal className="mt-12" data-testid="good-avoid-strip">
        <div className="grid gap-6 lg:grid-cols-[2fr_1fr]">
          <div>
            <p className="text-sm font-semibold text-green-800 flex items-center gap-1.5 mb-3"><Check size={16} /> Good</p>
            <div className="grid grid-cols-3 sm:grid-cols-6 gap-3">
              {EXAMPLES.map((e) => (
                <div key={e.id} className="aspect-square rounded-xl border-2 border-green-300 bg-white p-2 relative">
                  <img src={`/examples/${e.file}`} alt={`${e.label} logo, a good upload`} className="w-full h-full object-contain" />
                </div>
              ))}
            </div>
          </div>
          <div>
            <p className="text-sm font-semibold text-red-800 flex items-center gap-1.5 mb-3"><X size={16} /> Avoid</p>
            <div className="grid grid-cols-3 gap-3">
              {BAD.map(({ l, Icon }) => (
                <div key={l} className="aspect-square rounded-xl border-2 border-dashed border-red-300 bg-slate-200 grid place-items-center text-center p-2">
                  <span><Icon size={20} className="mx-auto text-slate-600" /><span className="block text-xs font-semibold text-slate-700 mt-1.5 leading-tight">{l}</span></span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </Reveal>

      <div className="grid gap-5 md:grid-cols-2 mt-10">
        <List title="Do" items={DO} Icon={Check} tone="text-green-800" testId="guidelines-do" />
        <List title="Avoid" items={AVOID} Icon={X} tone="text-red-800" testId="guidelines-avoid" />
      </div>
      <div className="mt-5">
        <List title="Good to know" items={KNOW} Icon={Info} tone="text-indigo-800" testId="guidelines-know" />
      </div>
      <Reveal className="mt-10">
        <Link to="/" data-testid="guidelines-cta-analyse" className="group inline-flex items-center gap-2 rounded-full bg-slate-900 text-white px-6 py-3 font-semibold hover:bg-indigo-700 transition-colors focus-ring">
          Analyse a logo <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
        </Link>
      </Reveal>
    </div>
  );
}
