import { useState } from "react";
import { Link } from "react-router-dom";
import { Download, RotateCcw, GitCompare, X, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { PARAMS, DISCLAIMER, STUDY_TITLE, FAMILIARITY_NOTE, POSITIONING_NOTE } from "@/lib/content";
import { downloadReportPdf } from "@/lib/pdf";
import { IndustrySelect } from "@/components/analyse/IndustrySelect";
import { ScoreCard } from "./ScoreCard";
import { Drivers } from "./Drivers";
import { AttributeTable } from "./AttributeTable";
import { Suggestions } from "./Suggestions";
import { SimilarBrands } from "./SimilarBrands";
import { CuesPanel } from "./CuesPanel";

const Header = ({ result, previewUrl, brandName, date, canRescore, onIndustryChange, onReset, rescoring }) => {
  const [pdfBusy, setPdfBusy] = useState(false);
  const c = result?.colour || {};
  const pdf = async () => {
    setPdfBusy(true);
    try { await downloadReportPdf(`LogoLens-${(brandName || "report").replace(/\s+/g, "-")}.pdf`); }
    catch { toast.error("Could not create the PDF. Please try again."); }
    finally { setPdfBusy(false); }
  };
  return (
    <div className="card p-5 sm:p-7 grid gap-6 md:grid-cols-[220px_1fr]" data-testid="report-header-card">
      <div className="checker rounded-xl border border-slate-200 h-44 md:h-full min-h-[160px] grid place-items-center p-5">
        {previewUrl ? <img src={previewUrl} alt="Your uploaded logo" className="max-h-36 max-w-full object-contain" /> : <span className="text-sm text-slate-500">No preview</span>}
      </div>
      <div className="min-w-0">
        <p className="eyebrow">Report · {date}</p>
        <p className="hidden pdf-only text-xs text-slate-600 mt-1">LogoLens · {STUDY_TITLE}</p>
        <h2 className="font-display text-2xl sm:text-3xl font-medium mt-2 break-words" data-testid="report-title">{brandName || "Your logo"}</h2>
        <div className="mt-4 max-w-sm no-pdf">
          <p className="text-xs font-semibold text-slate-700 mb-1.5">Industry {canRescore ? "(change to re-score)" : ""}</p>
          {canRescore
            ? <IndustrySelect value={result?.industry} onChange={onIndustryChange} testId="report-industry-select" disabled={rescoring} />
            : <p className="text-sm font-medium" data-testid="report-industry">{result?.industry} <span className="text-slate-500">· re-upload to re-score</span></p>}
        </div>
        <p className="hidden pdf-only text-sm font-medium mt-2">Industry: {result?.industry}</p>
        <div className="mt-5">
          <p className="text-sm text-slate-800" data-testid="main-colour-label">
            Main colour: <span className="font-semibold">{c.main_name}</span> <span className="font-mono">{c.main_hex}</span>
          </p>
          <div className="flex mt-2 rounded-xl overflow-hidden border border-slate-200 h-12" data-testid="palette-strip">
            {(c.palette || []).map((p) => (
              <div key={p.hex} className="relative flex items-end p-1.5 overflow-hidden" style={{ background: p.hex, flex: Math.max(p.share, 0.12) }} title={`${p.hex} · ${Math.round(p.share * 100)}%`}>
                <span className="font-mono text-[11px] bg-white/90 text-slate-900 rounded px-1 whitespace-nowrap">{p.share >= 0.3 ? `${p.hex} · ` : ""}{Math.round(p.share * 100)}%</span>
              </div>
            ))}
          </div>
          <div className="flex flex-wrap gap-2 mt-3">
            {c.on_box && <span className="text-xs font-semibold rounded-full border border-slate-300 px-2.5 py-1" data-testid="tag-on-box">On a solid background</span>}
            {c.light_on_dark && <span className="text-xs font-semibold rounded-full border border-slate-300 px-2.5 py-1" data-testid="tag-light-on-dark">Light on dark</span>}
          </div>
        </div>
        <div className="flex flex-wrap gap-2 mt-6 no-pdf">
          <button onClick={pdf} disabled={pdfBusy} data-testid="btn-download-pdf"
            className="inline-flex items-center gap-2 rounded-full bg-slate-900 text-white px-5 py-2.5 text-sm font-semibold hover:bg-slate-800 transition-colors focus-ring disabled:opacity-60">
            {pdfBusy ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />} Download PDF report
          </button>
          <button onClick={onReset} data-testid="btn-analyse-another"
            className="inline-flex items-center gap-2 rounded-full border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold hover:border-slate-900 transition-colors focus-ring">
            <RotateCcw size={16} /> Analyse another
          </button>
          <Link to="/compare" data-testid="btn-compare-with-another"
            className="inline-flex items-center gap-2 rounded-full border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold hover:border-slate-900 transition-colors focus-ring">
            <GitCompare size={16} /> Compare with another logo
          </Link>
        </div>
      </div>
    </div>
  );
};

export const Report = (props) => {
  const { result, narrative, onDescChange, canRescore, rescoring } = props;
  const [hideWarn, setHideWarn] = useState(false);
  const warnings = Array.isArray(result?.warnings) ? result.warnings : [];
  return (
    <div className={`space-y-16 transition-opacity duration-300 ${rescoring ? "opacity-60" : ""}`} data-testid="results-report">
      {warnings.length > 0 && !hideWarn && (
        <div className="rounded-xl border border-yellow-300 bg-yellow-50 p-4 flex gap-3 items-start no-pdf" role="status" data-testid="report-warnings">
          <ul className="text-sm text-yellow-900 space-y-1 flex-1">{warnings.map((w) => <li key={w}>{w}</li>)}</ul>
          <button onClick={() => setHideWarn(true)} aria-label="Dismiss warnings" className="p-1 rounded focus-ring" data-testid="dismiss-warnings"><X size={16} /></button>
        </div>
      )}
      <div id="pdf-page-1" className="space-y-6 bg-[#F8FAFC]">
        <Header {...props} />
        <p className="eyebrow pt-6">01 · The three scores</p>
        <div className="grid gap-5 md:grid-cols-3">
          {PARAMS.map((p, i) => <ScoreCard key={p} param={p} data={result?.scores?.[p]} holistic={result?.holistic} industry={result?.industry} index={i} />)}
        </div>
        <p className="text-sm font-medium text-slate-800 max-w-3xl leading-relaxed" data-testid="positioning-note">{POSITIONING_NOTE}</p>
        {result?.holistic?.available && result.holistic.reason && (
          <p className="text-sm text-slate-700" data-testid="holistic-reason"><span className="font-semibold text-slate-900">AI's first impression:</span> {result.holistic.reason}</p>
        )}
        <p className="text-xs text-slate-600 max-w-3xl leading-relaxed" data-testid="familiarity-note">{FAMILIARITY_NOTE}</p>
      </div>
      <div id="pdf-page-2" className="space-y-16 bg-[#F8FAFC]">
        <Drivers scores={result?.scores} />
        <CuesPanel cues={result?.holistic?.cues} />
        <AttributeTable result={result} onDescChange={onDescChange} canRescore={canRescore} />
      </div>
      <div id="pdf-page-3" className="space-y-16 bg-[#F8FAFC]">
        <Suggestions suggestions={result?.suggestions} narrative={narrative} />
        <SimilarBrands brands={result?.similar_brands} />
        <div className="border-t border-slate-200 pt-6" data-testid="report-disclaimer">
          <p className="eyebrow mb-2">Method note</p>
          <p className="text-sm text-slate-700 leading-relaxed max-w-3xl">{DISCLAIMER}</p>
          <p className="text-xs text-slate-600 mt-2" data-testid="report-study-title">{STUDY_TITLE}. IIM Ahmedabad Project Course, 2026.</p>
        </div>
      </div>
    </div>
  );
};
