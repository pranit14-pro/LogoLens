const KEY = "logolens-history";
const MAX = 8;

export function readHistory() {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) || "[]");
    return Array.isArray(v) ? v : [];
  } catch {
    return [];
  }
}

export function makeThumb(file) {
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      const s = 120 / Math.max(img.width, img.height);
      const c = document.createElement("canvas");
      c.width = Math.max(1, Math.round(img.width * s));
      c.height = Math.max(1, Math.round(img.height * s));
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      resolve(c.toDataURL("image/png"));
    };
    img.onerror = () => resolve(null);
    img.src = url;
  });
}

export async function pushHistory({ file, brandName, result }) {
  const thumb = await makeThumb(file);
  const entry = { id: `${Date.now()}`, date: new Date().toISOString(), name: brandName || file.name, thumb, result };
  const list = [entry, ...readHistory()].slice(0, MAX);
  try {
    localStorage.setItem(KEY, JSON.stringify(list));
  } catch {
    localStorage.setItem(KEY, JSON.stringify(list.slice(0, 3)));
  }
  return list;
}

export function clearHistory() {
  localStorage.removeItem(KEY);
}
