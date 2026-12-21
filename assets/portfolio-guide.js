// All targets are supplied by the page. Model output is text and catalog IDs only.
window.createPortfolioGuide = function ({ isZh, reduce, back, quick, input, overview, match }) {
  const $ = s => document.querySelector(s);
  const tr = (en, zh) => isZh() ? zh : en;
  const synth = window.speechSynthesis;
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  let mic, speech, sound = false, pending, frame, expiry, timer, panel, target;
  let interaction = 0;
  let stops = [], index = 0, paused = false, remaining, duration, started, video, home = 0;
  const pointer = document.createElement('div');
  pointer.className = 'guide-pointer';
  pointer.innerHTML = '<svg width="24" height="27" viewBox="0 0 24 27"><path d="M2 2L21 15L12 16L7 24Z" stroke="white" stroke-width="2" fill="currentColor"/></svg><span>Bob</span>';
  const ring = document.createElement('div');
  ring.className = 'guide-ring';
  for (const node of [pointer, ring]) {
    node.setAttribute('aria-hidden', 'true');
    document.body.append(node);
  }

  function clearFocus() {
    clearTimeout(expiry);
    cancelAnimationFrame(frame);
    target = null;
    pointer.style.opacity = ring.style.opacity = '0';
  }
  function point(node) {
    clearFocus();
    if (!node) return;
    target = node;
    let previous = '';
    function track() {
      const r = node.getBoundingClientRect();
      const bottom = panel ? innerHeight - panel.offsetHeight - 30 : innerHeight - 8;
      const y = Math.max(8, r.top), h = Math.min(bottom, r.bottom) - y;
      const x = Math.max(8, r.left), w = Math.min(r.right, innerWidth - 8) - x;
      const geometry = [x,y,w,h].join();
      frame = requestAnimationFrame(track);
      if (geometry === previous) return;
      previous = geometry;
      const visible = h > 12 && w > 12;
      ring.style.opacity = pointer.style.opacity = visible ? '1' : '0';
      if (visible) {
        Object.assign(ring.style, { width: w + 'px', height: h + 'px', transform: 'translate('+x+'px,'+y+'px)' });
        pointer.style.transform = 'translate('+Math.min(innerWidth - 68, x + w * .83)+'px,'+(y + h * .23)+'px)';
      }
    }
    track();
    if (!panel) expiry = setTimeout(clearFocus, 4000);
  }

  function silence() {
    if (!speech) return;
    speech = null;
    synth.cancel();
    if (synth.paused) synth.resume();
  }
  // The browser's default voice is often an old one. Prefer the neural or
  // premium voices the device already has, in the narration's language.
  const NOVELTY = /^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Eddy|Flo|Fred|Good News|Grandma|Grandpa|Jester|Junior|Kathy|Organ|Ralph|Reed|Rocko|Sandy|Shelley|Superstar|Trinoids|Whisper|Wobble|Zarvox)\b/;
  function voiceFor(lang) {
    const base = lang.slice(0, 2);
    let best, top = -1;
    for (const v of synth.getVoices?.() || []) {
      if (!v.lang.toLowerCase().replace('_', '-').startsWith(base) || NOVELTY.test(v.name)) continue;
      let score = v.lang.replace('_', '-') === lang ? 2 : 0;
      if (/premium|enhanced|natural|neural/i.test(v.name)) score += 6;
      else if (/^(Google|Microsoft)/.test(v.name)) score += 4;
      if (score > top) { top = score; best = v; }
    }
    return best;
  }
  synth?.getVoices?.();   // starts loading the list; Chrome fills it asynchronously

  function narrate() {
    silence();
    if (!sound || paused || !panel) return;
    const line = stops[index].why;
    const u = new SpeechSynthesisUtterance(line);
    u.lang = /[一-鿿]/.test(line) ? 'zh-CN' : 'en-US';
    const voice = voiceFor(u.lang);
    if (voice) u.voice = voice;
    speech = u;
    u.onend = () => { if (speech === u) speech = null; };
    u.onerror = () => {
      if (speech !== u) return;
      speech = null;
      sound = false;
      labels();
      panel.querySelector('[data-a=sound]').disabled = true;
    };
    synth.speak(u);
  }
  function labels() {
    const button = key => panel.querySelector('[data-a='+key+']');
    button('pause').textContent = paused ? tr('Resume','继续') : tr('Pause','暂停');
    button('next').textContent = index + 1 === stops.length ? tr('Finish','完成') : tr('Next →','下一站 →');
    button('end').ariaLabel = tr('End tour','结束导览');
    button('sound').hidden = !synth || !window.SpeechSynthesisUtterance;
    button('sound').textContent = sound ? tr('Mute','静音') : tr('Listen','朗读');
    button('sound').setAttribute('aria-pressed', String(sound));
  }
  function clock() {
    const bar = panel.querySelector('b');
    bar.style.transition = 'none';
    bar.style.width = (1 - remaining / duration) * 100 + '%';
    if (paused) return;
    void bar.offsetWidth;
    bar.style.transition = 'width '+remaining+'ms linear';
    bar.style.width = '100%';
    started = performance.now();
    timer = setTimeout(next, remaining);
  }
  function show() {
    const stop = stops[index];
    paused = false;
    video = null;
    duration = remaining = stop.ms || Math.max(9000, stop.why.length * (/[一-鿿]/.test(stop.why) ? 280 : 80) + 1500);
    panel.querySelector('.tour-k').textContent = tr('TOUR','导览')+' · '+(index+1)+' / '+stops.length;
    panel.querySelector('.tour-name').textContent = stop.label;
    panel.querySelector('.tour-why').textContent = stop.why;
    panel.classList.remove('swap');
    void panel.offsetWidth;
    panel.classList.add('in','swap');
    labels();
    stop.go();
    back.classList.remove('show');
    narrate();
    clock();
  }
  function pause() {
    interaction++;
    clearTimeout(pending);
    if (!panel) { clearFocus(); return; }
    if (paused) return;
    paused = true;
    clearTimeout(timer);
    remaining = Math.max(0, remaining - (performance.now() - started));
    scrollTo({ top: scrollY, behavior: 'instant' });
    video = target?.matches('video') ? target : target?.querySelector('video:last-child');
    video?.pause();
    if (speech) synth.pause();
    clearFocus();
    labels();
    clock();
  }
  function resume() {
    paused = false;
    stops[index].go();
    back.classList.remove('show');
    if (video && !reduce) video.play().catch(() => {});
    if (speech) synth.resume();
    else if (sound && remaining > duration * .75) narrate();
    labels();
    clock();
  }
  function next() {
    clearTimeout(timer);
    silence();
    if (++index < stops.length) show();
    else end(true);
  }
  // returnHome: the tour finished or the visitor closed it, so take them back to where they started.
  function end(returnHome) {
    interaction++;
    clearTimeout(pending);
    clearTimeout(timer);
    clearFocus();
    silence();
    const listening = mic;
    mic = null;
    listening?.abort();
    if (!panel) return;
    if (returnHome === true) scrollTo({ top: home, behavior: reduce ? 'instant' : 'smooth' });
    else if (!paused) scrollTo({ top: scrollY, behavior: 'instant' });
    panel.remove();
    panel = null;
    paused = false;
    video = null;
    back.classList.remove('show');
  }
  function play(list, delay = 0, voice = false) {
    end();
    const start = () => {
      if (document.hidden) return;
      resetFilter();
      home = scrollY;
      stops = list;
      index = 0;
      sound = voice && !!(synth && window.SpeechSynthesisUtterance);
      panel = document.createElement('section');
      panel.className = 'tour';
      panel.ariaLabel = tr('Portfolio tour','作品导览');
      panel.innerHTML = '<div class="tour-top"><span class="tour-k"></span><span class="tour-name"></span><span class="tour-ctrl"><button data-a="sound"></button><button data-a="pause"></button><button data-a="next"></button><button data-a="end">×</button></span></div><p class="tour-why" aria-live="polite"></p><i class="tour-bar"><b></b></i>';
      panel.onclick = e => {
        switch (e.target.dataset.a) {
          case 'pause': paused ? resume() : pause(); break;
          case 'next': next(); break;
          case 'end': end(true); break;
          case 'sound': sound = !sound; labels(); narrate(); break;
        }
      };
      document.body.append(panel);
      show();
    };
    if (delay) pending = setTimeout(start, delay);
    else start();
  }
  function resetFilter() {
    if ($(".work-row.is-dim")) $('[data-f="all"]').click();
  }
  for (const type of ['wheel','touchmove','pointerdown']) {
    addEventListener(type, e => { if (type !== 'pointerdown' || !panel?.contains(e.target)) pause(); }, { passive: true, capture: true });
  }
  addEventListener('keydown', e => {
    if (e.key === 'Escape') end(true);
    else if (!panel?.contains(e.target)) pause();
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(); mic?.abort(); } });
  addEventListener('pagehide', end);
  // Mobile autoplay and stage observers may try to restart a paused clip.
  document.addEventListener('play', e => { if (paused && video === e.target) video.pause(); }, true);

  const dialog = document.createElement('dialog');
  dialog.className = 'guide-jd';
  dialog.innerHTML = '<form method="dialog"><label for="guide-role"></label><textarea id="guide-role" maxlength="4000" required></textarea><small></small><div><button value="cancel" formnovalidate></button><button value="match"></button></div></form>';
  document.body.append(dialog);
  const field = dialog.querySelector('textarea');
  dialog.onclose = () => {
    if (dialog.returnValue === 'match' && field.value.trim()) {
      match(field.value.trim());
      field.value = '';
    }
  };
  function render(busy) {
    function chip(id, title, click) {
      const b = document.createElement('button');
      b.type = 'button';
      b.dataset.guide = id;
      b.textContent = title;
      b.disabled = busy;
      b.onclick = click;
      quick.append(b);
      return b;
    }
    // Silent by default; the tour bar's Listen button turns narration on.
    chip('overview', tr('90s tour','90 秒导览'), () => play(overview()));
    chip('jd', tr('Match a JD','匹配 JD'), () => {
      end();
      dialog.returnValue = '';
      dialog.querySelector('label').textContent = tr('Paste a job description','粘贴职位描述');
      dialog.querySelector('small').textContent = tr('Up to 4,000 characters. Ask Bob will process this text. Remove confidential details.','最多 4000 字，提交给 Ask Bob 分析。请先移除机密信息。');
      dialog.querySelector('[value=cancel]').textContent = tr('Cancel','取消');
      dialog.querySelector('[value=match]').textContent = tr('Show matching work →','查看匹配经历 →');
      dialog.showModal();
    });
    if (!Recognition) return;
    const title = tr('Dictate','语音输入');
    const b = chip('mic', title, () => {
      if (mic) { mic.stop(); return; }
      end();
      const rec = mic = new Recognition();
      rec.lang = tr('en-US','zh-CN');
      b.textContent = tr('Stop listening','停止录音');
      rec.onresult = e => {
        if (mic !== rec) return;
        input.value = e.results[0][0].transcript.slice(0, input.maxLength);
        input.dispatchEvent(new Event('input'));
        input.focus();
      };
      rec.onerror = e => { if (e.error !== 'aborted') b.textContent = tr('Retry dictation','重试语音输入'); };
      rec.onend = () => { if (mic === rec) mic = null; if (b.textContent === tr('Stop listening','停止录音')) b.textContent = title; };
      try { rec.start(); } catch { rec.onerror({}); rec.onend(); }
    });
  }
  return { play, end, point, render, resetFilter, get interaction() { return interaction; } };
};
