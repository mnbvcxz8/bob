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
  // A highlighter-yellow pointer with an ink keyline and a paper halo: visible on white pages and dark screenshots alike.
  pointer.innerHTML = `<svg viewBox="0 0 30 34" aria-hidden="true">
    <path d="M2 2 L2 30 L10 22.5 L24 22.5 Z" fill="none" stroke="#fff" stroke-width="5.5" stroke-linejoin="round"/>
    <path d="M2 2 L2 30 L10 22.5 L24 22.5 Z" fill="#ffd60a" stroke="#0a0a0a" stroke-width="2" stroke-linejoin="round"/>
  </svg><span><b></b>Bob<em></em></span>`;
  const tag = pointer.querySelector('em');
  const ring = document.createElement('div');
  ring.className = 'guide-ring';
  ring.innerHTML = '<i></i><i></i><i></i><i></i>';
  for (const node of [pointer, ring]) {
    node.setAttribute('aria-hidden', 'true');
    document.body.append(node);
  }

  let landing;
  function clearFocus() {
    clearTimeout(landing);
    pointer.classList.remove('is-ping');
    ring.classList.remove('is-lock');
    clearTimeout(expiry);
    cancelAnimationFrame(frame);
    target = null;
    pointer.style.opacity = ring.style.opacity = '0';
  }
  function point(node) {
    clearFocus();
    if (!node) return;
    target = node;
    // Inside a tour the tag counts the stops, in the page's 02 / 06 style.
    tag.textContent = panel ? String(index + 1).padStart(2, '0') + '/' + String(stops.length).padStart(2, '0') : '';
    let previous = '';
    function track() {
      const r = node.getBoundingClientRect();
      const bottom = panel ? innerHeight - panel.offsetHeight - 30 : innerHeight - 8;
      const y = Math.max(8, r.top), h = Math.min(bottom, r.bottom) - y;
      const x = Math.max(8, r.left), w = Math.min(r.right, innerWidth - 8) - x;
      const geometry = [x,y,w,h,innerWidth,bottom,r.top,r.height].join();
      frame = requestAnimationFrame(track);
      if (geometry === previous) return;
      previous = geometry;
      const visible = h > 12 && w > 12;
      ring.style.opacity = pointer.style.opacity = visible ? '1' : '0';
      if (visible) {
        // Vertically the frame follows the target's real edges, so a corner below the screen
        // or under the tour bar stays hidden instead of cutting across the work. Sideways it
        // stays inside the screen, so full-bleed cards on phones keep all four corners.
        Object.assign(ring.style, { width: w + 'px', height: r.height + 'px', transform: 'translate('+x+'px,'+r.top+'px)' });
        // Dock to the right on wide stages, above full-width cards on phones.
        const width = pointer.querySelector('span').offsetWidth + 30, height = 72;
        const beside = x + w + width <= innerWidth;
        const above = y > height && (!beside || y + h * .25 + height > bottom);
        const left = x > innerWidth - width;
        const inset = Math.min(9, w / 4);
        const tipX = left ? x + inset : Math.min(innerWidth - width, x + w - inset);
        pointer.classList.toggle('left', left);
        const tipY = above ? y + 6 : Math.min(bottom - height, y + (beside ? h * .25 : 8));
        pointer.classList.toggle('above', above);
        pointer.style.transform = 'translate('+tipX+'px,'+tipY+'px)';
        // Start the pulse after scrolling and pointer travel have settled.
        if (!reduce && !pointer.classList.contains('is-ping')) {
          clearTimeout(landing);
          landing = setTimeout(() => { pointer.classList.add('is-ping'); ring.classList.add('is-lock'); }, 520);
        }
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
  dialog.innerHTML = [
    '<form method="dialog">',
    '<div class="guide-jd-bar">',
    '<span><span class="idx">§ 00.JD</span><span class="guide-jd-kicker"></span></span>',
    '<button type="submit" class="guide-jd-x" value="cancel" formnovalidate>×</button>',
    '</div>',
    '<div class="guide-jd-head"><div class="guide-jd-head-in">',
    '<label for="guide-role" class="guide-jd-title"></label>',
    '<p class="guide-jd-sub"></p>',
    '</div></div>',
    '<div class="guide-jd-field">',
    '<textarea id="guide-role" maxlength="4000" required></textarea>',
    '<div class="guide-jd-meta">',
    '<small></small>',
    '<span class="guide-jd-meta-r">',
    '<button type="button" class="guide-jd-clear" hidden></button>',
    '<span class="guide-jd-count"></span>',
    '</span>',
    '</div>',
    '</div>',
    '<div class="guide-jd-foot">',
    '<span class="guide-jd-hint"><kbd></kbd><kbd>↵</kbd><span></span></span>',
    '<div class="guide-jd-btns">',
    '<button type="submit" class="guide-jd-cancel" value="cancel" formnovalidate></button>',
    '<button type="submit" class="guide-jd-submit" value="match"></button>',
    '</div>',
    '</div>',
    '</form>'
  ].join('');
  document.body.append(dialog);
  const field = dialog.querySelector('textarea');
  const countEl = dialog.querySelector('.guide-jd-count');
  const clearBtn = dialog.querySelector('.guide-jd-clear');
  const submitBtn = dialog.querySelector('[value=match]');
  const isMac = /Mac|iPhone|iPad|iPod/.test(navigator.platform || '');
  dialog.querySelector('.guide-jd-hint kbd').textContent = isMac ? '⌘' : 'Ctrl';
  function syncJd() {
    const len = field.value.length;
    const filled = !!field.value.trim();
    dialog.classList.toggle('is-filled', filled);
    countEl.textContent = len.toLocaleString() + ' / 4,000';
    countEl.classList.toggle('near', len >= 3600);
    clearBtn.hidden = !len;
    submitBtn.disabled = !filled;
  }
  field.addEventListener('input', syncJd);
  field.addEventListener('keydown', e => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter' && field.value.trim()) {
      e.preventDefault();
      dialog.close('match');
    }
  });
  clearBtn.onclick = () => {
    field.value = '';
    syncJd();
    field.focus();
  };
  dialog.addEventListener('click', e => {
    if (e.target === dialog) dialog.close('cancel');
  });
  dialog.onclose = () => {
    if (dialog.returnValue === 'match' && field.value.trim()) {
      match(field.value.trim());
      field.value = '';
      syncJd();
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
      dialog.querySelector('.guide-jd-kicker').textContent = tr('Match a JD','匹配 JD');
      dialog.querySelector('.guide-jd-x').ariaLabel = tr('Close','关闭');
      dialog.querySelector('.guide-jd-title').textContent = tr('Paste a job description','粘贴职位描述');
      dialog.querySelector('.guide-jd-sub').textContent = tr(
        'Ask Bob maps the requirements to the most relevant projects and career stops, then walks you through them.',
        'Ask Bob 会提取岗位要求，匹配最相关的项目与职业经历，并带你按顺序浏览。'
      );
      field.placeholder = tr(
        'Role overview, responsibilities, required experience, domain or team scope…',
        '粘贴岗位简介、职责、任职要求、行业背景或团队规模…'
      );
      dialog.querySelector('small').textContent = tr(
        'Processed by Ask Bob · remove confidential details',
        '由 Ask Bob 分析处理 · 请先移除机密信息'
      );
      clearBtn.textContent = tr('Clear','清空');
      dialog.querySelector('.guide-jd-hint span').textContent = tr('to match','直接匹配');
      dialog.querySelector('.guide-jd-cancel').textContent = tr('Cancel','取消');
      submitBtn.textContent = tr('Show matching work →','查看匹配经历 →');
      syncJd();
      dialog.showModal();
      field.focus();
    });
    syncMic(busy);
  }
  let askBusy = false;
  function syncMic(busy = askBusy) {
    askBusy = busy;
    if (!micBtn) return;
    micBtn.disabled = busy && !mic;
    micBtn.ariaLabel = mic ? tr('Stop dictation','停止语音输入') : tr('Dictate a question','语音提问');
    micBtn.title = micBtn.ariaLabel;
  }

  // Dictation lives in the question line itself, between the field and Return.
  // Words stream into the field as they are heard; the visitor still presses Return.
  let micBtn;
  if (Recognition && input?.form) {
    micBtn = document.createElement('button');
    micBtn.type = 'button';
    micBtn.className = 'ask-mic';
    micBtn.dataset.guide = 'mic';
    micBtn.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="7" y="2.5" width="6" height="10" rx="3"/><path d="M4.5 9.5a5.5 5.5 0 0 0 11 0M10 15v2.5"/></svg><i aria-hidden="true"><b></b><b></b><b></b></i>';
    input.form.insertBefore(micBtn, input.form.querySelector('[type=submit]'));
    let hint;
    const stopUi = () => {
      input.form.classList.remove('is-listening');
      micBtn.setAttribute('aria-pressed', 'false');
      if (hint != null) { input.placeholder = hint; hint = null; }
      syncMic();
    };
    micBtn.onclick = () => {
      if (mic) { mic.stop(); return; }
      end();
      const rec = mic = new Recognition();
      rec.lang = tr('en-US','zh-CN');
      rec.interimResults = true;
      hint = input.placeholder;
      input.value = '';
      input.dispatchEvent(new Event('input'));
      input.placeholder = tr('Listening…','正在听…');
      input.form.classList.add('is-listening');
      micBtn.setAttribute('aria-pressed', 'true');
      syncMic();
      rec.onresult = e => {
        if (mic !== rec) return;
        const text = Array.from(e.results, r => r[0].transcript).join('');
        input.value = text.slice(0, input.maxLength);
        input.dispatchEvent(new Event('input'));
      };
      rec.onerror = e => {
        if (e.error !== 'aborted' && e.error !== 'no-speech') input.placeholder = hint = tr('Mic unavailable. Type instead.','麦克风不可用，请直接输入');
      };
      rec.onend = () => {
        if (mic === rec) mic = null;
        stopUi();
        input.focus();
      };
      try { rec.start(); } catch { rec.onerror({}); rec.onend(); }
    };
  }
  return { play, end, point, render, resetFilter, get interaction() { return interaction; } };
};
