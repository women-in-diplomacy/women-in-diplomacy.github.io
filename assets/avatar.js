/* Айым — говорящий аватар. Обычный скрипт без библиотек. */
(function () {
  'use strict';
  const root = document.getElementById('avatar');
  if (!root) return;

  // Должно совпадать с HELLO в src/make_voice.py
  const HELLO = 'Здравствуйте! Я Айым, ИИ-консультант этого сайта. Спросите меня о зарплатах, карьере или о женщинах-послах.';
  const LABEL = { idle: 'Готова ответить', listening: 'Слушаю…', thinking: 'Думаю…', speaking: 'Говорю…' };

  const $ = s => root.querySelector(s);
  const face = $('.aiym-face'), statusText = $('#aiym-status-text');
  const qEl = $('#aiym-q'), aEl = $('#aiym-a'), linkEl = $('#aiym-link'), hintEl = $('#aiym-hint');
  const form = $('#aiym-form'), input = $('#aiym-input');
  const btnTalk = $('#aiym-talk'), btnInt = $('#aiym-interrupt'), btnEnd = $('#aiym-end');

  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const audio = new Audio();            // один элемент на все ответы (так проще с iOS)
  audio.preload = 'auto';

  let active = false;      // идёт ли голосовой разговор
  let state = 'idle';
  let rec = null;          // текущее распознавание
  let turn = 0;            // номер реплики: защищает от устаревших ответов
  let misses = 0;          // сколько раз подряд ничего не услышали
  let talking = false, fake = false, raf = 0, smooth = 0, stopVoice = null;
  let ctx = null, analyser = null, buf = null;

  /* ---------- интерфейс ---------- */
  function setState(s) {
    state = s;
    root.dataset.state = s;
    statusText.textContent = LABEL[s];
    btnInt.disabled = s !== 'speaking';
  }
  function hint(t) { hintEl.textContent = t || ''; hintEl.hidden = !t; }
  function show(q) { $('.aiym-log').hidden = false; $('#aiym-you').hidden = !q; qEl.textContent = q; }
  function setMouth(i) { face.dataset.mouth = ['closed', 'mid', 'open'][i]; }

  /* ---------- звук и рот ---------- */
  // AudioContext создаём только по нажатию кнопки (требование браузеров)
  function initAudio() {
    if (ctx) { ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {
      ctx = new AC();
      const src = ctx.createMediaElementSource(audio);
      analyser = ctx.createAnalyser();
      analyser.fftSize = 512;
      buf = new Uint8Array(analyser.fftSize);
      src.connect(analyser);
      analyser.connect(ctx.destination);
    } catch (e) { analyser = null; }   // тогда рот двигается «по таймеру»
  }

  // Каждый кадр меряем громкость и выбираем кадр рта
  function animate() {
    if (!talking) { setMouth(0); return; }
    if (reduce.matches) { setMouth(1); return; }   // меньше движения: рот просто приоткрыт
    let lvl;
    if (fake || !analyser) {                        // speechSynthesis: звука для анализа нет
      const t = performance.now();
      lvl = 0.22 + 0.2 * Math.sin(t / 85) + 0.1 * Math.sin(t / 37);
    } else {
      analyser.getByteTimeDomainData(buf);
      let s = 0;
      for (let i = 0; i < buf.length; i++) { const d = (buf[i] - 128) / 128; s += d * d; }
      lvl = Math.sqrt(s / buf.length) * 3;          // RMS громкость
    }
    smooth += (lvl - smooth) * 0.5;                 // сглаживание, чтобы рот не дрожал
    setMouth(smooth > 0.32 ? 2 : smooth > 0.1 ? 1 : 0);
    raf = requestAnimationFrame(animate);
  }

  // Говорит ответ: сначала mp3, при ошибке speechSynthesis. Promise завершается в конце речи.
  function speak(id, text) {
    stopSpeaking();
    return new Promise(resolve => {
      let done = false, usedTts = false, timer = 0;
      const finish = () => {
        if (done) return;
        done = true; talking = false; stopVoice = null;
        clearTimeout(timer); cancelAnimationFrame(raf);
        audio.onended = audio.onerror = null;
        setMouth(0);
        resolve();
      };
      stopVoice = () => { audio.pause(); if ('speechSynthesis' in window) speechSynthesis.cancel(); finish(); };

      const tts = () => {                            // запасной голос браузера
        if (done || usedTts) return;
        usedTts = true; fake = true;
        if (!('speechSynthesis' in window)) return finish();
        const u = new SpeechSynthesisUtterance(text);
        u.lang = 'ru-RU';
        const v = speechSynthesis.getVoices().find(v => v.lang && v.lang.startsWith('ru'));
        if (v) u.voice = v;
        u.onend = u.onerror = finish;
        timer = setTimeout(finish, 4000 + text.length * 90); // страховка: onend иногда не приходит
        speechSynthesis.cancel();
        speechSynthesis.speak(u);
      };

      talking = true; fake = false; smooth = 0;
      setState('speaking');
      raf = requestAnimationFrame(animate);
      audio.muted = false;
      audio.onended = finish;
      audio.onerror = tts;
      audio.src = 'assets/voice/' + encodeURIComponent(id) + '.mp3';
      audio.play().catch(tts);
    });
  }
  function stopSpeaking() { if (stopVoice) stopVoice(); }

  /* ---------- микрофон ---------- */
  function listen() {
    if (!active || talking) return;                 // пока Айым говорит, микрофон выключен
    if (!SR) return noMic('Этот браузер не распознаёт речь. Напишите вопрос в поле ниже, Айым ответит голосом.');
    const r = new SR();
    rec = r;
    r.lang = 'ru-RU'; r.interimResults = false; r.maxAlternatives = 1;
    let got = false;
    r.onresult = e => {
      got = true; misses = 0;
      const t = (e.results[0][0].transcript || '').trim();
      if (t) handle(t);
    };
    r.onerror = e => {
      if (['not-allowed', 'service-not-allowed', 'audio-capture'].includes(e.error)) {
        got = true; rec = null;
        noMic('Микрофон недоступен или запрещён. Разрешите его в настройках браузера или напишите вопрос ниже.');
      }
    };
    r.onend = () => {
      if (rec !== r) return;                        // это старое, уже отменённое распознавание
      rec = null;
      if (got || !active || state !== 'listening') return;
      if (++misses < 3) listen();                    // тишина: слушаем ещё
      else { stopTalk(); hint('Я вас не услышала. Нажмите «Поговорить» ещё раз или напишите вопрос.'); }
    };
    setState('listening');
    try { r.start(); } catch (e) { noMic('Не удалось включить микрофон. Напишите вопрос ниже.'); }
  }
  function stopListening() {
    if (rec) { const r = rec; rec = null; try { r.abort(); } catch (e) {} }
  }
  function noMic(msg) { stopTalk(); hint(msg); input.focus(); }

  /* ---------- диалог ---------- */
  async function handle(text) {
    const my = ++turn;
    stopListening(); stopSpeaking(); hint('');
    show(text); aEl.textContent = '…'; linkEl.hidden = true;
    setState('thinking');
    let ans;
    try { ans = await window.askAiym(text); }
    catch (e) { ans = { id: 'err', text: 'Извините, сейчас не получается найти ответ. Попробуйте ещё раз.', link: '' }; }
    if (my !== turn) return;                         // за это время задали новый вопрос
    aEl.textContent = ans.text;
    if (ans.link) { linkEl.href = ans.link; linkEl.hidden = false; }
    await speak(String(ans.id), ans.text);
    if (my === turn) next();
  }

  // После ответа: в разговоре снова слушаем (с паузой, чтобы не поймать эхо), иначе ждём
  function next() {
    if (!active) { setState('idle'); return; }
    setTimeout(() => { if (active && !talking && state !== 'thinking') listen(); }, 350);
  }

  async function startTalk() {
    initAudio();
    if (typeof window.musicPause === 'function') window.musicPause();
    hint(''); misses = 0;
    active = true;
    btnTalk.hidden = true; btnEnd.hidden = false;
    const my = ++turn;
    show(''); aEl.textContent = HELLO; linkEl.hidden = true;
    await speak('hello', HELLO);                     // play() вызывается сразу, внутри нажатия
    if (my === turn) next();
  }

  function stopTalk() {
    active = false; turn++;
    stopListening(); stopSpeaking();
    btnTalk.hidden = false; btnEnd.hidden = true;
    setState('idle');
  }

  /* ---------- события ---------- */
  btnTalk.addEventListener('click', startTalk);
  btnEnd.addEventListener('click', stopTalk);
  btnInt.addEventListener('click', stopSpeaking);   // после «Перебить» Айым снова слушает

  form.addEventListener('submit', e => {
    e.preventDefault();
    const t = input.value.trim();
    if (!t) return;
    input.value = '';
    initAudio();
    if (typeof window.musicPause === 'function') window.musicPause();
    // iOS: «разблокируем» аудио в момент нажатия, ведь ответ придёт позже
    if (!talking) { audio.muted = true; audio.src = 'assets/voice/hello.mp3';
      audio.play().then(() => { if (!talking) audio.pause(); audio.muted = false; })
                  .catch(() => { audio.muted = false; }); }
    handle(t);
  });

  // Ушли со вкладки: прекращаем разговор
  document.addEventListener('visibilitychange', () => { if (document.hidden && active) stopTalk(); });

  // Моргание раз в 2,5–6 с, только при закрытом рте (кадр blink нарисован с закрытым ртом)
  (function blink() {
    setTimeout(() => {
      if (face.dataset.mouth === 'closed' && !document.hidden) {
        face.classList.add('is-blink');
        setTimeout(() => face.classList.remove('is-blink'), 140);
      }
      blink();
    }, 2500 + Math.random() * 3500);
  })();

  // Сразу предупреждаем, если голосового ввода нет
  if (!SR) hint('В этом браузере нет распознавания речи. Пишите вопросы в поле ниже, Айым ответит голосом.');
  setState('idle');
})();
