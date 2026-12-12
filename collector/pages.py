"""A static page for every car, so search engines can find each one (since 12.12.2026).

  /avto/<slug>/           one car: photo, price, gap to market, seller's notes, button to the Telegram post
  /avto/<make>/           every car of one make
  /avto/                  all makes and the newest cars
  /perekupy/<id>/         every car of one Telegram channel, /perekupy/ lists the channels
  /goroda/<city>/         every car in one city, /goroda/<city>/<make>/ when a make has 3+ cars there,
                          /goroda/ lists the cities. Only cities that really have cars get a page:
                          empty city pages would be doorways and hurt the whole site in Yandex.
  /sitemap-cars.xml       all of the above, listed in robots.txt next to sitemap.xml

Called by collect.py every run. A page is written to the output folder only when its HTML changed
(hashes in state['pages']), so a run uploads a handful of files, not hundreds. The server deletes
only photos (cm-deploy.php), so a page of a car that left the site is overwritten with a short
"снята с продажи" page marked noindex instead of being deleted.

Text comes from other people's posts: collect.defang already stripped markup characters, and every
string is escaped here again.
"""
import hashlib
import html
import json
import os
import re
from datetime import datetime

SITE = 'https://xn--80aaudanjkachlr5b5d7bh.xn--p1ai'
HERE = os.path.dirname(os.path.abspath(__file__))
METRIKA = 114224966
MONTHS = ('января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря')
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
              ['a', 'b', 'v', 'g', 'd', 'e', 'e', 'zh', 'z', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f', 'h',
               'c', 'ch', 'sh', 'shch', '', 'y', '', 'e', 'yu', 'ya']))
CITY_IN = {'Санкт-Петербург': 'в Санкт-Петербурге', 'Москва': 'в Москве', 'Казань': 'в Казани', 'Челябинск': 'в Челябинске',
           'Екатеринбург': 'в Екатеринбурге', 'Ивантеевка': 'в Ивантеевке', 'Ростов-на-Дону': 'в Ростове-на-Дону',
           'Воронеж': 'в Воронеже', 'Чебоксары': 'в Чебоксарах', 'Ярославль': 'в Ярославле', 'Тула': 'в Туле', 'Тюмень': 'в Тюмени',
           'Хабаровск': 'в Хабаровске', 'Кемерово': 'в Кемерове', 'Новосибирск': 'в Новосибирске', 'Краснодар': 'в Краснодаре'}
# blog articles about cities: (slug, city, publish date); a city page links its article, /goroda/ links the rest once published
CITY_POSTS = [('avto-nizhe-rynka-spb', 'Санкт-Петербург', ''), ('avto-nizhe-rynka-moskva', 'Москва', ''),
              ('avto-nizhe-rynka-kazan', 'Казань', ''), ('avto-nizhe-rynka-chelyabinsk-ekaterinburg', 'Челябинск', ''),
              ('avto-nizhe-rynka-chelyabinsk-ekaterinburg', 'Екатеринбург', ''), ('avto-nizhe-rynka-novosibirsk', 'Новосибирск', '2026-11-16'),
              ('avto-nizhe-rynka-krasnodar', 'Краснодар', '2026-11-17'), ('avto-nizhe-rynka-nizhnij-novgorod', 'Нижний Новгород', '2026-11-18'),
              ('avto-nizhe-rynka-rostov', 'Ростов-на-Дону', '2026-11-19'), ('avto-nizhe-rynka-samara', 'Самара', '2026-11-20'),
              ('avto-nizhe-rynka-ufa', 'Уфа', '2026-12-16'), ('avto-nizhe-rynka-voronezh', 'Воронеж', '2026-12-18'),
              ('avto-nizhe-rynka-perm', 'Пермь', '2026-12-21')]
CITY_MIN_MAKE = 3  # a make gets its own page in a city from this many cars on sale
STATUS = {'active': ('В продаже', 'https://schema.org/InStock'), 'reserved': ('Под задатком', 'https://schema.org/LimitedAvailability'),
          'sold': ('Продана', 'https://schema.org/SoldOut')}
e = lambda t: html.escape(str(t if t is not None else ''), quote=True)


