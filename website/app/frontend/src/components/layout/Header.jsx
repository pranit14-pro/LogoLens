import { useState } from "react";
import { NavLink, Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Menu, X } from "lucide-react";
import { LogoMark } from "./LogoMark";

const LINKS = [
  { to: "/", label: "Analyse", id: "analyse" },
  { to: "/compare", label: "Compare", id: "compare" },
  { to: "/guidelines", label: "Upload guidelines", id: "guidelines" },
  { to: "/method", label: "How it works", id: "method" },
  { to: "/faq", label: "FAQ", id: "faq" },
  { to: "/team", label: "Team", id: "team" },
];

const Item = ({ l, onClick }) => (
  <NavLink to={l.to} end onClick={onClick} data-testid={`nav-link-${l.id}`}
    className="relative px-3.5 py-2 rounded-full text-sm font-semibold text-slate-600 hover:text-slate-900 transition-colors focus-ring whitespace-nowrap">
    {({ isActive }) => (
      <>
        {isActive && <motion.span layoutId="nav-pill" className="absolute inset-0 rounded-full bg-slate-900" transition={{ type: "spring", stiffness: 380, damping: 32 }} />}
        <span className={`relative ${isActive ? "text-white" : ""}`}>{l.label}</span>
      </>
    )}
  </NavLink>
);

export const Header = () => {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-50 backdrop-blur-xl bg-[#F8FAFC]/80 border-b border-slate-200/80">
      <div className="max-w-7xl mx-auto px-5 sm:px-8 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3 group focus-ring rounded-lg" data-testid="brand-home-link">
          <motion.span whileHover={{ rotate: -12, scale: 1.06 }} transition={{ type: "spring", stiffness: 300 }}><LogoMark size={34} /></motion.span>
          <span className="font-display text-lg font-semibold">LogoLens</span>
          <span className="hidden xl:inline font-mono text-[11px] tracking-wider text-slate-600 border border-slate-300 rounded-full px-2 py-0.5">IIM-A · 2026</span>
        </Link>
        <nav className="hidden lg:flex items-center gap-0.5" aria-label="Main">
          {LINKS.map((l) => <Item key={l.to} l={l} />)}
        </nav>
        <button className="lg:hidden p-2 rounded-lg focus-ring" onClick={() => setOpen((o) => !o)} aria-label="Menu" data-testid="mobile-menu-toggle">
          {open ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>
      {open && (
        <nav className="lg:hidden border-t border-slate-200 bg-white px-5 py-3 flex flex-col gap-1" data-testid="mobile-menu">
          {LINKS.map((l) => <Item key={l.to} l={l} onClick={() => setOpen(false)} />)}
        </nav>
      )}
    </header>
  );
};
