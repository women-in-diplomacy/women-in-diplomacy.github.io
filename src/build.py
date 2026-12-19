# Сборка сайта: общий каркас (шапка, меню, подвал, чат) + содержимое страниц.
# Запуск из папки «сайт»:  python -X utf8 src/build.py
import re, json, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
AUTHOR = "Мусабекова Амаль, Джайсанбай Ажар"
PROGRAM = ""   # впишите образовательную программу, например "6B03101 – Международные отношения", и запустите сборку
TEACHER = ""   # впишите ФИО преподавателя
SITE = "https://women-in-diplomacy.github.io/"

SOURCES = [
 ("Абдуллаева, Д. (2026, 9 декабря). Почему женщины зарабатывают почти на треть меньше мужчин, объяснили в Нацбанке РК. BES.media.", "https://bes.media/news/pochemu-zhenschiny-zarabatyvayut-pochti-na-tret-menshe-muzhchin-obyasnili-v-natsbanke-rk/", "Расчёты Национального банка: 28,2 %, вклад отраслей 60/40, остаточный разрыв 14–19 %."),
 ("Антонов, С. (2026, 10 декабря). Мужчины в Казахстане зарабатывают в среднем 518 тысяч, а женщины – на 28% меньше. Kursiv Media.", "https://kz.kursiv.media/2026-12-10/svan-pochemu-v-kazahstane-muzhchiny-zarabatyvayut-polmilliona-zhenshiny-menee-400-tys-tege/", "Средние зарплаты мужчин и женщин за 2025 год."),
 ("Смолин, А. (2026, 30 июня). Женщины в Казахстане стали зарабатывать ещё меньше мужчин? Разрыв достиг максимума за пять лет. Orda.kz.", "https://orda.kz/zhenschiny-v-kazahstane-stali-zarabatyvat-esche-menshe-muzhchin-razryv-dostig-maksimuma-za-pjat-let-416369/", "Соотношение зарплат по отраслям и регионам, доля женщин в отраслях (данные БНС, расчёт Finprom)."),
 ("Женщины в Казахстане зарабатывают на 28% меньше. (2026, 30 июня). Inbusiness.kz.", "https://inbusiness.kz/ru/last/zhenshiny-v-kazahstane-zarabatyvayut-na-28-menshe", "Проверка отраслевых цифр, отдельные виды деятельности."),
 ("World Bank. (2026). Labor force participation rate, female and male (% of population ages 15+) (modeled ILO estimate) [Набор данных SL.TLF.CACT.FE.ZS, SL.TLF.CACT.MA.ZS].", "https://data.worldbank.org/indicator/SL.TLF.CACT.FE.ZS?locations=KZ", "Участие женщин и мужчин в рабочей силе, 2025 год."),
 ("Искакова, Д. (2026, 8 марта). Сколько женщин в госуправлении в Казахстане. Kazinform.", "https://www.inform.kz/ru/skolko-zhenshin-v-politike-kazahstana-aba887", "Доля женщин на госслужбе, среди руководителей и политических служащих."),
 ("GenDip. (2025). Fact sheet regarding dataset on Gender and Diplomatic Representation, 1968–2024. University of Gothenburg.", "https://www.gu.se/sites/default/files/2025-08/GenDip%20Dataset%20Fact%20Sheet%201968-2024%20vJune25.pdf", "Доля женщин-послов по странам, место Казахстана, ряд 2003–2024."),
 ("University of Gothenburg. (2025, June 24). More female diplomats despite growing opposition to gender equality.", "https://www.gu.se/en/news/more-female-diplomats-despite-growing-opposition-to-gender-equality", "Мировая динамика 1968–2024 и причины отставания."),
 ("Masalimova, D. (2024, March 8). The “greedy work” of foreign service: On the status of women in the diplomatic corps of Kazakhstan. HKS Student Policy Review, Harvard Kennedy School.", "https://studentreview.hks.harvard.edu/the-greedy-work-of-foreign-service-on-the-status-of-women-in-the-diplomatic-corps-of-kazakhstan/", "Главный источник о МИД Казахстана: барьеры и рекомендации бывшей сотрудницы ведомства."),
 ("Личная история: дипломатия с женским лицом. (2024, 28 апреля). Manshuq.", "https://manshuq.com/articles/career-dana-masalimova-diplomatia-s-zhenskim-litsom-04-2024", "32 % дипломатических должностей в центральном аппарате, около 11 % за рубежом."),
 ("Чем запомнился Айбек Смадияров на посту официального представителя МИД РК. (2025, 9 декабря). Kazinform.", "https://www.inform.kz/ru/chem-zapomnilsya-aybek-smadiyarov-na-postu-ofitsialnogo-predstavitelya-mid-rk-9a5356", "Позиция МИД: женщины составляют почти половину центрального аппарата."),
 ("Международный день женщин в дипломатии: каков прогресс Казахстана в области гендерного равенства. (2024, 24 июня). Kazinform.", "https://www.inform.kz/ru/mezhdunarodniy-den-zhenshin-v-diplomatii-kakov-progress-kazahstana-v-oblasti-gendernogo-ravenstva-61f9b4", "История: Бультрикова, Арыстанбекова, Джарбусынова, Айтимова, Куспан."),
 ("Haastrup, T. (2026). Women in the diplomatic corps: Normative frameworks, structural barriers and policy recommendations. UN Women.", "https://knowledge.unwomen.org/sites/default/files/2026-02/policy-paper-women-in-the-diplomatic-corps-normative-frameworks-structural-barriers-and-policy-recommendations-en.pdf", "22,5 % женщин-послов в мире в 2025 году, барьеры, пример Мексики."),
 ("Буланова, Н. (2024, 21 июня). Роль женщин в дипломатии обсудили на панельной дискуссии в Астане. Казахстанская правда.", "https://kazpravda.kz/n/rol-zhenshchin-v-diplomatii-obsudili-na-panelnoy-diskussii-v-astane/", "Резолюция ООН A/RES/76/269 и Международный день женщин в дипломатии."),
]

