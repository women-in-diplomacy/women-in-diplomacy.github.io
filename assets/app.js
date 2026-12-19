// Общая логика всех страниц: меню, навигация по разделам, музыка, графики, чат-бот.
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const nf = new Intl.NumberFormat('ru-RU'), pct = v => String(v).replace('.', ',') + '\u00a0%';
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const plural = (n, a, b, c) => n % 10 === 1 && n % 100 !== 11 ? a : n % 10 > 1 && n % 10 < 5 && (n % 100 < 12 || n % 100 > 14) ? b : c;

/* ---------- меню и навигация ---------- */
const burger = $('.burger'), nav = $('.nav');
const setNav = o => { nav.classList.toggle('open', o); burger.setAttribute('aria-expanded', o); };
burger.onclick = () => setNav(!nav.classList.contains('open'));
document.addEventListener('click', e => { if (!e.target.closest('.bar')) setNav(false); });

const links = $$('.rail a'), secs = links.map(a => document.getElementById(a.hash.slice(1)));
const prog = $('.progress'), topBtn = $('.top');
let tick = false;
function onScroll() {
  tick = false;
  const max = document.documentElement.scrollHeight - innerHeight;
  prog.style.transform = `scaleX(${max > 0 ? scrollY / max : 0})`;
  topBtn.classList.toggle('show', scrollY > 500);
  $('.ask').classList.toggle('small', scrollY > 200 || innerWidth < 721);
  if (!links.length) return;
  let k = 0;
  secs.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * .35) k = i; });
  if (max - scrollY < 4) k = secs.length - 1;
  links.forEach((a, i) => {
    const was = a.classList.contains('on');
    a.classList.toggle('on', i === k);
    if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    if (i === k && !was) { const ol = a.closest('ol'); if (ol.scrollWidth > ol.clientWidth) ol.scrollTo({ left: a.offsetLeft - 60, behavior: 'smooth' }); }
  });
}
addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
addEventListener('resize', onScroll);
onScroll();
topBtn.onclick = () => { scrollTo({ top: 0 }); $('.logo').focus({ preventScroll: true }); };

