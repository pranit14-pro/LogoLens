import { motion } from "framer-motion";
import { Gauge, BarChart3, Lightbulb, Users, BadgeCheck } from "lucide-react";
import { Reveal } from "@/components/motion/Reveal";

const Bars = () => (
  <div className="space-y-3 mt-8" aria-hidden="true">
    {[["Roundness", 0.4, "#14B8A6"], ["Lightness", 0.31, "#14B8A6"], ["Descriptiveness", -0.09, "#334155"]].map(([l, v, c]) => (
      <div key={l} className="grid grid-cols-[110px_1fr] items-center gap-3 text-xs font-mono text-slate-700">
        <span>{l}</span>
        <span className="relative h-2.5 bg-slate-100 rounded-full">
          <span className="absolute left-1/2 -top-1 -bottom-1 w-px bg-slate-400" />
          <motion.span className="absolute top-0 bottom-0 rounded-full" style={v > 0 ? { left: "50%", background: c } : { right: "50%", background: c }}
            initial={{ width: 0 }} whileInView={{ width: `${Math.abs(v) * 110}%` }} viewport={{ once: true }} transition={{ duration: 1.2, delay: 0.3 }} />
        </span>
      </div>
    ))}
  </div>
);

export const WhatYouGet = () => (
  <section className="max-w-7xl mx-auto px-5 sm:px-8 py-20 sm:py-28" data-testid="what-you-get-section">
    <Reveal className="max-w-2xl">
      <p className="eyebrow">What you'll get</p>
      <h2 className="font-display text-3xl sm:text-4xl font-medium mt-3 leading-tight">A read you can argue with, not a vibe.</h2>
    </Reveal>
    <div className="grid gap-5 mt-12 md:grid-cols-6 md:grid-rows-2">
      <Reveal className="md:col-span-3 md:row-span-2 h-full">
        <div className="card p-7 sm:p-9 h-full flex flex-col" data-testid="tile-scores">
          <Gauge className="text-teal-600" size={26} />
          <h3 className="font-display text-2xl font-medium mt-5">Scores & benchmarks</h3>
          <p className="text-slate-700 mt-3 leading-relaxed">Approachable, Premium and Exciting on a 1–7 scale, ranked against real brands in your industry, each with an honest confidence label.</p>
          <div className="mt-auto pt-10 grid grid-cols-3 gap-3">
            {[["6.0", "#14B8A6", "Approachable"], ["2.4", "#4338CA", "Premium"], ["4.6", "#F97316", "Exciting"]].map(([n, c, l], i) => (
              <motion.div key={l} initial={{ opacity: 0, y: 16 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: 0.2 + i * 0.1 }}
                className="rounded-xl border border-slate-200 p-3 sm:p-4">
                <p className="font-display text-3xl font-medium" style={{ color: c }}>{n}</p>
                <p className="text-[12px] font-semibold text-slate-700 mt-1">{l}</p>
              </motion.div>
            ))}
          </div>
          <p className="font-mono text-[11px] text-slate-500 mt-3">Illustrative values</p>
        </div>
      </Reveal>
      <Reveal className="md:col-span-3 h-full" delay={0.08}>
        <div className="card p-7 h-full" data-testid="tile-drivers">
          <BarChart3 className="text-indigo-700" size={26} />
          <h3 className="font-display text-xl font-medium mt-4">What drives them</h3>
          <p className="text-slate-700 mt-2 text-sm leading-relaxed">See which measured features — roundness, colour, symmetry, complexity — push each score up or down.</p>
          <Bars />
        </div>
      </Reveal>
      <Reveal className="md:col-span-3 h-full" delay={0.16}>
        <div className="card p-7 h-full bg-slate-900 text-white border-slate-900" data-testid="tile-suggestions">
          <Lightbulb className="text-orange-400" size={26} />
          <h3 className="font-display text-xl font-medium mt-4">Design suggestions</h3>
          <p className="text-slate-300 mt-2 text-sm leading-relaxed">Concrete moves with the expected change — and the trade-offs on the other two scores, stated up front.</p>
          <div className="mt-6 flex flex-wrap gap-2 text-sm">
            <span className="rounded-full bg-indigo-500/25 text-indigo-100 px-3 py-1 font-semibold">+0.35 on Premium</span>
            <span className="rounded-full border border-slate-500 text-slate-200 px-3 py-1">Also: −0.37 Exciting</span>
          </div>
        </div>
      </Reveal>
    </div>
    <Reveal className="mt-8">
      <div className="flex flex-col sm:flex-row gap-3 sm:gap-8 items-start sm:items-center justify-center rounded-full sm:border sm:border-slate-200 sm:bg-white px-6 py-4 text-sm font-semibold text-slate-800" data-testid="credibility-strip">
        <span className="inline-flex items-center gap-2"><Users size={16} className="text-teal-600" /> Validated against 152 people in a blind survey</span>
        <span className="hidden sm:block w-1 h-1 rounded-full bg-slate-400" />
        <span className="inline-flex items-center gap-2"><BadgeCheck size={16} className="text-indigo-700" /> AI rater checked against 10 human raters</span>
      </div>
    </Reveal>
  </section>
);
