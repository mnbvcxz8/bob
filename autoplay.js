/* Phones and WeChat: muted clips that should be playing, play.
   Each page decides which clip plays (its own IntersectionObserver calls play()). Mobile
   browsers can still refuse those calls: WeChat until its JS bridge is ready, iOS in Low
   Power Mode until the first touch. When that happens the clip just sits on its poster.
   This retries play() for muted clips that are at least half on screen, on WeChat's bridge
   and on touch / scroll. Touch devices only; the desktop stage is left alone. */
(() => {
  if (!matchMedia("(pointer: coarse)").matches || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const inView = (v) => {
    const r = v.getBoundingClientRect();
    if (!r.height || !r.width) return false;
    const seen = Math.min(r.bottom, innerHeight) - Math.max(r.top, 0);
    return seen / r.height > 0.5;
  };
  const kick = () => {
    document.querySelectorAll("video").forEach((v) => {
      if (!v.muted || !v.paused || !inView(v)) return;
      if (!v.getAttribute("src") && !v.currentSrc) { if (!v.dataset.src) return; v.src = v.dataset.src; }
      const p = v.play(); if (p && p.catch) p.catch(() => {});
    });
  };
  // WeChat lets media start inside a bridge callback
  const viaBridge = () => { if (window.WeixinJSBridge && WeixinJSBridge.invoke) WeixinJSBridge.invoke("getNetworkType", {}, kick); else kick(); };
  if (window.WeixinJSBridge) viaBridge(); else document.addEventListener("WeixinJSBridgeReady", viaBridge, false);
  ["touchstart", "touchend", "click"].forEach((ev) => document.addEventListener(ev, kick, { passive: true }));
  let t = 0;
  addEventListener("scroll", () => { if (t) return; t = setTimeout(() => { t = 0; viaBridge(); }, 350); }, { passive: true });
  if (document.readyState === "complete") setTimeout(viaBridge, 600);
  else addEventListener("load", () => setTimeout(viaBridge, 600));
})();
