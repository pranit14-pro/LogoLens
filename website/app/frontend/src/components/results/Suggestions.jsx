import ReactMarkdown from "react-markdown";
import { Sparkles, AlertTriangle, ArrowRight } from "lucide-react";
import { PARAM_META, PARAMS } from "@/lib/content";
import { Reveal } from "@/components/motion/Reveal";

const fmt = (key, v) => (key === "dominance" ? `${Math.round(v * 100)}%` : Number(v).toFixed(key === "warm_hue" ? 2 : key === "n_colours" ? 0 : key === "lightness" || key === "vividness" ? 0 : 1));
const signed = (v) => `${v > 0 ? "+" : "−"}${Math.abs(v).toFixed(2)}`;

const SuggestionCard = ({ s, n }) => {
  const m = PARAM_META[s.parameter];
  const fx = Object.entries(s.side_effects || {});
  return (
    <div className="card p-5 flex flex-col gap-3 h-full" data-testid={`suggestion-card-${n}`}>
      <p className="font-mono text-sm text-slate-800">
        <span className="font-semibold">{s.attribute_label}</span>: {fmt(s.attribute, s.current)} <ArrowRight size={13} className="inline -mt-0.5" /> aim for about {fmt(s.attribute, s.suggested)}
      </p>
      <p className="text-[15px] leading-relaxed text-slate-800">{s.advice}</p>
      <div className="mt-auto flex flex-wrap gap-2 pt-2">
        <span className="rounded-full px-3 py-1 text-sm font-semibold" style={{ background: m.soft, color: m.ink }} data-testid={`suggestion-expected-${n}`}>
          {signed(s.expected_change)} on {m.label}
        </span>
        {fx.map(([q, v]) => (
          <span key={q} className="rounded-full px-3 py-1 text-sm font-medium border border-slate-300 text-slate-700">
            Also: {signed(v)} {PARAM_META[q].label}
          </span>
        ))}
      </div>
      {s.caution && <p className="text-xs text-slate-700 flex gap-1.5 items-start"><AlertTriangle size={13} className="mt-0.5 shrink-0 text-amber-600" /> {s.caution}</p>}
    </div>
  );
};

export const Suggestions = ({ suggestions, narrative }) => {
  const list = Array.isArray(suggestions) ? suggestions : [];
  const groups = [];
  list.forEach((s) => {
    const key = `${s.parameter}|${s.goal}`;
    let g = groups.find((x) => x.key === key);
    if (!g) { g = { key, s, items: [] }; groups.push(g); }
    g.items.push(s);
  });
  groups.sort((a, b) => PARAMS.indexOf(a.s.parameter) - PARAMS.indexOf(b.s.parameter));
  let n = 0;
  return (
    <section data-testid="suggestions-section">
      <Reveal>
        <p className="eyebrow">04 · Suggestions</p>
        <h2 className="font-display text-2xl sm:text-3xl font-medium mt-2">How to shift it</h2>
      </Reveal>
      {groups.length === 0 && (
        <p className="card p-6 mt-6 text-slate-700" data-testid="no-suggestions">Your logo already sits at the strong end of the industry on the drivers we measure for this goal.</p>
      )}
      <div className="space-y-8 mt-6">
        {groups.map((g) => {
          const m = PARAM_META[g.s.parameter];
          return (
            <div key={g.key}>
              <h3 className="font-display text-lg font-medium flex items-center gap-2" style={{ color: m.ink }}>
                <span className="w-2.5 h-2.5 rounded-full" style={{ background: m.color }} />
                To look {g.s.goal === "increase" ? "more" : "less"} {m.adj}
              </h3>
              <div className="grid gap-4 md:grid-cols-3 mt-3">
                {g.items.map((s, i) => { n += 1; const k = n; return <Reveal key={`${s.attribute}-${i}`} delay={i * 0.06}><SuggestionCard s={s} n={k} /></Reveal>; })}
              </div>
            </div>
          );
        })}
      </div>
      {narrative !== null && (
        <Reveal className="mt-10 rounded-2xl p-6 sm:p-8 bg-[#F1F5F9] border border-slate-200" data-testid="ai-narrative-panel">
          <div className="flex items-center justify-between gap-3 flex-wrap">
            <h3 className="font-display text-xl font-medium">In plain words</h3>
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded-full px-3 py-1">
              <Sparkles size={13} /> AI-written summary of the numbers above
            </span>
          </div>
          {narrative === "loading" ? (
            <div className="space-y-2.5 mt-5" data-testid="ai-narrative-loading">
              {[92, 80, 86, 60].map((w, i) => <div key={i} className="h-3.5 rounded bg-slate-200 animate-pulse" style={{ width: `${w}%` }} />)}
            </div>
          ) : (
            <div className="mt-4 text-[15px] leading-relaxed text-slate-800 space-y-3 [&_strong]:text-slate-950 [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:list-decimal [&_ol]:pl-5 [&_h1]:font-semibold [&_h2]:font-semibold [&_h3]:font-semibold" data-testid="ai-narrative-text">
              <ReactMarkdown>{narrative}</ReactMarkdown>
            </div>
          )}
        </Reveal>
      )}
    </section>
  );
};
