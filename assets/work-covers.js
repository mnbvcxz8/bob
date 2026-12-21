// AI Work has a pinned desktop preview and an inline preview on each mobile row.
document.querySelectorAll("canvas[data-cover]").forEach(canvas => {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const clip = canvas.closest(".sw-clip");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const draw = canvas.dataset.cover === "blueprint" ? blueprint : createWave();
  let frame = 0, lastTime = 0, time = 0;
  let visible = false, progress = 0;
  let x = 0, y = 0, targetX = 0, targetY = 0;
  let compact = false;

  function active() {
    return visible && !document.hidden && (!clip || clip.classList.contains("on"));
  }

  function schedule() {
    if (active() && !frame) frame = requestAnimationFrame(render);
  }

  function render(now) {
    frame = 0;
    if (!active()) return;
    if (!motion.matches && now - lastTime < 32) {
      schedule();
      return;
    }
    if (!motion.matches) {
      time += Math.min(now - lastTime, 60) / 1000;
      if (clip) progress = Number(canvas.dataset.progress || 0);
    }
    lastTime = now;
    x += (targetX - x) * .18;
    y += (targetY - y) * .18;
    ctx.save();
    ctx.scale(canvas.width / 1600, canvas.height / 1000);
    draw();
    ctx.restore();
    if (!motion.matches) schedule();
  }

  function updateSize() {
    const width = canvas.clientWidth;
    if (!width) return;
    compact = width < 560;
    canvas.width = Math.min(2400, Math.round(width * devicePixelRatio));
    canvas.height = Math.round(canvas.width / 1.6);
    schedule();
  }

  function mobileProgress() {
    if (!visible || motion.matches) return;
    const rect = canvas.getBoundingClientRect();
    progress = Math.max(0, Math.min(1, (innerHeight - rect.top) / (innerHeight + rect.height)));
  }

  if (clip) {
    new MutationObserver(schedule).observe(clip, { attributeFilter: ["class"] });
  } else {
    window.addEventListener("scroll", mobileProgress, { passive: true });
  }
  new ResizeObserver(updateSize).observe(canvas);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (!clip) mobileProgress();
    schedule();
  }).observe(canvas);
  new MutationObserver(schedule).observe(document.documentElement, { attributeFilter: ["lang"] });
  document.addEventListener("visibilitychange", schedule);
  motion.addEventListener("change", schedule);
  canvas.addEventListener("pointermove", event => {
    if (motion.matches) return;
    const rect = canvas.getBoundingClientRect();
    targetX = (event.clientX - rect.left) * 2 / rect.width - 1;
    targetY = (event.clientY - rect.top) * 2 / rect.height - 1;
  });
  canvas.addEventListener("pointerleave", () => { targetX = targetY = 0; });

  function label(text, left, top, font, color, spacing = 0) {
    ctx.font = font;
    ctx.fillStyle = color;
    ctx.letterSpacing = spacing + "px";
    ctx.fillText(text, left, top);
    ctx.letterSpacing = "0px";
  }

  function circle(cx, cy, radius, color, lineWidth = 0) {
    ctx.beginPath();
    ctx.arc(cx, cy, radius, 0, Math.PI * 2);
    if (lineWidth) {
      ctx.lineWidth = lineWidth;
      ctx.strokeStyle = color;
      ctx.stroke();
    } else {
      ctx.fillStyle = color;
      ctx.fill();
    }
  }

  function createWave() {
    const dust = Array.from({ length: 1600 }, () => ({
      pos: Math.random() * 1600,
      phase: Math.random(),
      offset: (Math.random() - .5) * 290 * Math.random() ** 2,
      size: .7 + Math.random() * 1.6
    }));
    return () => {
      const glow = ctx.createRadialGradient(820, 610, 0, 820, 610, 890);
      glow.addColorStop(0, "#401b0d");
      glow.addColorStop(1, "#070605");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, 1600, 1000);
      for (let tick = 0; tick <= 100; tick++) {
        ctx.fillStyle = tick % 10 ? "#76543b" : "#c79668";
        ctx.fillRect(60 + tick * 14.8, 68, 2, tick % 10 ? 8 : 18);
      }
      ctx.textAlign = "center";
      label("Gistory", 790, 373, '270px "Times New Roman", serif', "#fff6e3", -15);
      const caption = document.documentElement.lang.startsWith("zh") ? "语音与翻译" : "SPEECH & TRANSLATION";
      label(caption, 800, 922, compact ? "42px monospace" : "29px monospace", "#f4c692", 4);
      ctx.translate(0, 630);
      const drift = 90 * Math.sin(time * .59) + x * 80;
      function amplitude(pos) {
        const left = (pos - 375 - drift) / 184;
        const right = (pos - 1210 + drift) / 214;
        const center = (pos - 805) / 115;
        return 13 + 148 * Math.exp(-left * left) + 165 * Math.exp(-right * right)
          + 37 * Math.exp(-center * center) + progress * 75;
      }
      function wave(pos, phase, amplitude) {
        const swell = Math.sin(pos * .0097 + time * 1.22 + phase * 2.94)
          * Math.cos(.003 * pos - phase * 1.8 + time * .3);
        const ripple = .29 * Math.cos(pos * .017 - time * .67 - phase * 3.2)
          + .1 * Math.sin(pos * .031 + phase * 3 + time);
        return 171 * Math.tanh(amplitude * (.78 * swell + ripple) / 171) + y * 20 * Math.sin(pos / 510);
      }
      const gradient = ctx.createLinearGradient(0, 0, 1600, 0);
      ["#dd5424", "#ff9141", "#ffe6af", "#ff6a21", "#ffe8af", "#fd6822"]
        .forEach((color, i) => gradient.addColorStop(i / 5, color));
      ctx.strokeStyle = gradient;
      ctx.globalCompositeOperation = "lighter";
      const step = compact ? 10 : 5;
      const amplitudes = [];
      for (let pos = 0; pos <= 1600; pos += step) amplitudes.push(amplitude(pos));
      const lines = compact ? 48 : 84;
      for (let k = 0; k < lines; k++) {
        const phase = k / (lines - 1);
        const bright = k % 14 === 0;
        ctx.globalAlpha = bright ? .75 : .13 + .11 * Math.sin(phase * 17) ** 2;
        ctx.lineWidth = (bright ? 1.6 : .88) * (compact ? 1.55 : 1);
        ctx.beginPath();
        amplitudes.forEach((amp, i) => ctx.lineTo(i * step, wave(i * step, phase, amp)));
        ctx.stroke();
      }
      ctx.globalCompositeOperation = "source-over";
      ctx.globalAlpha = .5;
      ctx.fillStyle = "#ffbb77";
      for (const {pos, phase, offset, size} of dust) {
        ctx.fillRect(pos, wave(pos, phase, amplitude(pos)) + offset, size, size);
      }
      ctx.globalAlpha = 1;
      const cursor = 800 + x * 660;
      const focus = wave(cursor, .5, amplitude(cursor));
      ctx.fillStyle = "#ffcd8366";
      ctx.fillRect(cursor, -154, 2, 309);
      ctx.translate(cursor, focus);
      if (compact) ctx.scale(1.7, 1.7);
      circle(0, 0, 4, "#fffefa");
      circle(0, 0, 10, "#ffc999", 1);
    };
  }

  function blueprint() {
    const blue = "#1536ef", accent = "#cdff45", wire = "#cce0ff";
    const angle = .66 + x * .35 + .08 * Math.sin(time * .64);
    const cos = Math.cos(angle), sin = Math.sin(angle), tilt = .43 + y * .09;
    const split = 132 + progress * 67 + Math.sin(time * 1.4) * 9;
    ctx.fillStyle = blue;
    ctx.fillRect(0, 0, 1600, 1000);
    ctx.fillStyle = "#c8daff52";
    for (let col = 25; col < 1600; col += 25) {
      for (let row = 25; row < 1000; row += 25) ctx.fillRect(col, row, 2, 2);
    }
    const zh = document.documentElement.lang.startsWith("zh");
    const names = zh ? ["智能体", "人工审批", "CRM"] : ["Agent", "Human approval", "CRM"];
    const selected = Math.min(2, Math.floor(progress * 3));
    label(zh ? "企业系统" : "ENTERPRISE SYSTEMS", 76, 188, compact ? "39px monospace" : "28px monospace", accent, 2);
    label("ERP/CRM", 65, 373, 'bold 143px "Helvetica Neue", Arial, sans-serif', "#fff", -10);
    label("Agent", 65, 540, 'bold 180px "Helvetica Neue", Arial, sans-serif', "#fff", -11);
    names.forEach((name, i) => {
      const top = 690 + i * 73;
      const color = selected === i ? accent : "#fff";
      circle(89, top - 13, 9, color, selected === i ? 0 : 2);
      label(name, 124, top, compact ? "48px Arial, sans-serif" : "37px Arial, sans-serif", color);
    });
    ctx.translate(1120, 500);
    ctx.scale(1.08, 1.08);
    const corners = [[-299, -229], [299, -229], [299, 229], [-299, 229]];
    ctx.strokeStyle = wire;
    ctx.lineWidth = 1.2;
    ctx.setLineDash([4, 6]);
    for (const [a, b] of corners) {
      const left = cos * a - sin * b;
      const top = (sin * a + cos * b) * tilt;
      ctx.beginPath();
      ctx.moveTo(left, top - split - 30);
      ctx.lineTo(left, top + split + 30);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    for (let i = 2; i >= 0; i--) {
      const z = (i - 1) * split;
      const color = i === selected ? accent : wire;
      ctx.save();
      ctx.transform(cos, sin * tilt, -sin, cos * tilt, 0, z);
      ctx.strokeStyle = color;
      ctx.lineWidth = 2.4;
      ctx.fillStyle = i === selected ? "#132cd6ed" : "#1434e9e6";
      ctx.fillRect(-299, -229, 598, 458);
      ctx.strokeRect(-299, -229, 598, 458);
      ctx.fillStyle = "#a7bcff66";
      for (let k = -260; k <= 260; k += 26) ctx.fillRect(k, -227, 1, 455);
      for (let k = -208; k <= 208; k += 26) ctx.fillRect(-297, k, 595, 1.2);
      for (const [a, b] of corners) circle(a, b, 6, color);

      if (i === 0) {
        for (let k = 0; k < 25; k++) {
          ctx.save();
          ctx.rotate(k * Math.PI / 12.5 + time * .22);
          ctx.scale(1, .48);
          circle(74, 0, 111, color, 2);
          ctx.restore();
        }
        circle(0, 0, 25, color);
        for (const [a, b] of corners) {
          circle(a * .8, b * .7, 17, color, 2);
          circle(a * .8, b * .7, 6, color);
          ctx.beginPath();
          ctx.moveTo(a * .8, b * .7);
          ctx.lineTo(a * .6, b * .7);
          ctx.lineTo(a * .4, b * .45);
          ctx.stroke();
        }
      } else if (i === 1) {
        ctx.fillStyle = color;
        ctx.fillRect(-269, 0, 538, 3);
        for (const left of [-165, 0, 165]) {
          ctx.fillStyle = left === 0 ? accent : wire;
          ctx.fillRect(left - 61, -55, 122, 110);
          ctx.fillStyle = blue;
          ctx.fillRect(left - 42, -26, 84, 9);
          ctx.fillRect(left - 42, -3, 58, 9);
        }
      } else {
        for (let col = -3; col <= 3; col++) {
          for (let row = -2; row <= 2; row++) {
            ctx.fillStyle = (col + row) % 4 ? color : accent;
            ctx.fillRect(col * 73 - 29, row * 70 - 24, 58, 48);
          }
        }
      }
      ctx.restore();
    }
  }
});
