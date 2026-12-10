import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { INDUSTRIES } from "@/lib/content";

export const IndustrySelect = ({ value, onChange, testId = "industry-select", disabled }) => (
  <Select value={value || undefined} onValueChange={onChange} disabled={disabled}>
    <SelectTrigger className="h-12 rounded-xl bg-white text-[15px] font-medium" data-testid={testId}>
      <SelectValue placeholder="Choose an industry" />
    </SelectTrigger>
    <SelectContent className="rounded-xl" data-lenis-prevent>
      {INDUSTRIES.map((i, idx) => (
        <SelectItem key={i} value={i} data-testid={`${testId}-option-${idx}`}>{i}</SelectItem>
      ))}
    </SelectContent>
  </Select>
);
