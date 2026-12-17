# 2026-12-17: 下载「热门」类：异世界 / deepseek娘化 / 修仙玄幻 / NTR / 催眠 / 多人
# 要求：不要连载（一章就结束 = episode_list 只有 1 章）、要彩漫（tag 含 全彩/彩色/彩漫/color）、日漫国漫（同人/单行本/短篇）
import os
import sys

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


KWS = ['异世界', 'deepseek', 'deepseek娘', '娘化', '修仙', '玄幻', 'ntr', 'NTR', '催眠', '多人', '深度求索']
COLOR_TAGS = ['全彩', '彩色', '彩漫', '彩頁', '彩页', '彩色版', '上色', 'coloring', 'color', 'full color', 'fullcolor', 'colour']
BAD_CATS = ['韓漫', '韩漫', '美漫', '3D', 'cosplay', '英文站']


def is_color(album):
    tags = [str(t) for t in (getattr(album, 'tags', None) or [])]
    txt = ' '.join([str(getattr(album, 'name', '') or ''), str(getattr(album, 'description', '') or ''), ' '.join(tags)]).lower()
    if any(w.lower() in txt for w in COLOR_TAGS):
        return True
    return False


def cat_ok(cat_title):
    if not cat_title:
        return True
    t = str(cat_title)
    if any(b.lower() in t.lower() for b in BAD_CATS):
        return False
    return True


def main():
    target = int(os.environ.get('TARGET_MB', '2000')) * 1024 * 1024
    base = os.environ.get('JM_DOWNLOAD_DIR') or os.path.abspath(os.path.join(here, '..', 'hot_download'))
    os.makedirs(base, exist_ok=True)

    option = real.JmOption.default()
    option.dir_rule.base_dir = base
    option.client.impl = 'api'
    client = option.new_jm_client()

    cand = {}
    seen = set()
    for kw in KWS:
        for page in range(1, 4):
            for fn, label in ((client.search_site, 'site'), (client.search_tag, 'tag')):
                try:
                    pg = fn(kw, page=page, order_by='mv', time='a')
                except Exception as e:
                    print('SEARCH_ERR kw=%s %s page=%s %r' % (kw, label, page, e), flush=True)
                    continue
                items = list(getattr(pg, 'content', []) or [])
                print('SEARCH kw=%s %s page=%s n=%s' % (kw, label, page, len(items)), flush=True)
                if not items:
                    break
                for aid, info in items:
                    aid = str(aid)
                    if aid in seen:
                        continue
                    seen.add(aid)
                    cand[aid] = (kw, info)
        if len(cand) >= 400:
            break
    print('CAND_TOTAL', len(cand), flush=True)

    chosen = []
    for aid, (kw, info) in cand.items():
        cat = ''
        if isinstance(info, dict):
            c = info.get('category') or info.get('category_sub') or {}
            if isinstance(c, dict):
                cat = str(c.get('title') or '')
        if not cat_ok(cat):
            print('SKIP cat=%s aid=%s' % (cat, aid), flush=True)
            continue
        try:
            album = client.get_album_detail(aid)
        except Exception as e:
            print('DETAIL_ERR %s %r' % (aid, e), flush=True)
            continue
        eps = list(getattr(album, 'episode_list', None) or [])
        if len(eps) != 1:
            print('SKIP multi-ep=%d %s %s' % (len(eps), aid, str(getattr(album, 'name', ''))[:50]), flush=True)
            continue
        if not is_color(album):
            print('SKIP not-color %s %s tags=%s' % (aid, str(getattr(album, 'name', ''))[:50], str(getattr(album, 'tags', ''))[:100]), flush=True)
            continue
        chosen.append((aid, getattr(album, 'name', '') or '', str(getattr(album, 'page_count', '')), cat, kw))
        print('PICK %s | %s | pages=%s | cat=%s | kw=%s | tags=%s' % (
            aid, str(getattr(album, 'name', ''))[:60], getattr(album, 'page_count', ''), cat, kw,
            ','.join(str(t) for t in (getattr(album, 'tags', None) or []))[:120]), flush=True)

    print('CHOSEN', len(chosen), flush=True)

    albums = 0
    for aid, nm, pages, cat, kw in chosen:
        cur = du(base)
        if cur >= target:
            break
        print('=== DOWNLOAD %s %s (have %.1f MB)' % (aid, nm[:50], cur / 1048576), flush=True)
        try:
            option.download_album(aid)
            albums += 1
        except Exception as e:
            print('FAIL %s %r' % (aid, e), flush=True)

    final = du(base)
    print('DONE albums=%s bytes=%s (%.1f MB)' % (albums, final, final / 1048576), flush=True)


main()
sys.exit(0)
