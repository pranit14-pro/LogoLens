const ITEMS = [
  { t: "Approachable", c: "#0F766E" },
  { t: "193 brands · 4 industries", c: null },
  { t: "Premium", c: "#4338CA" },
  { t: "152 blind-survey respondents", c: null },
  { t: "Exciting", c: "#C2410C" },
  { t: "10 human raters · r = 0.74–0.80", c: null },
];

const Row = () => (
  <div className="flex items-center shrink-0">
    {ITEMS.map((it, i) => (
      <span key={i} className="flex items-center">
        <span className={`font-display text-4xl sm:text-6xl lg:text-7xl px-6 sm:px-10 whitespace-nowrap ${it.c ? "" : "outline-text"}`}
          style={it.c ? { color: it.c } : undefined}>{it.t}</span>
        <span className="w-3 h-3 rounded-full bg-slate-900 shrink-0" />
      </span>
    ))}
  </div>
);

export const Marquee = () => (
  <section className="marquee relative overflow-hidden border-y border-slate-200 bg-white py-8 sm:py-10" aria-label="Study at a glance" data-testid="editorial-marquee">
    <div className="marquee-track flex w-max">
      <Row /><Row />
    </div>
  </section>
);
