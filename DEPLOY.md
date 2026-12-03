# 本番公開（Cloudflare Pages）

本番ドメイン: https://creo-study-mita.com

## 仕組み
- Cloudflare Pages をこのリポジトリの `main` ブランチにつなぎ、マージのたびに自動で本番へ反映する。
- ビルドで `tools/build_site.py` を実行し、`dist/` に公開用のファイルだけを作る。
  - `creo-study-mita-onepage.html` → `index.html`、`news.html` はそのまま（URLは `/news`）
  - 検索よけ（noindex）を外し、canonical・og:url・robots.txt・sitemap.xml を本番ドメインで入れる
  - A/B/C比較案・README・tools は公開しない
- リポジトリ内の元ファイルは noindex のままなので、GitHub Pages の確認用URLは検索に出ない。

## Cloudflare Pages の設定値
| 項目 | 値 |
|---|---|
| 本番ブランチ | `main` |
| フレームワーク | なし（None） |
| ビルドコマンド | `python3 tools/build_site.py` |
| ビルド出力ディレクトリ | `dist` |

カスタムドメインは Pages プロジェクトの「カスタムドメイン」で `creo-study-mita.com` と `www.creo-study-mita.com` を追加する。

## 手元で確認
```
python3 tools/build_site.py
python3 -m http.server -d dist 8000
```
