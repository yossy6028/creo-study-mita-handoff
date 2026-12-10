#!/usr/bin/env python3
"""既存サイトに組み込んでもらうためのファイル一式を作るスクリプト。

    python3 tools/build_handoff.py [出力先フォルダ]

出力先（既定は handoff/）に次を作る。元のファイルは変えない。
  index.html   … トップ（creo-study-mita-onepage.html から、noindex と「試作版」表示を外したもの）
  news.html    … お知らせ一覧（トップへのリンクを index.html に直し、noindex を外したもの）
  assets/      … ページが使う画像だけ
  はじめにお読みください.txt … 組み込む方への説明
（出力先には目印のファイル .build_handoff_output も作られる。渡すときは含めなくてよい）
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "handoff").resolve()
MARK = ".build_handoff_output"

def prepare_out():
    # 元ファイルのあるフォルダやその親を消さないように確かめてから作り直す
    protected = [ROOT / d for d in ("assets", "tools", ".git")]
    if OUT == ROOT or OUT in ROOT.parents or any(OUT == d or d in OUT.parents for d in protected):
        sys.exit(f"出力先に使えないフォルダです: {OUT}")
    if OUT.exists():
        if not OUT.is_dir():
            sys.exit(f"出力先がファイルです: {OUT}")
        if any(OUT.iterdir()) and not (OUT / MARK).exists():
            sys.exit(f"出力先が空でなく、このスクリプトが作ったフォルダでもありません: {OUT}")
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / MARK).write_text("tools/build_handoff.py の出力先\n", encoding="utf-8")

def clean(html):
    html = re.sub(r'<!-- 試作版のため検索エンジンに載せない。公開時にこの行を削除する -->\n<meta name="robots" content="noindex, nofollow">\n', '', html)
    html = html.replace('  <div class="proto-ribbon">試作版（確認用）</div>\n', '')
    assert 'noindex' not in html
    return html

# お知らせは、吉井側の GitHub Pages に置いた news.json を読みに行って表示する。
# 組み込み先のサーバーを触らずに、news.json の更新だけでお知らせを変えられるようにするため。
# 読み込めないとき（オフライン・GitHub停止など）は、ファイルに書き込まれたお知らせがそのまま表示される。
NEWS_URL = "https://yossy6028.github.io/creo-study-mita-handoff/news.json"

LOADER = """<script>
/* お知らせを news.json（吉井管理）から読み込んで表示する。失敗したら書き込み済みの内容のまま */
(function () {
  var MODE = "__MODE__", SRC = "__URL__", TOP_COUNT = 3;
  var COLOR = {"お知らせ": "var(--aqua)", "イベント": "var(--coral)", "休講": "var(--gold)", "講習": "var(--green)"};
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function jdate(d) { var p = d.split("-"); return +p[0] + "年" + +p[1] + "月" + +p[2] + "日"; }
  function cat(c) { var s = el("span", "news-cat", c); s.style.color = COLOR[c] || "var(--aqua)"; return s; }
  function time(d) { var t = el("time", null, jdate(d)); t.setAttribute("datetime", d); return t; }
  function ok(it) { return it && /^\\d{4}-\\d{2}-\\d{2}$/.test(it.date) && /^[A-Za-z0-9-]+$/.test(it.id) && typeof it.title === "string"; }
  fetch(SRC, {cache: "no-cache"}).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (items) {
    if (!Array.isArray(items)) return;
    items = items.filter(ok).sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
    if (MODE === "top") {
      var sec = document.getElementById("news"); if (!sec) return;
      if (!items.length) { sec.style.display = "none"; return; }
      var ul = sec.querySelector(".news-list"); if (!ul) return;
      ul.textContent = "";
      items.slice(0, TOP_COUNT).forEach(function (it) {
        var a = el("a"); a.href = "news.html#" + it.id;
        a.appendChild(time(it.date)); a.appendChild(cat(it.category || "お知らせ"));
        a.appendChild(el("span", "news-title", it.title)); a.appendChild(el("span", "news-arrow", "→"));
        var li = el("li"); li.appendChild(a); ul.appendChild(li);
      });
      sec.style.display = "";
    } else {
      var box = document.querySelector(".news-items"); if (!box) return;
      box.textContent = "";
      if (!items.length) { box.appendChild(el("p", "news-empty", "現在お知らせはありません。")); return; }
      items.forEach(function (it) {
        var art = el("article", "news-item"); art.id = it.id;
        var meta = el("div", "news-meta"); meta.appendChild(time(it.date)); meta.appendChild(cat(it.category || "お知らせ"));
        art.appendChild(meta); art.appendChild(el("h2", null, it.title));
        (Array.isArray(it.body) ? it.body : []).forEach(function (p) { art.appendChild(el("p", null, String(p))); });
        box.appendChild(art);
      });
      if (location.hash) { var t = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) t.scrollIntoView(); }
    }
  }).catch(function () {});
})();
</script>
"""

def add_loader(html, mode):
    assert html.count("</body>") == 1
    return html.replace("</body>", LOADER.replace("__MODE__", mode).replace("__URL__", NEWS_URL) + "</body>")

def main():
    prepare_out()
    top = clean((ROOT / "creo-study-mita-onepage.html").read_text(encoding="utf-8"))
    assert 'proto-ribbon">' not in top and 'class="todo' not in top
    news = clean((ROOT / "news.html").read_text(encoding="utf-8"))
    news = news.replace('creo-study-mita-onepage.html', 'index.html')
    news = re.sub(r'<!-- このファイルは tools/build_news.py で作られる。[^\n]*-->\n', '', news)
    top = add_loader(top, "top")
    news = add_loader(news, "list")
    (OUT / "index.html").write_text(top, encoding="utf-8")
    (OUT / "news.html").write_text(news, encoding="utf-8")
    used = set(re.findall(r'assets/[\w\-./]+\.(?:png|jpe?g|webp|svg)', top + news))
    for rel in sorted(used):
        dst = OUT / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)
    (OUT / "はじめにお読みください.txt").write_text(README, encoding="utf-8")
    print(f"{OUT} に index.html・news.html と画像 {len(used)} 点を出力しました")

README = """クレオスタディ三田教室ページ 組み込み用ファイル

