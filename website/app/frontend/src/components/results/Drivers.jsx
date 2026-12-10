import { motion } from "framer-motion";
import { PARAMS, PARAM_META, GLOSSARY } from "@/lib/content";
import { Reveal } from "@/components/motion/Reveal";

const DriverChart = ({ param, contributions }) => {
  const m = PARAM_META[param];
  const rows = Object.entries(contributions || {}).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]));
  const max = Math.max(0.5, ...rows.map(([, v]) => Math.abs(v)));
  return (
    <div className="card p-6" data-testid={`diverging-drivers-chart-${param}`}>
      <h3 className="font-display text-lg font-medium mb-1" style={{ color: m.ink }}>{m.label}</h3>
      <p className="text-xs text-slate-600 mb-5">◀ less {m.adj} · more {m.adj} ▶</p>
      <div className="space-y-4">
        {rows.map(([k, v]) => {
          const w = (Math.abs(v) / max) * 50;
          const pos = v >= 0;
          return (
            <div key={k}>
              <div className="flex justify-between text-sm mb-1.5 gap-2">
                <span className="font-semibold">{GLOSSARY[k]?.label || k}</span>
                <span className="font-mono text-xs text-slate-700 text-right">
                  {pos ? "+" : "−"}{Math.abs(v).toFixed(2)} {pos ? "▲" : "▼"} <span className="hidden sm:inline">{pos ? "more" : "less"} {m.adj}</span>
                </span>
              </div>
              <div className="relative h-3 rounded-full bg-slate-100">
                <span className="absolute left-1/2 -top-1 -bottom-1 w-px bg-slate-500" />
                <motion.span className="absolute top-0 bottom-0 rounded-full"
                  style={pos ? { left: "50%", background: m.color } : { right: "50%", background: "repeating-linear-gradient(135deg,#334155 0 3px,#64748B 3px 6px)" }}
                  initial={{ width: 0 }} whileInView={{ width: `${w}%` }} viewport={{ once: true }}
                  transition={{ duration: 1, ease: [0.22, 1, 0.36, 1] }} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const Drivers = ({ scores }) => (
  <section data-testid="diverging-drivers-chart">
    <Reveal>
      <p className="eyebrow">02 · Why these scores?</p>
      <h2 className="font-display text-2xl sm:text-3xl font-medium mt-2">What drives each score</h2>
      <p className="text-sm text-slate-700 mt-2 max-w-2xl">These bars explain the design-based estimate: how far each measured feature moves it compared with an average logo in this industry. Solid bars push up, striped bars push down.</p>
    </Reveal>
    <div className="grid gap-5 md:grid-cols-3 mt-6">
      {PARAMS.map((p, i) => (
        <Reveal key={p} delay={i * 0.08}><DriverChart param={p} contributions={scores?.[p]?.contributions} /></Reveal>
      ))}
    </div>
  </section>
);