ICON = {
 "note": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/></svg>',
 "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
 "up": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20V5M5 12l7-7 7 7"/></svg>',
 "x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
 "logo": '<svg viewBox="0 0 34 24" aria-hidden="true"><ellipse cx="17" cy="12" rx="9" ry="5" fill="#8FA5CF"/><g fill="#8FA5CF"><rect x="3" y="10" width="4" height="4" rx="1"/><rect x="27" y="10" width="4" height="4" rx="1"/><rect x="9" y="1" width="4" height="4" rx="1"/><rect x="9" y="19" width="4" height="4" rx="1"/><rect x="21" y="19" width="4" height="4" rx="1"/></g><rect x="21" y="1" width="4" height="4" rx="1" fill="#FF6A3D"/></svg>',
}

PAGES = [("index.html", "Главная"), ("market.html", "Рынок труда"), ("diplomacy.html", "Дипломатия"),
         ("media.html", "Медиа"), ("agent.html", "ИИ-агент"), ("about.html", "О проекте")]

def refs(s):  # [3] или [3, 4] -> ссылки на список источников
    s = re.sub(r"(\d) %", "\\1\u00a0%", s)
    s = re.sub(r" (\[\d)", "\u00a0\\1", s)
    return re.sub(r"\[(\d+(?:, \d+)*)\]", lambda m: " ".join(f'<a class="ref" href="about.html#src-{n}" aria-label="Источник {n}">[{n}]</a>' for n in m[1].split(", ")), s)

def bars(rows, mx=100, mark=None, sort=None):
    a = f' data-mark="{mark}"' if mark else ""
    a += f' data-sort="{sort}"' if sort else ""
    return f"<div class=\"bars\" data-max=\"{mx}\"{a} data-bars='{json.dumps(rows, ensure_ascii=False)}'></div>"

LEG_WM = '<div class="legend"><span><i class="w"></i>Женщины</span><span><i></i>Мужчины</span></div>'

def seats(title, note):
    return f'''<div class="panel"><h3>{title}</h3><p class="note">{note}</p>
<div class="table-seats"><svg viewBox="0 0 640 420" role="img"></svg><div>
<div class="legend"><span><i class="w"></i>Посол-женщина</span><span><i class="c"></i>Посол-мужчина</span></div>
<div class="res" aria-live="polite"></div></div></div>
<p class="note">Выберите страну:</p><div class="chips"></div></div>'''.replace('<div class="panel">', '<div class="panel seats-box">')

AVATAR = (ROOT / "src/avatar.html").read_text(encoding="utf-8")  # говорящий аватар, код получен от Claude
# ------------------------------------------------------------------ страницы
B = {}
B["index.html"] = dict(desc="Интерактивное исследование гендерных различий на рынке труда Казахстана на примере дипломатической службы.", toc=[("avatar", "Разговор с Айым"), ("seats", "Стол послов"), ("facts", "Три факта"), ("parts", "Что на сайте"), ("goal", "Цель проекта")],
 head='''<div class="hero"><img src="assets/img/hero.webp" width="1536" height="1024" alt="Иллюстрация: одна женщина-дипломат сидит за длинным столом переговоров среди пустых кресел" fetchpriority="high">
<div class="txt"><div class="wrap"><div class="box"><h1>Женщины в дипломатии</h1><p>Почему женщин много на рынке труда и почти нет среди послов. Исследование гендерных различий на примере дипломатии Казахстана.</p>
<div class="row"><a class="btn" href="diplomacy.html">Перейти к дипломатии</a><a class="btn ghost" href="#avatar">Поговорить с Айым</a></div></div></div></div></div>''',
 body=AVATAR + f'''<section id="seats"><h2>63 посольских кресла, женщины занимают два</h2>
<p class="lead">Каждое кресло на схеме — один пост главы дипломатической миссии в базе GenDip за 2024 год. Сравните Казахстан с другими странами [7].</p>
{seats("Кто представляет страну за рубежом", "Нажмите на страну, и рассадка изменится.")}</section>
<section id="facts"><h2>Три факта, с которых начинается исследование</h2>
<div class="facts"><div><strong>28,2 %</strong><p>На столько средняя зарплата женщин ниже, чем у мужчин. Это 2025 год, и разрыв растёт с 2021 года [1, 2].</p></div>
<div><strong>56 %</strong><p>Доля женщин на государственной службе. Среди руководителей их уже 38,9 % [6].</p></div>
<div><strong>3,17 %</strong><p>Доля женщин среди послов Казахстана в 2024 году. В среднем по миру — 23,4 % [7].</p></div></div></section>
<section id="parts"><h2>Что есть на сайте</h2><ul class="goto">
<li><a href="market.html"><h3>Рынок труда</h3><p>Занятость, зарплаты по отраслям и регионам, калькулятор разрыва.</p></a></li>
<li><a href="diplomacy.html"><h3>Дипломатия</h3><p>Карьерная воронка в МИД, история, барьеры и модель «Когда станет 40 %».</p></a></li>
<li><a href="media.html"><h3>Медиа</h3><p>Видео, музыка и иллюстрации, созданные нейросетями, вместе с промптами.</p></a></li>
<li><a href="agent.html"><h3>ИИ-агент</h3><p>Таблица новостей по теме, которую агент сам пополняет каждый день.</p></a></li></ul></section>
<section id="goal"><h2>Цель проекта</h2><p class="lead">Показать на данных, где именно на карьерном пути женщины теряют позиции, и проверить это на профессии, в которой страну представляют лично.</p>
<p>Дипломатия выбрана не случайно. Здесь нет прямого запрета для женщин, работодатель один и правила приёма общие, а результат всё равно резко отличается. Значит, причину стоит искать в устройстве самой работы.</p>
<p>Остались вопросы? Спросите ИИ-консультанта Айым, она отвечает по источникам сайта.</p><button class="btn" type="button" data-chat>Задать вопрос Айым</button></section>''')

