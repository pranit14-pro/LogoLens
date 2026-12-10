import { Link } from "react-router-dom";
import { LogoMark } from "./LogoMark";
import { STUDY_TITLE } from "@/lib/content";

const LINKS = [
  ["/", "Analyse", "analyse"],
  ["/compare", "Compare", "compare"],
  ["/guidelines", "Upload guidelines", "guidelines"],
  ["/method", "How it works", "method"],
  ["/faq", "FAQ", "faq"],
  ["/team", "Team", "team"],
];

export const Footer = () => (
  <footer className="border-t border-slate-200 bg-white mt-24" data-testid="site-footer">
    <div className="max-w-7xl mx-auto px-5 sm:px-8 py-12 grid gap-8 md:grid-cols-[1.4fr_1fr] items-start">
      <div className="flex gap-4 items-start">
        <LogoMark size={40} />
        <div>
          <p className="font-display text-base font-semibold">LogoLens</p>
          <p className="text-sm text-slate-700 mt-2 max-w-md" data-testid="footer-study-title">{STUDY_TITLE}</p>
          <p className="text-sm text-slate-600 mt-2 max-w-md">
            Built from an IIM Ahmedabad Project Course study (2026). Scores are estimates, not guarantees.
          </p>
        </div>
      </div>
      <div className="flex flex-wrap gap-x-6 gap-y-2 md:justify-end text-sm font-semibold text-slate-700">
        {LINKS.map(([to, l, id]) => (
          <Link key={to} to={to} className="hover:text-slate-950 focus-ring rounded" data-testid={`footer-link-${id}`}>{l}</Link>
        ))}
      </div>
    </div>
  </footer>
);
