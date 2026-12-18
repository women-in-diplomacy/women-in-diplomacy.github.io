// ИИ-агент «Мониторинг»: собирает новости, понимает смысл заголовков нейросетью, обновляет data/news.json.
// Запуск: node agent/agent.mjs   (каждый день его запускает GitHub Actions)
// Ключ --kb пересчитывает векторы базы знаний чат-бота (data/kb-vectors.json).
import { readFile, writeFile } from 'node:fs/promises';
import { pipeline } from '@huggingface/transformers';

const DATA = new URL('../data/', import.meta.url);
const DAYS = 120, KEEP = 80, NEW_PER_RUN = 40;
const ru = q => `https://news.google.com/rss/search?q=${encodeURIComponent(q)}&hl=ru&gl=KZ&ceid=KZ:ru`;
const en = q => `https://news.google.com/rss/search?q=${encodeURIComponent(q)}&hl=en-US&gl=US&ceid=US:en`;
const FEEDS = [ru('женщины в дипломатии посол'), ru('гендерный разрыв зарплата Казахстан'), ru('женщины руководящие должности Казахстан'), en('women in diplomacy ambassadors'), en('gender pay gap Central Asia Kazakhstan')];

const THEMES = {
  'Женщины в дипломатии': ['женщины-дипломаты и женщины-послы', 'women ambassadors and women in diplomacy', 'роль женщин в дипломатии и международных отношениях', 'women in foreign service and peace negotiations'],
  'Зарплаты и занятость': ['гендерный разрыв в оплате труда', 'gender pay gap and women employment', 'зарплаты женщин и мужчин по отраслям', 'женщины на рынке труда'],
  'Женщины во власти': ['доля женщин на руководящих должностях и госслужбе', 'женщины в парламенте и правительстве', 'women in leadership and government positions'],
  'Права и политика': ['гендерное равенство и права женщин, законы', 'gender equality policy and women rights', 'поддержка женского предпринимательства']
};
const OTHER = ['спортивный матч и чемпионат', 'шоу-бизнес, певица, кино, мода', 'криминал, убийство, суд', 'погода и стихийные бедствия', 'назначение мужчины послом', 'встреча министров, двусторонние переговоры', 'football match sport', 'celebrity entertainment news', 'military strike war'];

const unesc = s => s.replace(/<!\[CDATA\[|\]\]>/g, '').replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(n)).replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').trim();
const tag = (x, t) => unesc(x.match(new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`))?.[1] || '');
const dot = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; };

const model = await pipeline('feature-extraction', 'Xenova/multilingual-e5-small', { dtype: 'q8' });
const embed = async (list, kind) => (await model(list.map(t => `${kind}: ${t}`), { pooling: 'mean', normalize: true })).tolist();

if (process.argv.includes('--kb')) {
  const kb = JSON.parse(await readFile(new URL('kb.json', DATA), 'utf8')), out = [];
  for (const k of kb) out.push((await embed([...k.q, k.a], 'passage')).map(v => v.map(x => +x.toFixed(4))));
  await writeFile(new URL('kb-vectors.json', DATA), JSON.stringify(out));
  console.log('Векторы базы знаний:', out.length); process.exit(0);
}

// 1. Сбор
const found = [];
for (const url of FEEDS) {
  try {
    const res = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0 (news monitor)' }, signal: AbortSignal.timeout(30000) });
    if (!res.ok) throw new Error(res.status);
    for (const [, x] of (await res.text()).matchAll(/<item>([\s\S]*?)<\/item>/g)) {
      const source = tag(x, 'source'), d = new Date(tag(x, 'pubDate')); let title = tag(x, 'title');
      if (source && title.endsWith(' - ' + source)) title = title.slice(0, -source.length - 3);
      if (title && !isNaN(d) && Date.now() - d < DAYS * 864e5 && d < Date.now() + 864e5) found.push({ date: d.toISOString().slice(0, 10), title, link: tag(x, 'link'), source: source || 'Не указан' });
    }
  } catch (e) { console.warn('Лента недоступна:', e.message); }
}
console.log('Найдено свежих заголовков:', found.length);
let old = { items: [] };
try { old = JSON.parse(await readFile(new URL('news.json', DATA), 'utf8')); } catch { /* первый запуск */ }
if (!found.length) { console.log('Новых данных нет, таблица не изменена.'); process.exit(0); }

// 2. Понимание смысла
const themeVec = {}; for (const [k, v] of Object.entries(THEMES)) themeVec[k] = await embed(v, 'passage');
const otherVec = await embed(OTHER, 'passage');
const known = new Set(old.items.flatMap(r => [r.link, r.title.toLowerCase()]));
const keptVec = old.items.length ? await embed(old.items.map(r => r.title), 'query') : [];
found.sort((a, b) => b.date.localeCompare(a.date));
const fresh = [];
for (const r of found) {
  if (fresh.length >= NEW_PER_RUN) break;
  if (known.has(r.link) || known.has(r.title.toLowerCase())) continue;
  known.add(r.link); known.add(r.title.toLowerCase());
  // обязательный признак темы: в заголовке есть слово о женщинах или гендере
  if (!/женщ|гендер|жен-|women|woman|female|gender|девуш/i.test(r.title)) continue;
  const [v] = await embed([r.title], 'query');
  // 3. Решение: ближайшая тема против посторонних тем
  const ranked = Object.entries(themeVec).map(([k, list]) => [k, Math.max(...list.map(u => dot(u, v)))]).sort((a, b) => b[1] - a[1]);
  if (Math.max(...otherVec.map(u => dot(u, v))) >= ranked[0][1]) continue;
  if (keptVec.some(u => dot(u, v) > .955)) continue; // почти такой же заголовок уже есть
  keptVec.push(v); fresh.push({ ...r, theme: ranked[0][0], score: Math.round(ranked[0][1] * 100) });
}

// 4. Запись
const items = [...fresh, ...old.items].sort((a, b) => b.date.localeCompare(a.date)).slice(0, KEEP);
await writeFile(new URL('news.json', DATA), JSON.stringify({ updated: new Date().toISOString(), scanned: found.length, added: fresh.length, items }, null, 1));
console.log(`Добавлено: ${fresh.length}, всего в таблице: ${items.length}`);
