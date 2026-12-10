import { useRef } from "react";
import { motion, useScroll, useTransform } from "framer-motion";
import { Reveal } from "@/components/motion/Reveal";

const Frame = ({ src, alt, label, caption, testId, shape }) => {
  const ref = useRef(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], ["-8%", "8%"]);
  return (
    <figure ref={ref} data-testid={testId} className="group">
      <div className={`relative overflow-hidden bg-slate-200 aspect-[4/5] ${shape}`}>
        <motion.img src={src} alt={alt} style={{ y, scale: 1.18 }} className="absolute inset-0 w-full h-full object-cover" loading="lazy" />
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_30%_20%,transparent_30%,rgba(15,23,42,0.55)_100%)] transition-opacity duration-700 group-hover:opacity-60" />
        <span className="absolute left-4 bottom-4 font-mono text-xs uppercase tracking-widest text-white bg-slate-900/70 backdrop-blur px-3 py-1.5 rounded-full">{label}</span>
      </div>
      <figcaption className="text-sm text-slate-700 mt-4 leading-relaxed max-w-sm">{caption}</figcaption>
    </figure>
  );
};

export const IndustryMatters = () => (
  <section className="max-w-7xl mx-auto px-5 sm:px-8 py-16 sm:py-24" data-testid="industry-matters-section">
    <div className="grid gap-12 lg:grid-cols-[0.9fr_1.1fr] items-center">
      <Reveal>
        <p className="eyebrow">Why industry by industry</p>
        <h2 className="font-display text-3xl sm:text-4xl font-medium mt-3 leading-tight">The same cue means different things on different shelves.</h2>
        <p className="text-slate-700 mt-5 leading-relaxed max-w-lg">
          A vivid red feels fun for a soft drink but cheap for a beauty brand. That's why every logo is scored against reference points from its own category — Beauty, Beverages, Fashion or Packaged food — or against the average of all four.
        </p>
        <div className="grid grid-cols-2 gap-4 mt-8 max-w-md">
          {[["55", "Beauty & personal care"], ["45", "Beverages – non-alcoholic"], ["43", "Fashion, apparel & footwear"], ["50", "Packaged food & snacks"]].map(([n, l]) => (
            <div key={l} className="border-l-2 border-slate-900 pl-3">
              <p className="font-display text-2xl font-medium">{n}</p>
              <p className="text-xs text-slate-700 font-semibold mt-0.5">{l}</p>
            </div>
          ))}
        </div>
        <p className="font-mono text-[11px] text-slate-500 mt-3">Study brands per industry</p>
      </Reveal>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 sm:gap-8">
        <Reveal><Frame testId="photo-beauty" src="/img/beauty.jpg" alt="Serum bottles on a stone ledge" label="Beauty" shape="rounded-t-[999px] rounded-b-2xl"
          caption="In beauty, muted, darker palettes and sharp shapes read as upscale." /></Reveal>
        <Reveal delay={0.12} className="sm:mt-16"><Frame testId="photo-pantry" src="/img/pantry.jpg" alt="Packaged goods on wooden shelves" label="Packaged food" shape="rounded-2xl"
          caption="On a pantry shelf, rounded and warm cues signal friendliness first." /></Reveal>
      </div>
    </div>
  </section>
);