/* ---------- фоновая музыка: помнит место при переходе между страницами ---------- */
const store = { get: k => { try { return sessionStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { sessionStorage.setItem(k, v); } catch { } } };
const audio = new Audio(); audio.preload = 'none'; audio.loop = true; audio.src = 'assets/media/music.mp3';
const mBtn = $('#music'), vol = $('#volume');
vol.value = store.get('vol') ?? .35; audio.volume = +vol.value;
const paint = () => { const on = !audio.paused, t = on ? 'Выключить музыку' : 'Включить музыку'; mBtn.setAttribute('aria-pressed', on); mBtn.setAttribute('aria-label', t); mBtn.title = t; $$('[data-music]').forEach(b => b.textContent = t); };
audio.onplay = audio.onpause = paint;
const startMusic = () => { const t = +(store.get('t') || 0); if (t && audio.currentTime < 1) audio.addEventListener('loadedmetadata', () => { audio.currentTime = t; }, { once: true }); return audio.play(); };
const toggleMusic = () => { if (audio.paused) { store.set('play', 1); startMusic().catch(paint); } else { store.set('play', 0); audio.pause(); } };
mBtn.onclick = toggleMusic;
$$('[data-music]').forEach(b => { b.onclick = toggleMusic; });
vol.oninput = () => { audio.volume = +vol.value; store.set('vol', vol.value); };
addEventListener('pagehide', () => { if (audio.currentTime) store.set('t', audio.currentTime); });
if (store.get('play') === '1') startMusic().catch(paint);
$$('video').forEach(v => v.addEventListener('play', () => audio.pause()));

/* ---------- стол с креслами: данные GenDip, 2024 (женщин, всего, доля, место) ---------- */
const C = {
  kz: ['Казахстан', 2, 63, 3.17, 129], kg: ['Кыргызстан', 1, 26, 3.85, 126], uz: ['Узбекистан', 0, 37, 0, 134],
  cn: ['Китай', 22, 174, 12.64, 101], tr: ['Турция', 29, 140, 20.71, 77], de: ['Германия', 45, 150, 30, 47],
  fr: ['Франция', 50, 159, 31.45, 45], se: ['Швеция', 40, 88, 45.45, 14], us: ['США', 85, 170, 50, 8],
  ca: ['Канада', 51, 100, 51, 7], fi: ['Финляндия', 39, 75, 52, 6]
};
function seats(box) {
  const svg = $('svg', box), out = $('.res', box), chips = $('.chips', box);
  const draw = k => {
    const [name, w, n, share, rank] = C[k], rings = n > 120 ? 3 : n > 70 ? 2 : 1, W = 640, H = 420;
    const base = [[272, 168], [246, 142], [220, 118]][rings - 1], step = 34, size = [20, 18, 15][rings - 1];
    const len = [...Array(rings)].map((_, r) => base[0] + base[1] + r * step * 2), sum = len.reduce((a, b) => a + b);
    const per = len.map(l => Math.round(n * l / sum)); per[rings - 1] += n - per.reduce((a, b) => a + b);
    const red = new Set(); for (let i = 0; i < w; i++) red.add(Math.floor((i + .5) * n / w));
    let s = `<ellipse cx="${W / 2}" cy="${H / 2}" rx="${base[0] - 26}" ry="${base[1] - 26}" fill="#16233F"/>`, idx = 0;
    per.forEach((q, r) => {
      const rx = base[0] + r * step, ry = base[1] + r * step, N = 720, pts = [], L = [0]; // равные промежутки по длине эллипса
      for (let i = 0; i <= N; i++) { const a = i / N * 2 * Math.PI - Math.PI / 2; pts.push([rx * Math.cos(a), ry * Math.sin(a)]); if (i) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); }
      for (let j = 0; j < q; j++) {
        const i = Math.max(0, L.findIndex(v => v >= L[N] * j / q)), [x, y] = pts[i];
        const ang = Math.atan2(y / (ry * ry), x / (rx * rx)) * 180 / Math.PI + 90;
        s += `<rect x="${-size / 2}" y="${-size / 2}" width="${size}" height="${size}" rx="5" transform="translate(${(W / 2 + x).toFixed(1)} ${(H / 2 + y).toFixed(1)}) rotate(${ang.toFixed(1)})" fill="${red.has(idx++) ? '#C93F18' : '#8FA5CF'}"/>`;
      }
    });
    svg.innerHTML = s;
    svg.setAttribute('aria-label', `${name}: ${w} из ${n} послов — женщины`);
    out.replaceChildren(el('p', 'count', `${w} из ${n}`), el('p', '', `${name}: женщины занимают ${pct(share)} посольских постов. Место в мировом рейтинге: ${rank}.`));
    $$('button', chips).forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k));
  };
  for (const [k, v] of Object.entries(C)) { const b = el('button', '', v[0]); b.type = 'button'; b.dataset.k = k; b.onclick = () => draw(k); chips.append(b); }
  draw('kz');
}
$$('.table-seats').forEach(seats);

/* ---------- столбики ---------- */
$$('[data-bars]').forEach(box => {
  const orig = JSON.parse(box.dataset.bars), max = +box.dataset.max || 100, mark = box.dataset.mark;
  const render = d => box.replaceChildren(...d.map(([n, v, c]) => {
    const r = el('div', 'r'), t = el('span', 't'), b = el('b', c || '');
    r.title = `${n}: ${pct(v)}`; b.style.width = v / max * 100 + '%'; t.append(b);
    if (mark) { const u = el('u'); u.style.left = mark / max * 100 + '%'; t.append(u); }
    r.append(el('span', '', n), t, el('span', 'v', pct(v))); return r;
  }));
  render(orig);
  const sort = box.dataset.sort && document.getElementById(box.dataset.sort);
  if (sort) sort.onchange = () => render(sort.value === 'up' ? [...orig].sort((a, b) => a[1] - b[1]) : sort.value === 'down' ? [...orig].sort((a, b) => b[1] - a[1]) : orig);
});

