import axios from "axios";

const BASE = process.env.REACT_APP_BACKEND_URL;
const API = `${BASE}/api`;

const errMsg = (e) => {
  const s = e?.response?.status;
  if (s === 413) return "That file is larger than 10 MB. Try a smaller export.";
  const d = e?.response?.data?.detail;
  if (typeof d === "string") return d;
  return "Something went wrong reaching the analyser. Please try again.";
};

export async function analyseLogo({ file, industry, brandName, targets, descriptiveness, descOrigin, descReason, reuseHolistic }) {
  const fd = new FormData();
  fd.append("file", file);
  fd.append("industry", industry);
  if (brandName) fd.append("brand_name", brandName);
  if (targets) fd.append("targets", JSON.stringify(targets));
  if (descriptiveness != null) {
    fd.append("descriptiveness", String(descriptiveness));
    if (descOrigin) fd.append("descriptiveness_origin", descOrigin);
    if (descReason) fd.append("descriptiveness_reason", descReason);
  }
  if (reuseHolistic?.available) fd.append("reuse_holistic", JSON.stringify(reuseHolistic));
  try {
    const { data } = await axios.post(`${API}/analyse`, fd);
    return data;
  } catch (e) {
    throw new Error(errMsg(e));
  }
}

export async function fetchNarrative(result, brandName) {
  try {
    const { data } = await axios.post(`${API}/narrative`, { result, brand_name: brandName || "" }, { timeout: 25000 });
    return data?.narrative ?? null;
  } catch {
    return null;
  }
}

export async function compareLogos(fileA, fileB, industry) {
  const fd = new FormData();
  fd.append("file_a", fileA);
  fd.append("file_b", fileB);
  fd.append("industry", industry);
  try {
    const { data } = await axios.post(`${API}/compare`, fd);
    return data;
  } catch (e) {
    throw new Error(errMsg(e));
  }
}

let metaCache = null;
export async function getMeta() {
  if (metaCache) return metaCache;
  try {
    const { data } = await axios.get(`${API}/meta`);
    metaCache = data;
    return data;
  } catch {
    return null;
  }
}

export async function loadExample(name) {
  const res = await fetch(name.includes("/") ? name : `/examples/${name}`);
  const blob = await res.blob();
  return new File([blob], name, { type: blob.type || "image/png" });
}

const ACCEPT = ["png", "jpg", "jpeg", "webp", "svg"];
export function validateFile(file) {
  if (!file) return "No file selected.";
  const ext = file.name.split(".").pop().toLowerCase();
  if (!ACCEPT.includes(ext) && !file.type.startsWith("image/"))
    return "That file doesn't look like an image. Try PNG, JPG, WEBP or SVG.";
  if (file.size > 10 * 1024 * 1024) return "That file is larger than 10 MB. Try a smaller export.";
  return null;
}