SECT = [["Образование", 101.5], ["Строительство", 97.7], ["Административные услуги", 96.3], ["Недвижимость", 72.6], ["Финансы и страхование", 69.3], ["Программирование", 66.5], ["Авиаперевозки пассажиров", 59.0], ["Издательская деятельность", 58.3]]
B["market.html"] = dict(desc="Занятость, заработная плата, отрасли и регионы: чем отличается положение женщин и мужчин на рынке труда Казахстана.", h1="Рынок труда: работают почти наравне, получают по-разному",
 lead="Занятость, зарплаты, отрасли и регионы Казахстана. Все цифры за 2025 год, если не указано другое.",
 toc=[("work", "Кто работает"), ("pay", "Сколько платят"), ("sectors", "Отрасли"), ("why", "Откуда разрыв"), ("regions", "Регионы"), ("calc-s", "Калькулятор"), ("sum", "Вывод")],
 body=f'''<section id="work"><h2>Женщины Казахстана работают чаще, чем в среднем по миру</h2>
<p>В рабочей силе участвуют 62,6 % женщин и 73,4 % мужчин старше 15 лет. Разница — 10,8 пункта, а в мире в среднем 24,2 [5]. Поэтому объяснить низкие доходы тем, что женщины «просто не работают», не получится.</p>
<div class="pair"><div class="panel"><h3>Женщины в рабочей силе</h3><p class="note">Доля от всех женщин старше 15 лет</p>{bars([["Казахстан",62.6],["Швеция",61.5],["Германия",55.3],["Мир",48.9],["Кыргызстан",44.1],["Узбекистан",41.2],["Турция",37.1]],80)}</div>
<div class="panel"><h3>Мужчины в рабочей силе</h3><p class="note">Доля от всех мужчин старше 15 лет</p>{bars([["Казахстан",73.4,"m"],["Швеция",67.6,"m"],["Германия",66.1,"m"],["Мир",73.1,"m"],["Кыргызстан",71.4,"m"],["Узбекистан",73.9,"m"],["Турция",71.9,"m"]],80)}</div></div>
<p class="note">Оценка Международной организации труда, данные Всемирного банка, обновление от 16 декабря 2026 года [5].</p></section>
<section id="pay"><h2>На каждые 100 тенге мужчины женщина получает 71,8</h2>
<div class="facts"><div><strong>518,3 тыс.</strong><p>Средняя зарплата мужчин, тенге в месяц [1, 2]</p></div><div><strong>372,2 тыс.</strong><p>Средняя зарплата женщин, тенге в месяц [1, 2]</p></div><div><strong>146,1 тыс.</strong><p>Разница каждый месяц. За год набирается больше 1,75 млн тенге.</p></div></div>
<p style="margin-top:28px">В 2020 году женщины получали 75 % от мужской зарплаты, в 2025 году — 71,8 % [3]. Разрыв не сокращается, а растёт. Среди руководителей и госслужащих мужчины в среднем зарабатывают примерно на 30 % больше [3].</p></section>
<section id="sectors"><h2>В дорогих отраслях разница обычно заметнее</h2>
<div class="panel"><h3>Зарплата женщин в процентах от зарплаты мужчин</h3><p class="note">Чёрная линия — равная оплата (100 %)</p>
<div style="max-width:300px;margin-bottom:20px"><label for="sort1">Порядок</label><select id="sort1"><option value="down">Сначала равная оплата</option><option value="up">Сначала большой разрыв</option></select></div>
{bars(SECT,110,100,"sort1")}<p class="note">Данные Бюро национальной статистики в расчёте Finprom [3, 4].</p></div>
<div class="panel"><h3>Доля женщин среди работников отрасли</h3><p class="note">Чёрная линия — половина работников</p>{bars([["Здравоохранение",77.8],["Образование",75.7],["Госуправление",36.3],["Административные услуги",24.8],["Строительство",14.0]],100,50)}
<p class="note">Источник [3]. Госуправление в этой группе включает больше организаций, чем гражданская государственная служба, где женщин 56 % [6], поэтому цифры не совпадают.</p></div>
<p>Образование — единственная крупная отрасль, где женщины в среднем получают немного больше. Но средняя зарплата здесь 322,7 тыс. тенге при 444 тыс. по стране [3]. Равенство есть там, где платят меньше.</p></section>
<section id="why"><h2>Откуда берётся разрыв</h2><p>Национальный банк разложил разрыв на две части [1].</p>
<div class="split"><div><strong>60 %</strong><span>В каких отраслях работают: мужчины чаще в добыче и транспорте, женщины в школах и больницах</span></div><div><strong>40 %</strong><span>Разная оплата внутри одной отрасли</span></div></div>
<p>Если представить, что женщины и мужчины распределены по отраслям и группам профессий одинаково, разрыв всё равно остался бы на уровне 14–19 % [1]. Эту часть выбором профессии объяснить нельзя.</p>
<figure><img src="assets/img/market.webp" width="1536" height="1024" loading="lazy" alt="Иллюстрация: учительница и врач стоят на нижних ступенях лестницы, нефтяник и водитель — на верхних"><figcaption>Иллюстрация создана в ChatGPT. Промпт — на странице «Медиа».</figcaption></figure></section>
<section id="regions"><h2>Нефтяные регионы: там, где платят больше всего, разрыв самый большой</h2>
<div class="panel"><h3>Зарплата женщин в процентах от зарплаты мужчин</h3><p class="note">Чёрная линия — среднее по стране, 71,8 %</p>{bars([["Жетысуская область",92.5],["Северо-Казахстанская",85.5],["Жамбылская",85.1],["Атырауская",57.9],["Мангистауская",47.5]],100,71.8)}<p class="note">Показаны регионы с самым маленьким и самым большим разрывом [3]. В Астане, Алматы и Шымкенте — от 75 до 82 %.</p></div></section>
<section id="calc-s"><h2>Посчитайте разрыв сами</h2><div class="panel"><form id="calc" class="pair"><div class="fields"><div><label for="salary">Зарплата мужчины, тенге в месяц</label><input id="salary" type="number" min="0" step="10000" value="500000" inputmode="numeric"></div>
<div><label for="field">Сфера</label><select id="field"><option value="71.8">В среднем по стране</option>{''.join(f'<option value="{v}">{n}</option>' for n, v in SECT)}<option value="47.5">Мангистауская область</option></select></div></div><div class="out" id="calc-out" aria-live="polite"></div></form>
<p class="note">Расчёт показывает среднее соотношение по отрасли [3, 4], а не зарплату конкретного человека.</p></div></section>
<section id="sum"><h2>Вывод по рынку труда</h2><p class="lead">Женщины работают почти так же часто, как мужчины, но реже попадают в дорогие отрасли и на руководящие места.</p><p>Чтобы увидеть второй механизм в чистом виде, посмотрим на профессию, где у всех один работодатель и общие правила приёма.</p><a class="btn" href="diplomacy.html">Перейти к дипломатии</a></section>''')

