import { Loader2, ScanSearch, Lightbulb, ChevronDown, ArrowRight, ShieldCheck } from "lucide-react";
import { Link } from "react-router-dom";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { Input } from "@/components/ui/input";
import { Dropzone } from "@/components/analyse/Dropzone";
import { IndustrySelect } from "@/components/analyse/IndustrySelect";
import { GoalToggles } from "@/components/analyse/GoalToggles";
import { ProgressPanel } from "@/components/analyse/ProgressPanel";
import { EXAMPLES } from "@/lib/content";

export const UploadCard = ({ s, set, onAnalyse, onExample }) => (
  <div className="card p-5 sm:p-7 relative" data-testid="upload-card">
    <div className="flex items-center justify-between mb-5">
      <p className="eyebrow">Analyse a logo</p>
      <span className="font-mono text-[11px] text-slate-600">~ 10 seconds</span>
    </div>
    <Dropzone file={s.file} previewUrl={s.previewUrl} onFile={set.file} error={s.error} setError={set.error} />
    <p className="mt-2 text-xs text-slate-600 flex items-center gap-1.5" data-testid="privacy-line"><ShieldCheck size={13} /> Your logo is analysed and then discarded. Nothing is stored.</p>
    <div className="mt-4">
      <p className="text-xs font-semibold text-slate-600 mb-2">Try an example:</p>
      <div className="grid grid-cols-6 gap-2">
        {EXAMPLES.map((ex) => (
          <button key={ex.id} type="button" onClick={() => onExample(ex)} data-testid={`sample-preset-${ex.id}`} title={`${ex.label} · ${ex.industry}`} aria-label={`Load ${ex.label} example`}
            className="aspect-square rounded-xl border border-slate-200 bg-white p-1.5 hover:border-slate-900 hover:-translate-y-0.5 transition-[transform,border-color] focus-ring overflow-hidden">
            <img src={`/examples/${ex.file}`} alt={ex.label} className="w-full h-full object-contain" />
          </button>
        ))}
      </div>
    </div>
    <Collapsible className="mt-4 rounded-xl border border-slate-200 bg-slate-50">
      <CollapsibleTrigger className="group w-full flex items-center justify-between px-4 py-2.5 text-sm font-semibold focus-ring rounded-xl" data-testid="tips-toggle">
        <span className="flex items-center gap-2"><Lightbulb size={15} className="text-amber-600" /> Tips for best results</span>
        <ChevronDown size={16} className="transition-transform group-data-[state=open]:rotate-180" />
      </CollapsibleTrigger>
      <CollapsibleContent className="px-4 pb-3 text-sm text-slate-700" data-testid="tips-content">
        <ul className="list-disc pl-5 space-y-1">
          <li>Logo on its own, on a transparent or plain white background.</li>
          <li>At least 300 × 300 px, cropped close, official colours.</li>
          <li>No photos of signs, mock-ups or attached taglines.</li>
        </ul>
        <Link to="/guidelines" className="inline-flex items-center gap-1 font-semibold text-indigo-700 hover:underline mt-2 focus-ring rounded" data-testid="tips-guidelines-link">
          Read the upload guidelines <ArrowRight size={14} />
        </Link>
      </CollapsibleContent>
    </Collapsible>
    <div className="mt-6">
      <label className="text-sm font-semibold block mb-1.5" htmlFor="industry">Industry <span className="text-red-600">*</span></label>
      <IndustrySelect value={s.industry} onChange={set.industry} />
      <p className="text-xs text-slate-600 mt-2 leading-relaxed">Logos are judged against brands in the same industry. A bright colour reads differently for a soft drink than for a fashion label.</p>
    </div>
    <div className="mt-5">
      <label className="text-sm font-semibold block mb-1.5" htmlFor="brand-name">Brand name <span className="font-normal text-slate-600">(optional)</span></label>
      <Input id="brand-name" value={s.brandName} onChange={(e) => set.brandName(e.target.value)} placeholder="Used only in the written summary"
        className="h-12 rounded-xl bg-white" data-testid="brand-name-input" maxLength={80} />
    </div>
    <div className="mt-5"><GoalToggles goals={s.goals} setGoals={set.goals} /></div>
    <div className="mt-6">
      {s.loading ? <ProgressPanel industry={s.industry} /> : (
        <button type="button" onClick={onAnalyse} disabled={!s.file || !s.industry} data-testid="btn-run-analysis"
          className="group w-full h-14 rounded-full bg-slate-900 text-white font-semibold text-base inline-flex items-center justify-center gap-2.5 hover:bg-indigo-700 transition-[background-color,transform] active:scale-[0.98] disabled:bg-slate-300 disabled:text-slate-600 disabled:cursor-not-allowed focus-ring">
          {s.loading ? <Loader2 className="animate-spin" size={18} /> : <ScanSearch size={19} className="group-hover:rotate-12 transition-transform" />}
          Analyse logo
        </button>
      )}
    </div>
  </div>
);
