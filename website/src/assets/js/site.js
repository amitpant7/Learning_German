'use strict';
/* Deutsch lernen – small helpers: mobile menu, tabs, copy buttons, and the live sample Anki card. */

// ---------- mobile menu
const menuBtn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
menuBtn?.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  menuBtn.setAttribute('aria-expanded', open);
});

// ---------- tabs: <div data-tabs> <div class="tabs"><button data-tab="x">… </div> <div class="tabpanel" data-panel="x">…
for (const box of document.querySelectorAll('[data-tabs]')) {
  const buttons = [...box.querySelectorAll('.tabs [data-tab]')], panels = [...box.querySelectorAll('[data-panel]')];
  const show = id => {
    buttons.forEach(b => b.setAttribute('aria-selected', b.dataset.tab === id));
    panels.forEach(p => { p.hidden = p.dataset.panel !== id; });
  };
  buttons.forEach(b => b.addEventListener('click', () => { show(b.dataset.tab); history.replaceState(null, '', '#' + b.dataset.tab); }));
  const ua = navigator.userAgent;
  const guess = /android/i.test(ua) ? 'android' : /iphone|ipad|ipod/i.test(ua) ? 'iphone' : 'computer';
  const fromHash = () => {
    const wanted = decodeURIComponent(location.hash.slice(1));
    const target = wanted && box.querySelector(`[data-panel] [id="${CSS.escape(wanted)}"]`);
    if (target) {                       // e.g. #a1-grammar: open that level and that topic
      show(target.closest('[data-panel]').dataset.panel);
      if (target.tagName === 'DETAILS') target.open = true;
      target.scrollIntoView({ block: 'start' });
      return true;
    }
    if (buttons.some(b => b.dataset.tab === wanted)) { show(wanted); return true; }
  };
  if (!fromHash()) show(buttons.some(b => b.dataset.tab === guess) ? guess : buttons[0].dataset.tab);
  window.addEventListener('hashchange', fromHash);
}

// ---------- copy buttons: <button data-copy="#selector">
document.addEventListener('click', e => {
  const b = e.target.closest('[data-copy]'); if (!b) return;
  const text = document.querySelector(b.dataset.copy)?.textContent || '';
  navigator.clipboard.writeText(text).then(() => {
    const old = b.textContent; b.textContent = 'Copied ✓'; setTimeout(() => { b.textContent = old; }, 1800);
  });
});

// ---------- sample card: renders a real note with the deck's own templates + CSS in a shadow root
const demos = document.querySelectorAll('.anki-demo');
if (demos.length) {
  fetch('/assets/samples/samples.json').then(r => r.json()).then(data => demos.forEach(el => sampleCard(el, data)));
}

