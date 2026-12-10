import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { MaskedLines, Reveal } from "@/components/motion/Reveal";
import { STUDY_TITLE } from "@/lib/content";

const Sec = ({ n, title, children }) => (
  <Reveal className="grid gap-4 md:grid-cols-[180px_1fr] py-10 border-t border-slate-200">
    <p className="font-mono text-sm text-slate-600">{String(n).padStart(2, "0")}</p>
    <div className="min-w-0">
      <h2 className="font-display text-2xl font-medium">{title}</h2>
      <div className="mt-4 text-slate-700 leading-relaxed space-y-4 max-w-3xl">{children}</div>
    </div>
  </Reveal>
);

const Table = ({ head, rows, testId }) => (
  <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white" data-lenis-prevent data-testid={testId}>
    <table className="w-full text-sm min-w-[520px]">
      <thead className="bg-slate-50 text-left">
        <tr>{head.map((h) => <th key={h} className="px-4 py-3 font-semibold text-slate-800">{h}</th>)}</tr>
      </thead>
      <tbody className="divide-y divide-slate-100">
        {rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j} className="px-4 py-3 text-slate-700">{c}</td>)}</tr>)}
      </tbody>
    </table>
  </div>
);

const Split = () => (
  <div className="flex h-10 rounded-xl overflow-hidden text-xs font-semibold text-white">
    <motion.div initial={{ width: 0 }} whileInView={{ width: "69.4%" }} viewport={{ once: true }} transition={{ duration: 1.2 }} className="bg-slate-900 flex items-center px-3 whitespace-nowrap">134 training</motion.div>
    <div className="flex-1 bg-indigo-700 flex items-center px-3 whitespace-nowrap">59 test</div>
  </div>
);

