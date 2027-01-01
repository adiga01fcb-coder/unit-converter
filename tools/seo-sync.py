#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Идемпотентная SEO-синхронизация сайта: Open Graph/Twitter, хлебные крошки,
BreadcrumbList, блок «Другие калькуляторы», навигация, sitemap.xml.
Запуск из корня проекта: python3 tools/seo-sync.py
Список страниц берётся из pages-log.json (поле pages: file, topic, date).
Тег google-site-verification в index.html не трогается (скрипт проверяет, что он на месте)."""
import json, re, sys, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep
BASE = 'https://adiga01fcb-coder.github.io/unit-converter/'
OG_IMG = BASE + 'og-image.png'
GSV = '<meta name="google-site-verification" content="ihgsXX3nr25yl1JNaEN5GUwBnRv7LHqOLeevcveJTWw" />'
TODAY = datetime.date.today().isoformat()

log = json.load(open(ROOT + 'pages-log.json', encoding='utf8'))
PAGES = [(p['file'], p['topic'], p['date']) for p in log['pages']]
SHORT = {  # короткие названия для хлебных крошек и ссылок
    'razmery-obuvi.html': 'Размеры обуви', 'kalkulyator-imt.html': 'Калькулятор ИМТ',
    'kalkulyator-procentov.html': 'Калькулятор процентов', 'diagonal-televizora.html': 'Диагональ телевизора',
    'rimskie-cifry.html': 'Римские цифры', 'kalkulyator-dney.html': 'Дни между датами',
    'skolko-gramm-v-stakane.html': 'Граммы в стакане и ложке', 'chasovye-poyasa-rossii.html': 'Часовые пояса России',
    'kalkulyator-nds.html': 'Калькулятор НДС', 'kalkulyator-vozrasta.html': 'Калькулятор возраста',
    'perevod-temperatury.html': 'Перевод температуры', 'perevod-dliny.html': 'Перевод длины',
    'perevod-vesa.html': 'Перевод веса', 'kalkulyator-ipoteki.html': 'Калькулятор ипотеки',
    'kalkulyator-kredita.html': 'Калькулятор кредита', 'kalkulyator-ndfl.html': 'Калькулятор НДФЛ',
    'kalkulyator-otpusknyh.html': 'Калькулятор отпускных',
    'proizvodstvennyj-kalendar.html': 'Производственный календарь',
    'kalkulyator-ploshchadi-i-obema.html': 'Площадь и объём',
    'kalkulyator-oboev.html': 'Калькулятор обоев',
    'kalkulyator-kraski-i-plitki.html': 'Краска и плитка',
    'perevod-skorosti.html': 'Перевод скорости',
    'perevod-davleniya.html': 'Перевод давления',
    'perevod-moshchnosti-i-energii.html': 'Мощность и энергия',
    'perevod-dannyh-i-skorosti-interneta.html': 'Данные и интернет',
    'razmery-bumagi.html': 'Размеры бумаги',
    'kalkulyator-ppi-ekrana.html': 'PPI и размер экрана',
    'kalkulyator-idealnogo-vesa-i-kalorij.html': 'Идеальный вес и калории',
    'kalkulyator-skidki-natsenki-i-marzhi.html': 'Скидка, наценка и маржа',
    'kalkulyator-vremeni.html': 'Калькулятор времени',
    'perevod-sistem-schisleniya.html': 'Системы счисления',
    'kalkulyator-srednego-i-mediany.html': 'Среднее и медиана',
    'kalkulyator-drobej.html': 'Калькулятор дробей',
    'razmery-kolec-brasletov-i-golovnyh-uborov.html': 'Кольца, браслеты и головные уборы',
    'perevod-obema.html': 'Перевод объёма',
    'perevod-ploshchadi.html': 'Перевод площади',
}
def short(f, topic): return SHORT.get(f, topic)

def sub_once(s, old, new):
    assert s.count(old) == 1, (old, s.count(old))
    return s.replace(old, new)

def process(fname):
    path = ROOT + fname
    s = open(path, encoding='utf8').read()
    orig = s
    is_index = fname == 'index.html'
    title = re.search(r'<meta property="og:title" content="(.*?)">', s).group(1)
    desc = re.search(r'<meta property="og:description" content="(.*?)">', s).group(1)
    # --- Open Graph / Twitter
    s = s.replace('<meta property="og:image" content="favicon.svg">', f'<meta property="og:image" content="{OG_IMG}">')
    extra = ''
    if 'og:site_name' not in s:
        extra += '  <meta property="og:site_name" content="Конвертер единиц">\n'
    if 'og:image:width' not in s:
        extra += ('  <meta property="og:image:width" content="1200">\n  <meta property="og:image:height" content="630">\n'
                  '  <meta property="og:image:alt" content="Конвертер единиц и онлайн-калькуляторы">\n')
    if 'twitter:card' not in s:
        extra += (f'  <meta name="twitter:card" content="summary_large_image">\n  <meta name="twitter:title" content="{title}">\n'
                  f'  <meta name="twitter:description" content="{desc}">\n  <meta name="twitter:image" content="{OG_IMG}">\n')
    if extra:
        m = re.search(r'  <meta property="og:image" content="[^"]*">\n', s)
        s = s[:m.end()] + extra + s[m.end():]
    # --- JSON-LD
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
    ld = json.loads(m.group(2))
    graph = ld['@graph']
    types = [x['@type'] for x in graph]
    url = BASE + ('' if is_index else fname)
    if is_index and 'WebSite' not in types:
        graph.append({"@type": "WebSite", "name": "Конвертер единиц", "url": BASE, "inLanguage": "ru"})
    if not is_index and 'BreadcrumbList' not in types:
        topic = [t for f, t, d in PAGES if f == fname][0]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": short(fname, topic), "item": url}]})
    new_ld = json.dumps(ld, ensure_ascii=False, indent=2)
    new_ld = '\n'.join('  ' + l for l in new_ld.split('\n'))
    s = s[:m.start(2)] + '\n' + new_ld + '\n  ' + s[m.end(2):]
    if not is_index:
        # --- навигация: ссылка на полный список
        if 'href="index.html#spravochnik"' not in s:
            s = sub_once(s, '        <a href="index.html">На главную</a>\n', '        <a href="index.html">На главную</a>\n        <a href="index.html#spravochnik">Все калькуляторы</a>\n')
        # --- хлебные крошки
        topic = [t for f, t, d in PAGES if f == fname][0]
        bc = ('      <!-- bc:start -->\n      <nav class="breadcrumbs" aria-label="Хлебные крошки">\n        <ol>\n'
              '          <li><a href="index.html">Главная</a></li>\n'
              f'          <li aria-current="page">{short(fname, topic)}</li>\n        </ol>\n      </nav>\n      <!-- bc:end -->\n')
        if '<!-- bc:start -->' in s:
            s = re.sub(r'      <!-- bc:start -->.*?<!-- bc:end -->\n', lambda _: bc, s, flags=re.S)
        else:
            s = sub_once(s, '    <div class="wrap">\n      <header class="hero" id="verh">', '    <div class="wrap">\n' + bc + '      <header class="hero" id="verh">')
        # --- блок «Другие калькуляторы»
        items = ['          <li><a href="index.html">Конвертер единиц: граммы, мили, температура и ещё 20 пар</a></li>\n']
        for f, t, d in PAGES:
            if f != fname:
                items.append(f'          <li><a href="{f}">{short(f, t)}</a></li>\n')
        rel = ('      <!-- related:start -->\n      <section class="card related" id="drugie-kalkulyatory">\n        <h2>Другие калькуляторы и таблицы</h2>\n        <ul>\n'
               + ''.join(items) + '        </ul>\n      </section>\n      <!-- related:end -->\n\n')
        if '<!-- related:start -->' in s:
            s = re.sub(r'      <!-- related:start -->.*?<!-- related:end -->\n\n', lambda _: rel, s, flags=re.S)
        else:
            s = sub_once(s, '      <footer class="site-footer">', rel + '      <footer class="site-footer">')
    else:
        # --- главная: навигация и справочник для новых страниц
        for f, t, d in PAGES:
            if f'href="{f}"' not in s.split('<main')[0]:
                s = sub_once(s, '        <a href="kalkulyator-dney.html">Дни между датами</a>\n', '        <a href="kalkulyator-dney.html">Дни между датами</a>\n' + f'        <a href="{f}">{short(f, t)}</a>\n') if f not in ('kalkulyator-dney.html',) else s
        s = s.replace('<p>Сайт локальный, никуда не публиковался. Откройте файл <code>index.html</code> в браузере — интернет не нужен.</p>',
                      '<p>Бесплатный конвертер единиц и онлайн-калькуляторы. Все расчёты выполняются в браузере, регистрация не нужна.</p>')
    assert (GSV in s) == (is_index), fname
    if s != orig:
        open(path, 'w', encoding='utf8').write(s)
        return True
    return False

HANDBOOK = {
    'skolko-gramm-v-stakane.html': '<li><a href="skolko-gramm-v-stakane.html">Сколько грамм в стакане и ложке</a> — таблица муки, сахара, молока, масла, крупы и соли в столовой и чайной ложке, стаканах 200 и 250 мл, калькулятор кулинарных мер.</li>',
    'chasovye-poyasa-rossii.html': '<li><a href="chasovye-poyasa-rossii.html">Часовые пояса России</a> — время в городах сейчас, разница с Москвой, перевод времени между городами и таблица 11 часовых поясов.</li>',
    'kalkulyator-nds.html': '<li><a href="kalkulyator-nds.html">Калькулятор НДС</a> — начислить или выделить НДС по ставкам 22 %, 10 %, 7 %, 5 %, 0 % и 20 %, формулы и таблица сумм.</li>',
    'kalkulyator-vozrasta.html': '<li><a href="kalkulyator-vozrasta.html">Калькулятор возраста</a> — сколько лет, месяцев и дней по дате рождения, прожитые дни и недели, дни до следующего дня рождения, таблица возраста по году рождения.</li>',
    'perevod-temperatury.html': '<li><a href="perevod-temperatury.html">Перевод температуры</a> — градусы Цельсия в Фаренгейты и Кельвины и обратно, точные формулы, таблицы для погоды, температуры тела и духовки.</li>',
    'perevod-dliny.html': '<li><a href="perevod-dliny.html">Перевод длины</a> — мили, футы, дюймы и ярды в километры, метры и сантиметры и обратно, рост в футах и дюймах, старорусские меры, точные коэффициенты и таблицы.</li>',
    'perevod-vesa.html': '<li><a href="perevod-vesa.html">Перевод веса</a> — фунты, унции, стоуны, тройские унции и пуды в килограммы и граммы и обратно, вес в стоунах и фунтах, точные коэффициенты и таблицы.</li>',
    'kalkulyator-ipoteki.html': '<li><a href="kalkulyator-ipoteki.html">Калькулятор ипотеки</a> — ежемесячный платёж, переплата и график погашения по годам, аннуитетные и дифференцированные платежи, таблица платежей на 1 млн ₽.</li>',
    'kalkulyator-kredita.html': '<li><a href="kalkulyator-kredita.html">Калькулятор кредита</a> — ежемесячный платёж и переплата по потребительскому кредиту, помесячный график погашения, аннуитетные и дифференцированные платежи, таблица платежей на 100 000 ₽.</li>',
    'kalkulyator-ndfl.html': '<li><a href="kalkulyator-ndfl.html">Калькулятор НДФЛ</a> — сумма на руки из начисленной и обратно по ставкам 2026 и 2027 годов, прогрессивная шкала 13–22 %, нерезиденты 30 %, удержание налога по месяцам, таблица зарплат до и после налога.</li>',
    'kalkulyator-otpusknyh.html': '<li><a href="kalkulyator-otpusknyh.html">Калькулятор отпускных</a> — средний дневной заработок через 29,3, неполные месяцы, минимум от МРОТ 2026 года, НДФЛ и сумма на руки, праздники в отпуске и срок выплаты, таблица отпускных по зарплатам.</li>',    'proizvodstvennyj-kalendar.html': '<li><a href="proizvodstvennyj-kalendar.html">Производственный календарь 2026 и 2027</a> — рабочие, выходные и праздничные дни по месяцам, переносы и сокращённые дни, норма часов при 40-, 36- и 24-часовой неделе, калькулятор рабочих дней между датами и срока в рабочих днях.</li>',
    'kalkulyator-ploshchadi-i-obema.html': '<li><a href="kalkulyator-ploshchadi-i-obema.html">Калькулятор площади и объёма</a> — площадь комнаты, стены или участка в м², сотках и гектарах, кубы бетона на ленточный фундамент и плиту, литры в бассейне и бочке, точный перевод квадратных и кубических футов, акров и галлонов.</li>',
    'kalkulyator-oboev.html': '<li><a href="kalkulyator-oboev.html">Калькулятор обоев</a> — сколько рулонов нужно на комнату по полосам с учётом высоты стен, припуска, раппорта и смещения, окон и дверей; площадь стен в м², рулоны 0,53 × 10,05 и 1,06 × 10,05 м или свои, таблица для типичных комнат.</li>',
    'kalkulyator-kraski-i-plitki.html': '<li><a href="kalkulyator-kraski-i-plitki.html">Калькулятор краски и плитки</a> — сколько литров краски и банок нужно на стены и потолок по площади, слоям и расходу с этикетки; сколько плитки и коробок на пол и стены с учётом шва, запаса и раскладки рядами; таблицы для комнат и плиток на 1 м².</li>',
    'perevod-skorosti.html': '<li><a href="perevod-skorosti.html">Перевод скорости</a> — км/ч в м/с и обратно, мили в час и узлы в км/ч, темп бега в мин/км и время на 5 км, 10 км, полумарафоне и марафоне, сила ветра по шкале Бофорта в м/с, км/ч и узлах, точные коэффициенты и таблицы.</li>',
    'perevod-davleniya.html': '<li><a href="perevod-davleniya.html">Перевод давления</a> — мм рт. ст. в гПа и кПа, бары в атмосферы и psi, кгс/см² в МПа, таблицы для прогноза погоды, давления в шинах и систем отопления, атмосферное давление на высоте, точные коэффициенты.</li>',
    'perevod-moshchnosti-i-energii.html': '<li><a href="perevod-moshchnosti-i-energii.html">Перевод мощности и энергии</a> — киловатты в лошадиные силы и обратно (как в ПТС и для налога), кВт·ч в ккал, Гкал и джоули, ккал в кДж для этикеток, BTU кондиционера в кВт, расчёт расхода электроэнергии прибора, точные коэффициенты и таблицы.</li>',
    'perevod-dannyh-i-skorosti-interneta.html': '<li><a href="perevod-dannyh-i-skorosti-interneta.html">Перевод данных и скорости интернета</a> — биты и байты, десятичные (КБ, МБ, ГБ, ТБ) и двоичные (КиБ, МиБ, ГиБ, ТиБ) единицы, Мбит/с в МБ/с и МиБ/с, калькулятор времени скачивания файла, таблицы тарифов и реального объёма накопителей в Windows.</li>',
    'kalkulyator-ppi-ekrana.html': '<li><a href="kalkulyator-ppi-ekrana.html">Калькулятор PPI и размера экрана</a> — плотность пикселей PPI/PPCM, шаг пикселя, физические размеры экрана, дистанция Retina, сравнение двух экранов и подбор диагонали под нужный PPI.</li>',
    'kalkulyator-idealnogo-vesa-i-kalorij.html': '<li><a href="kalkulyator-idealnogo-vesa-i-kalorij.html">Идеальный вес и норма калорий</a> — расчёт идеального веса по 5 формулам (Девина, Робинсона, Миллера, Лоренца, Брока) и ИМТ ВОЗ, базовый обмен BMR, суточная норма калорий TDEE и БЖУ, таблицы по росту и активности.</li>',
    'kalkulyator-skidki-natsenki-i-marzhi.html': '<li><a href="kalkulyator-skidki-natsenki-i-marzhi.html">Калькулятор скидки, наценки и маржи</a> — цена со скидкой и обратный расчёт, двойная скидка, наценка, маржа и прибыль, цена продажи по целевой наценке или марже, перевод наценки в маржу и таблицы соответствия.</li>',
    'perevod-obema.html': '<li><a href="perevod-obema.html">Перевод объёма</a> — литры в галлоны США и имперские галлоны, кварты, пинты, жидкие унции, кубометры и кубические футы, сравнение галлона США и Великобритании, точные коэффициенты и таблицы.</li>',
    'perevod-ploshchadi.html': '<li><a href="perevod-ploshchadi.html">Перевод площади</a> — сотки в квадратные метры, гектары в сотки, акры в гектары и сотки, квадратные футы и мили, площадь участка по длине и ширине, точные коэффициенты и таблицы.</li>',
}
def index_handbook():
    p = ROOT + 'index.html'
    s = open(p, encoding='utf8').read()
    for f, li in HANDBOOK.items():
        if f in [x[0] for x in PAGES] and f'<li><a href="{f}">' not in s:
            s = sub_once(s, '        </ul>\n      </section>\n\n      <footer class="site-footer">', '          ' + li + '\n        </ul>\n      </section>\n\n      <footer class="site-footer">')
    assert GSV in s
    open(p, 'w', encoding='utf8').write(s)

def sitemap():
    lm = {}
    old = open(ROOT + 'sitemap.xml', encoding='utf8').read()
    for loc, d in re.findall(r'<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>', old):
        lm[loc] = d
    urls = [(BASE, TODAY)] + [(BASE + f, d if BASE + f in lm else d) for f, t, d in PAGES]
    out = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u, d in urls:
        d = TODAY if os.environ.get('SEO_TOUCH_ALL') else lm.get(u, d)
        if u == BASE: d = max(d, lm.get(BASE, d))
        out += f'  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n'
    out += '</urlset>\n'
    open(ROOT + 'sitemap.xml', 'w', encoding='utf8').write(out)

if __name__ == '__main__':
    files = ['index.html'] + [f for f, t, d in PAGES]
    for f in files:
        print(f, 'changed' if process(f) else 'same')
    index_handbook()
    # главная: ссылки в навигации для новых страниц (после process, т.к. нужны href)
    sitemap()
    print('done')
