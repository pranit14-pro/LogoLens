import { useRef, useState } from "react";
import { UploadCloud, AlertCircle } from "lucide-react";
import { validateFile } from "@/lib/api";

export const Dropzone = ({ file, previewUrl, onFile, error, setError, label = "Drag & drop your logo here, or click to browse", testId = "logo-dropzone", compact = false }) => {
  const inputRef = useRef(null);
  const [over, setOver] = useState(false);

  const take = (f) => {
    const err = validateFile(f);
    if (err) { setError?.(err); return; }
    setError?.(null);
    onFile(f);
  };

  const open = () => inputRef.current?.click();

  return (
    <div>
      <input ref={inputRef} type="file" className="sr-only" accept=".png,.jpg,.jpeg,.webp,.svg,image/*"
        data-testid={`${testId}-input`} onChange={(e) => { const f = e.target.files?.[0]; if (f) take(f); e.target.value = ""; }} />
      {!file ? (
        <button type="button" onClick={open} data-testid={testId}
          onDragOver={(e) => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)}
          onDrop={(e) => { e.preventDefault(); setOver(false); const f = e.dataTransfer.files?.[0]; if (f) take(f); }}
          className={`w-full rounded-2xl border-2 border-dashed transition-[background-color,border-color,transform] duration-300 focus-ring
            flex flex-col items-center justify-center text-center gap-3 px-6 ${compact ? "py-10" : "py-12 sm:py-14"}
            ${over ? "border-indigo-600 bg-indigo-50 scale-[1.01]" : error ? "border-red-400 bg-red-50/50" : "border-slate-300 bg-slate-50/60 hover:border-slate-500 hover:bg-white"}`}>
          <span className="w-12 h-12 rounded-2xl bg-slate-900 text-white grid place-items-center"><UploadCloud size={22} /></span>
          <span className="font-semibold text-slate-900 hidden sm:block">{label}</span>
          <span className="font-semibold text-slate-900 sm:hidden">Choose file</span>
          <span className="font-mono text-xs text-slate-600">PNG · JPG · WEBP · SVG — max 10 MB</span>
        </button>
      ) : (
        <div className="rounded-2xl border border-slate-200 overflow-hidden" data-testid={`${testId}-preview`}>
          <div className="checker h-40 sm:h-44 flex items-center justify-center p-5">
            <img src={previewUrl} alt="Your uploaded logo" className="max-h-[8.5rem] max-w-full object-contain" />
          </div>
          <div className="flex items-center justify-between gap-3 px-4 py-3 bg-white border-t border-slate-200">
            <span className="text-sm font-medium truncate" data-testid={`${testId}-filename`}>{file.name}</span>
            <button type="button" onClick={open} className="text-sm font-semibold text-indigo-700 hover:underline focus-ring rounded" data-testid={`${testId}-replace`}>Replace</button>
          </div>
        </div>
      )}
      {error && (
        <p className="mt-3 flex items-start gap-2 text-sm text-red-700" role="alert" data-testid={`${testId}-error`}>
          <AlertCircle size={16} className="mt-0.5 shrink-0" /> {error}
        </p>
      )}
    </div>
  );
};
