import html2canvas from "html2canvas";
import { jsPDF } from "jspdf";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function downloadReportPdf(fileName = "logolens-report.pdf") {
  const pdf = new jsPDF({ unit: "mm", format: "a4" });
  const W = 210, H = 297, M = 10;
  const ids = ["pdf-page-1", "pdf-page-2", "pdf-page-3"];
  const startY = window.scrollY;
  const last = document.getElementById("pdf-page-3");
  const end = last ? last.getBoundingClientRect().bottom + window.scrollY : document.body.scrollHeight;
  for (let y = document.getElementById("pdf-page-1")?.offsetTop || 0; y < end; y += 500) {
    window.scrollTo(0, y);
    await sleep(90);
  }
  await sleep(1300);
  window.scrollTo(0, startY);
  document.documentElement.classList.add("pdf-capture");
  try {
    for (let i = 0; i < ids.length; i++) {
      const el = document.getElementById(ids[i]);
      if (!el) continue;
      const canvas = await html2canvas(el, { scale: 2, backgroundColor: "#ffffff", useCORS: true, windowWidth: 1280 });
      const ratio = Math.min((W - 2 * M) / canvas.width, (H - 2 * M) / canvas.height);
      const w = canvas.width * ratio, h = canvas.height * ratio;
      if (i > 0) pdf.addPage();
      pdf.addImage(canvas.toDataURL("image/jpeg", 0.92), "JPEG", (W - w) / 2, M, w, h);
    }
    pdf.save(fileName);
  } finally {
    document.documentElement.classList.remove("pdf-capture");
  }
}
