import { useEffect, useState } from "react";
import { ATTR_ROWS, GLOSSARY, GENERAL } from "@/lib/content";
import { getMeta } from "@/lib/api";
import { Tip } from "@/components/common/Tip";
import { Slider } from "@/components/ui/slider";
import { Reveal } from "@/components/motion/Reveal";

const pos = (v, [lo, hi]) => `${Math.min(100, Math.max(0, ((v - lo) / (hi - lo)) * 100))}%`;

const RangeBar = ({ value, pct, domain }) => (
  <div className="relative h-2.5 rounded-full bg-slate-100 w-full min-w-[120px]">
    {pct && (
      <>
        <span className="absolute top-0 bottom-0 rounded-full bg-slate-200" style={{ left: pos(pct[0], domain), right: `calc(100% - ${pos(pct[4], domain)})` }} />
        <span className="absolute top-0 bottom-0 rounded-full bg-slate-300" style={{ left: pos(pct[1], domain), right: `calc(100% - ${pos(pct[3], domain)})` }} />
        <span className="absolute -top-0.5 -bottom-0.5 w-0.5 bg-slate-500" style={{ left: pos(pct[2], domain) }} />
      </>
    )}
    {value != null && <span className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-3.5 h-3.5 rounded-full bg-slate-900 ring-2 ring-white" style={{ left: pos(value, domain) }} />}
  </div>
);

const sourceLabel = (o) => (o === "ai" ? "rated by AI" : o === "user" ? "set by you" : "default");

export const AttributeTable = ({ result, onDescChange, canRescore }) => {
  const [meta, setMeta] = useState(null);
  const [desc, setDesc] = useState(result?.attributes?.descriptiveness ?? 2);
  useEffect(() => { getMeta().then(setMeta); }, []);
  useEffect(() => { setDesc(result?.attributes?.descriptiveness ?? 2); }, [result]);
  useEffect(() => {
    if (desc === result?.attributes?.descriptiveness) return undefined;
    const t = setTimeout(() => onDescChange?.(desc), 500);
    return () => clearTimeout(t);
  }, [desc]); // eslint-disable-line react-hooks/exhaustive-deps

  const ind = result?.industry;
  const table = ind === GENERAL ? meta?.pooled_attribute_percentiles : meta?.attribute_percentiles?.[ind];
  const att = result?.attributes || {};
  const origin = result?.descriptiveness_origin;
  const showSlider = canRescore && origin !== "ai";

  return (
    <section data-testid="attribute-profile-table">
      <Reveal>
        <p className="eyebrow">03 · Design attribute profile</p>
        <h2 className="font-display text-2xl sm:text-3xl font-medium mt-2">What we measured</h2>
        <p className="text-sm text-slate-700 mt-2">The dot is your logo; the grey band is the middle 80% of {ind === GENERAL ? "all study logos" : `${ind} logos`} (darker = middle 50%, line = median).</p>
      </Reveal>
      <Reveal className="card mt-6 divide-y divide-slate-100">
        {ATTR_ROWS.map((r) => {
          const v = att[r.key];
          return (
            <div key={r.key} className="grid grid-cols-1 sm:grid-cols-[1.3fr_0.7fr_1.4fr] gap-2 sm:gap-6 items-center px-5 sm:px-6 py-4" data-testid={`attribute-row-${r.key}`}>
              <div>
                <p className="text-sm font-semibold flex items-center gap-1.5">{r.name}
                  <Tip testId={`attribute-tip-${r.key}`}>{GLOSSARY[r.key]?.tip}</Tip>
                </p>
                <p className="text-xs text-slate-600 mt-0.5">{r.note}</p>
                {r.key === "descriptiveness" && (
                  <p className="text-xs mt-1 font-mono text-slate-700" data-testid="descriptiveness-source">
                    Source: {sourceLabel(origin)}
                    {origin === "ai" && result?.descriptiveness_reason && <span className="ml-1 inline-flex align-middle"><Tip testId="descriptiveness-reason-tip">{result.descriptiveness_reason}</Tip></span>}
                  </p>
                )}
              </div>
              <p className="font-mono text-base font-medium" data-testid={`attribute-value-${r.key}`}>{v == null ? "—" : r.fmt(v)}</p>
              <RangeBar value={v} pct={table?.[r.key]} domain={r.domain} />
              {r.key === "descriptiveness" && showSlider && (
                <div className="sm:col-span-3 rounded-xl bg-amber-50 border border-amber-200 p-4 no-pdf" data-testid="descriptiveness-slider-panel">
                  <p className="text-sm font-semibold">How literally does the logo show what the brand does?</p>
                  <p className="text-xs text-slate-700 mt-0.5">1 = abstract, 7 = shows the product. Moving this re-scores the logo.</p>
                  <div className="flex items-center gap-4 mt-3">
                    <Slider min={1} max={7} step={1} value={[desc]} onValueChange={([x]) => setDesc(x)} className="flex-1" data-testid="descriptiveness-slider" />
                    <span className="font-mono text-sm w-10 text-right">{desc}</span>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </Reveal>
    </section>
  );
};
