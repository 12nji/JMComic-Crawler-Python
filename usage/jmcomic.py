# 2026-12-17: 下载「最热门」本子直到约 1GB
# 放在 usage/ 下是为了在 workflow_download.py 执行 from jmcomic import * 时先导入本文件，
# 跑完直接 exit(0)，这样不用改上游 workflow 文件。
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
# 把 usage/ 从 sys.path 拿掉，再加载真正的 jmcomic 包
sys.path[:] = [p for p in sys.path if os.path.abspath(p or '.') != here]
sys.modules.pop('jmcomic', None)
import jmcomic as real  # noqa: E402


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
    base = os.environ.get('JM_DOWNLOAD_DIR') or os.path.abspath(os.path.join(here, '..', 'hot_download'))
    os.makedirs(base, exist_ok=True)

    option = real.JmOption.default()
    option.dir_rule.base_dir = base
    option.client.impl = 'api'
    client = option.new_jm_client()

    # 2026-12-17 主人：不要韩漫，只要国漫/日漫那种 ⇒ 只取 同人 / 单行本 / 短篇 三个分类（排除 韩漫 hanman、美漫 meiman）
    cats = ['doujin', 'single', 'short']
    rank = []
    seen = set()
    for page in range(1, 15):
        got_any = False
        for cat in cats:
            try:
                pg = client.month_ranking(page, category=cat)
            except Exception as e:
                print('RANK_ERROR cat=%s page=%s %r' % (cat, page, e), flush=True)
                continue
            items = list(getattr(pg, 'content', []) or [])
            print('RANK cat=%s page=%s count=%s' % (cat, page, len(items)), flush=True)
            if items:
                got_any = True
            for aid, info in items:
                aid = str(aid)
                if aid in seen:
                    continue
                seen.add(aid)
                rank.append(aid)
        if not got_any:
            break
        if len(rank) >= 400:
            break

    print('RANK_TOTAL %s' % len(rank), flush=True)

    albums = 0
    for aid in rank:
        cur = du(base)
        if cur >= target:
            break
        print('=== DOWNLOAD %s (have %.1f MB)' % (aid, cur / 1048576), flush=True)
        try:
            option.download_album(aid)
            albums += 1
        except Exception as e:
            print('FAIL %s %r' % (aid, e), flush=True)

    final = du(base)
    print('DONE albums=%s bytes=%s (%.1f MB)' % (albums, final, final / 1048576), flush=True)


main()
sys.exit(0)