export default function Method() {
  return (
    <div data-testid="method-page">
      <section className="max-w-7xl mx-auto px-5 sm:px-8 pt-14 sm:pt-20 grid gap-10 lg:grid-cols-[1.2fr_0.8fr] items-end">
        <div>
          <p className="eyebrow">How it works</p>
          <MaskedLines as="h1" lines={["Can AI read a logo", "the way people do?"]} className="font-display text-4xl sm:text-5xl lg:text-6xl font-medium mt-4 leading-[1.05]" />
          <p className="text-base md:text-lg text-slate-700 mt-6 max-w-2xl">The research behind LogoLens, how the model was built and validated, and where it falls short.</p>
        </div>
        <motion.div initial={{ clipPath: "inset(0 0 100% 0)" }} animate={{ clipPath: "inset(0 0 0% 0)" }} transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1], delay: 0.3 }}
          className="rounded-2xl overflow-hidden aspect-[4/3] bg-slate-200">
          <img src="/img/sketch.jpg" alt="Logo sketches on paper with a pencil" className="w-full h-full object-cover" />
        </motion.div>
      </section>

      <div className="max-w-7xl mx-auto px-5 sm:px-8 mt-16">
        <Sec n={1} title="The question">
          <p>Can AI read the positioning signals in a logo the way people do?</p>
        </Sec>
        <Sec n={2} title="What we measured">
          <p>Three dimensions — <b className="text-teal-700">Approachable</b>, <b className="text-indigo-700">Premium</b> and <b className="text-orange-700">Exciting</b> — and nine design attributes measured from pixels.</p>
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="card p-5">
              <p className="font-semibold text-slate-950">Colour</p>
              <p className="text-sm mt-2">Hue, lightness, vividness, dominance and contrast. Measured by clustering the logo's pixels in the perceptual CIELAB colour space.</p>
            </div>
            <div className="card p-5">
              <p className="font-semibold text-slate-950">Shape and design</p>
              <ul className="text-sm mt-2 space-y-1.5">
                <li><b>Roundness:</b> the share of the outline's turning that happens at sharp corners.</li>
                <li><b>Symmetry:</b> the logo compared with its mirror image.</li>
                <li><b>Complexity:</b> compressed file size and the number of separate shapes.</li>
                <li><b>Descriptiveness:</b> how literally the logo shows the business, rated 1–7.</li>
              </ul>
            </div>
          </div>
          <Table testId="drivers-table" head={["Dimension", "Design drivers (direction)"]} rows={[
            ["Approachability", "roundness ↑, descriptiveness ↑, lightness ↑"],
            ["Premiumness", "roundness ↓, lightness ↓, vividness ↓, number of colours ↓, complexity ↓"],
            ["Excitement", "symmetry ↓, vividness ↑, warm hue ↑"],
          ]} />
        </Sec>
        <Sec n={3} title="How the AI was built">
          <p>193 real logos in four industries. An AI rater scored the 134 training logos (59 were held back for the survey) and was checked against 10 classmates.</p>
          <Split />
          <div className="grid grid-cols-3 gap-3">
            {[["0.74", "Approachability", "#0F766E"], ["0.80", "Premiumness", "#4338CA"], ["0.69", "Excitement", "#C2410C"]].map(([r, l, c]) => (
              <div key={l} className="card p-4">
                <p className="font-display text-2xl sm:text-3xl font-medium" style={{ color: c }}>r = {r}</p>
                <p className="text-xs font-semibold mt-1">AI rater vs 10 classmates · {l}</p>
              </div>
            ))}
          </div>
          <p>A literature-based design model reproduced the AI rater's scores better than a model trained on them: <b className="text-slate-950">r = 0.45</b> vs <b className="text-slate-950">0.22</b>.</p>
        </Sec>
        <Sec n={4} title="Tested against people, twice">
          <div className="grid gap-4 md:grid-cols-2">
            <div className="card p-5" data-testid="wave1-card">
              <p className="eyebrow">Wave 1</p>
              <p className="text-sm mt-3">152 people compared 8 pairs of held-back logos on a 7-point scale (1 = Logo A much more, 4 = about equal, 7 = Logo B much more). The study's predictions matched the human majority on:</p>
              <div className="mt-4 space-y-2.5">
                {[["Premiumness", 8, "#4338CA"], ["Approachability", 5, "#14B8A6"], ["Excitement", 2, "#F97316"]].map(([l, n, c]) => (
                  <div key={l} className="grid grid-cols-[110px_1fr_36px] items-center gap-2 text-sm">
                    <span className="font-semibold">{l}</span>
                    <span className="h-2.5 rounded-full bg-slate-100 overflow-hidden">
                      <motion.span className="block h-full rounded-full" style={{ background: c }} initial={{ width: 0 }} whileInView={{ width: `${(n / 8) * 100}%` }} viewport={{ once: true }} transition={{ duration: 1 }} />
                    </span>
                    <span className="font-mono text-right">{n}/8</span>
                  </div>
                ))}
              </div>
              <p className="text-sm mt-4">On premiumness the predictions agreed with people as well as a typical person does.</p>
            </div>
            <div className="card p-5" data-testid="wave2-card">
              <p className="eyebrow">Wave 2</p>
              <p className="text-sm mt-3">24 logos, with predictions saved before any responses came in. 26 people (after attention checks) rated them, alongside 116 AI-simulated respondents built from Indian population statistics, reported separately.</p>
              <div className="mt-4 rounded-xl bg-indigo-50 border border-indigo-200 p-4" data-testid="wave2-headline">
                <p className="font-display text-3xl font-medium text-indigo-700">r = 0.79</p>
                <p className="text-xs font-semibold text-slate-700 mt-1">AI rating vs the 26 people · premiumness · 16 unseen logos</p>
              </div>
              <p className="text-sm mt-3">Among the 26 people, the AI rating predicted premiumness on the 16 unseen logos well (r = 0.79), including with brand names masked. Approachability and excitement were not predicted reliably.</p>
            </div>
          </div>
        </Sec>
        <Sec n={5} title="What shapes perception">
          <p>Industry and brand familiarity matter most; warm colours make logos look more approachable; serif lettering, restrained colour and gold read as premium.</p>
        </Sec>
        <Sec n={6} title="Limits">
          <ul className="list-disc pl-5 space-y-2">
            <li>Small set of survey logos.</li>
            <li>Mostly international brands shown to an Indian audience.</li>
            <li>Culture shapes how colours and shapes are read.</li>
            <li>Excitement is hard to judge from a static logo.</li>
          </ul>
          <p className="text-sm">{STUDY_TITLE}. IIM Ahmedabad Project Course, 2026. <Link to="/team" className="font-semibold text-indigo-700 hover:underline">Meet the team</Link></p>
        </Sec>
      </div>
    </div>
  );
}
