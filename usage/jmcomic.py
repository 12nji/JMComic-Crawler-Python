# 2026-12-17: 1GB 同人彩漫：原神 / 海贼王 / 王者荣耀，按最热排序，品质优先（赞/观看）
import os
import sys
from concurrent.futures import ThreadPoolExecutor

here = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or '.') != here]
sys.modules.pop('jmcomic', None)
import jmcomic as real


def du(path):
    total = 0
    for root, dirs, files in os.walk(path):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(root, fn))
            except OSError:
                pass
    return total


KWS = ['原神', '海贼王', '海賊王', 'One Piece', '王者荣耀']
COLOR_TAGS = ['全彩', '彩色', '彩漫', '彩頁', '彩页', '彩色版', '上色', 'coloring', 'color', 'full color', 'fullcolor', 'colour']
BAD_CATS = ['韓漫', '韩漫', '美漫', '3D', 'cosplay', '英文站']


def is_color(album):
    tags = [str(t) for t in (getattr(album, 'tags', None) or [])]
    txt = ' '.join([str(getattr(album, 'name', '') or ''), str(getattr(album, 'description', '') or ''), ' '.join(tags)]).lower()
    return any(w.lower() in txt for w in COLOR_TAGS)


def cp_ok(cat_title):
    """同人文：只要 同人 分类"""
    t = str(cat_title or '')
    if not t:
        return False
    return '同人' in t


def num(s):
    try:
        return float(str(s).replace(',', '').strip() or 0)
    except Exception:
        return 0.0


def main():
    target = int(os.environ.get('TARGET_MB', '1000')) * 1024 * 1024
    base = os.environ.get('JM_DOWNLOAD_DIR') or os.path.abspath(os.path.join(here, '..', 'hot_download'))
    os.makedirs(base, exist_ok=True)

    option = real.JmOption.default()
    option.dir_rule.base_dir = base
    option.client.impl = 'api'
    client = option.new_jm_client()

    cand = []
    seen = set()
    for kw in KWS:
        for page in range(1, 6):
            for fn, label in ((client.search_site, 'site'), (client.search_tag, 'tag')):
                try:
                    pg = fn(kw, page=page, order_by='mv', time='a')
                except Exception as e:
                    print('SEARCH_ERR kw=%s %s page=%s %r' % (kw, label, page, e), flush=True)
                    continue
                items = list(getattr(pg, 'content', []) or [])
                print('SEARCH kw=%s %s page=%s n=%s' % (kw, label, page, len(items)), flush=True)
                for aid, info in items:
                    aid = str(aid)
                    if aid in seen:
                        continue
                    seen.add(aid)
                    cat = ''
                    if isinstance(info, dict):
                        c = info.get('category') or info.get('category_sub') or {}
                        if isinstance(c, dict):
                            cat = str(c.get('title') or '')
                    cand.append((aid, cat, kw))
                if len(items) == 0:
                    break
    print('CAND_TOTAL', len(cand), flush=True)

    def one(item):
        aid, cat, kw = item
        if not cp_ok(cat):
            return None
        try:
            album = client.get_album_detail(aid)
        except Exception as e:
            print('DETAIL_ERR %s %r' % (aid, e), flush=True)
            return None
        eps = list(getattr(album, 'episode_list', None) or [])
        if len(eps) != 1:
            return None
        if not is_color(album):
            return None
        nm = str(getattr(album, 'name', '') or '')
        views = num(getattr(album, 'views', 0))
        likes = num(getattr(album, 'likes', 0))
        return (views, likes, kw, aid, nm, cat, str(getattr(album, 'page_count', '') or ''))

    picks = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(one, cand):
            if r:
                picks.append(r)
    picks.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print('CHOSEN', len(picks), flush=True)
    for p in picks[:30]:
        print('TOP views=%.0f likes=%.0f kw=%s aid=%s %s' % (p[0], p[1], p[2], p[3], p[4][:50]), flush=True)

    # 各游戏轮流取，保证都有
    bykw = {}
    for p in picks:
        bykw.setdefault(p[2], []).append(p)
    ordered = []
    while any(bykw.values()):
        for kw in KWS:
            lst = bykw.get(kw) or []
            if lst:
                ordered.append(lst.pop(0))
    print('ORDERED', len(ordered), flush=True)

    albums = 0
    for views, likes, kw, aid, nm, cat, pages in ordered:
        cur = du(base)
        if cur >= target:
            break
        print('=== DOWNLOAD %s %s (views=%.0f likes=%.0f have %.1f MB)' % (aid, nm[:50], views, likes, cur / 1048576), flush=True)
        try:
            option.download_album(aid)
            albums += 1
        except Exception as e:
            print('FAIL %s %r' % (aid, e), flush=True)

    final = du(base)
    print('DONE albums=%s bytes=%s (%.1f MB)' % (albums, final, final / 1048576), flush=True)


main()
sys.exit(0)
