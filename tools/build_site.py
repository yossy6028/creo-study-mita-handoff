#!/usr/bin/env python3
"""本番公開用のファイル一式を dist/ に作る（Cloudflare Pages のビルドで実行）。

- creo-study-mita-onepage.html を index.html として出す
- news.html があれば一緒に出し、トップへのリンクを "/" に直す
- 検索よけ（noindex）を外し、canonical と og:url を本番ドメインで入れる
- A/B/C比較案・README・tools は出さない
- 旧ファイル名へのアクセスは _redirects でトップへ転送する

リポジトリ内の元ファイルは変更しない（GitHub Pages の確認用は noindex のまま）。
"""
import os
import re
import shutil
import sys

SITE = os.environ.get("SITE_URL", "https://creo-study-mita.com").rstrip("/")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")

ONEPAGE = "creo-study-mita-onepage.html"
# (元ファイル, 出力名, 本番URLのパス)  ※Cloudflare Pages は .html を省いたURLで配信する
PAGES = [(ONEPAGE, "index.html", "/"), ("news.html", "news.html", "/news")]
STATIC = ["assets", "llms.txt"]

ROBOTS_RE = re.compile(r'\s*<meta\s+name="robots"\s+content="noindex[^"]*"\s*/?>', re.I)


def transform(html, path):
    url = SITE + path
    html, n = ROBOTS_RE.subn("", html)
    if n == 0:
        print(f"  注意: noindex が見つかりませんでした ({path})")
    # トップへのリンクを本番の形に
    html = html.replace(f'href="{ONEPAGE}#', 'href="/#')
    html = html.replace(f'href="{ONEPAGE}"', 'href="/"')
    # og:image を絶対URLに
    html = re.sub(r'(<meta property="og:image" content=")(?!https?://)/?', r"\g<1>" + SITE + "/", html)
    head_add = []
    if 'rel="canonical"' not in html:
        head_add.append(f'<link rel="canonical" href="{url}">')
    if 'property="og:url"' not in html:
        head_add.append(f'<meta property="og:url" content="{url}">')
    if head_add:
        html = html.replace("</head>", "\n".join(head_add) + "\n</head>", 1)
    return html


def main():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    urls = []
    for src, out, path in PAGES:
        p = os.path.join(ROOT, src)
        if not os.path.exists(p):
            if src == ONEPAGE:
                sys.exit(f"{src} がありません")
            continue
        with open(p, encoding="utf-8") as f:
            html = transform(f.read(), path)
        with open(os.path.join(DIST, out), "w", encoding="utf-8") as f:
            f.write(html)
        urls.append(SITE + path)
        print(f"  {src} -> dist/{out}")
    for name in STATIC:
        p = os.path.join(ROOT, name)
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(DIST, name))
        elif os.path.exists(p):
            shutil.copy2(p, DIST)
    with open(os.path.join(DIST, "_redirects"), "w") as f:
        f.write(f"/{ONEPAGE} / 301\n/{ONEPAGE[:-5]} / 301\n")
    with open(os.path.join(DIST, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    with open(os.path.join(DIST, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            f.write(f"  <url><loc>{u}</loc></url>\n")
        f.write("</urlset>\n")
    print(f"dist/ を作成しました（{SITE}）")


if __name__ == "__main__":
    main()
