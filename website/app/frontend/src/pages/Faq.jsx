import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";
import { MaskedLines, Reveal } from "@/components/motion/Reveal";
import { FAQ } from "@/lib/content";

export default function Faq() {
  return (
    <div className="max-w-4xl mx-auto px-5 sm:px-8 pt-14 sm:pt-20" data-testid="faq-page">
      <p className="eyebrow">FAQ</p>
      <MaskedLines as="h1" lines={["Short answers."]} className="font-display text-4xl sm:text-5xl lg:text-6xl font-medium mt-4" />
      <Reveal className="mt-10">
        <Accordion type="single" collapsible className="card px-5 sm:px-7">
          {FAQ.map((f, i) => (
            <AccordionItem key={f.q} value={`q${i}`} className={i === FAQ.length - 1 ? "border-b-0" : ""}>
              <AccordionTrigger className="text-left font-display text-base sm:text-lg font-medium py-6 hover:no-underline" data-testid={`faq-question-${i}`}>{f.q}</AccordionTrigger>
              <AccordionContent className="text-[15px] text-slate-700 leading-relaxed pb-6" data-testid={`faq-answer-${i}`}>
                {f.link ? <Link to={f.link} className="font-semibold text-indigo-700 hover:underline">{f.a}</Link> : f.a}
              </AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>
      </Reveal>
      <Reveal className="mt-10">
        <Link to="/" data-testid="faq-cta-analyse" className="group inline-flex items-center gap-2 rounded-full bg-slate-900 text-white px-6 py-3 font-semibold hover:bg-indigo-700 transition-colors focus-ring">
          Analyse a logo <ArrowRight size={18} className="group-hover:translate-x-1 transition-transform" />
        </Link>
      </Reveal>
    </div>
  );
}
