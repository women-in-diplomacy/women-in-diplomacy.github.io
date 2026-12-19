"""Озвучка ответов из data/kb.json для аватара Айым (edge-tts, бесплатно, без ключей).

Запуск из корня проекта:
    pip install edge-tts num2words
    python src/make_voice.py            # озвучить новые и изменённые ответы
    python src/make_voice.py --force    # переозвучить всё
    python src/make_voice.py --check    # только показать текст «для голоса», без озвучки
"""
import asyncio, hashlib, json, re, sys
from pathlib import Path

import edge_tts
from num2words import num2words

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "data" / "kb.json"
OUT = ROOT / "assets" / "voice"
VOICE = "en-US-AvaMultilingualNeural"   # мультиязычный голос, по-русски читает чисто
RATE = "-5%"                            # чуть медленнее, чтобы лучше понимали

# Должно совпадать с HELLO в assets/avatar.js
HELLO = "Здравствуйте! Я Айым, ИИ-консультант этого сайта. Спросите меня о зарплатах, карьере или о женщинах-послах."

# Сокращения → слова (порядок важен: длинные раньше коротких)
ABBR = {
    r"\bи\s?т\.\s?д\.": "и так далее",
    r"\bи\s?т\.\s?п\.": "и тому подобное",
    r"\bв\s?т\.\s?ч\.": "в том числе",
    r"\bт\.\s?е\.": "то есть",
    r"\bт\.\s?к\.": "так как",
    r"\bв РК\b": "в Казахстане",
    r"\bРК\b": "Казахстана",
    r"\bок\.": "около",
    r"\bчел\.": "человек",
    r"\bгг\.": "годы",
    r"№\s?": "номер ",
}
UNITS = {  # формы: 1, 2–4, 5+
    "%": ("процент", "процента", "процентов"),
    "тыс": ("тысяча", "тысячи", "тысяч"),
    "млн": ("миллион", "миллиона", "миллионов"),
    "млрд": ("миллиард", "миллиарда", "миллиардов"),
}


def plural(n, forms):
    """Выбор формы слова по числу: 1 процент, 2 процента, 5 процентов."""
    n = abs(n) % 100
    if 11 <= n <= 14:
        return forms[2]
    n %= 10
    return forms[0] if n == 1 else forms[1] if 2 <= n <= 4 else forms[2]


def fem(words):
    """Женский род на конце: один → одна, два → две (одна тысяча, две десятых)."""
    return re.sub(r"\bодин$", "одна", re.sub(r"\bдва$", "две", words))


def say(num):
    """«3,17» → «три целых семнадцать сотых», «12» → «двенадцать»."""
    if "," not in num:
        return num2words(int(num), lang="ru")
    i, f = num.split(",")
    f = f[:3]
    whole = plural(int(i), ("целая", "целых", "целых"))
    base = ("десят", "сот", "тысячн")[len(f) - 1]
    end = plural(int(f), ("ая", "ых", "ых"))
    return f"{fem(num2words(int(i), lang='ru'))} {whole} {fem(num2words(int(f), lang='ru'))} {base}{end}"


def unit(m):
    """Число + единица: «518,3 тыс.» → «пятьсот восемнадцать целых три десятых тысячи»."""
    num, key = m.group(1), m.group(2).rstrip(".")
    forms = UNITS[key]
    if "," in num:                      # у дробных всегда родительный падеж: «процента»
        return f"{say(num)} {forms[1]}"
    words = fem(say(num)) if key == "тыс" else say(num)
    return f"{words} {plural(int(num), forms)}"


def normalize(text):
    """Готовит текст для голоса: числа с % и тыс., дроби, годы, сокращения → слова."""
    t = text
    t = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", t)          # «15 000» → «15000»
    t = re.sub(r"\b(в|во|на)\s+(\d{4})\s*г\.", r"\1 \2 году", t)       # «в 2023 г.» → «в 2023 году»
    t = re.sub(r"(\d{4})\s*г\.", r"\1 года", t)                        # «с 1991 г.» → «с 1991 года»
    t = re.sub(r"(?<![\d,])(\d+(?:,\d+)?)\s*(%|(?:тыс|млн|млрд)\.?(?![а-яё]))", unit, t)
    t = re.sub(r"(?<![\d,])(\d+,\d+)", lambda m: say(m.group(1)), t)   # прочие дроби
    for pat, rep in ABBR.items():
        t = re.sub(pat, rep, t)
    # Целые числа без единиц («в 2023 году», «47 стран») голос сам склоняет по смыслу
    return re.sub(r"\s{2,}", " ", t).strip()


def jobs_from_kb():
    """id → текст. id = номер ответа в kb.json; первый ответ с off:true ещё и no.mp3."""
    kb = json.loads(KB.read_text(encoding="utf-8"))
    jobs = {"hello": HELLO}
    for i, item in enumerate(kb):
        jobs[str(i)] = item.get("say", item["a"])   # say: текст для голоса, если в ответе много цифр
        if item.get("off") and "no" not in jobs:
            jobs["no"] = jobs.pop(str(i))
    return jobs


async def main():
    force, check = "--force" in sys.argv, "--check" in sys.argv
    jobs = jobs_from_kb()
    if check:
        for vid, text in jobs.items():
            print(f"[{vid}] {normalize(text)}\n")
        return

    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "_manifest.json"     # хэши: переозвучиваем только изменённое
    manifest = json.loads(man_path.read_text("utf-8")) if man_path.exists() else {}

    for vid, text in jobs.items():
        spoken = normalize(text)
        h = hashlib.md5((VOICE + RATE + spoken).encode("utf-8")).hexdigest()
        mp3 = OUT / f"{vid}.mp3"
        if not force and mp3.exists() and manifest.get(vid) == h:
            continue
        print(f"→ {vid}.mp3: {spoken[:70]}…")
        try:
            await edge_tts.Communicate(spoken, VOICE, rate=RATE).save(str(mp3))
            manifest[vid] = h
            man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), "utf-8")
        except Exception as e:            # без файла сайт сам переключится на speechSynthesis
            print(f"  ошибка {vid}: {e}")
    print("Готово:", OUT)


if __name__ == "__main__":
    asyncio.run(main())