■ 中身
  index.html   三田教室のページ（1ページ）
  news.html    お知らせ一覧ページ（index.html の「お知らせ」欄・メニューからリンク）
  assets/      ページで使う画像

■ 置き方
  ・このフォルダの中身を、フォルダ構成を変えずにサーバーの1つのフォルダ（例：/mita/）に置いてください。
    画像や news.html へのリンクはすべて相対パスなので、置き場所の名前は自由です。
  ・index.html のファイル名を変える場合は、news.html の中の「index.html」へのリンクも合わせて変えてください。
  ・文字コードは UTF-8 です。
  ・外部から読み込んでいるのは Google Fonts、アクセス欄の Google マップ（埋め込み）、
    お知らせのデータ（下の「お知らせについて」）です。

■ 公開後に設定していただきたいこと
  ・検索エンジン向けの canonical（正規URL）は入れていません。公開URLが決まったら、
    index.html と news.html の <head> に <link rel="canonical" href="公開URL"> を加えてください。
  ・SNS共有用の画像（og:image）は相対パスです。必要なら絶対URLに変えてください。

■ お問い合わせフォーム
  ・送信ボタンを押すと、入力内容を本文にしたメールが、閲覧者のメールソフトで
    mita@creo-study.com 宛てに作成される方式です（サーバー側の設定は不要です）。

■ お知らせについて
  ・お知らせ（トップの「お知らせ」欄と news.html）は、ページを開いたときに
    https://yossy6028.github.io/creo-study-mita-handoff/news.json を読み込んで表示します。
    お知らせの追加・変更は制作者（吉井）がこのデータを更新するだけで反映されるため、
    サーバー側のファイルを差し替えていただく必要はありません。
  ・読み込めなかった場合は、ファイルに書き込まれているお知らせがそのまま表示されます。

■ 更新について
  ・お知らせ以外の文章の更新は、制作者（吉井）が修正したファイルをお渡しします。
"""

if __name__ == "__main__":
    main()