def translit(s):
    s = ''.join(TR.get(ch, ch) for ch in str(s).lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def make_slug(c):
    return translit(c['make']) or 'drugie'


def url(c):
    """/avto/kia-rio-2017-12345/: make, model and year in the address, post id keeps it unique."""
    words = translit(f"{c['make']} {c['model']} {c.get('year') or ''}")[:70].strip('-')
    return f"/avto/{words or 'avto'}-{c['id']}/"


def sellers():
    """Seller name and city by id, read from sellers.js (the site's own file, copied next to this one
    by tools/sync_collector.sh). Missing file or seller: the id stands in for the name."""
    for f in (os.path.join(HERE, 'sellers.js'), os.path.join(HERE, '..', 'assets', 'js', 'sellers.js')):
        if os.path.exists(f):
            js = open(f, encoding='utf-8').read()
            break
    else:
        return {}
    marks = [(m.start(), m.group(1) or m.group(2)) for m in re.finditer(r"\bid: '([\w-]+)'|board\('([\w-]+)'", js)]
    out = {}
    for i, (pos, sid) in enumerate(marks):
        block = js[pos:marks[i + 1][0] if i + 1 < len(marks) else len(js)]
        get = lambda rx: (re.search(rx, block) or [None, ''])[1]
        out.setdefault(sid, {'name': get(r"name: '([^']+)'") or sid, 'city': get(r"city: '([^']*)'"),
                             'channel': get(r"channel: '(?:https://t\.me/)?(\w+)'"), 'subs': int(get(r"subscribers: (\d+)") or 0),
                             'tagline': get(r"tagline: '([^']*)'"), 'person': get(r"person: '([^']*)'")})
    return out


def rub(n):
    return f"{int(n):,}".replace(',', ' ') + ' ₽' if n else ''


def krub(n):
    if not n:
        return ''
    return (f"{n / 1e6:.2f}".rstrip('0').rstrip('.').replace('.', ',') + ' млн ₽') if n >= 1_000_000 else f"{round(n / 1000)} тыс. ₽"


def day(iso):
    d = datetime.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def name(c):
    return f"{c['make']} {c['model']}".strip() + (f" {c['year']}" if c.get('year') else '')


def specs(c, s):
    rows = [('Год', c.get('year')), ('Пробег', f"{int(c['mileage']):,}".replace(',', ' ') + ' км' if c.get('mileage') else None),
            ('Двигатель', c.get('engine_line') or (f"{c['volume']} л" if c.get('volume') else None)), ('Топливо', c.get('fuel')),
            ('Коробка', c.get('gearbox')), ('Привод', 'Полный' if c.get('awd') else None),
            ('Владельцев по ПТС', c.get('owners')), ('Город', s.get('city')), ('Продавец', s.get('name')),
            ('Telegram-канал', '@' + s['channel'] if s.get('channel') else None)]
    cell = lambda k, v: f'<a href="/goroda/{city_slug(v)}/">{e(v)}</a>' if k == 'Город' else e(v)
    return ''.join(f'<tr><th>{k}</th><td>{cell(k, v)}</td></tr>' for k, v in rows if v)


def notes(c):
    seen, out = set(), []
    for group in ('tech', 'body', 'history', 'equipment'):
        for t in (c.get('groups') or {}).get(group, []):
            t = str(t).strip()
            if 3 < len(t) < 140 and t.lower() not in seen:
                seen.add(t.lower())
                out.append(t)
    return out[:14]


CSS = """:root{--bg:#06080c;--card:#10141b;--line:#232a35;--fg:#f3f4ef;--mute:#a6adb8;--acc:#ffd21f;--ok:#4cd98a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}
a{color:var(--acc)}.w{max-width:980px;margin:0 auto;padding:16px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 16px;border-bottom:1px solid var(--line)}
.logo{font:800 22px/1 'Sofia XC','Arial Narrow',sans-serif;color:var(--fg);text-decoration:none;letter-spacing:.02em}.logo b{color:var(--acc)}
.top nav a{color:var(--mute);text-decoration:none;margin-left:14px;font-size:14px}
.crumbs{font-size:13px;color:var(--mute);margin:4px 0 12px}.crumbs a{color:var(--mute)}
h1{font:800 clamp(30px,6vw,48px)/1.05 'Sofia XC','Arial Narrow',sans-serif;margin:0 0 12px;letter-spacing:.01em}
.grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:24px}@media(max-width:760px){.grid{grid-template-columns:minmax(0,1fr)}}
.ph{width:100%;height:auto;max-height:72vh;object-fit:contain;border-radius:6px;background:var(--card);display:block}
.thumbs{display:flex;gap:6px;overflow-x:auto;margin-top:6px}.thumbs img{width:96px;height:72px;object-fit:cover;border-radius:4px;flex:none;cursor:pointer}
.price{font:800 40px/1 'Sofia XC','Arial Narrow',sans-serif}.gap{display:inline-block;background:var(--acc);color:#06080c;font-weight:800;padding:4px 10px;border-radius:4px;margin:8px 0}
.st{display:inline-block;font-size:13px;padding:3px 8px;border-radius:4px;border:1px solid var(--line);color:var(--mute);margin-left:6px}.st.active{color:var(--ok);border-color:var(--ok)}
.mkt{color:var(--mute);font-size:14px}
.btn{display:block;text-align:center;background:var(--acc);color:#06080c;font-weight:800;text-decoration:none;padding:14px;border-radius:6px;margin:16px 0 8px}
.pc{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:760px){.pc{grid-template-columns:1fr}}
.pc>div{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:14px 16px}
.tg{color:var(--mute);font-size:13px;margin:18px 0 0}.tg a{color:var(--acc);font-weight:700;text-decoration:none}
.btn2{display:block;text-align:center;border:1px solid var(--line);color:var(--fg);text-decoration:none;padding:12px;border-radius:6px}
table{width:100%;border-collapse:collapse;margin:16px 0}th,td{text-align:left;padding:8px 0;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--mute);font-weight:400;width:45%}
ul.n{padding-left:18px}ul.n li{margin:4px 0}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;padding:0;list-style:none}
.cards a{display:block;background:var(--card);border-radius:6px;overflow:hidden;color:var(--fg);text-decoration:none;height:100%}
.cards img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block}.cards div{padding:8px 10px}.cards b{display:block}.cards span{color:var(--mute);font-size:14px}
.cards span,.cards em{display:block}.cards em{font-style:normal;color:var(--acc);font-weight:700;font-size:14px}.cards .sold{opacity:.55}
.tags{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}.tags a{display:block;border:1px solid var(--line);border-radius:4px;padding:6px 10px;color:var(--fg);text-decoration:none}
.tags small{color:var(--mute)}footer{color:var(--mute);font-size:13px;border-top:1px solid var(--line);margin-top:32px;padding:16px}
h2{font:800 28px/1.1 'Sofia XC','Arial Narrow',sans-serif;margin:28px 0 12px}p.lead{color:#d6d9df}"""


SWAP = "document.querySelector('.ph').src=this.src"  # a thumbnail opens big in place of the main photo
TG_CHANNEL = 'lowcarmarket'  # our channel, tools/tg_post.py posts there; a click is the "tg_sub" goal
TG = (f'<p class="tg">Мы отслеживаем каналы перекупов и выкладываем самые выгодные машины в наш Telegram-канал '
      f'<a href="https://t.me/{TG_CHANNEL}" target="_blank" rel="noopener" onclick="window.ym&&ym({METRIKA},\'reachGoal\',\'tg_sub\')">@{TG_CHANNEL}</a></p>')


def shell(title, desc, path, body, ld=(), noindex=False, img=None, tg=True):
    lds = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<' + chr(92) + '/') + '</script>' for x in ld)
    og = f'{SITE}/{img}' if img else f'{SITE}/assets/img/og.jpg'
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{'noindex, follow' if noindex else 'index, follow'}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{e(og)}">
<meta name="theme-color" content="#06080c">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/css/fonts.css">
<style>{CSS}</style>
{lds}
<script>
(function(m,e,t,r,i,k,a){{m[i]=m[i]||function(){{(m[i].a=m[i].a||[]).push(arguments)}};m[i].l=1*new Date();
for(var j=0;j<document.scripts.length;j++){{if(document.scripts[j].src===r){{return;}}}}
k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)
}})(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id={METRIKA}','ym');
ym({METRIKA},'init',{{ssr:true,clickmap:true,referrer:document.referrer,url:location.href,accurateTrackBounce:true,trackLinks:true}});
</script>
</head>
<body>
<header class="top"><a class="logo" href="/">КАР<b>МАРКЕТ</b></a><nav><a href="/#catalog">Каталог</a><a href="/avto/">Марки</a><a href="/perekupy/">Каналы</a><a href="/goroda/">Города</a><a href="/live.html">Эфир</a><a href="/blog/">Блог</a></nav></header>
<main class="w">
{body}
{TG if tg else ''}
</main>
<footer><div class="w" style="padding:0">КарМаркет Россия собирает машины из Telegram-каналов перекупов. Сайт машины не продаёт: цена, состояние и сделка - у продавца в его посте. <a href="/avto/">Все марки</a> · <a href="/goroda/">Города</a> · <a href="/perekupy/">Каналы перекупов</a> · <a href="/blog/">Блог</a></div></footer>
</body>
</html>
"""


def card(c, s):
    sold = ' class="sold"' if c['status'] == 'sold' else ''
    st = '' if c['status'] == 'active' else f" · {STATUS[c['status']][0].lower()}"
    gap = '<em>-' + krub(c['gap']) + ' к рынку</em>' if c.get('gap') else ''
    return (f'<li><a href="{url(c)}"{sold}><img src="/{e(c["card"])}" alt="{e(name(c))}" loading="lazy" width="320" height="240">'
            f'<div><b>{e(name(c))}</b><span>{rub(c["price"])}{e(st)}</span>{gap}'
            f'<span>{e(s.get("city") or s.get("name") or "")}</span></div></a></li>')


def similar(c, cars, n=6):
    same = [x for x in cars if x is not c and x['make'] == c['make'] and x['status'] != 'sold']
    near = [x for x in cars if x is not c and x['make'] != c['make'] and x['status'] != 'sold'
            and c['price'] and abs(x['price'] - c['price']) <= c['price'] * .25]
    return (same + near)[:n]


def load_models():
    """What a model is good at and what to check on a viewing, by generation (collector/models.json).
    About the model, never about one car: we have not seen the car."""
    f = os.path.join(HERE, 'models.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []


MODELS = load_models()


def model_info(c):
    y = c.get('year')
    if not y:
        return None  # no year, no generation
    for m in MODELS:
        if (m['make'].lower() == c['make'].lower() and re.match(m['model'], (c.get('model') or '').lower())
                and m['from'] <= y <= m['to']):
            return m
    return None


def model_block(c):
    m = model_info(c)
    if not m:
        return ''
    li = lambda xs: ''.join(f'<li>{e(x)}</li>' for x in xs)
    return (f'<h2>{e(m["gen"])}: чем хорош и на что смотреть</h2><div class="pc">'
            f'<div><b>Чем хороша модель</b><ul class="n">{li(m["plus"])}</ul></div>'
            f'<div><b>На что смотреть при осмотре</b><ul class="n">{li(m["check"])}</ul></div></div>'
            '<p class="mkt">Это общие сведения о модели, а не о конкретной машине. Её состояние проверяйте на осмотре и по VIN.</p>')


def car_page(c, cars, S):
    s = S.get(c['seller'], {'name': c['seller'], 'city': ''})
    nm, path, (label, avail) = name(c), url(c), STATUS.get(c['status'], STATUS['active'])
    where = CITY_IN.get(s.get('city'), f"({s['city']})" if s.get('city') else '')
    gap = f", на {krub(c['gap'])} ниже рынка" if c.get('gap') else ''
    title = f"{nm} за {rub(c['price'])}{gap}" + (f" {where}" if where and not where.startswith('(') else '') + ' | КарМаркет'
    desc = (f"{nm} {where} за {rub(c['price'])}{gap}. {label}. Объявление из Telegram-канала {s['name']}"
            + (f" (@{s['channel']})" if s.get('channel') else '') + f" от {day(c['date'])}: "
            "состояние, характеристики и ссылка на пост продавца.").replace('  ', ' ')
    imgs = [g['src'] for g in c.get('gallery') or []] or [c['card']]
    mkt = max(c.get('market') or 0, c.get('avito') or 0)
    lead = (f"{nm} продаётся {where + ' ' if where else ''}за {rub(c['price'])}"
            + (f" - это на {krub(c['gap'])} ниже рынка по оценке продавца" if c.get('gap') else '')
            + f". Объявление опубликовано {day(c['date'])} в Telegram-канале «{s['name']}». "
            + ('Машина уже продана, ниже похожие варианты.' if c['status'] == 'sold' else
               'Машина под задатком: если сделка сорвётся, она снова будет в продаже.' if c['status'] == 'reserved' else
               'Цена, торг и осмотр обсуждаются с продавцом в посте.'))
    n = notes(c)
    sim = similar(c, cars)
    ld = [{'@context': 'https://schema.org', '@type': 'Car', 'name': nm, 'brand': {'@type': 'Brand', 'name': c['make']}, 'model': c['model'],
           **({'vehicleModelDate': str(c['year'])} if c.get('year') else {}),
           **({'mileageFromOdometer': {'@type': 'QuantitativeValue', 'value': c['mileage'], 'unitCode': 'KMT'}} if c.get('mileage') else {}),
           **({'fuelType': c['fuel']} if c.get('fuel') else {}), **({'vehicleTransmission': c['gearbox']} if c.get('gearbox') else {}),
           'image': [f'{SITE}/{i}' for i in imgs[:5]], 'url': SITE + path,
           'offers': {'@type': 'Offer', 'price': c['price'], 'priceCurrency': 'RUB', 'availability': avail, 'url': SITE + path,
                      'seller': {'@type': 'Organization', 'name': s['name']}}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'КарМаркет', 'item': SITE + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': 'Машины', 'item': SITE + '/avto/'},
              {'@type': 'ListItem', 'position': 3, 'name': c['make'], 'item': f"{SITE}/avto/{make_slug(c)}/"},
              {'@type': 'ListItem', 'position': 4, 'name': nm}]}]
    body = f"""<div class="crumbs"><a href="/">Главная</a> / <a href="/avto/">Машины</a> / <a href="/avto/{make_slug(c)}/">{e(c['make'])}</a> / {e(nm)}</div>
<h1>{e(nm)}</h1>
<div class="grid">
<div><img class="ph" src="/{e(imgs[0])}" alt="{e(nm)}" width="800" height="600" fetchpriority="high">
{('<div class="thumbs">' + ''.join(f'<img src="/{e(i)}" alt="{e(nm)}, фото {k + 2}" loading="lazy" onclick="{SWAP}">' for k, i in enumerate(imgs[1:8])) + '</div>') if len(imgs) > 1 else ''}</div>
<div><div class="price">{rub(c['price'])}<span class="st {c['status']}">{label}</span></div>
{f'<div class="gap">-{krub(c["gap"])} к рынку</div>' if c.get('gap') else ''}
{f'<div class="mkt">Рынок по оценке продавца: {rub(mkt)}</div>' if mkt else ''}
<a class="btn" href="{e(c['source'])}" target="_blank" rel="noopener" onclick="window.ym&&ym({METRIKA},'reachGoal','tg',{{seller:'{e(c['seller'])}'}})">Открыть объявление в Telegram</a>
<a class="btn2" href="/perekupy/{e(c['seller'])}/">Все машины {e(s['name'])}</a>
<table>{specs(c, s)}</table>
{TG}</div>
</div>
<p class="lead">{e(lead)}</p>
{('<h2>Что пишет продавец</h2><ul class="n">' + ''.join(f'<li>{e(t)}</li>' for t in n) + '</ul>') if n else ''}
{model_block(c)}
<p class="mkt">Данные взяты из поста продавца и могут быть неточными. Перед покупкой проверьте машину по VIN и на осмотре: <a href="/blog/proverka-avto-pered-pokupkoj/">чек-лист проверки</a>, <a href="/blog/chto-takoe-zazor/">что такое зазор до рынка</a>.</p>
{('<h2>Похожие машины</h2><ul class="cards">' + ''.join(card(x, S.get(x['seller'], {})) for x in sim) + '</ul>') if sim else ''}
<p><a href="/avto/{make_slug(c)}/">Все {e(c['make'])} ниже рынка</a> · <a href="/#catalog">Каталог с фильтрами</a></p>"""
    return shell(title, desc, path, body, ld, img=imgs[0], tg=False)


def gone_page(path, title, cars, S):
    """A car that left the site: short page, noindex, links to what is on sale now."""
    make = title.split(' ')[0] if title else ''
    alts = [x for x in cars if x['make'] == make and x['status'] != 'sold'][:6] or [x for x in cars if x['status'] == 'active'][:6]
    body = (f'<div class="crumbs"><a href="/">Главная</a> / <a href="/avto/">Машины</a></div><h1>{e(title or "Машина")} снята с продажи</h1>'
            '<p class="lead">Этой машины больше нет в каналах продавцов: её продали или убрали объявление. Посмотрите похожие варианты.</p>'
            '<ul class="cards">' + ''.join(card(x, S.get(x['seller'], {})) for x in alts) + '</ul>'
            '<p><a class="btn2" href="/#catalog">Все машины в каталоге</a></p>')
    return shell(f'{title or "Машина"} снята с продажи | КарМаркет', 'Машина снята с продажи. Похожие машины ниже рынка от перекупов.', path, body, noindex=True)


def make_page(make, slug, items, S):
    on = [x for x in items if x['status'] != 'sold']
    path = f'/avto/{slug}/'
    lo = min((x['price'] for x in on), default=0)
    models = sorted({x['model'] for x in on if x['model']})
    cities = sorted({S.get(x['seller'], {}).get('city') for x in on} - {None, ''})
    title = f"{make} ниже рынка с пробегом - {len(on)} {plural(len(on), 'машина', 'машины', 'машин')} от перекупов" + (f" от {krub(lo)}" if lo else '')
    desc = (f"{make} с пробегом ниже рынка: {len(on)} {plural(len(on), 'объявление', 'объявления', 'объявлений')} из Telegram-каналов перекупов"
            + (f" в городах {', '.join(cities)}" if cities else '') + ". Цена, зазор до рынка и ссылка на пост продавца.")
    lead = (f"Сейчас на КарМаркете {len(on)} {make} в продаже и под задатком"
            + (f": {', '.join(models[:12])}" if models else '') + '. Машины собираются из Telegram-каналов перекупов каждые несколько минут, '
            'проданные отмечаются и пропадают. Нажмите на машину, чтобы увидеть цену, зазор до рынка и пост продавца.')
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'{make} ниже рынка', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': SITE + url(x), 'name': name(x)} for i, x in enumerate(items[:50])]}]
    body = (f'<div class="crumbs"><a href="/">Главная</a> / <a href="/avto/">Машины</a> / {e(make)}</div>'
            f'<h1>{e(make)} ниже рынка</h1><p class="lead">{e(lead)}</p>'
            '<ul class="cards">' + ''.join(card(x, S.get(x['seller'], {})) for x in items) + '</ul>'
            '<p><a href="/avto/">Другие марки</a> · <a href="/#catalog">Каталог с фильтрами</a> · '
            '<a href="/blog/kak-kupit-mashinu-nizhe-rynka/">Как купить машину ниже рынка</a></p>')
    return shell(title, desc, path, body, ld, noindex=not on)


def hub_page(groups, cars, S):
    on = [x for x in cars if x['status'] != 'sold']
    body = ('<div class="crumbs"><a href="/">Главная</a> / Машины</div><h1>Машины ниже рынка по маркам</h1>'
            f'<p class="lead">{len(on)} {plural(len(on), "машина", "машины", "машин")} от медийных перекупов и досок объявлений в Telegram. '
            'Выберите марку или посмотрите последние поступления.</p><ul class="tags">'
            + ''.join(f'<li><a href="/avto/{slug}/">{e(make)} <small>{n}</small></a></li>' for make, slug, n in groups)
            + '</ul><h2>Новые машины</h2><ul class="cards">' + ''.join(card(x, S.get(x['seller'], {})) for x in on[:48]) + '</ul>')
    return shell(f'Машины ниже рынка от перекупов - {len(on)} объявлений по маркам | КарМаркет',
                 'Машины с пробегом ниже рынка из Telegram-каналов перекупов по маркам: Kia, Hyundai, Volkswagen, Toyota, BMW и другие. Цена, зазор и пост продавца.',
                 '/avto/', body)


def seller_page(sid, s, items, S, all_sellers):
    on = [x for x in items if x['status'] != 'sold']
    path, nm, ch = f'/perekupy/{sid}/', s.get('name') or sid, s.get('channel')
    where = CITY_IN.get(s.get('city'), f"({s['city']})" if s.get('city') else '')
    subs = s.get('subs') or 0
    subs_t = (f"{subs // 1000} тыс." if subs >= 10000 else f"{subs:,}".replace(',', '\u00a0')) + ' ' + plural(subs, 'подписчик', 'подписчика', 'подписчиков') if subs else ''
    title = f"{nm}" + (f" (@{ch})" if ch else '') + f" - машины ниже рынка из Telegram-канала" + (f" {where}" if where and not where.startswith('(') else '') + ' | КарМаркет'
    desc = (f"{nm}" + (f" @{ch}" if ch else '') + f": {len(on)} {plural(len(on), 'машина', 'машины', 'машин')} в продаже из Telegram-канала перекупа"
            + (f" {where}" if where else '') + (f", {subs_t}" if subs_t else '') + ". Цены, зазор до рынка и ссылки на посты.")
    lead = (f"{nm} - Telegram-канал" + (f" @{ch}" if ch else '') + (f" {where}" if where else '') + (f", {subs_t}" if subs_t else '') + '. '
            + (s.get('tagline') + ' ' if s.get('tagline') else '')
            + f"Сейчас в канале {len(on)} {plural(len(on), 'машина', 'машины', 'машин')} в продаже и под задатком. КарМаркет собирает объявления канала "
            'автоматически каждые несколько минут: здесь их удобно смотреть с ценой и зазором до рынка, а покупка идёт через пост продавца.')
    others = [(x, S.get(x, {})) for x, n in all_sellers if x != sid]
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'Машины {nm}', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': SITE + url(x), 'name': name(x)} for i, x in enumerate(items[:50])]}]
    body = (f'<div class="crumbs"><a href="/">Главная</a> / <a href="/perekupy/">Каналы перекупов</a> / {e(nm)}</div>'
            f'<h1>{e(nm)}: машины из Telegram-канала</h1><p class="lead">{e(lead)}</p>'
            + (f'<p><a class="btn" style="display:inline-block;padding:12px 20px" href="https://t.me/{e(ch)}" target="_blank" rel="noopener">Открыть канал @{e(ch)}</a></p>' if ch else '')
            + '<ul class="cards">' + ''.join(card(x, s) for x in items) + '</ul>'
            + '<h2>Другие каналы перекупов</h2><ul class="tags">'
            + ''.join(f'<li><a href="/perekupy/{x}/">{e(o.get("name") or x)}' + (f' <small>{e(o.get("city"))}</small>' if o.get('city') else '') + '</a></li>' for x, o in others)
            + '</ul><p><a href="/seller.html?id=' + e(sid) + '">Витрина продавца</a> · <a href="/blog/kanaly-perekupov-rossii/">Каналы перекупов России</a> · '
            '<a href="/blog/kak-vybrat-kanal-perekupa/">Как выбрать канал перекупа</a></p>')
    return shell(title, desc, path, body, ld, noindex=not on)


def sellers_hub(all_sellers, S):
    rows = ''.join(f'<li><a href="/perekupy/{x}/">{e(S.get(x, {}).get("name") or x)}'
                   + (f' <small>@{e(S[x]["channel"])}</small>' if S.get(x, {}).get('channel') else '')
                   + (f' <small>{e(S[x]["city"])}</small>' if S.get(x, {}).get('city') else '') + f' <small>{n} авто</small></a></li>' for x, n in all_sellers)
    body = ('<div class="crumbs"><a href="/">Главная</a> / Каналы перекупов</div><h1>Telegram-каналы перекупов</h1>'
            f'<p class="lead">{len(all_sellers)} {plural(len(all_sellers), "канал", "канала", "каналов")} медийных перекупов и досок объявлений, '
            'чьи машины КарМаркет собирает в одну ленту. Откройте канал, чтобы увидеть его машины с ценой и зазором до рынка.</p>'
            f'<ul class="tags">{rows}</ul><p><a href="/blog/kanaly-perekupov-rossii/">Каналы перекупов России: как выбрать</a> · <a href="/avto/">Машины по маркам</a></p>')
    return shell(f'Telegram-каналы перекупов с машинами ниже рынка - {len(all_sellers)} каналов | КарМаркет',
                 'Telegram-каналы перекупов России с машинами ниже рынка: Lex Auto, EVGEN AVTO, DESHMAN_AUTO, AMSTEPDAM и другие. Машины каждого канала в одной ленте.',
                 '/perekupy/', body)


def city_of(c, S):
    return c.get('city') or S.get(c['seller'], {}).get('city') or ''


def city_in(city):
    return CITY_IN.get(city) or f'в городе {city}'


def city_slug(city):
    return translit(city) or 'gorod'


def city_post(city, today):
    return next((p for p, c, d in CITY_POSTS if c == city and d[:10] <= today), None)


def city_page(city, items, makes, S, cities, today):
    """Every car in one city: numbers in the lead are real, so the page is not a doorway."""
    on = [x for x in items if x['status'] != 'sold']
    cs, where = city_slug(city), city_in(city)
    path = f'/goroda/{cs}/'
    lo = min((x['price'] for x in on), default=0)
    gaps = [x['gap'] for x in on if x.get('gap')]
    chans = sorted({x['seller'] for x in on}, key=lambda sid: -sum(y['seller'] == sid for y in on))
    top = sorted({x['make'] for x in on}, key=lambda m: -sum(y['make'] == m for y in on))
    n = len(on)
    title = f"Машины ниже рынка {where} - {n} {plural(n, 'авто', 'авто', 'авто')} с пробегом от перекупов" + (f" от {krub(lo)}" if lo else '') + ' | КарМаркет'
    desc = (f"Авто с пробегом ниже рынка {where}: {n} {plural(n, 'машина', 'машины', 'машин')} из Telegram-каналов перекупов"
            + (f", {', '.join(top[:5])}" if top else '') + ". Цена, зазор до рынка и ссылка на пост продавца.")
    lead = (f"Сейчас {where} {n} {plural(n, 'машина', 'машины', 'машин')} в продаже и под задатком из "
            f"{len(chans)} {plural(len(chans), 'Telegram-канала', 'Telegram-каналов', 'Telegram-каналов')} перекупов"
            + (f", дешевле всего за {rub(lo)}" if lo else '')
            + (f". В среднем ниже рынка на {krub(sum(gaps) // len(gaps))}, самый большой зазор {krub(max(gaps))}" if gaps else '')
            + (f". Больше всего машин марок {', '.join(top[:4])}" if top else '') + '. '
            'Список обновляется каждые несколько минут, проданные машины пропадают сами. Перед покупкой проверьте машину по VIN и на осмотре.')
    post = city_post(city, today)
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'Машины ниже рынка {where}', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': SITE + url(x), 'name': name(x)} for i, x in enumerate(items[:50])]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'КарМаркет', 'item': SITE + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': 'Города', 'item': SITE + '/goroda/'},
              {'@type': 'ListItem', 'position': 3, 'name': city}]}]
    body = (f'<div class="crumbs"><a href="/">Главная</a> / <a href="/goroda/">Города</a> / {e(city)}</div>'
            f'<h1>Машины ниже рынка {e(where)}</h1><p class="lead">{e(lead)}</p>'
            + (('<ul class="tags">' + ''.join(f'<li><a href="/goroda/{cs}/{ms}/">{e(m)} <small>{k}</small></a></li>' for m, ms, k in makes) + '</ul>') if makes else '')
            + '<ul class="cards">' + ''.join(card(x, S.get(x['seller'], {})) for x in items) + '</ul>'
            + (('<h2>Каналы перекупов ' + e(where) + '</h2><ul class="tags">'
                + ''.join(f'<li><a href="/perekupy/{e(sid)}/">{e(S.get(sid, {}).get("name") or sid)}</a></li>' for sid in chans) + '</ul>') if chans else '')
            + '<h2>Другие города</h2><ul class="tags">'
            + ''.join(f'<li><a href="/goroda/{city_slug(c)}/">{e(c)} <small>{k}</small></a></li>' for c, k in cities if c != city) + '</ul>'
            + '<p>' + (f'<a href="/blog/{post}/">Как купить авто ниже рынка {e(where)}</a> · ' if post else '')
            + '<a href="/blog/proverka-avto-pered-pokupkoj/">Чек-лист проверки</a> · <a href="/#catalog">Каталог с фильтрами</a></p>')
    return shell(title, desc, path, body, ld, noindex=not on, img=on[0]['card'] if on and on[0].get('card') else None)


def city_make_page(city, make, ms, items, S):
    on = [x for x in items if x['status'] != 'sold']
    cs, where = city_slug(city), city_in(city)
    path = f'/goroda/{cs}/{ms}/'
    lo = min((x['price'] for x in on), default=0)
    models = sorted({x['model'] for x in on if x['model']})
    n = len(on)
    title = f"{make} с пробегом {where} ниже рынка - {n} {plural(n, 'машина', 'машины', 'машин')}" + (f" от {krub(lo)}" if lo else '') + ' | КарМаркет'
    desc = (f"Купить {make} с пробегом {where} ниже рынка: {n} {plural(n, 'объявление', 'объявления', 'объявлений')} от перекупов"
            + (f" ({', '.join(models[:6])})" if models else '') + ". Цена, зазор до рынка и пост продавца.")
    lead = (f"{make} {where}: {n} {plural(n, 'машина', 'машины', 'машин')} от перекупов" + (f", модели {', '.join(models[:10])}" if models else '')
            + (f", от {rub(lo)}" if lo else '') + '. Машины собираются из Telegram-каналов автоматически, нажмите на машину, '
            'чтобы увидеть цену, зазор до рынка и пост продавца.')
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'{make} {where}', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': SITE + url(x), 'name': name(x)} for i, x in enumerate(items[:50])]}]
    body = (f'<div class="crumbs"><a href="/">Главная</a> / <a href="/goroda/">Города</a> / <a href="/goroda/{cs}/">{e(city)}</a> / {e(make)}</div>'
            f'<h1>{e(make)} с пробегом {e(where)}</h1><p class="lead">{e(lead)}</p>'
            '<ul class="cards">' + ''.join(card(x, S.get(x['seller'], {})) for x in items) + '</ul>'
            f'<p><a href="/goroda/{cs}/">Все машины {e(where)}</a> · <a href="/avto/{ms}/">{e(make)} во всех городах</a> · <a href="/#catalog">Каталог с фильтрами</a></p>')
    return shell(title, desc, path, body, ld, noindex=not on)


def cities_hub(cities, today):
    others = []
    for p, c, d in CITY_POSTS:
        if c not in dict(cities) and d[:10] <= today and p not in [x for x, _ in others]:
            others.append((p, c))
    total = sum(k for _, k in cities)
    body = ('<div class="crumbs"><a href="/">Главная</a> / Города</div><h1>Машины ниже рынка по городам России</h1>'
            f'<p class="lead">{total} {plural(total, "машина", "машины", "машин")} от перекупов в {len(cities)} '
            f'{plural(len(cities), "городе", "городах", "городах")}. Город берётся из канала продавца: там машину можно посмотреть вживую. '
            'Новые каналы и города добавляются, когда в них появляются перекупы с хорошими ценами.</p><ul class="tags">'
            + ''.join(f'<li><a href="/goroda/{city_slug(c)}/">{e(c)} <small>{k}</small></a></li>' for c, k in cities) + '</ul>'
            + (('<h2>Как искать машину ниже рынка в других городах</h2><ul class="tags">'
                + ''.join(f'<li><a href="/blog/{p}/">{e(c)}</a></li>' for p, c in others) + '</ul>') if others else '')
            + '<p><a href="/avto/">Машины по маркам</a> · <a href="/perekupy/">Каналы перекупов</a></p>')
    return shell(f'Машины ниже рынка по городам России - {total} авто от перекупов | КарМаркет',
                 'Авто с пробегом ниже рынка по городам: ' + ', '.join(c for c, _ in cities[:6]) + '. Машины из Telegram-каналов перекупов с ценой и зазором до рынка.',
                 '/goroda/', body)


def plural(n, a, b, c):
    n = abs(n) % 100
    return c if 10 < n < 20 else a if n % 10 == 1 else b if 2 <= n % 10 <= 4 else c


def write(out, path, text, state, new):
    h = hashlib.sha1(text.encode()).hexdigest()[:12]
    old = state.get(path)
    if old and old.get('h') == h and not old.get('gone'):
        return False
    f = os.path.join(out, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'w', encoding='utf-8') as fh:
        fh.write(text)
    if not old or old.get('gone'):
        new.append(path)
    return True


def build(cars, out, state, trusted=True):
    """Write changed pages into `out`. Returns (paths written, new paths for IndexNow).
    trusted=False (a channel failed, or almost no cars): cars missing from this run are left alone."""
    S = sellers()
    pages = state.setdefault('pages', {})
    written, new = [], []
    by_make = {}
    for c in cars:
        by_make.setdefault((c['make'], make_slug(c)), []).append(c)
        p, t = url(c), car_page(c, cars, S)
        if write(out, p, t, pages, new):
            written.append(p)
        pages[p] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 't': name(c), 'd': c['date'][:10], 'car': 1}
    order = lambda items: sorted(items, key=lambda x: (x['status'] == 'sold', x['status'] == 'reserved', -(x.get('gap') or 0)))
    groups = sorted(((m, s, sum(x['status'] != 'sold' for x in v)) for (m, s), v in by_make.items()), key=lambda g: (-g[2], g[0]))
    live = {url(c) for c in cars} | {f'/avto/{s}/' for _, s, _ in groups} | {'/avto/'}
    for (m, s), items in by_make.items():
        p, t = f'/avto/{s}/', make_page(m, s, order(items), S)
        if write(out, p, t, pages, new):
            written.append(p)
        pages[p] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 'd': max(x['date'][:10] for x in items)}
    by_seller = {}
    for c in cars:
        by_seller.setdefault(c['seller'], []).append(c)
    all_sellers = sorted(((x, sum(c['status'] != 'sold' for c in v)) for x, v in by_seller.items()), key=lambda g: -g[1])
    for sid, items in by_seller.items():
        p, t = f'/perekupy/{sid}/', seller_page(sid, S.get(sid, {'name': sid}), order(items), S, all_sellers)
        if write(out, p, t, pages, new):
            written.append(p)
        pages[p] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 'd': max(x['date'][:10] for x in items), 'kind': 'seller'}
    t = sellers_hub(all_sellers, S)
    if write(out, '/perekupy/', t, pages, new):
        written.append('/perekupy/')
    pages['/perekupy/'] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 'd': max((x['date'][:10] for x in cars), default='')}
    live |= {f'/perekupy/{x}/' for x in by_seller} | {'/perekupy/'}
    today = datetime.now().strftime('%Y-%m-%d')
    by_city = {}
    for c in cars:
        if city_of(c, S):
            by_city.setdefault(city_of(c, S), []).append(c)
    cities = sorted(((x, sum(c['status'] != 'sold' for c in v)) for x, v in by_city.items()), key=lambda g: (-g[1], g[0]))
    cities = [(x, k) for x, k in cities if k]
    for city, k in cities:
        items, cs = order(by_city[city]), city_slug(city)
        mk = {}
        for c in items:
            if c['status'] != 'sold':
                mk.setdefault((c['make'], make_slug(c)), []).append(c)
        makes = sorted(((m, ms, len(v)) for (m, ms), v in mk.items() if len(v) >= CITY_MIN_MAKE), key=lambda g: (-g[2], g[0]))
        for m, ms, _ in makes:
            p, t = f'/goroda/{cs}/{ms}/', city_make_page(city, m, ms, [x for x in items if x['make'] == m], S)
            if write(out, p, t, pages, new):
                written.append(p)
            pages[p] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 'd': max(x['date'][:10] for x in mk[(m, ms)]), 'kind': 'citymake', 't': city, 'm': m}
            live.add(p)
        p, t = f'/goroda/{cs}/', city_page(city, items, makes, S, cities, today)
        if write(out, p, t, pages, new):
            written.append(p)
        pages[p] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 'd': max(x['date'][:10] for x in items), 'kind': 'city', 't': city}
        live.add(p)
    t = cities_hub(cities, today)
    if write(out, '/goroda/', t, pages, new):
        written.append('/goroda/')
    pages['/goroda/'] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 'd': max((x['date'][:10] for x in cars), default='')}
    live.add('/goroda/')
    t = hub_page(groups, cars, S)
    if write(out, '/avto/', t, pages, new):
        written.append('/avto/')
    pages['/avto/'] = {'h': hashlib.sha1(t.encode()).hexdigest()[:12], 'd': max((x['date'][:10] for x in cars), default='')}
    if trusted:
        for p, v in list(pages.items()):
            if p in live or v.get('gone'):
                continue
            if v.get('car'):
                t = gone_page(p, v.get('t'), cars, S)
            elif v.get('kind') == 'seller':
                sid = p.strip('/').split('/')[-1]
                t = seller_page(sid, S.get(sid, {'name': sid}), [], S, [])
            elif v.get('kind') == 'city':
                t = city_page(v.get('t') or '', [], [], S, [], '')
            elif v.get('kind') == 'citymake':
                t = city_make_page(v.get('t') or '', v.get('m') or '', p.strip('/').split('/')[-1], [], S)
            else:
                make = p.strip('/').split('/')[-1]
                t = make_page(make.capitalize(), make, [], S)
            f = os.path.join(out, p.strip('/'), 'index.html')
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, 'w', encoding='utf-8').write(t)
            written.append(p)
            pages[p] = {**v, 'gone': 1}
    rows = ''.join(f'  <url><loc>{SITE}{p}</loc>' + (f"<lastmod>{v['d']}</lastmod>" if v.get('d') else '') + '</url>\n'
                   for p, v in sorted(pages.items()) if p in live)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'sitemap-cars.xml'), 'w', encoding='utf-8') as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + '</urlset>\n')
    return written, new
