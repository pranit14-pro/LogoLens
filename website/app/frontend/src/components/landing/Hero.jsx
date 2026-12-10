import { useRef } from "react";
import { motion, useMotionValue, useSpring, useTransform, useScroll } from "framer-motion";
import { MaskedLines } from "@/components/motion/Reveal";
import { PARAM_META } from "@/lib/content";

const Lenses = ({ y }) => (
  <motion.svg style={{ y }} viewBox="0 0 400 400" className="absolute -right-24 -top-10 w-[520px] h-[520px] opacity-[0.16] pointer-events-none hidden lg:block" aria-hidden="true">
    <motion.g animate={{ rotate: 360 }} transition={{ duration: 120, repeat: Infinity, ease: "linear" }} style={{ originX: "200px", originY: "200px" }}>
      <circle cx="160" cy="170" r="110" fill="none" stroke="#14B8A6" strokeWidth="14" />
      <circle cx="240" cy="170" r="110" fill="none" stroke="#4338CA" strokeWidth="14" />
      <circle cx="200" cy="240" r="110" fill="none" stroke="#F97316" strokeWidth="14" />
    </motion.g>
  </motion.svg>
);

const Tilt = ({ children }) => {
  const mx = useMotionValue(0), my = useMotionValue(0);
  const rx = useSpring(useTransform(my, [-0.5, 0.5], [7, -7]), { stiffness: 110, damping: 16 });
  const ry = useSpring(useTransform(mx, [-0.5, 0.5], [-9, 9]), { stiffness: 110, damping: 16 });
  const onMove = (e) => {
    if (e.pointerType !== "mouse") return;
    const r = e.currentTarget.getBoundingClientRect();
    mx.set((e.clientX - r.left) / r.width - 0.5);
    my.set((e.clientY - r.top) / r.height - 0.5);
  };
  return (
    <div style={{ perspective: 1400 }} onPointerMove={onMove} onPointerLeave={() => { mx.set(0); my.set(0); }}>
      <motion.div style={{ rotateX: rx, rotateY: ry, transformStyle: "preserve-3d" }}>{children}</motion.div>
    </div>
  );
};

export const Hero = ({ children }) => {
  const ref = useRef(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], [0, 160]);
  const titleY = useTransform(scrollYProgress, [0, 1], [0, -40]);
  return (
    <section ref={ref} className="relative overflow-hidden blueprint grain" data-testid="hero-section">
      <Lenses y={y} />
      <div className="relative max-w-7xl mx-auto px-5 sm:px-8 pt-14 sm:pt-20 pb-16 sm:pb-24 grid gap-12 lg:grid-cols-[1.05fr_0.95fr] items-start">
        <motion.div style={{ y: titleY }} className="lg:pt-8">
          <Tilt>
          <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.8 }} className="eyebrow flex items-center gap-2">
            <span className="w-8 h-px bg-slate-500" /> IIM Ahmedabad · Project Course study · 2026
          </motion.p>
          <MaskedLines testId="hero-title" lines={["How does", "your logo", "come across?"]}
            className="font-display font-medium text-[2.6rem] leading-[1.02] sm:text-6xl lg:text-[3.9rem] xl:text-[4.4rem] mt-6 text-slate-950 lg:whitespace-nowrap" />
          <motion.p initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.7, duration: 0.8 }}
            className="text-base md:text-lg text-slate-700 mt-7 max-w-xl leading-relaxed" data-testid="hero-subtitle">
            Drop a logo and get a research-backed read on how approachable, premium and exciting it looks, what drives it, and how to shift it.
          </motion.p>
          <div className="flex flex-wrap gap-2.5 mt-7">
            {Object.entries(PARAM_META).map(([k, m], i) => (
              <motion.span key={k} initial={{ opacity: 0, scale: 0.85 }} animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.9 + i * 0.1, type: "spring", stiffness: 260, damping: 18 }}
                whileHover={{ y: -3 }} data-testid={`hero-chip-${k}`}
                className="inline-flex items-center gap-2 rounded-full bg-white border border-slate-200 px-4 py-2 text-sm font-semibold shadow-sm">
                <span className="w-2.5 h-2.5 rounded-full" style={{ background: m.color }} /> {m.label}
              </motion.span>
            ))}
          </div>
          </Tilt>
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35, duration: 1, ease: [0.22, 1, 0.36, 1] }}>
          {children}
        </motion.div>
      </div>
    </section>
  );
};