B["diplomacy.html"] = dict(desc="Сколько женщин работает в дипломатии Казахстана, почему их мало среди послов и что можно изменить.", h1="Дипломатия: чем выше пост, тем меньше женщин",
 lead="Одна профессия, один работодатель, общие правила. И очень разные шансы стать послом.",
 toc=[("funnel", "Карьерная воронка"), ("world", "Казахстан и мир"), ("history", "История"), ("barriers", "Почему так"), ("model", "Когда станет 40 %"), ("ideas", "Что изменить"), ("limits", "Точность данных")],
 body=f'''<section id="funnel"><h2>Женщины есть в министерстве, но не за рубежом</h2>
<p>Посол почти всегда проходит путь от сотрудника аппарата до нескольких командировок за границу. На каждом шаге доля женщин падает.</p>
<div class="panel"><h3>Доля женщин на разных ступенях службы</h3><p class="note">МИД Казахстана, 2024 год</p>{bars([["Весь центральный аппарат, оценка МИД",50],["Дипломатические должности в центральном аппарате",32],["Дипломаты за рубежом",11],["Генеральные консулы: 2 из 21",9.5],["Главы миссий: 4 из 75",5.3]],60)}
<p class="note">Источники по порядку: [11] («почти половина»), [10], [9, 10], [9], [9]. Показатели взяты из разных публикаций, поэтому сравнивать их стоит как общую картину, а не до десятых.</p></div>
<p>Командировка за рубеж — главное условие повышения. Если на этом шаге женщин остаётся 11 %, то среди послов их не может стать много [9].</p></section>
<section id="world"><h2>129-е место среди стран мира</h2>{seats("Рассадка послов по странам", "Данные GenDip, 2024 год. Учтены главы миссий, включая временных поверенных.")}
<div class="pair"><div class="panel"><h3>Женщины-послы в мире</h3><p class="note">Доля от всех послов</p>{bars([["1968",0.9],["2021",21],["2024",23.4]],30)}<p class="note">Источник [8].</p></div><div class="panel"><h3>Женщины-послы Казахстана</h3><p class="note">Доля от всех послов, тот же масштаб</p>{bars([["2003",3.03],["2008",2.27],["2014",0],["2019",4.92],["2021",4.92],["2024",3.17]],30)}<p class="note">Источник [7].</p></div></div>
<p>За двадцать лет мир прошёл путь почти до четверти, а показатель Казахстана не поднимался выше 5 % [7]. У соседей похоже: у Кыргызстана 1 посол из 26, у Узбекистана ни одного из 37. В Канаде, Финляндии и США женщин около половины.</p></section>
<section id="history"><h2>Сильные имена были всегда</h2><p>Дело не в отсутствии способных женщин. Казахстан в ООН начинался именно с женщины [12].</p>
<ol class="steps"><li><b>1966</b><p>Балжан Бультрикова становится министром иностранных дел Казахской ССР.</p></li><li><b>1989–1991</b><p>Министерство возглавляет Акмарал Арыстанбекова. После неё женщин на посту министра не было.</p></li><li><b>1992</b><p>Арыстанбекова — первый постоянный представитель независимого Казахстана при ООН. Она проработала там больше семи лет.</p></li><li><b>1999–2003</b><p>Постоянный представитель при ООН — Мадина Джарбусынова.</p></li><li><b>2010–2013</b><p>Этот пост занимает Бырганым Айтимова.</p></li><li><b>2021</b><p>Дипломат Айгуль Куспан возглавляет комитет Мажилиса по международным делам, обороне и безопасности.</p></li><li><b>2024</b><p>Джарбусынову избирают в Комитет ООН по ликвидации дискриминации в отношении женщин на 2025–2028 годы. Она первая в нём из Центральной Азии.</p></li></ol></section>
<section id="barriers"><h2>Почему так получается</h2>
<figure><img src="assets/img/airport.webp" width="1536" height="1024" loading="lazy" alt="Иллюстрация: женщина-дипломат с чемоданом идёт по аэропорту и разговаривает с ребёнком по видеосвязи под большими часами"><figcaption>Иллюстрация создана в ChatGPT. Промпт — на странице «Медиа».</figcaption></figure>
<h3>«Жадная работа»</h3><p>Так исследователи называют профессии, где хорошо платят и повышают тех, кто доступен в любое время. Дипломатия именно такая: переезды, ночные встречи, график без предсказуемости. Когда забота о детях в основном на женщине, карьера тормозит сильнее [9].</p>
<h3>Отбор в командировки</h3><p>Бывшая сотрудница МИД Дана Масалимова пишет, что некоторые послы возражают против назначения женщин в отдельные страны. Без зарубежного опыта сложнее получить повышение [9].</p>
<h3>Карьера супруга</h3><p>За послом обычно едет семья. Муж, готовый поставить свою работу на паузу, встречается редко. Поэтому Масалимова предлагает помогать супругам с работой за рубежом [9].</p>
<h3>Закрытые связи</h3><p>Профессиональные сети внутри ведомств остаются мужскими, и кандидатов на высокие посты чаще находят через них [8]. Женщинам реже поручают оборону, санкции и экономику, а эти темы ускоряют карьеру [13].</p></section>
<section id="model"><h2>Когда женщин-послов станет 40 %</h2><p>Простая модель: из 63 послов каждый год меняется часть, и какую-то долю новых мест получают женщины. Подвигайте ползунки.</p>
<div class="panel"><form id="sim" class="pair"><div class="fields"><div><label for="share">Женщины среди новых назначений: <span id="share-v"></span></label><input type="range" id="share" min="5" max="70" step="5" value="50"></div><div><label for="rot">Новых назначений в год: <span id="rot-v"></span></label><input type="range" id="rot" min="5" max="30" value="15"></div><div><label for="goal">Целевая доля: <span id="goal-v"></span></label><input type="range" id="goal" min="10" max="50" step="5" value="40"></div></div><div class="out" id="sim-out" aria-live="polite"></div></form>
<p class="note">Это учебная модель авторов, а не прогноз. Число назначений в год — допущение: предполагается, что посол работает около четырёх лет.</p></div></section>
<section id="ideas"><h2>Что можно изменить</h2>
<div class="scroll"><table class="cards"><thead><tr><th>Мера</th><th>Какую проблему решает</th><th>Откуда идея</th></tr></thead><tbody>
<tr><td>Публиковать долю женщин по рангам каждый год</td><td>Сейчас цифры приходится собирать из интервью и статей</td><td>Предложение авторов</td></tr>
<tr><td>Собирать данные об уходе и проводить интервью с теми, кто увольняется</td><td>Непонятно, на каком шаге и почему уходят дипломаты</td><td>{"[9]"}</td></tr>
<tr><td>Гибкий график и оценка по результату</td><td>«Жадная работа»</td><td>{"[9]"}</td></tr>
<tr><td>Помощь супругам с работой за рубежом</td><td>Отказ от командировок из-за карьеры супруга</td><td>{"[9]"}</td></tr>
<tr><td>Квота при приёме, как в Мексике: две женщины на одного мужчину</td><td>Узкий вход в профессию</td><td>{"[13]"}</td></tr>
<tr><td>Наставничество и сети женщин-дипломатов</td><td>Закрытые связи</td><td>{"[13]"}</td></tr></tbody></table></div>
<figure><img src="assets/img/future.webp" width="1536" height="1024" loading="lazy" alt="Иллюстрация: женщины и мужчины поровну сидят за круглым столом переговоров на фоне гор"><figcaption>Как выглядит равное представительство. Иллюстрация создана в ChatGPT.</figcaption></figure></section>
<section id="limits"><h2>Насколько точны эти данные</h2><p>Источники расходятся, и это важно знать.</p><ul><li>Глав миссий из Казахстана: 4 из 75 по подсчёту Масалимовой в марте 2024 года [9] и 2 из 63 в базе GenDip [7]. Разные списки постов и даты.</li><li>Генеральные консулы: 2 женщины из 21 в статье Масалимовой [9] и 1 из 21 в её интервью через месяц [10]. На графике использована первая цифра.</li><li>Средние зарплаты за 2025 год: 518,3 и 372,2 тыс. тенге у Нацбанка [1, 2], 519 и 372,8 тыс. в расчёте Finprom [3, 4]. Разрыв одинаковый — 28,2 %.</li><li>Доля в центральном аппарате: «почти половина» сотрудников по словам МИД [11] и 32 % дипломатических должностей [10]. В первом случае считают всех сотрудников, во втором только дипломатов.</li><li>Мировой показатель: 23,4 % в 2024 году у GenDip [7] и 22,5 % в 2025 году у Women in Diplomacy Index [13]. Методики разные.</li></ul><p>Вывод при этом не меняется: при любом способе подсчёта женщин среди послов Казахстана меньше 6 %.</p></section>''')

