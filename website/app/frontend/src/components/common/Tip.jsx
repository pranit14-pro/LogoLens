import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { Info } from "lucide-react";

export const Tip = ({ children, label = "More info", testId, icon }) => (
  <Popover>
    <PopoverTrigger asChild>
      <button type="button" aria-label={label} data-testid={testId}
        className="inline-flex items-center justify-center rounded-full text-slate-500 hover:text-slate-900 focus-ring transition-colors">
        {icon || <Info size={14} />}
      </button>
    </PopoverTrigger>
    <PopoverContent className="w-72 text-sm leading-relaxed text-slate-700 rounded-xl" side="top">
      {children}
    </PopoverContent>
  </Popover>
);
