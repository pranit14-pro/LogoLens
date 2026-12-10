import { useCallback, useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { format } from "date-fns";
import { toast } from "sonner";
import { Hero } from "@/components/landing/Hero";
import { UploadCard } from "@/components/landing/UploadCard";
import { Marquee } from "@/components/landing/Marquee";
import { WhatYouGet } from "@/components/landing/WhatYouGet";
import { IndustryMatters } from "@/components/landing/IndustryMatters";
import { History } from "@/components/landing/History";
import { Report } from "@/components/results/Report";
import { analyseLogo, fetchNarrative, loadExample } from "@/lib/api";
import { readHistory, pushHistory, clearHistory } from "@/lib/history";
import { scrollToEl, scrollTop } from "@/lib/lenis";

const KEEP = { approachability: "keep", premiumness: "keep", excitement: "keep" };

export default function Home() {
  const location = useLocation();
  const navigate = useNavigate();
  const reportRef = useRef(null);
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [industry, setIndustry] = useState("");
  const [brandName, setBrandName] = useState("");
  const [goals, setGoals] = useState(KEEP);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [rescoring, setRescoring] = useState(false);
  const [result, setResult] = useState(null);
  const [report, setReport] = useState(null);
  const [narrative, setNarrative] = useState(null);
  const [history, setHistory] = useState(readHistory);

  const takeFile = useCallback((f) => {
    setFile(f);
    setPreviewUrl((old) => { if (old?.startsWith("blob:")) URL.revokeObjectURL(old); return URL.createObjectURL(f); });
  }, []);

  const targets = () => (Object.values(goals).some((v) => v !== "keep") ? goals : null);

  const loadNarrative = async (res, name) => {
    setNarrative("loading");
    const text = await fetchNarrative(res, name);
    setNarrative(text || null);
  };

  const run = async ({ f = file, ind = industry, desc, fresh = true } = {}) => {
    if (!f || !ind) return;
    const prev = result;
    const keepDesc = !fresh && prev && prev.descriptiveness_origin !== "default";
    fresh ? setLoading(true) : setRescoring(true);
    setError(null);
    try {
      const res = await analyseLogo({
        file: f, industry: ind, brandName, targets: targets(),
        descriptiveness: desc ?? (keepDesc ? prev.attributes?.descriptiveness : undefined),
        descOrigin: desc != null ? "user" : keepDesc ? prev.descriptiveness_origin : undefined,
        descReason: desc == null && keepDesc ? prev.descriptiveness_reason : undefined,
        reuseHolistic: desc != null ? prev?.holistic : undefined,
      });
      setResult(res);
      setReport({ previewUrl: URL.createObjectURL(f), brandName, date: format(new Date(), "d MMM yyyy"), canRescore: true, file: f });
      setIndustry(ind);
      if (fresh) {
        setHistory(await pushHistory({ file: f, brandName, result: res }));
        setTimeout(() => scrollToEl(reportRef.current), 120);
      }
      loadNarrative(res, brandName);
    } catch (e) {
      if (fresh) setError(e.message);
      else toast.error(e.message);
    } finally {
      setLoading(false);
      setRescoring(false);
    }
  };

  useEffect(() => {
    const st = location.state;
    if (st?.file && st?.industry) {
      takeFile(st.file);
      setIndustry(st.industry);
      navigate(".", { replace: true, state: null });
      run({ f: st.file, ind: st.industry });
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const onExample = async (ex) => {
    try {
      const f = await loadExample(ex.file);
      takeFile(f);
      setIndustry(ex.industry);
      setBrandName(ex.label);
      setError(null);
    } catch { setError("Could not load the example. Please try again."); }
  };

  const reset = () => {
    setResult(null); setReport(null); setNarrative(null); setFile(null); setPreviewUrl(null);
    setBrandName(""); setGoals(KEEP); setError(null);
    scrollTop();
  };

  const openHistory = (h) => {
    setResult(h.result);
    setNarrative(null);
    setReport({ previewUrl: h.thumb, brandName: h.name, date: format(new Date(h.date), "d MMM yyyy"), canRescore: false, file: null });
    setTimeout(() => scrollToEl(reportRef.current), 80);
  };

  const s = { file, previewUrl, industry, brandName, goals, error, loading };
  const set = { file: takeFile, industry: setIndustry, brandName: setBrandName, goals: setGoals, error: setError };

  return (
    <div data-testid="home-page">
      <Hero><UploadCard s={s} set={set} onAnalyse={() => run()} onExample={onExample} /></Hero>
      <div ref={reportRef}>
        {result && report && (
          <section className="max-w-7xl mx-auto px-5 sm:px-8 py-14 sm:py-20" data-testid="report-section">
            <Report result={result} narrative={narrative} previewUrl={report.previewUrl} brandName={report.brandName} date={report.date}
              canRescore={report.canRescore} rescoring={rescoring} onReset={reset}
              onIndustryChange={(ind) => run({ f: report.file, ind, fresh: false })}
              onDescChange={(d) => run({ f: report.file, ind: result.industry, desc: d, fresh: false })} />
          </section>
        )}
      </div>
      <Marquee />
      <WhatYouGet />
      <IndustryMatters />
      <History items={history} onOpen={openHistory} onClear={() => { clearHistory(); setHistory([]); }} />
    </div>
  );
}