function renderTemplate(t, f) {
  t = t.replace(/<script[\s\S]*?<\/script>/gi, '');
  for (let i = 0; i < 3; i++)       // conditional sections {{#Field}}…{{/Field}} / {{^Field}}…{{/Field}}
    t = t.replace(/\{\{([#^])([^}]+)\}\}([\s\S]*?)\{\{\/\2\}\}/g, (m, kind, name, inner) => {
      const has = (f[name.trim()] || '').replace(/<[^>]+>/g, '').trim() !== '' || /<img/i.test(f[name.trim()] || '');
      return (kind === '#') === has ? inner : '';
    });
  return t.replace(/\{\{([^#^/][^}]*)\}\}/g, (m, name) => f[name.trim()] ?? '');
}

function sampleCard(el, data) {
  const lvl = el.dataset.level, s = data.levels[lvl]; if (!s) return;
  const base = `/assets/samples/${lvl.toLowerCase()}/`;
  const fields = { ...s.fields };
  for (const k of Object.keys(fields)) {
    fields[k] = fields[k]   // pictures first: the sound button's data-src must not be rewritten a second time
      .replace(/<img([^>]*?)\ssrc="([^"]+)"/g, (m, pre, fn) => `<img${pre} src="${base}${encodeURIComponent(fn)}"`)
      .replace(/\[sound:([^\]]+)\]/g, (m, fn) => `<button class="snd" type="button" data-src="${base}${encodeURIComponent(fn)}" aria-label="Play">▶</button>`);
  }
  let dir = 0, back = false;
  el.innerHTML = '';
  const host = document.createElement('div'); host.className = 'anki';
  const root = host.attachShadow({ mode: 'open' });
  const bar = document.createElement('div'); bar.className = 'anki-bar';
  bar.innerHTML = `<button class="btn primary small" type="button" data-act="flip">Show answer</button>
    <span class="seg"><button type="button" data-dir="0" aria-pressed="true">German → English</button><button type="button" data-dir="1" aria-pressed="false">English → German</button></span>`;
  const credit = document.createElement('div'); credit.className = 'credit';
  credit.innerHTML = Object.entries(s.attribution || {}).map(([fn, a]) => {
    if (!a) return '';
    const isAudio = /\.(ogg|mp3)$/i.test(fn);
    const link = isAudio ? `https://commons.wikimedia.org/wiki/File:${encodeURIComponent(fn)}` : a.url;
    const lic = /^cc|public/i.test(a.license || '') ? a.license : 'CC ' + (a.license || '').toUpperCase();
    return `${isAudio ? 'Audio' : 'Photo'}: <a href="${link}" target="_blank" rel="noopener">${a.creator ? a.creator + ', ' : ''}${isAudio ? 'Wikimedia Commons' : 'Flickr'}</a> (${lic})`;
  }).filter(Boolean).join(' · ');
  el.append(host, bar, credit);

  const draw = () => {
    const t = data.model.tmpls[dir];
    const front = renderTemplate(t.qfmt, fields);
    const html = back ? renderTemplate(t.afmt, { ...fields, FrontSide: front }) : front;
    root.innerHTML = `<style>${data.model.css}
      :host { display: block; }
      .card { min-height: 260px; }
      .snd { border: 0; width: 46px; height: 46px; border-radius: 50%; background: #4a90d9; color: #fff; font-size: 18px; cursor: pointer; margin: 6px 0; box-shadow: 0 2px 6px rgba(0,0,0,.2); }
      .snd:hover { filter: brightness(1.1); }
      .image img { max-width: 100%; }
    </style><div class="card">${html}</div>`;
    for (const w of root.querySelectorAll('.german-word')) {
      const t = w.textContent.trim();
      w.classList.add(t.startsWith('die ') ? 'feminine' : t.startsWith('der ') ? 'masculine' : t.startsWith('das ') ? 'neuter' : 'x');
    }
    // .ogg doesn't play in Safari before iOS 18.4 - the samples also ship as .mp3
    const ogg = new Audio().canPlayType('audio/ogg; codecs=vorbis');
    root.querySelectorAll('.snd').forEach(b => b.addEventListener('click', () => new Audio(ogg ? b.dataset.src : b.dataset.src.replace(/\.ogg$/i, '.mp3')).play()));
    bar.querySelector('[data-act="flip"]').textContent = back ? 'Show question' : 'Show answer';
    bar.querySelectorAll('[data-dir]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.dir === dir));
  };
  bar.addEventListener('click', e => {
    if (e.target.closest('[data-act="flip"]')) { back = !back; draw(); }
    const d = e.target.closest('[data-dir]'); if (d) { dir = +d.dataset.dir; back = false; draw(); }
  });
  draw();
}

// ---------- who's downloading: ask for a name once (shared with the Hören portal), then remember it
const VISITOR_KEY = 'deutsch.visitor.v1';
function getVisitor() {
  try { const v = JSON.parse(localStorage.getItem(VISITOR_KEY) || 'null'); if (v?.id && v?.name) return v; } catch {}
  const c = Object.fromEntries(document.cookie.split('; ').filter(Boolean).map(p => { const i = p.indexOf('='); return [p.slice(0, i), decodeURIComponent(p.slice(i + 1))]; }));
  return c.dv_id && c.dv_name ? { id: c.dv_id, name: c.dv_name } : null;
}
function saveVisitor(v) {
  try { localStorage.setItem(VISITOR_KEY, JSON.stringify(v)); } catch {}
  const opts = `; path=/; max-age=31536000; SameSite=Lax${location.protocol === 'https:' ? '; Secure' : ''}`;
  document.cookie = 'dv_id=' + encodeURIComponent(v.id) + opts;
  document.cookie = 'dv_name=' + encodeURIComponent(v.name) + opts;
}
function askName(onDone, title) {
  const dlg = document.createElement('dialog');
  dlg.className = 'ask-name';
  dlg.innerHTML = `<form method="dialog">
    <h3></h3>
    <input name="n" required minlength="2" maxlength="40" autocomplete="name" placeholder="Your Name" aria-label="Your Name">
    <div class="btn-row"><button class="btn primary" value="ok">Download</button><button class="btn" value="cancel" formnovalidate>Cancel</button></div></form>`;
  dlg.querySelector('h3').textContent = title;
  dlg.addEventListener('close', () => {
    const name = dlg.querySelector('input').value.trim();
    dlg.remove();
    if (dlg.returnValue === 'ok' && name.length >= 2) {
      const v = { id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2), name };
      saveVisitor(v);
      fetch('/api/visit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...v, page: 'download' }) }).catch(() => {});
      onDone();
    }
  });
  document.body.append(dlg);
  dlg.addEventListener('close', () => {
    const name = dlg.querySelector('input').value.trim();
    dlg.remove();
    if (dlg.returnValue === 'ok' && name.length >= 2) {
      const v = { id: crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(36).slice(2), name };
      saveVisitor(v);
      fetch('/api/visit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...v, page: 'download' }) }).catch(() => {});
      onDone();
    }
  });
  dlg.showModal();
  dlg.querySelector('input').focus();
}
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="/download/"]');
  if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
  const v = getVisitor();
  if (v) { saveVisitor(v); return; }          // refresh the cookies, then the normal download goes ahead
  e.preventDefault();
  askName(() => { location.href = a.href; }, 'One quick thing before you download 🙂');
});

// ---------- chapter charts: tooltip on hover, tap or keyboard focus
for (const fig of document.querySelectorAll('figure.chart')) {
  const tip = fig.querySelector('.chart-tip');
  const show = bar => {
    fig.querySelectorAll('.bar.on').forEach(b => b.classList.remove('on'));
    if (!bar) { tip.hidden = true; return; }
    bar.classList.add('on');
    const [head, body] = bar.dataset.tip.split('|');
    tip.replaceChildren(Object.assign(document.createElement('b'), { textContent: head }), body);
    const r = bar.querySelector('.mark').getBoundingClientRect(), f = fig.getBoundingClientRect();
    const x = Math.min(Math.max(r.left + r.width / 2 - f.left, 90), f.width - 90);
    tip.style.left = x + 'px'; tip.style.top = (r.top - f.top) + 'px'; tip.hidden = false;
  };
  fig.querySelectorAll('.bar').forEach(bar => {
    bar.addEventListener('pointerenter', () => show(bar));
    bar.addEventListener('focus', () => show(bar));
    bar.addEventListener('click', () => show(bar));
  });
  fig.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') show(null); });
  fig.addEventListener('focusout', () => setTimeout(() => { if (!fig.contains(document.activeElement)) show(null); }));
}
