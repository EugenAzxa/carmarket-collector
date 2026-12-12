#!/usr/bin/env python3
"""Post the best fresh car to our Telegram channel @lowcarmarket (since 12.12.2026).

Usage: python3 tools/tg_post.py work/state.json out [--dry]

Runs in collect.yml after the collector, before state.json goes to the server: what was posted is
remembered in state['tg']. One car per run at most: the biggest gap to market among active cars of
the last 24 hours, not posted before. No more than MAX_DAY posts a day, GAP_MIN minutes apart, only
09:00-23:00 MSK. The photo gets a band with the price and the gap; the caption links to the car's
page on the site (the "tg" Metrika goal counts who goes on to the seller).
Needs TG_BOT_TOKEN (the bot is an admin of the channel). --dry prints the post and sends nothing.
"""
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import push

CHANNEL = '@lowcarmarket'
MSK = timezone(timedelta(hours=3))
HOURS = range(9, 23)       # Moscow time
MAX_DAY = 10
GAP_MIN = 50               # minutes between posts
MIN_GAP_RUB = 80_000       # a smaller gap is not worth a post
FRESH = timedelta(hours=24)
FONTS = ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf')


def rub(v):
    return f'{v:,}'.replace(',', ' ') + ' ₽'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def load_cars(out):
    js = open(os.path.join(out, 'assets', 'js', 'cars.js'), encoding='utf-8').read()
    return json.loads(re.search(r'window\.CARS = (\[.*?\]);\s*window\.UPCOMING', js, re.S).group(1))


def sellers():
    """Seller names and cities: the same reader as the car pages (collector/pages.py)."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'collector'))
    import pages
    return pages.sellers()


def pick(cars, posted, now):
    ok = [c for c in cars if c['status'] == 'active' and (c.get('gap') or 0) >= MIN_GAP_RUB and c.get('page')
          and c['slug'] not in posted and (c.get('card') or c.get('gallery'))
          and now - datetime.fromisoformat(c['date']) <= FRESH]
    return max(ok, key=lambda c: c['gap'], default=None)


def tags(c, s):
    """2-4 hashtags: make, city, price bracket. Tapping one shows every post with it in the channel,
    and Telegram's own search finds public posts by hashtag."""
    word = lambda t: re.sub(r'[^0-9A-Za-zА-Яа-яЁё]', '', t)
    p = c['price']
    bracket = next((f'до{t}' for lim, t in ((500_000, '500тыс'), (1_000_000, '1млн'), (2_000_000, '2млн'), (3_000_000, '3млн'),
                                             (5_000_000, '5млн')) if p <= lim), 'от5млн')
    out = [word(c['make']), word(s.get('city') or ''), bracket]
    return ' '.join('#' + t for t in out if t)


def caption(c, s):
    name = f"{c['make']} {c['model']}" + (f" {c['year']}" if c.get('year') else '')
    specs = [f"пробег {c['mileage']:,} км".replace(',', ' ') if c.get('mileage') else None, (c.get('gearbox') or '').lower() or None,
             (c.get('fuel') or '').lower() or None, f"{c['volume']} л" if c.get('volume') else None]
    where = ', '.join(x for x in (s.get('city'), s.get('name')) if x)
    link = f"{push.SITE}{c['page']}?utm_source=tg&amp;utm_medium=channel"
    return '\n'.join(x for x in (
        f'<b>{esc(name)}</b>',
        f"{rub(c['price'])}, ниже рынка на {rub(c['gap'])}",
        f"Рынок по оценке продавца: {rub(c['market'])}" if c.get('market') else None,
        esc(', '.join(x for x in specs if x)).capitalize() or None,
        esc(where) or None,
        '',
        f'<a href="{link}">Фото, описание и пост продавца</a>',
        f'Все машины ниже рынка: <a href="{push.SITE}/?utm_source=tg&amp;utm_medium=channel">машиныпонизурынка.рф</a>',
        '',
        esc(tags(c, s)),
    ) if x is not None)


