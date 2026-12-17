import os
import sys

from jmcomic import JmOption


def du(path):
    total = 0
    for root, dirs, files in os.walk(path):
        for fn in files:
            try:
                total += os.path.getsize(os.path.join(root, fn))
            except OSError:
                pass
    return total


def main():
    target = int(os.environ.get('TARGET_MB', '1000')) * 1024 * 1024
    base = os.path.abspath('hot_download')
    os.makedirs(base, exist_ok=True)

    option = JmOption.default()
    option.dir_rule.base_dir = base
    option.client.impl = 'api'
    client = option.new_jm_client()

    # 月排行（按观看数），多页取最热的本子
    rank = []
    seen = set()
    for page in range(1, 9):
        try:
            pg = client.month_ranking(page)
        except Exception as e:
            print('RANK_ERROR page=%s %r' % (page, e), flush=True)
            break
        items = list(getattr(pg, 'content', []) or [])
        print('RANK page=%s count=%s' % (page, len(items)), flush=True)
        if not items:
            break
        for aid, info in items:
            aid = str(aid)
            if aid in seen:
                continue
            seen.add(aid)
            name = ''
            try:
                name = str((info or {}).get('name', '') or '')
            except Exception:
                pass
            rank.append((aid, name))
        if len(rank) >= 150:
            break

    print('RANK_TOTAL %s' % len(rank), flush=True)

    albums = 0
    for aid, name in rank:
        cur = du(base)
        if cur >= target:
            break
        print('=== DOWNLOAD %s %s (have %.1f MB)' % (aid, name[:40], cur / 1048576), flush=True)
        try:
            option.download_album(aid)
            albums += 1
        except Exception as e:
            print('FAIL %s %r' % (aid, e), flush=True)

    final = du(base)
    print('DONE albums=%s bytes=%s (%.1f MB)' % (albums, final, final / 1048576), flush=True)


if __name__ == '__main__':
    main()
