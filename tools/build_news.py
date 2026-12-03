#!/usr/bin/env python3
"""お知らせを更新するスクリプト。

news.json を書き換えたあと、リポジトリのルートで
    python3 tools/build_news.py
を実行すると、次の2か所が作り直される。
  - news.html（お知らせ一覧ページ。全件を新しい順に表示）
  - creo-study-mita-onepage.html の「お知らせ」欄（新しい順に3件。0件なら欄ごと非表示）

news.json の1件の形：
  {"id": "英数字とハイフン", "date": "YYYY-MM-DD", "category": "お知らせ",
   "title": "見出し", "body": ["段落1", "段落2"]}
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOP = ROOT / "creo-study-mita-onepage.html"
NEWS_PAGE = ROOT / "news.html"
TOP_COUNT = 3
CAT_COLOR = {"お知らせ": "var(--aqua)", "イベント": "var(--coral)", "休講": "var(--gold)", "講習": "var(--green)"}

def esc(s): return html.escape(s, quote=True)

def jdate(d):
    y, m, dd = d.split("-")
    return f"{int(y)}年{int(m)}月{int(dd)}日"

def load():
    items = json.loads((ROOT / "news.json").read_text(encoding="utf-8"))
    for it in items:
        for k in ("id", "date", "title", "body"):
            if k not in it: sys.exit(f"news.json: {k} がない項目があります: {it}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", it["date"]): sys.exit(f"日付の形が違います: {it['date']}")
        if not re.fullmatch(r"[A-Za-z0-9-]+", it["id"]): sys.exit(f"id は英数字とハイフンのみ: {it['id']}")
        it.setdefault("category", "お知らせ")
    ids = [it["id"] for it in items]
    if len(ids) != len(set(ids)): sys.exit("news.json: id が重複しています")
    return sorted(items, key=lambda x: x["date"], reverse=True)

def cat(c): return f'<span class="news-cat" style="color:{CAT_COLOR.get(c, "var(--aqua)")}">{esc(c)}</span>'

def top_block(items):
    if not items:
        return "  <!-- お知らせが0件のため非表示 -->\n"
    rows = "\n".join(
        f'        <li><a href="news.html#{esc(it["id"])}"><time datetime="{it["date"]}">{jdate(it["date"])}</time>{cat(it["category"])}<span class="news-title">{esc(it["title"])}</span><span class="news-arrow">→</span></a></li>'
        for it in items[:TOP_COUNT])
    return f'''  <section id="news" class="section news-top">
    <div class="wrap news-wrap rv">
      <div class="news-head">
        <h2>お知らせ</h2>
        <a class="news-more" href="news.html">一覧を見る →</a>
      </div>
      <ul class="news-list">
{rows}
      </ul>
    </div>
  </section>
'''

def news_page(items):
    arts = "\n".join(
        f'''      <article class="news-item" id="{esc(it["id"])}">
        <div class="news-meta"><time datetime="{it["date"]}">{jdate(it["date"])}</time>{cat(it["category"])}</div>
        <h2>{esc(it["title"])}</h2>
''' + "\n".join(f"        <p>{esc(p)}</p>" for p in it["body"]) + "\n      </article>"
        for it in items) or '      <p class="news-empty">現在お知らせはありません。</p>'
    tpl = (ROOT / "tools" / "news_template.html").read_text(encoding="utf-8")
    latest = items[0]["date"] if items else ""
    return tpl.replace("{{ARTICLES}}", arts).replace("{{DATE_MODIFIED}}", latest)

def main():
    items = load()
    top = TOP.read_text(encoding="utf-8")
    pat = re.compile(r"(  <!-- NEWS:START[^\n]*-->\n).*?(  <!-- NEWS:END -->)", re.S)
    if not pat.search(top): sys.exit("トップページに NEWS:START / NEWS:END の目印がありません")
    top = pat.sub(lambda m: m.group(1) + top_block(items) + m.group(2), top)
    TOP.write_text(top, encoding="utf-8")
    NEWS_PAGE.write_text(news_page(items), encoding="utf-8")
    print(f"お知らせ {len(items)} 件で news.html とトップページを更新しました")

if __name__ == "__main__":
    main()