/* ---------- калькулятор разрыва ---------- */
const calc = $('#calc');
if (calc) {
  const run = () => {
    const s = Math.max(0, +$('#salary').value || 0), w = Math.round(s * $('#field').value / 1e4) * 100, y = (s - w) * 12;
    $('#calc-out').replaceChildren(el('strong', '', nf.format(w) + ' тенге в месяц'), el('p', '', !s ? 'Введите зарплату, чтобы увидеть результат.' :
      y > 0 ? `Столько в среднем получает женщина там, где мужчина получает ${nf.format(s)} тенге. Разница за год: ${nf.format(y)} тенге.` : `Здесь женщины в среднем получают больше мужчин. Разница за год: ${nf.format(-y)} тенге.`));
  };
  calc.oninput = run; calc.onsubmit = e => e.preventDefault(); run();
}

/* ---------- модель: сколько лет до цели ---------- */
const sim = $('#sim');
if (sim) {
  const run = () => {
    const p = +$('#share').value, rot = +$('#rot').value, goal = +$('#goal').value, N = 63;
    $('#share-v').textContent = p + ' %'; $('#rot-v').textContent = rot; $('#goal-v').textContent = goal + ' %';
    let w = 2, y = 0;
    while (w / N * 100 < goal && y < 60) { w += rot * p / 100 - rot * w / N; y++; }
    $('#sim-out').replaceChildren(...(y >= 60
      ? [el('strong', '', 'Цель недостижима'), el('p', '', `Если женщины получают ${p} % новых назначений, их доля не поднимется выше ${p} %. Увеличьте долю назначений.`)]
      : [el('strong', '', `${2024 + y} год`), el('p', '', `Через ${y} ${plural(y, 'год', 'года', 'лет')} от точки отсчёта (2024 год, 2 женщины из 63) доля женщин-послов достигнет ${goal} %.`)]));
  };
  sim.oninput = run; sim.onsubmit = e => e.preventDefault(); run();
}