PR = {
 "hero": "A long oval negotiating table seen from a high three-quarter angle, many identical empty steel-blue chairs, and one confident Kazakh woman diplomat in a vermilion-orange suit seated at the table with an open folder, looking at the viewer. Flat gouache editorial illustration with visible paper grain, bold simplified shapes, long soft shadows. Strict limited palette: deep ink navy, steel blue, vermilion orange, cool pale grey background. No text, no letters, no flags, no logos.",
 "market": "Split scene of the Kazakhstan labour market: on the left a vermilion-orange group of women - a teacher with books and a doctor with a stethoscope; on the right a steel-blue group of men - an oil worker in a helmet near a drilling rig and a truck driver. Between them a tall staircase where the blue side stands several steps higher. Flat gouache editorial illustration, visible paper grain, cool pale grey background. No text, no letters, no logos.",
 "airport": "A woman diplomat in a vermilion-orange coat walks through a steel-blue airport hall with a suitcase and a diplomatic briefcase, while talking on a video call with her small child on the phone; a huge round clock hangs above her, aircraft outside the window. Flat gouache editorial illustration, visible paper grain, cool pale grey background. No text, no letters, no logos.",
 "future": "A round negotiating table seen from above where women in vermilion-orange suits and men in steel-blue suits sit in equal numbers, alternating, discussing documents; sunlight falls across the table, snowy mountains of Almaty in the window. Flat gouache editorial illustration, visible paper grain, cool pale grey background. No text, no letters, no flags, no logos.",
 "aiym": "Portrait of a friendly virtual assistant named Aiym: a fictional young Kazakh woman consultant with short dark hair, vermilion-orange jacket, small headset, calm smile, shoulders-up, centered face, plain pale blue-grey background. Flat gouache editorial illustration, visible paper grain. No text, no letters, no logos.",
 "music": "Instrumental only, no vocals. Calm cinematic background track for a website about women in diplomacy. Solo dombra plucks blended with soft piano and warm strings, light pulse, 80 BPM, D minor resolving to F major, thoughtful, dignified, hopeful.",
}
NARRATION = (ROOT / "src" / "narration.txt").read_text(encoding="utf-8").strip() if (ROOT / "src" / "narration.txt").exists() else ""
CLAUDE = (ROOT / "src/prompt_claude.txt").read_text(encoding="utf-8").strip()
def pr(k, txt): return f'<details><summary>Промпт</summary><div class="prompt" id="p-{k}" lang="en">{html.escape(txt)}</div><button class="btn ghost" type="button" data-copy="#p-{k}">Скопировать промпт</button></details>'
def work(k, t, d, w=1536, h=1024): return f'<div class="work"><img src="assets/img/{k}.webp" width="{w}" height="{h}" loading="lazy" alt="{t}"><div><h3>{t}</h3><p>{d}</p>{pr(k, PR[k])}</div></div>'
B["media.html"] = dict(desc="Видео, музыка и иллюстрации проекта, созданные нейросетями, с полными промптами.", h1="Медиа: что создали нейросети",
 lead="Видео, музыка и пять иллюстраций. У каждого объекта указаны нейросеть и полный промпт.", toc=[("video", "Видео"), ("music-s", "Музыка"), ("pics", "Иллюстрации"), ("talk", "Аватар"), ("tools", "Чем сделано")],
 body=f'''<section id="video"><h2>Видео «Женщины в дипломатии»</h2><video controls preload="metadata" poster="assets/img/poster.webp" width="1280" height="720"><source src="assets/media/video.mp4" type="video/mp4"><track kind="subtitles" src="assets/media/video.vtt" srclang="ru" label="Русский"></video>
<p class="note">Ролик собран из иллюстраций ChatGPT, нейронного голоса Microsoft (en-US-AvaMultilingualNeural) и музыки Gemini. Монтаж сделан программой FFmpeg.</p><details><summary>Текст озвучки</summary><div class="prompt">{html.escape(NARRATION)}</div></details></section>
<section id="music-s"><h2>Фоновая музыка</h2><p>Трек A Measure of Grace: домбра, фортепиано и струнные, около трёх минут. Музыка играет на всех страницах и продолжается с того же места, когда вы переходите дальше. Громкость и кнопка выключения всегда в шапке.</p><div class="row" style="margin-bottom:20px"><button class="btn" type="button" data-music>Включить музыку</button></div><p>Нейросеть: Google Gemini, генерация музыки по текстовому описанию.</p>{pr("music", PR["music"])}</section>
<section id="pics"><h2>Иллюстрации</h2><p>Все изображения сделаны в ChatGPT по одной формуле: сцена, стиль, ограниченная палитра и список запретов. Оранжевый цвет везде обозначает женщин, синий — мужчин, так же как на графиках.</p>
{work("hero","Одна за столом","Главный образ проекта: одна женщина среди пустых кресел.")}{work("market","Лестница отраслей","Учитель и врач внизу, нефтяник и водитель наверху. Так выглядит отраслевой разрыв в зарплатах.")}{work("airport","«Жадная работа»","Командировка, часы и звонок ребёнку: конфликт между графиком дипломата и семьёй.")}{work("future","Равный стол","Представительство поровну, к которому ведут меры из раздела «Дипломатия».")}{work("aiym","Айым, ИИ-консультант","Портрет чат-бота. Персонаж вымышленный.",1254,1254)}</section>
<section id="talk"><h2>Говорящий аватар</h2><p>Айым на главной странице слушает вопрос через микрофон и отвечает вслух. Для неё ChatGPT нарисовал три варианта портрета: рот приоткрыт, рот открыт, глаза закрыты. Пока звучит ответ, программа измеряет громкость и выбирает нужный кадр.</p><p>Код аватара написал Claude по списку требований к сайту. Ниже полный запрос.</p><details><summary>Промпт для Claude</summary><div class="prompt" id="p-claude" style="white-space:pre-line">{html.escape(CLAUDE)}</div><button class="btn ghost" type="button" data-copy="#p-claude">Скопировать промпт</button></details><div class="row" style="margin-top:20px"><a class="btn" href="index.html#avatar">Поговорить с Айым</a></div></section>
<section id="tools"><h2>Чем сделано</h2><div class="scroll"><table><thead><tr><th>Нейросеть</th><th>Задача</th><th>Что понравилось</th><th>Ограничение</th></tr></thead><tbody>
<tr><td>ChatGPT, генерация изображений</td><td>5 иллюстраций и 3 кадра лица для аватара</td><td>Держит один стиль в серии, если продолжать тот же чат</td><td>Дневной лимит генераций, одна картинка делается около минуты</td></tr>
<tr><td>Google Gemini</td><td>Фоновая музыка</td><td>Трек с первой попытки, скачивается в MP3</td><td>Нельзя править отдельный инструмент, только создать заново</td></tr>
<tr><td>Microsoft Neural TTS</td><td>Голос в видео и у аватара</td><td>Естественная русская речь без оплаты</td><td>Мало управления эмоцией, числа нужно писать словами</td></tr>
<tr><td>multilingual-e5-small</td><td>Чат-бот и ИИ-агент</td><td>Работает без ключей и платных лимитов</td><td>Находит готовый ответ, но не пишет новый. Первая загрузка около 120 МБ</td></tr>
<tr><td>Claude и Claude Code</td><td>Код сайта, агента и аватара</td><td>Собирает сайт целиком и сам его проверяет</td><td>Факты и источники нужно проверять по первоисточникам</td></tr></tbody></table></div></section>''')

