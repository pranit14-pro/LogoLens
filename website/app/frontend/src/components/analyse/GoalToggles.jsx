import { useState } from "react";
import { ChevronDown } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { PARAMS, PARAM_META } from "@/lib/content";

const OPTS = [
  { v: "decrease", l: "Less" },
  { v: "keep", l: "Keep" },
  { v: "increase", l: "More" },
];

export const GoalToggles = ({ goals, setGoals }) => {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-xl border border-slate-200 bg-white">
      <button type="button" onClick={() => setOpen((o) => !o)} aria-expanded={open} data-testid="goals-toggle"
        className="w-full flex items-center justify-between px-4 py-3 text-sm font-semibold focus-ring rounded-xl">
        <span>What should your logo say? <span className="font-normal text-slate-600">(optional)</span></span>
        <ChevronDown size={18} className={`transition-transform duration-300 ${open ? "rotate-180" : ""}`} />
      </button>
      <AnimatePresence initial={false}>
        {open && (
          <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }} className="overflow-hidden">
            <div className="px-4 pb-4 space-y-3">
              {PARAMS.map((p) => (
                <div key={p} className="flex items-center justify-between gap-3">
                  <span className="text-sm font-semibold flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full" style={{ background: PARAM_META[p].color }} />
                    {PARAM_META[p].label}
                  </span>
                  <div className="inline-flex rounded-full bg-slate-100 p-1" role="radiogroup" aria-label={`${PARAM_META[p].label} goal`}>
                    {OPTS.map((o) => {
                      const active = goals[p] === o.v;
                      return (
                        <button key={o.v} type="button" role="radio" aria-checked={active}
                          data-testid={`goal-${p}-${o.l.toLowerCase()}`}
                          onClick={() => setGoals({ ...goals, [p]: o.v })}
                          className={`px-3 py-1 rounded-full text-xs font-semibold transition-colors focus-ring ${active ? "bg-slate-900 text-white" : "text-slate-600 hover:text-slate-900"}`}>
                          {o.l}
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))}
              <p className="text-xs text-slate-600">Leave everything on Keep and we'll suggest ways to raise your two weakest scores.</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
