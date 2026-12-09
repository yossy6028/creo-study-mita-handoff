#!/usr/bin/env python3
"""3層パララックス（奥行きのある動き）の試作ページを作るスクリプト。

    python3 tools/build_parallax.py

creo-study-mita-onepage.html を読み、次を加えた creo-study-mita-parallax.html を出力する。
元のファイルは変えないので、文章の直しは onepage 側で行い、このスクリプトを再実行すればよい。

  ・トップ画面の写真を「奥（scene）・中（mid）・手前（near）」の3枚に分け、
    スクロールとマウスの動きに合わせて層ごとに違う速さで動かす
  ・「コース」と「教室」の間、「アクセス」と「お問い合わせ」の間に、同じ作りの区切り画面を入れる
  ・動きを減らす設定（prefers-reduced-motion）とタッチ端末では、マウス追従を止める

画像は assets/parallax/<名前>-scene|mid|near.webp。mid と near は透過画像。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "creo-study-mita-onepage.html"
OUT = ROOT / "creo-study-mita-parallax.html"


def layers(name, alt, near=True):
    near_tag = (f'      <img class="plx-l plx-near" data-depth="0.6" src="assets/parallax/{name}-near.webp" alt="" aria-hidden="true">\n' if near else '')
    return (
        f'<div class="plx" data-plx>\n'
        f'      <img class="plx-l plx-scene" data-depth="0.12" src="assets/parallax/{name}-scene.webp" alt="{alt}">\n'
        f'      <img class="plx-l plx-mid" data-depth="0.32" src="assets/parallax/{name}-mid.webp" alt="" aria-hidden="true">\n'
        + near_tag +
        f'    </div>'
    )


def band(name, alt, title, text, cta=None, near=True):
    btn = f'\n        <a class="btn-primary" href="{cta[1]}">{cta[0]}</a>' if cta else ''
    return f'''
  <!-- ===== 3層の区切り画面（{name}） ===== -->
  <section class="plx-band" aria-label="{title}">
    {layers(name, alt, near)}
    <div class="plx-band-veil"></div>
    <div class="plx-band-inner rv">
      <p class="plx-band-title">{title}</p>
      <p class="plx-band-text">{text}</p>{btn}
    </div>
  </section>
'''


CSS = """
  /* ===== 3層パララックス ===== */
  .plx { position: absolute; inset: 0; overflow: hidden; }
  .plx-l { position: absolute; left: -6%; top: -8%; width: 112%; height: 116%; object-fit: cover; display: block; will-change: transform; pointer-events: none; }
  .plx-scene { z-index: 0; }
  .plx-mid { z-index: 1; }
  .plx-near { z-index: 2; }
  .hero-bg.plx-host { inset: 0; }
  .hero-bg.plx-host .plx-l { transition: none; transform: none; width: 112%; height: 116%; }
  .plx-band { position: relative; height: 78svh; min-height: 460px; overflow: hidden; display: flex; align-items: center; }
  .plx-band-veil { position: absolute; inset: 0; z-index: 3; background: linear-gradient(100deg, rgba(251,248,243,.9) 0%, rgba(251,248,243,.6) 34%, rgba(251,248,243,0) 62%); }
  .plx-band-inner { position: relative; z-index: 4; max-width: 1200px; width: 100%; margin: 0 auto; padding: 0 56px; }
  .plx-band-title { font-family: var(--round); font-weight: 800; font-size: clamp(28px, 3.6vw, 46px); line-height: 1.5; margin: 0 0 16px; color: var(--ink); }
  .plx-band-text { font-size: 16px; line-height: 2; color: var(--sub); max-width: 440px; margin: 0 0 28px; }
  @media (max-width: 760px) {
    .plx-band { height: 64svh; min-height: 420px; align-items: flex-end; }
    .plx-band-veil { background: linear-gradient(0deg, rgba(251,248,243,.95) 0%, rgba(251,248,243,.7) 45%, rgba(251,248,243,0) 80%); }
    .plx-band-inner { padding: 0 20px 36px; }
    .plx-l { object-position: 74% center; }  /* スマホでは人物・机のある右側を見せる */
  }
  @media (prefers-reduced-motion: reduce) {
    .plx-l { transform: none !important; }
  }