B["agent.html"] = dict(desc="ИИ-агент проекта ежедневно собирает и сортирует новости о женщинах в дипломатии и на рынке труда.", h1="ИИ-агент: новости по теме каждый день",
 lead="Агент сам читает новостные ленты, отбирает подходящее по смыслу и обновляет таблицу.", toc=[("table", "Таблица"), ("how", "Как работает"), ("rules", "Инструкция агента")],
 body='''<section id="table"><h2>Мониторинг новостей</h2><div class="facts"><div><strong id="total">…</strong><p>Новостей в таблице</p></div><div><strong id="added">…</strong><p>Добавлено за последний запуск</p></div><div><strong id="scanned">…</strong><p>Просмотрено заголовков за последний запуск</p></div></div><p class="note" style="margin-top:16px">Последнее обновление: <span id="upd">загрузка</span></p>
<div class="filters"><div><label for="q">Поиск по заголовку и источнику</label><input id="q" type="search" placeholder="Например, посол"></div><div><label for="theme">Тема</label><select id="theme"><option value="">Все темы</option></select></div></div><p class="note" id="news-info" aria-live="polite">Загружаю таблицу</p>
<div class="scroll"><table id="news" class="news"><thead><tr><th aria-sort="descending"><button type="button" data-k="date">Дата</button></th><th><button type="button" data-k="title">Новость</button></th><th><button type="button" data-k="source">Источник</button></th><th><button type="button" data-k="theme">Тема</button></th><th><button type="button" data-k="score">Близость</button></th></tr></thead><tbody></tbody></table></div><p class="note">«Близость» показывает, насколько заголовок похож по смыслу на описание темы. Нажмите на название столбца, чтобы отсортировать таблицу. Заголовки принадлежат их изданиям.</p></section>
<section id="how"><h2>Как работает агент</h2><ol class="steps"><li><b>Запуск по расписанию</b><p>Каждое утро GitHub Actions включает агента. Компьютер авторов для этого не нужен.</p></li><li><b>Сбор</b><p>Агент читает ленты Google News на русском и английском по пяти запросам.</p></li><li><b>Понимание смысла</b><p>Нейросеть multilingual-e5-small превращает каждый заголовок в набор чисел и сравнивает его с описаниями тем.</p></li><li><b>Решение</b><p>Неподходящие новости и повторы агент отбрасывает, остальным назначает тему.</p></li><li><b>Обновление сайта</b><p>Результат записывается в таблицу, и страница показывает свежие данные.</p></li></ol><p>Такой способ выбран из-за лимитов: конструкторы вроде Zapier в бесплатном тарифе ограничивают число действий, а здесь платного сервиса и секретных ключей нет.</p></section>
<section id="rules"><h2>Инструкция агента</h2><div class="prompt">Цель: раз в день находить свежие новости о женщинах в дипломатии и гендерных различиях на рынке труда и добавлять в таблицу только новые.<br>1. Прочитай ленты по пяти запросам.<br>2. Возьми новости за последние 120 дней.<br>3. Сравни смысл заголовка с описаниями четырёх тем: «Женщины в дипломатии», «Зарплаты и занятость», «Женщины во власти», «Права и политика».<br>4. Выбери самую близкую тему. Если заголовок ближе к посторонним темам (спорт, шоу-бизнес, криминал, погода), пропусти его.<br>5. Удали повторы: одинаковые ссылки и почти одинаковые по смыслу заголовки.<br>6. Сохрани дату, заголовок, ссылку, источник, тему и близость. Держи не больше 80 последних записей.<br>7. Запиши, сколько заголовков просмотрено и сколько добавлено.</div><p class="note">Код агента открыт: папка <code>agent</code> в репозитории проекта.</p></section>''')

