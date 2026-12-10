import { Eye } from "lucide-react";
import CUES from "@/lib/design_cues.json";
import { Reveal } from "@/components/motion/Reveal";

export const CuesPanel = ({ cues }) => {
  const present = Object.entries(cues || {}).filter(([k, v]) => v && CUES[k]);
  if (!present.length) return null;
  return (
    <section data-testid="design-cues-panel">
      <Reveal>
        <p className="eyebrow flex items-center gap-2"><Eye size={14} /> Design cues spotted</p>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 mt-4">
          {present.map(([k]) => (
            <div key={k} className="card p-5" data-testid={`design-cue-${k}`}>
              <div className="flex items-start justify-between gap-3">
                <p className="font-semibold text-slate-950">{CUES[k].label}</p>
                <span className="font-mono text-[11px] uppercase tracking-wider text-slate-700 bg-slate-100 rounded-full px-2 py-0.5 shrink-0">{CUES[k].reads_as}</span>
              </div>
              <p className="text-sm text-slate-700 mt-2 leading-relaxed">{CUES[k].text}</p>
            </div>
          ))}
        </div>
        <p className="text-xs text-slate-600 mt-3">Cues explain the reading. They do not change the score.</p>
      </Reveal>
    </section>
  );
};
