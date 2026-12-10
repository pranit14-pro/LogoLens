import { PARAMS, PARAM_META } from "@/lib/content";
import { Reveal } from "@/components/motion/Reveal";

export const SimilarBrands = ({ brands }) => {
  const list = Array.isArray(brands) ? brands : [];
  return (
    <section data-testid="similar-brands-section">
      <Reveal>
        <p className="eyebrow">05 · Similar brands in our dataset</p>
        <h2 className="font-display text-2xl sm:text-3xl font-medium mt-2">Closest design profiles</h2>
        <p className="text-sm text-slate-700 mt-2">Brands from our 2009 US logo dataset with the most similar design profile.</p>
      </Reveal>
      <div className="grid gap-4 md:grid-cols-3 mt-6">
        {list.map((b, i) => (
          <Reveal key={b.brand} delay={i * 0.08}>
            <div className="card p-5" data-testid={`similar-brand-${i}`}>
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="font-display text-lg font-medium">{b.brand}</p>
                  <p className="text-xs text-slate-600 mt-0.5">{b.industry}</p>
                </div>
                <span className="font-mono text-sm font-medium bg-slate-900 text-white rounded-full px-2.5 py-1">{Math.round((b.similarity ?? 0) * 100)}%</span>
              </div>
              <div className="mt-4 space-y-2">
                {PARAMS.map((p) => (
                  <div key={p} className="grid grid-cols-[96px_1fr_32px] items-center gap-2 text-xs">
                    <span className="text-slate-700 font-medium">{PARAM_META[p].label}</span>
                    <span className="h-2 rounded-full bg-slate-100 overflow-hidden">
                      <span className="block h-full rounded-full" style={{ width: `${(((b.scores?.[p] ?? 1) - 1) / 6) * 100}%`, background: PARAM_META[p].color }} />
                    </span>
                    <span className="font-mono text-right">{b.scores?.[p]?.toFixed(1)}</span>
                  </div>
                ))}
              </div>
            </div>
          </Reveal>
        ))}
      </div>
    </section>
  );
};