src_html = "".join(f'<li id="src-{i}">{html.escape(t)} <a href="{html.escape(u)}" target="_blank" rel="noopener">Открыть источник</a><br><span class="note">Что взято: {html.escape(w)}</span></li>' for i, (t, u, w) in enumerate(SOURCES, 1))
B["about.html"] = dict(desc="Цель, задачи, выводы, устройство чат-бота и полный список источников проекта «Женщины в дипломатии».", h1="О проекте: выводы, источники, устройство",
 lead="Экзаменационный проект по дисциплине «Информационно-коммуникационные технологии». Тема 37: гендерные различия на рынке труда.", toc=[("results", "Выводы"), ("method", "Как собирались данные"), ("bot", "Чат-бот и аватар"), ("reflect", "Оценка нейросетей"), ("sources", "Источники")],
 body=f'''<section id="results"><h2>Что показало исследование</h2><h3>Участие в труде почти сравнялось, результат — нет</h3><p>Женщины Казахстана работают чаще, чем в среднем по миру, но получают на 28,2 % меньше мужчин [1, 5].</p><h3>Разрыв создают два механизма</h3><p>Первый — отрасли: на него приходится около 60 % разницы. Второй — карьерная лестница и оплата внутри отраслей. При одинаковых профессиях всё равно осталось бы 14–19 % [1].</p><h3>Дипломатия показывает второй механизм крупным планом</h3><p>Женщины занимают 32 % дипломатических должностей в центральном аппарате, 11 % за рубежом и 3–5 % постов глав миссий [7, 9, 10]. Узкое место — зарубежная командировка.</p><h3>Изменить это реально</h3><p>По учебной модели сайта, если половину новых назначений будут получать женщины, доля 40 % достижима примерно за шесть лет.</p></section>
<section id="method"><h2>Как собирались данные</h2><p>Сначала отбирались первичные источники: Национальный банк, Всемирный банк, Гётеборгский университет, ООН-женщины. Затем статьи, которые ссылаются на официальную статистику. Отраслевые цифры сверены по двум публикациям [3, 4]. Если источники расходились, на сайте показаны оба значения и объяснена причина.</p><p>Цифры взяты в готовом виде, собственных опросов в проекте нет. Калькулятор и модель назначений сделаны специально для проекта.</p></section>
<section id="bot"><h2>Как устроены чат-бот и аватар</h2><p>Айым — вежливый консультант, который говорит коротко и никогда не придумывает цифры. Вопрос превращается в набор чисел нейросетью multilingual-e5-small, затем находится самый близкий по смыслу ответ из базы знаний. Текст вопроса обрабатывается в браузере и никуда не отправляется.</p><p>Говорящий аватар на главной странице использует ту же базу. Речь посетителя в текст переводит служба браузера, ответы заранее озвучены нейронным голосом, а рот двигается по громкости звука. Если микрофона нет, вопрос можно написать.</p><div class="prompt">Ты — Айым, консультант сайта «Женщины в дипломатии». Отвечай только по базе знаний проекта. Будь краткой: два–четыре предложения простым языком. К каждому ответу давай раздел сайта и номер источника. Если близкого по смыслу ответа нет, честно скажи об этом и предложи темы. Не выдумывай цифры, не оценивай людей и политиков.</div><p class="note">Это правила, по которым составлена база ответов и задан порог отказа. На телефоне нейросеть включается по кнопке, чтобы не тратить мобильный трафик.</p><div class="row"><a class="btn" href="index.html#avatar">Поговорить голосом</a><button class="btn ghost" type="button" data-chat>Открыть чат</button></div></section>
<section id="reflect"><h2>Оценка нейросетей</h2><h3>Что сработало</h3><p>ChatGPT удержал единый стиль всех иллюстраций, а Gemini сделал подходящую музыку с первого раза. Небольшая открытая модель оказалась надёжнее бесплатных облачных чатов: у неё нет дневного лимита.</p><h3>Что было трудно</h3><p>Часть сервисов требует подписку или запись с камеры, бесплатный доступ к языковым моделям нестабилен. Нейросети легко дают уверенную, но неточную цифру, поэтому каждый факт проверен по первоисточнику.</p><h3>Что улучшить</h3><p>Получить официальную статистику МИД по рангам, провести опрос студентов международных отношений и добавить казахскую версию сайта.</p></section>
<section id="sources"><h2>Источники</h2><p>Номера в квадратных скобках по всему сайту ведут в этот список. Все страницы открыты и проверены 18–19 декабря 2026 года.</p><ol class="src">{src_html}</ol></section>''')

