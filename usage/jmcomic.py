# 2026-12-17: 玄幻修仙 + AI同人娘 类型，单独下载约 500MB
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


def main():
    target = int(os.environ.get('TARGET_MB', '500')) * 1024 * 1024
    base = os.environ.get('JM_DOWNLOAD_DIR') or os.path.abspath(os.path.join(here, '..', 'hot_download'))
    os.makedirs(base, exist_ok=True)

    option = real.JmOption.default()
    option.dir_rule.base_dir = base
    option.client.impl = 'api'
    client = option.new_jm_client()

    kws = ['玄幻', '修仙', 'AI同人', 'AI', '仙侠', '修真']
    rank = []
    seen = set()
    for page in range(1, 7):
        got = False
        for kw in kws:
            try:
                pg = client.search_site(kw, page=page, order_by='mv', time='a')
            except Exception as e:
                print('SEARCH_ERROR kw=%s page=%s %r' % (kw, page, e), flush=True)
                continue
            items = list(getattr(pg, 'content', []) or [])
            print('SEARCH kw=%s page=%s count=%s' % (kw, page, len(items)), flush=True)
            if items:
                got = True
            for aid, info in items:
                aid = str(aid)
                if aid in seen:
                    continue
                seen.add(aid)
                try:
                    nm = str((info or {}).get('name', '') or '')
                except Exception:
                    nm = ''
                rank.append((aid, nm))
        if not got:
            break
        if len(rank) >= 300:
            break

    print('SEARCH_TOTAL %s' % len(rank), flush=True)

    albums = 0
    for aid, nm in rank:
        cur = du(base)
        if cur >= target:
            break
        print('=== DOWNLOAD %s %s (have %.1f MB)' % (aid, nm[:40], cur / 1048576), flush=True)
        try:
            option.download_album(aid)
            albums += 1
        except Exception as e:
            print('FAIL %s %r' % (aid, e), flush=True)

    final = du(base)
    print('DONE albums=%s bytes=%s (%.1f MB)' % (albums, final, final / 1048576), flush=True)


main()
sys.exit(0)
