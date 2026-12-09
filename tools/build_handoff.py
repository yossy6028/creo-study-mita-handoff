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

def main():
    prepare_out()
    top = clean((ROOT / "creo-study-mita-onepage.html").read_text(encoding="utf-8"))
    assert 'proto-ribbon">' not in top and 'class="todo' not in top
    news = clean((ROOT / "news.html").read_text(encoding="utf-8"))
    news = news.replace('creo-study-mita-onepage.html', 'index.html')
    news = re.sub(r'<!-- このファイルは tools/build_news.py で作られる。[^\n]*-->\n', '', news)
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
  ・外部から読み込んでいるのは Google Fonts と、アクセス欄の Google マップ（埋め込み）だけです。

■ 公開後に設定していただきたいこと
  ・検索エンジン向けの canonical（正規URL）は入れていません。公開URLが決まったら、
    index.html と news.html の <head> に <link rel="canonical" href="公開URL"> を加えてください。
  ・SNS共有用の画像（og:image）は相対パスです。必要なら絶対URLに変えてください。

■ お問い合わせフォーム
  ・送信ボタンを押すと、入力内容を本文にしたメールが、閲覧者のメールソフトで
    mita@creo-study.com 宛てに作成される方式です（サーバー側の設定は不要です）。

■ 更新について
  ・文章やお知らせの更新は、制作者（吉井）が修正したファイルをお渡しします。
"""

if __name__ == "__main__":
    main()
