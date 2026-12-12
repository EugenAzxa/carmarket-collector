"""One-off check of candidate channels before they are added (12.12.2026). Not part of the collector run.

python3 collector/probe.py out_dir channel [channel ...]   (+invite links are read for title only)

Writes out_dir/probe.json and out_dir/<channel>.jpg (avatar). Nothing goes to the site.
"""
import html
import json
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boards
import telegram as tg


def info(src):
    g = lambda rx: (lambda m: html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))).strip() if m else None)(re.search(rx, src, re.S))
    subs = re.search(r'<span class="counter_value">([^<]+)</span>\s*<span class="counter_type">(?:subscribers|members)', src)
    if not subs:
        subs = re.search(r'tgme_page_extra">([^<]*?(?:subscribers|members)[^<]*)<', src)
    return {'title': g(r'tgme_channel_info_header_title[^>]*>(.*?)</div>') or g(r'tgme_page_title[^>]*>(.*?)</div>'),
            'subs': subs.group(1).strip() if subs else None,
            'about': (g(r'tgme_channel_info_description[^>]*>(.*?)</div>') or g(r'tgme_page_description[^>]*>(.*?)</div>') or '')[:400],
            'avatar': (re.search(r'<i class="tgme_page_photo_image[^>]*>\s*<img src="([^"]+)"', src)
                       or re.search(r'tgme_page_photo_image[^>]*><img src="([^"]+)"', src)
                       or re.search(r'<img src="(https://cdn[^"]+)"', src) or [None, None])[1]}


def probe(ch, out):
    r = {'channel': ch}
    try:
        if ch.startswith('+'):
            r.update(info(tg.get(f'https://t.me/{ch}').decode('utf-8', 'replace')), kind='invite')
            return r
        src = tg.get(f'https://t.me/s/{ch}').decode('utf-8', 'replace')
        r.update(info(src))
        if 'tgme_widget_message_wrap' not in src:
            r['kind'] = 'no preview'
            r.update(info(tg.get(f'https://t.me/{ch}').decode('utf-8', 'replace')))
            return r
        r['kind'] = 'public'
        posts = tg.fetch(ch, max_pages=8, since=datetime.now(timezone.utc) - timedelta(days=12))
        dates = sorted(p['date'] for p in posts.values() if p['date'])
        r['posts'], r['first'], r['last'] = len(posts), dates[0][:10], dates[-1][:10]
        r['with_photo'] = sum(bool(p['photos'] or p['thumbs']) for p in posts.values())
        cfg = boards.source(ch, 'probe')
        cars, _, review = cfg.build(posts)
        cutoff = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
        cars = [c for c in cars if c['date'] >= cutoff]
        r['cars'] = len(cars)
        r['status'] = dict(Counter(c['status'] for c in cars))
        r['market'] = sum(bool(c['market']) for c in cars)
        r['sample'] = [f"{c['make']} | {c['model']} | {c['year']} | {c['price']} | рынок {c['market']} | {c['status']} | {c['id']}" for c in cars[:12]]
        r['review'] = dict(Counter(x['why'] for x in review))
        used = {c['id'] for c in cars}
        long_ = [p for k, p in sorted(posts.items(), reverse=True) if len(p['text']) > 80]
        r['texts_ok'] = [f"[{p['id']}] " + p['text'][:500] for p in long_ if p['id'] in used][:3]
        r['texts_miss'] = [f"[{p['id']}] " + p['text'][:500] for p in long_ if p['id'] not in used][:5]
    except Exception as e:  # noqa: BLE001 - a probe reports, it does not stop
        r['error'] = f'{type(e).__name__}: {e}'[:200]
    finally:
        if r.get('avatar'):
            try:
                open(os.path.join(out, ch.strip('+') + '.jpg'), 'wb').write(tg.get(r['avatar']))
            except Exception:  # noqa: BLE001
                pass
    return r


def avatars(out, chans):
    """320 px avatar from t.me/<channel> (og:image); the t.me/s preview only has 160 px."""
    for ch in chans:
        try:
            src = tg.get(f'https://t.me/{ch}').decode('utf-8', 'replace')
            m = re.search(r'<meta property="og:image" content="([^"]+)"', src)
            if m and 'telesco.pe' in m.group(1) or m and 'cdn' in m.group(1):
                open(os.path.join(out, ch + '.jpg'), 'wb').write(tg.get(html.unescape(m.group(1))))
                print(ch, 'avatar ok', flush=True)
            else:
                print(ch, 'no avatar', m.group(1) if m else None, flush=True)
        except Exception as e:  # noqa: BLE001
            print(ch, 'avatar error', e, flush=True)
        time.sleep(1)


def main():
    out, chans = sys.argv[1], sys.argv[2:]
    os.makedirs(out, exist_ok=True)
    if chans and chans[0] == '--avatars':
        return avatars(out, chans[1:])
    res = []
    for ch in chans:
        res.append(probe(ch, out))
        print(ch, res[-1].get('kind'), res[-1].get('subs'), res[-1].get('last'), 'cars', res[-1].get('cars'), res[-1].get('error', ''), flush=True)
        time.sleep(2)
    json.dump(res, open(os.path.join(out, 'probe.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
