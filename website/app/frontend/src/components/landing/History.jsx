import { History as HistoryIcon, Trash2 } from "lucide-react";
import { PARAMS, PARAM_META, shortIndustry } from "@/lib/content";
import { Reveal } from "@/components/motion/Reveal";

export const History = ({ items, onOpen, onClear }) => {
  if (!items?.length) return null;
  return (
    <section className="max-w-7xl mx-auto px-5 sm:px-8 pb-8" data-testid="history-section">
      <Reveal>
        <div className="flex items-center justify-between gap-3">
          <p className="eyebrow flex items-center gap-2"><HistoryIcon size={14} /> Recent analyses · saved only in this browser</p>
          <button onClick={onClear} className="text-xs font-semibold text-slate-600 hover:text-red-700 inline-flex items-center gap-1 focus-ring rounded" data-testid="history-clear">
            <Trash2 size={13} /> Clear
          </button>
        </div>
        <div className="flex gap-4 overflow-x-auto pb-3 mt-4 snap-x" data-lenis-prevent>
          {items.map((h, i) => (
            <button key={h.id} onClick={() => onOpen(h)} data-testid={`history-item-${i}`}
              className="card snap-start shrink-0 w-64 p-4 text-left hover:-translate-y-1 transition-transform focus-ring">
              <div className="flex items-center gap-3">
                <span className="checker w-14 h-14 rounded-lg border border-slate-200 grid place-items-center shrink-0 overflow-hidden">
                  {h.thumb && <img src={h.thumb} alt="" className="max-w-[90%] max-h-[90%] object-contain" />}
                </span>
                <span className="min-w-0">
                  <span className="block text-sm font-semibold truncate">{h.name}</span>
                  <span className="block text-xs text-slate-600 truncate">{shortIndustry(h.result?.industry)}</span>
                </span>
              </div>
              <div className="flex gap-3 mt-3">
                {PARAMS.map((p) => (
                  <span key={p} className="font-mono text-xs font-medium" style={{ color: PARAM_META[p].ink }}>
                    {PARAM_META[p].label.slice(0, 1)} {(h.result?.holistic?.available ? h.result.holistic.scores?.[p] : h.result?.scores?.[p]?.score)?.toFixed(1)}
                  </span>
                ))}
              </div>
            </button>
          ))}
        </div>
      </Reveal>
    </section>
  );
};
