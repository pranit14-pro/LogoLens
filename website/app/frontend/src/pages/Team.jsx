import { useState } from "react";
import { motion } from "framer-motion";
import { Quote } from "lucide-react";
import { MaskedLines, Reveal } from "@/components/motion/Reveal";

const TEAM = [
  { id: "tanvi-gupta", photo: "https://customer-assets-jai6qajn.emergentagent.net/job_hero-landing-90--7jmitpo9/artifacts/2fa951a95cc5e48f_Tanvigupta.png", focus: { pos: "50% 40%", scale: 1.25, origin: "50% 45%" }, name: "Prof. Tanvi Gupta", role: "Faculty Guide, Marketing Area, IIM Ahmedabad", line: "Guided the research design and analysis.", color: "#4338CA" },
  { id: "apurva-bardia", photo: "https://customer-assets-jai6qajn.emergentagent.net/job_hero-landing-90--7jmitpo9/artifacts/aca805a896efd9f3_apurvabardia.jpeg", focus: { pos: "51% 45%", scale: 2.6, origin: "51% 47%" }, name: "Apurva Bardia", role: "PGP, IIM Ahmedabad", line: "Research, survey design and analysis.", color: "#14B8A6" },
  { id: "pranit-rastogi", photo: "https://customer-assets-jai6qajn.emergentagent.net/job_hero-landing-90--7jmitpo9/artifacts/0cb83dbf92b9d8cf_Pranit%20Rastogi_Photograph.jpg", focus: { pos: "50% 15%", scale: 1.15, origin: "50% 35%" }, name: "Pranit Rastogi", role: "PGP, IIM Ahmedabad", line: "Research, modelling and LogoLens build.", color: "#F97316" },
];

const initials = (n) => n.replace("Prof. ", "").split(" ").map((w) => w[0]).join("").slice(0, 2);

const Avatar = ({ p }) => {
  const [ok, setOk] = useState(true);
  return (
    <div className="w-[200px] h-[200px] sm:w-[240px] sm:h-[240px] rounded-full overflow-hidden mx-auto border border-slate-200 ring-4 ring-slate-50 shadow-lg grid place-items-center"
      style={{ background: `${p.color}1A` }} data-testid={`team-photo-${p.id}`}>
      {ok ? (
        <img src={p.photo} alt={p.name} className="w-full h-full object-cover" onError={() => setOk(false)}
          style={{ objectPosition: p.focus?.pos, transform: `scale(${p.focus?.scale ?? 1})`, transformOrigin: p.focus?.origin }} />
      ) : (
        <span className="font-display text-6xl font-medium" style={{ color: p.color }} data-testid={`team-initials-${p.id}`}>{initials(p.name)}</span>
      )}
    </div>
  );
};

export default function Team() {
  return (
    <div className="max-w-7xl mx-auto px-5 sm:px-8 pt-14 sm:pt-20" data-testid="team-page">
      <p className="eyebrow">Team & acknowledgements</p>
      <MaskedLines as="h1" lines={["The people", "behind the lens."]} className="font-display text-4xl sm:text-5xl lg:text-6xl font-medium mt-4 leading-[1.05]" />
      <div className="grid gap-6 md:grid-cols-3 mt-14">
        {TEAM.map((p, i) => (
          <Reveal key={p.id} delay={i * 0.1}>
            <motion.div whileHover={{ y: -6 }} transition={{ type: "spring", stiffness: 260, damping: 20 }} className="card p-8 text-center h-full" data-testid={`team-card-${p.id}`}>
              <Avatar p={p} />
              <h2 className="font-display text-xl font-medium mt-6">{p.name}</h2>
              <p className="text-sm font-semibold mt-1.5" style={{ color: p.color === "#F97316" ? "#C2410C" : p.color === "#14B8A6" ? "#0F766E" : p.color }}>{p.role}</p>
              <p className="text-sm text-slate-700 mt-3">{p.line}</p>
            </motion.div>
          </Reveal>
        ))}
      </div>
      <Reveal className="mt-20 grid gap-8 lg:grid-cols-[1fr_1.6fr]">
        <h2 className="font-display text-3xl font-medium">Acknowledgements</h2>
        <p className="text-base md:text-lg text-slate-700 leading-relaxed" data-testid="acknowledgements-text">
          We are deeply grateful to our faculty guide, Prof. Tanvi Gupta, for her valuable insights and thoughtful direction throughout this project. She gave generously of her time, and her guidance at every stage helped us shape a broad question into a focused and rigorous study. We also thank the Indian Institute of Management Ahmedabad for the opportunity to pursue this work, our classmates and the respondents who took part in our surveys, and our friends and families for their constant support.
        </p>
      </Reveal>
      <Reveal className="mt-14">
        <div className="rounded-2xl border border-slate-300 bg-white p-6 sm:p-8 max-w-3xl" data-testid="cite-box">
          <p className="eyebrow flex items-center gap-2"><Quote size={14} /> Cite this tool</p>
          <p className="mt-4 font-mono text-sm text-slate-800 leading-relaxed">
            Bardia, A., & Rastogi, P. (2026). <em>LogoLens: Assessing positioning signals in brand logos</em> [Web tool]. Project Course, Indian Institute of Management Ahmedabad.
          </p>
        </div>
      </Reveal>
    </div>
  );
}