"""

JS = """
/* 3層パララックス：スクロールとマウスに合わせて、層ごとに違う速さで動かす */
(function () {
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return;
  var fine = window.matchMedia('(pointer: fine)').matches;
  var hosts = Array.prototype.slice.call(document.querySelectorAll('[data-plx]'));
  var items = hosts.map(function (h) {
    return { host: h, layers: Array.prototype.slice.call(h.querySelectorAll('.plx-l')).map(function (img) {
      return { el: img, d: parseFloat(img.getAttribute('data-depth')) || 0 };
    }) };
  });
  var mx = 0, my = 0, tx = 0, ty = 0, ticking = false;
  var SCROLL = 0.55;  /* スクロール量に対する動きの強さ */
  var MOUSE = 26;     /* マウス追従の最大移動量(px)。手前の層ほど大きく動く */
  function frame() {
    tx += (mx - tx) * 0.08; ty += (my - ty) * 0.08;
    var vh = window.innerHeight;
    items.forEach(function (it) {
      var r = it.host.getBoundingClientRect();
      if (r.bottom < -50 || r.top > vh + 50) return;
      var c = (r.top + r.height / 2 - vh / 2);
      it.layers.forEach(function (l) {
        var y = -c * l.d * SCROLL + ty * l.d * MOUSE;
        var x = tx * l.d * MOUSE;
        l.el.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';
      });
    });
    if (Math.abs(mx - tx) > 0.002 || Math.abs(my - ty) > 0.002) requestAnimationFrame(frame); else ticking = false;
  }
  function kick() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', kick, { passive: true });
  window.addEventListener('resize', kick);
  if (fine) window.addEventListener('mousemove', function (e) {
    mx = -(e.clientX / window.innerWidth - 0.5) * 2;
    my = -(e.clientY / window.innerHeight - 0.5) * 2;
    kick();
  }, { passive: true });
  kick();
})();
"""


def main():
    html = SRC.read_text(encoding="utf-8")

    # トップ画面：1枚の写真 → 3層
    old_hero = re.search(r'<div class="hero-bg"><img src="assets/generated/hero-fullscreen-a\.jpeg" alt="([^"]*)"></div>', html)
    assert old_hero, "トップ画面の画像タグが見つかりません"
    alt = old_hero.group(1)
    html = html.replace(old_hero.group(0), '<div class="hero-bg plx-host">\n    ' + layers("hero", alt) + '\n    </div>')
    # 元の1枚用のスクロール移動は止める（3層側で動かす）
    html = html.replace("var heroBg = document.querySelector('.hero-bg');", "var heroBg = null; /* 3層パララックス側で動かす */")
    assert "var heroBg = null;" in html

    # 区切り画面1：コース → 教室
    b1 = band("band1", "机に向かって学ぶ子どもたち（イメージ）",
              "自分で考えて、自分で解く。",
              "答えを覚えるのではなく、考え方を身につける。<br>その積み重ねが、学び続ける力になります。",
              near=False)  # band1-near（鉛筆）は大きすぎたため使わない
    anchor1 = '  <!-- ===== 2. 教室 ===== -->'
    assert anchor1 in html
    html = html.replace(anchor1, b1 + anchor1, 1)

    # 区切り画面2：アクセス → お問い合わせ
    b2 = band("band2", "教室で学ぶ子どもたち（イメージ）",
              "まずは、教室の雰囲気を確かめに。",
              "無料体験では、教室の環境や雰囲気を確かめていただき、<br>お子さまに合った学び方をご提案します。",
              ("無料体験・お問い合わせ", "#contact"))
    anchor2 = '  <!-- ===== 6. お問い合わせフォーム ===== -->'
    assert anchor2 in html
    html = html.replace(anchor2, b2 + anchor2, 1)

    html = html.replace("</style>", CSS + "</style>", 1)
    idx = html.rfind("</body>")
    html = html[:idx] + "<script>" + JS + "</script>\n" + html[idx:]
    OUT.write_text(html, encoding="utf-8")
    print(f"{OUT.name} を出力しました")


if __name__ == "__main__":
    main()
