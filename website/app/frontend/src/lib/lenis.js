let instance = null;
export const setLenis = (l) => { instance = l; };
export const scrollToEl = (el, offset = -90) => {
  if (!el) return;
  if (instance) instance.scrollTo(el, { offset, duration: 1.2 });
  else el.scrollIntoView({ behavior: "smooth", block: "start" });
};
export const scrollTop = () => {
  if (instance) instance.scrollTo(0, { immediate: true });
  else window.scrollTo(0, 0);
};
