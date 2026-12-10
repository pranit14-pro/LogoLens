import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Flag, Loader2, ArrowUpRight, Shuffle } from "lucide-react";
import { Dropzone } from "@/components/analyse/Dropzone";
import { IndustrySelect } from "@/components/analyse/IndustrySelect";
import { ConfidenceBadge } from "@/components/common/ConfidenceBadge";
import { MaskedLines, Reveal } from "@/components/motion/Reveal";
import { PARAMS, PARAM_META } from "@/lib/content";
import { compareLogos, loadExample } from "@/lib/api";
import { Tip } from "@/components/common/Tip";
import { DESIGN_TIP } from "@/components/results/ScoreCard";

const useSlot = () => {
  const [file, setFile] = useState(null);
  const [url, setUrl] = useState(null);
  const [error, setError] = useState(null);
  const take = (f) => { setFile(f); setUrl((o) => { if (o) URL.revokeObjectURL(o); return URL.createObjectURL(f); }); };
  return { file, url, error, setError, take };
};

const Tug = ({ p, v }) => {
  const m = PARAM_META[p];
  const gap = v?.gap ?? 0;
  const left = 50 - Math.max(-1, Math.min(1, gap / 6)) * 50;
  const text = v?.winner === "About equal" ? "About equal" : `${v?.winner} looks more ${m.adj}`;
  return (
    <div className="card p-5 sm:p-6" data-testid={`compare-tug-of-war-${p}`}>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="font-display text-lg font-medium" style={{ color: m.ink }}>{m.label}</h3>
        <ConfidenceBadge level={v?.confidence} testId={`compare-confidence-${p}`} />
      </div>
      <div className="mt-6 grid grid-cols-[28px_1fr_28px] items-center gap-3">
        <span className={`font-display text-base text-center rounded-lg py-1 ${v?.winner === "A" ? "bg-slate-900 text-white" : "text-slate-700"}`}>A</span>
        <div className="relative h-4 rounded-full bg-slate-100">
          <span className="absolute left-1/2 -top-1.5 -bottom-1.5 w-px bg-slate-500" />
          <motion.span className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-7 h-7 rounded-full border-[3px] border-white shadow-md grid place-items-center"
            style={{ background: m.color }} initial={{ left: "50%" }} animate={{ left: `${left}%` }} transition={{ type: "spring", stiffness: 60, damping: 12, delay: 0.3 }} />
        </div>
        <span className={`font-display text-base text-center rounded-lg py-1 ${v?.winner === "B" ? "bg-slate-900 text-white" : "text-slate-700"}`}>B</span>
      </div>
      <div className="flex flex-wrap items-center justify-between gap-2 mt-5">
        <p className="font-semibold flex items-center gap-2" data-testid={`compare-verdict-${p}`}>
          {v?.winner !== "About equal" && <Flag size={16} className="text-slate-900" />} {text}
        </p>
        <p className="font-mono text-sm text-slate-700" data-testid={`compare-gap-${p}`}>gap {gap > 0 ? "+" : ""}{gap.toFixed(2)}</p>
      </div>
    </div>
  );
};

const Mini = ({ tag, res, url, onFull }) => {
  const hasH = res?.holistic?.available;
  return (
  <div className="card p-5" data-testid={`compare-mini-${tag}`}>
    <div className="flex items-center gap-4">
      <span className="checker w-20 h-20 rounded-xl border border-slate-200 grid place-items-center overflow-hidden shrink-0">
        <img src={url} alt={`Logo ${tag}`} className="max-w-[88%] max-h-[88%] object-contain" />
      </span>
      <div>
        <p className="font-display text-2xl font-medium">Logo {tag}</p>
        <button onClick={onFull} data-testid={`compare-full-report-${tag}`} className="text-sm font-semibold text-indigo-700 inline-flex items-center gap-1 hover:underline focus-ring rounded mt-1">
          See full report <ArrowUpRight size={14} />
        </button>
      </div>
    </div>
    <div className="grid grid-cols-3 gap-3 mt-5">
      {PARAMS.map((p) => (
        <div key={p} className="rounded-xl p-3" style={{ background: PARAM_META[p].soft }}>
          <p className="font-display text-2xl font-medium" style={{ color: PARAM_META[p].ink }}>{(hasH ? res.holistic.scores?.[p] : res?.scores?.[p]?.score)?.toFixed(1)}</p>
          <p className="text-[12px] font-semibold text-slate-700">{PARAM_META[p].label}</p>
          {hasH && <p className="text-[11px] text-slate-600 mt-0.5">Design-based estimate: {res?.scores?.[p]?.score?.toFixed(1)}</p>}
        </div>
      ))}
    </div>
    {hasH ? (
      <p className="text-xs font-semibold text-slate-700 mt-3 flex items-center gap-1.5" data-testid={`compare-score-label-${tag}`}>
        Big numbers: AI rating (checked against people in our study) <Tip testId={`compare-design-tip-${tag}`}>{DESIGN_TIP}</Tip>
      </p>
    ) : <p className="text-xs font-semibold text-slate-700 mt-3">Showing design-based estimate</p>}
  </div>
  );
};

