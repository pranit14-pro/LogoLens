import { motion } from "framer-motion";
import { PARAM_META, shortIndustry, GAP_NOTE } from "@/lib/content";
import { ConfidenceBadge } from "@/components/common/ConfidenceBadge";
import { Tip } from "@/components/common/Tip";

export const DESIGN_TIP = "Calculated from measurable design features (shape, colour, lightness) using directions from published research. Use it to see why a logo scores as it does.";

const ARC = "M 14 70 A 56 56 0 0 1 126 70";

export const Gauge = ({ score, color, size = 140 }) => {
  const frac = Math.min(1, Math.max(0, (score - 1) / 6));
  const ang = Math.PI * (1 - frac);
  const nx = 70 + 56 * Math.cos(ang), ny = 70 - 56 * Math.sin(ang);
  return (
    <svg viewBox="0 0 140 84" width={size} height={size * 0.6} aria-hidden="true">
      <path d={ARC} fill="none" stroke="#E2E8F0" strokeWidth="12" strokeLinecap="round" />
      <motion.path d={ARC} fill="none" stroke={color} strokeWidth="12" strokeLinecap="round"
        initial={{ pathLength: 0 }} whileInView={{ pathLength: frac }} viewport={{ once: true }}
        transition={{ duration: 1.4, ease: [0.22, 1, 0.36, 1], delay: 0.15 }} />
      <motion.circle r="7" fill="#fff" stroke="#0F172A" strokeWidth="3"
        initial={{ cx: 14, cy: 70, opacity: 0 }} whileInView={{ cx: nx, cy: ny, opacity: 1 }} viewport={{ once: true }}
        transition={{ duration: 1.4, ease: [0.22, 1, 0.36, 1], delay: 0.15 }} />
      <text x="14" y="83" fontSize="9" fill="#475569" textAnchor="middle" fontFamily="JetBrains Mono">1</text>
      <text x="126" y="83" fontSize="9" fill="#475569" textAnchor="middle" fontFamily="JetBrains Mono">7</text>
    </svg>
  );
};

export const ScoreCard = ({ param, data, holistic, industry, index }) => {
  const m = PARAM_META[param];
  const pct = data?.industry_percentile ?? 0;
  const design = data?.score ?? 1;
  const hasH = holistic?.available && holistic?.scores?.[param] != null;
  const headline = hasH ? holistic.scores[param] : design;
  const bigGap = hasH && Math.abs(headline - design) > 1.5;
  const bench = `Design profile vs ${shortIndustry(industry)} logos in our study: higher than ${pct}%`;
  return (
    <motion.div initial={{ opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: 0.15 }}
      transition={{ duration: 0.7, delay: index * 0.1, ease: [0.22, 1, 0.36, 1] }}
      className="card p-6 relative overflow-hidden" data-testid={`score-gauge-${param}`}>
      <span className="absolute top-0 left-0 right-0 h-1" style={{ background: m.color }} />
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-display text-xl font-medium" style={{ color: m.ink }}>{m.label}</h3>
          <p className="text-xs text-slate-600 mt-1 leading-snug">{m.short}</p>
        </div>
        <ConfidenceBadge level={data?.confidence} testId={`confidence-badge-${param}`} />
      </div>
      <div className="flex items-end gap-4 mt-5">
        <Gauge score={headline} color={m.color} />
        <div className="pb-2">
          <p className="font-display text-5xl font-medium leading-none" data-testid={`score-value-${param}`}>{headline.toFixed(1)}</p>
          <p className="font-mono text-xs text-slate-600 mt-1">/ 7</p>
        </div>
      </div>
      <p className="text-xs font-semibold text-slate-800 mt-2" data-testid={`score-label-${param}`}>{hasH ? "AI rating (checked against people in our study)" : "Design-based estimate"}</p>
      <p className="text-sm text-slate-700 mt-2 flex items-center gap-1.5" data-testid={`design-estimate-${param}`}>
        {hasH ? <>Design-based estimate: <span className="font-mono font-semibold">{design.toFixed(2)}</span> <Tip testId={`design-tip-${param}`}>{DESIGN_TIP}</Tip></> : <span className="font-semibold" data-testid={`fallback-note-${param}`}>Showing design-based estimate</span>}
      </p>
      {bigGap && <p className="text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-lg p-2.5 mt-3 leading-relaxed" data-testid={`gap-note-${param}`}>{GAP_NOTE}</p>}
      <p className="mt-4 inline-flex rounded-full px-3 py-1 text-sm font-semibold" style={{ background: m.soft, color: m.ink }} data-testid={`score-band-${param}`}>
        Design band: {data?.band}
      </p>
      <p className="text-sm text-slate-700 mt-3" data-testid={`score-benchmark-${param}`}>{bench}</p>
      <details className="mt-4 group no-pdf">
        <summary className="text-xs font-semibold text-slate-600 cursor-pointer hover:text-slate-900 list-none" data-testid={`model-b-toggle-${param}`}>
          + Advanced: second model
        </summary>
        <p className="text-xs text-slate-600 mt-2 leading-relaxed">
          A trained regression model gives {data?.score_model_B?.toFixed(2)}. In our study the simpler literature-based model was more accurate, so it is the headline score.
        </p>
      </details>
    </motion.div>
  );
};
