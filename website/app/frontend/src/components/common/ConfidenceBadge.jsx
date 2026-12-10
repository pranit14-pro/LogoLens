import { FlaskConical, ShieldCheck, Gauge } from "lucide-react";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { CONFIDENCE_TIP } from "@/lib/content";

const STYLE = {
  High: { cls: "bg-green-50 text-green-800 border-green-300", Icon: ShieldCheck },
  Medium: { cls: "bg-amber-50 text-amber-800 border-amber-300", Icon: Gauge },
  Experimental: { cls: "bg-slate-100 text-slate-700 border-slate-300", Icon: FlaskConical },
};

export const ConfidenceBadge = ({ level, testId }) => {
  const s = STYLE[level] || STYLE.Experimental;
  return (
    <Popover>
      <PopoverTrigger asChild>
        <button type="button" data-testid={testId}
          className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold focus-ring ${s.cls}`}>
          <s.Icon size={13} /> {level} confidence
        </button>
      </PopoverTrigger>
      <PopoverContent className="w-72 text-sm leading-relaxed text-slate-700 rounded-xl" side="top">
        {CONFIDENCE_TIP[level]}
      </PopoverContent>
    </Popover>
  );
};