def photo(c, out):
    """The car's big photo with a dark band at the bottom: gap and price, readable in the feed."""
    from PIL import Image, ImageDraw, ImageFont
    src = (c.get('gallery') or [{}])[0].get('src') or c['card']
    f = os.path.join(out, src)
    data = open(f, 'rb').read() if os.path.exists(f) else urllib.request.urlopen(
        urllib.request.Request(f'{push.SITE}/{src}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
    im = Image.open(io.BytesIO(data)).convert('RGB')
    if im.width > 1200:
        im = im.resize((1200, round(im.height * 1200 / im.width)))
    font = next((p for p in FONTS if os.path.exists(p)), None)
    if font:
        w, h = im.size
        band = round(h * .2)
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rectangle([0, h - band, w, h], fill=(6, 8, 12, 215))
        pad = round(w * .035)

        def fit(text, size):  # shrink until the line fits the photo's width
            while size > 10 and d.textlength(text, font=ImageFont.truetype(font, size)) > w - 2 * pad:
                size -= 2
            return ImageFont.truetype(font, size)
        top, bottom = f"-{c['gap']:,} к рынку".replace(',', ' '), f"Цена {c['price']:,}  ·  машиныпонизурынка.рф".replace(',', ' ')
        d.text((pad, h - band + band * .12), top, font=fit(top, round(band * .42)), fill=(61, 220, 132))
        d.text((pad, h - band + band * .62), bottom, font=fit(bottom, round(band * .24)), fill=(235, 235, 235))
        im = Image.alpha_composite(im.convert('RGBA'), layer).convert('RGB')
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=88)
    return buf.getvalue()


def send(token, jpg, text):
    b = uuid.uuid4().hex
    parts = []
    for k, v in (('chat_id', CHANNEL), ('caption', text), ('parse_mode', 'HTML')):
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(f'--{b}\r\nContent-Disposition: form-data; name="photo"; filename="car.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()
                 + jpg + f'\r\n--{b}--\r\n'.encode())
    req = urllib.request.Request(f'https://api.telegram.org/bot{token}/sendPhoto', data=b''.join(parts),
                                 headers={'Content-Type': f'multipart/form-data; boundary={b}'})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    except urllib.error.HTTPError as e:  # Telegram says why: "bot is not a member of the channel chat", "need administrator rights"
        sys.exit(f'tg: {e.code} {e.read().decode("utf-8", "replace")[:300]}')
    if not r.get('ok'):
        raise RuntimeError(r)
    return r['result']['message_id']


def main():
    state_path, out = sys.argv[1], sys.argv[2]
    dry = '--dry' in sys.argv
    token = os.environ.get('TG_BOT_TOKEN', '')
    if not token and not dry:
        print('tg: no TG_BOT_TOKEN, skipped')
        return
    now = datetime.now(timezone.utc)
    msk = now.astimezone(MSK)
    state = json.load(open(state_path, encoding='utf-8'))
    tg = state.setdefault('tg', {'posted': [], 'last': None, 'day': None, 'n': 0})
    if tg.get('day') != msk.strftime('%Y-%m-%d'):
        tg['day'], tg['n'] = msk.strftime('%Y-%m-%d'), 0
    why = ('night' if msk.hour not in HOURS else 'day limit' if tg['n'] >= MAX_DAY
           else 'too soon' if tg.get('last') and now - datetime.fromisoformat(tg['last']) < timedelta(minutes=GAP_MIN) else None)
    if why and not dry:
        print('tg: not now,', why)
        return
    c = pick(load_cars(out), set(tg['posted']), now)
    if not c:
        print('tg: nothing worth a post')
        return
    text = caption(c, sellers().get(c['seller'], {}))
    jpg = photo(c, out)
    if dry:
        print(text)
        open(os.path.join(out, 'tg_preview.jpg'), 'wb').write(jpg)
        return
    mid = send(token, jpg, text)
    tg['posted'] = (tg['posted'] + [c['slug']])[-500:]
    tg['last'], tg['n'] = now.isoformat(timespec='seconds'), tg['n'] + 1
    tmp = state_path + '.tmp'
    json.dump(state, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
    os.replace(tmp, state_path)
    print(f"tg: posted {c['slug']} (message {mid}), {tg['n']} today")


if __name__ == '__main__':
    main()