/* ---------- таблица ИИ-агента ---------- */
const news = $('#news');
if (news) (async () => {
  const body = $('tbody', news), q = $('#q'), th = $('#theme'), info = $('#news-info');
  let rows = [], key = 'date', dir = -1;
  try {
    const d = await fetch('data/news.json', { cache: 'no-cache' }).then(r => r.json()); rows = d.items;
    $('#upd').textContent = new Date(d.updated).toLocaleString('ru-RU', { dateStyle: 'long', timeStyle: 'short' });
    $('#added').textContent = d.added; $('#scanned').textContent = d.scanned; $('#total').textContent = rows.length;
    [...new Set(rows.map(r => r.theme))].sort().forEach(t => th.append(new Option(t, t)));
  } catch { info.textContent = 'Таблица не загрузилась. Проверьте интернет и обновите страницу.'; return; }
  const show = () => {
    const s = q.value.trim().toLowerCase();
    const v = rows.filter(r => (!th.value || r.theme === th.value) && (!s || (r.title + ' ' + r.source).toLowerCase().includes(s)))
      .sort((a, b) => (a[key] > b[key] ? 1 : a[key] < b[key] ? -1 : 0) * dir);
    body.replaceChildren(...v.map(r => {
      const tr = el('tr'), a = el('a', '', r.title); if (/^https:\/\//.test(r.link)) a.href = r.link; a.target = '_blank'; a.rel = 'noopener';
      const c = [el('td', 'd', r.date.split('-').reverse().join('.')), el('td'), el('td', '', r.source), el('td'), el('td', 'd', r.score + ' %')];
      c[1].append(a); c[3].append(el('span', 'tag', r.theme)); tr.append(...c); return tr;
    }));
    info.textContent = v.length ? `Показано: ${v.length} из ${rows.length}.` : 'По этому запросу новостей нет. Измените слово или тему.';
  };
  $$('th button', news).forEach(b => b.onclick = () => {
    dir = key === b.dataset.k ? -dir : (b.dataset.k === 'date' || b.dataset.k === 'score' ? -1 : 1); key = b.dataset.k;
    $$('th', news).forEach(t => t.removeAttribute('aria-sort')); b.parentElement.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending'); show();
  });
  q.oninput = th.onchange = show; show();
})();

/* ---------- чат-бот: ищет ответ по смыслу нейросетью прямо в браузере ---------- */
const chat = $('.chat'), log = $('.log'), status = $('#bot-status'), askBtn = $('.ask');
let kb, vec, model, loading;
const say = (t, me, a) => {
  const m = el('div', 'msg' + (me ? ' me' : ''), t);
  if (a) { m.append(el('br')); a.forEach(([x, h]) => { const l = el('a', '', x); l.href = h; m.append(l); }); }
  log.append(m); log.scrollTop = log.scrollHeight; return m;
};
const stem = s => (s.toLowerCase().replace(/ё/g, 'е').match(/[a-zа-яәғқңөұүһі0-9]+/g) || []).filter(w => w.length > 2 && !/^(что|как|это|для|или|при|про|они|кто|мне|вам)$/.test(w)).map(w => w.slice(0, 5));
function loadModel() {
  if (model || loading) return loading;
  status.textContent = 'Загружаю нейросеть, отвечать уже могу';
  loading = (async () => {
    try {
      const t = await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.7.1'); let last;
      const m = await t.pipeline('feature-extraction', 'Xenova/multilingual-e5-small', { dtype: 'q8', progress_callback: p => {
        if (p.status === 'progress' && /onnx/.test(p.file)) { const v = Math.round(p.progress); if (v !== last) { last = v; status.textContent = `Загружаю нейросеть: ${v} %`; } }
      } });
      vec = await fetch('data/kb-vectors.json').then(r => r.json()); model = m;
      status.textContent = 'Нейросеть работает в вашем браузере';
    } catch (e) { console.warn(e); status.textContent = 'Отвечаю по ключевым словам'; }
    loading = null;
  })();
  return loading;
}
const loadKb = async () => { kb ||= await fetch('data/kb.json').then(r => r.json()); };
async function openChat() {
  chat.hidden = false; askBtn.hidden = true; $('#bot-q').focus();
  if (log.childElementCount) return;
  try { await loadKb(); } catch { say('База знаний не загрузилась. Проверьте интернет и откройте чат ещё раз.'); return; }
  say('Здравствуйте! Я Айым, ИИ-консультант проекта. Спросите о зарплатах, занятости или карьере женщин в дипломатии. Отвечаю только по источникам сайта.');
  if (matchMedia('(max-width:720px)').matches || navigator.connection?.saveData) { const b = $('#smart'); b.hidden = false; b.onclick = () => { b.hidden = true; loadModel(); }; }
  else loadModel();
}
const closeChat = () => { chat.hidden = true; askBtn.hidden = false; askBtn.focus(); };
async function answer(text) {
  const w = stem(text);
  const kw = kb.map(k => { const bag = new Set(stem(k.q.join(' ') + ' ' + k.tags)); return w.length ? w.filter(x => bag.has(x)).length / w.length : 0; });
  let score = kw, ok = .34;
  if (model) {
    const v = (await model('query: ' + text, { pooling: 'mean', normalize: true })).data;
    score = vec.map((list, i) => Math.max(...list.map(u => u.reduce((s, x, j) => s + x * v[j], 0))) + kw[i] * .06); ok = .87;
  }
  const i = score.indexOf(Math.max(...score));
  return score[i] >= ok ? kb[i] : kb.find(k => k.off);
}
async function send(t) {
  t = t.trim().slice(0, 300); if (!t || !kb) return;
  say(t, true); const m = say('Ищу в источниках…'), r = await answer(t); m.remove();
  say(r.a, false, r.link ? [['Открыть раздел', r.link], ...(r.src || []).map(n => [`Источник ${n}`, `about.html#src-${n}`])] : null);
}
// связь с говорящим аватаром (assets/avatar.js)
window.askAiym = async t => { await loadKb(); const r = await answer(t); return { id: r.off ? 'no' : kb.indexOf(r), text: r.a, link: r.link }; };
window.musicPause = () => audio.pause();
$('#avatar')?.addEventListener('pointerdown', () => { if (!matchMedia('(max-width:720px)').matches && !navigator.connection?.saveData) loadModel(); }, { once: true });
askBtn.onclick = openChat; $$('[data-chat]').forEach(b => { b.onclick = openChat; }); $('#bot-x').onclick = closeChat;
chat.addEventListener('keydown', e => { if (e.key === 'Escape') closeChat(); });
$('.chat form').onsubmit = e => { e.preventDefault(); const i = $('#bot-q'); send(i.value); i.value = ''; };
$$('.sugg button').forEach(b => { b.onclick = () => send(b.textContent); });
