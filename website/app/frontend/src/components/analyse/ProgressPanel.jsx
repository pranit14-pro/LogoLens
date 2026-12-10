import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Check, Loader2 } from "lucide-react";
import { shortIndustry } from "@/lib/content";

export const ProgressPanel = ({ industry }) => {
  const steps = [
    "Cleaning up the image",
    "Measuring colour, shape and complexity",
    `Scoring against ${shortIndustry(industry)} brands`,
    "Writing suggestions",
  ];
  const [done, setDone] = useState(0);
  useEffect(() => {
    const ts = [500, 1300, 2300].map((ms, i) => setTimeout(() => setDone(i + 1), ms));
    return () => { ts.forEach(clearTimeout); };
  }, []);
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5" data-testid="analysis-progress-panel" aria-live="polite">
      <p className="eyebrow mb-4">Analysing</p>
      <ol className="space-y-3">
        {steps.map((s, i) => (
          <motion.li key={s} initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.08 }}
            className="flex items-center gap-3 text-sm">
            <span className={`w-6 h-6 rounded-full grid place-items-center shrink-0 ${i < done ? "bg-slate-900 text-white" : "border border-slate-300"}`}>
              {i < done ? <Check size={13} /> : i === done ? <Loader2 size={13} className="animate-spin text-slate-700" /> : null}
            </span>
            <span className={i <= done ? "text-slate-900 font-medium" : "text-slate-500"}>{s}</span>
          </motion.li>
        ))}
      </ol>
    </div>
  );
};