AV_CSS, AV_JS = '<link rel="stylesheet" href="assets/avatar.css">', '<script src="assets/avatar.js" defer></script>'
def page(fn, name):
    p = B[fn]; i = [x[0] for x in PAGES].index(fn)
    menu = "".join(f'<a href="{f}"{" aria-current=page" if f == fn else ""}>{n}</a>' for f, n in PAGES)
    toc = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in p["toc"])
    head = p.get("head") or f'<div class="page-head"><div class="wrap"><h1>{p["h1"]}</h1><p>{p["lead"]}</p></div></div>'
    prev = f'<a href="{PAGES[i-1][0]}">Назад: {PAGES[i-1][1]}</a>' if i else "<span></span>"
    nxt = f'<a href="{PAGES[i+1][0]}">Дальше: {PAGES[i+1][1]}</a>' if i + 1 < len(PAGES) else '<a href="index.html">На главную</a>'
    title = "Женщины в дипломатии: гендерные различия на рынке труда" if fn == "index.html" else f"{name} | Женщины в дипломатии"
    body = p["body"].replace('<div class="table-seats">', '<div class="table-seats">')
    # блок кресел: .table-seats должен включать кнопки стран
    body = body.replace('<div class="panel seats-box">', '<div class="panel">')
    body = re.sub(r'(<div class="table-seats">.*?</div></div></div>)\n(<p class="note">Выберите страну:</p><div class="chips"></div>)', lambda m: m[1][:-len("</div></div>")] + m[2] + "</div></div>", body, flags=re.S)
    extra = "".join(f"<p>{x}</p>" for x in ([f"Образовательная программа: {PROGRAM}"] if PROGRAM else []) + ([f"Преподаватель: {TEACHER}"] if TEACHER else []))
    out = f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{p["desc"]}"><meta property="og:title" content="{title}"><meta property="og:description" content="{p["desc"]}"><meta property="og:image" content="{SITE}assets/img/poster.webp"><meta name="theme-color" content="#16233F">
<link rel="icon" href="assets/img/icon.svg" type="image/svg+xml"><link rel="preload" href="assets/fonts/geologica-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="assets/style.css">{AV_CSS if fn == "index.html" else ""}</head><body>
<a class="skip" href="#main">К содержанию</a>
<header class="bar"><a class="logo" href="index.html">{ICON["logo"]}Женщины в дипломатии</a><nav class="nav" id="nav" aria-label="Страницы сайта">{menu}</nav>
<div class="sound"><button class="icon" id="music" type="button" aria-pressed="false" aria-label="Включить музыку" title="Включить музыку">{ICON["note"]}</button><input id="volume" type="range" min="0" max="1" step="0.05" aria-label="Громкость музыки"></div>
<button class="icon burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Меню">{ICON["menu"]}</button></header><div class="progress" aria-hidden="true"></div>
{head}
<div class="wrap shell"><nav class="rail" aria-label="Разделы страницы"><p>На этой странице</p><ol>{toc}</ol></nav><main id="main">{refs(body)}</main></div>
<nav class="next" aria-label="Соседние страницы"><div class="wrap">{prev}{nxt}</div></nav>
<footer><div class="wrap"><div><p><strong>{AUTHOR}</strong></p><p>Экзаменационный проект по дисциплине «Информационно-коммуникационные технологии» (ИКТ)</p><p>Университет Нархоз, Школа цифровых технологий, 1 курс</p>{extra}<p>© 2027</p></div><div><p><strong>Исследование</strong></p><a href="market.html">Рынок труда</a><a href="diplomacy.html">Дипломатия</a><a href="about.html#results">Выводы</a></div><div><p><strong>Проверить</strong></p><a href="about.html#sources">Источники</a><a href="media.html">Промпты</a><a href="https://github.com/women-in-diplomacy/women-in-diplomacy.github.io" target="_blank" rel="noopener">Код на GitHub</a></div></div></footer>
<button class="top" type="button" aria-label="Наверх" title="Наверх">{ICON["up"]}</button>
<button class="btn ask" type="button"><img src="assets/img/aiym-s.webp" width="88" height="88" alt=""><span>Спросить Айым</span></button>
<div class="chat" role="dialog" aria-label="Чат с ИИ-консультантом Айым" hidden><div class="chat-head"><img src="assets/img/aiym-s.webp" width="88" height="88" alt=""><div><b>Айым, ИИ-консультант</b><small id="bot-status" aria-live="polite">Отвечаю по источникам сайта</small></div><button class="icon" id="bot-x" type="button" aria-label="Закрыть чат">{ICON["x"]}</button></div>
<div class="log" aria-live="polite"></div><button class="btn ghost" id="smart" type="button" hidden>Включить нейросеть (120 МБ, лучше по Wi-Fi)</button><div class="sugg"><button type="button">Сколько женщин-послов у Казахстана?</button><button type="button">Почему женщины получают меньше?</button><button type="button">Что такое «жадная работа»?</button><button type="button">Откуда взяты данные?</button></div>
<form><input id="bot-q" maxlength="300" autocomplete="off" aria-label="Ваш вопрос" placeholder="Ваш вопрос"><button class="btn" type="submit">Спросить</button></form></div>
<script src="assets/app.js" defer></script>{AV_JS if fn == "index.html" else ""}</body></html>'''
    (ROOT / fn).write_text(out, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    for f, n in PAGES: page(f, n)
    (ROOT / "assets/img/icon.svg").write_text(ICON["logo"].replace('<svg viewBox="0 0 34 24"', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -5 34 34"'), encoding="utf-8")
    print("Собрано страниц:", len(PAGES))