export default function Compare() {
  const navigate = useNavigate();
  const A = useSlot(), B = useSlot();
  const [industry, setIndustry] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [res, setRes] = useState(null);

  const go = async () => {
    setLoading(true); setError(null);
    try { setRes(await compareLogos(A.file, B.file, industry)); }
    catch (e) { setError(e.message); }
    finally { setLoading(false); }
  };

  const example = async () => {
    A.take(await loadExample("coca_cola_zero.png"));
    B.take(await loadExample("7up.png"));
    setIndustry("Beverages – non-alcoholic");
  };

  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 pt-14 sm:pt-20" data-testid="compare-page">
      <p className="eyebrow flex items-center gap-2"><Flag size={14} /> Logo Race</p>
      <MaskedLines as="h1" lines={["Two logos.", "One verdict."]} className="font-display text-4xl sm:text-5xl lg:text-6xl font-medium mt-4 leading-[1.05]" />
      <p className="text-base md:text-lg text-slate-700 mt-5 max-w-2xl">See which one reads as more approachable, premium or exciting, and by how much. This mirrors the study's blind human survey, "Logo Race".</p>

      <Reveal className="card p-5 sm:p-7 mt-10">
        <div className="grid gap-6 md:grid-cols-2">
          {[["a", A], ["b", B]].map(([k, S]) => (
            <div key={k}>
              <p className="font-display text-lg font-medium mb-3">Logo {k.toUpperCase()}</p>
              <Dropzone file={S.file} previewUrl={S.url} onFile={S.take} error={S.error} setError={S.setError} testId={`compare-dropzone-${k}`} compact />
            </div>
          ))}
        </div>
        <div className="grid gap-4 md:grid-cols-[1fr_auto_auto] items-end mt-6">
          <div>
            <p className="text-sm font-semibold mb-1.5">Industry <span className="text-red-600">*</span></p>
            <IndustrySelect value={industry} onChange={setIndustry} testId="compare-industry-select" />
          </div>
          <button onClick={example} data-testid="compare-example-btn" className="h-12 rounded-full border border-slate-300 bg-white px-5 text-sm font-semibold inline-flex items-center justify-center gap-2 hover:border-slate-900 transition-colors focus-ring">
            <Shuffle size={16} /> Load example pair
          </button>
          <button onClick={go} disabled={!A.file || !B.file || !industry || loading} data-testid="btn-compare-race"
            className="h-12 rounded-full bg-slate-900 text-white px-8 text-sm font-semibold inline-flex items-center justify-center gap-2 hover:bg-indigo-700 transition-colors disabled:bg-slate-300 disabled:text-slate-600 focus-ring">
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Flag size={16} />} Compare
          </button>
        </div>
        {error && <p className="text-sm text-red-700 mt-4" role="alert" data-testid="compare-error">{error}</p>}
      </Reveal>

      {res && (
        <section className="mt-14 space-y-5" data-testid="compare-results">
          <h2 className="font-display text-2xl sm:text-3xl font-medium">Race result</h2>
          <div className="grid gap-5 lg:grid-cols-3">
            {PARAMS.map((p) => <Tug key={p} p={p} v={res.verdict?.[p]} />)}
          </div>
          <div className="grid gap-5 md:grid-cols-2 pt-4">
            <Mini tag="A" res={res.logo_a} url={A.url} onFull={() => navigate("/", { state: { file: A.file, industry } })} />
            <Mini tag="B" res={res.logo_b} url={B.url} onFull={() => navigate("/", { state: { file: B.file, industry } })} />
          </div>
          <p className="text-xs text-slate-600">"About equal" means the scores are within 0.25 of each other. {res.basis === "holistic" ? "Verdicts use the AI rating (checked against people in our study); design-based estimates are shown under each score." : "Showing design-based estimates (the holistic AI rating was unavailable). Descriptiveness uses the study default (2.0)."}</p>
        </section>
      )}
    </div>
  );
}
