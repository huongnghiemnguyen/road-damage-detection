"""Dựng trang tài liệu design system Smart Road Eyes.

Cách chạy (từ thư mục road_damage_project):
    python scripts/ds_docs/build.py
    python scripts/ds_docs/build.py --artifact <đường_dẫn_ra.html>   # bản một tệp, nhúng CSS và ảnh

Đầu vào: demo/design_system/tokens.json, tokens.css, components/bundle.css, docs.css
Đầu ra:  demo/design_system/docs.html
"""
import base64
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402
import foundation, components, patterns  # noqa: E402,E401

ROOT = HERE.parents[1]
DS = ROOT / "demo" / "design_system"
IMG_PATH = ROOT / "data" / "raw" / "images" / "vlcsnap-2025-02-18-17h02m23s142.jpg"
GROUP_ORDER = ["Bắt đầu", "Foundation", "Components", "Thành phần nghiệp vụ", "Patterns", "Sản phẩm"]
FONTS = "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap"
FA = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/js/all.min.js"

JS = r"""
(function () {
  var root = document.documentElement;
  var KEY = 'sre-ds-theme';
  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function setTheme(t, save) {
    root.setAttribute('data-theme', t);
    document.querySelectorAll('[data-theme-btn]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.themeBtn === t)); });
    if (save) { try { localStorage.setItem(KEY, t); } catch (e) {} }
  }
  var initial = stored() || root.getAttribute('data-theme') ||
    (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  setTheme(initial, false);
  document.querySelectorAll('[data-theme-btn]').forEach(function (b) { b.addEventListener('click', function () { setTheme(b.dataset.themeBtn, true); }); });

  document.querySelectorAll('.doc-preview').forEach(function (p) {
    var btns = p.querySelectorAll('[data-pt]');
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        p.querySelectorAll('.doc-stage').forEach(function (s) { if (b.dataset.pt) s.setAttribute('data-theme', b.dataset.pt); else s.removeAttribute('data-theme'); });
        btns.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      });
    });
  });

  document.querySelectorAll('.doc-code__copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var txt = b.parentElement.querySelector('code').textContent;
      function done(ok) { b.textContent = ok ? 'Đã chép' : 'Bôi đen để chép'; setTimeout(function () { b.textContent = 'Sao chép'; }, 1600); }
      try { navigator.clipboard.writeText(txt).then(function () { done(true); }, function () { sel(); }); } catch (e) { sel(); }
      function sel() { var r = document.createRange(); r.selectNodeContents(b.parentElement.querySelector('code')); var s = getSelection(); s.removeAllRanges(); s.addRange(r); done(false); }
    });
  });

  var side = document.querySelector('.doc-side');
  var menuBtn = document.querySelector('.doc-menu-btn');
  if (menuBtn) menuBtn.addEventListener('click', function () { var o = side.classList.toggle('is-open'); menuBtn.setAttribute('aria-expanded', String(o)); });
  side.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { side.classList.remove('is-open'); menuBtn && menuBtn.setAttribute('aria-expanded', 'false'); }); });

  var toc = document.querySelector('.doc-toc__list');
  var current = null;
  function activate(id) {
    if (id === current) return; current = id;
    side.querySelectorAll('a').forEach(function (a) { a.setAttribute('aria-current', String(a.getAttribute('href') === '#' + id)); });
    var sec = document.getElementById(id); if (!sec || !toc) return;
    toc.innerHTML = '';
    sec.querySelectorAll('h3[id]').forEach(function (h) { var a = document.createElement('a'); a.href = '#' + h.id; a.textContent = h.textContent; toc.appendChild(a); });
  }
  var secs = Array.prototype.slice.call(document.querySelectorAll('.doc-sec'));
  function onScroll() {
    var y = window.scrollY + 120, id = secs[0].id;
    for (var i = 0; i < secs.length; i++) { if (secs[i].offsetTop <= y) id = secs[i].id; else break; }
    activate(id);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
})();
"""


def build_body():
    tokens = json.loads((DS / "tokens.json").read_text(encoding="utf-8"))
    fails = foundation.build(tokens)
    components.build()
    patterns.build(fails)
    secs = sorted(lib.SECTIONS, key=lambda s: GROUP_ORDER.index(s[0]))
    n_comp = sum(1 for s in secs if s[0] in ("Components", "Thành phần nghiệp vụ"))

    nav, last = [], None
    for g, sid, title, _, _ in secs:
        if g != last:
            nav.append(f'<div class="doc-side__group">{g}</div>')
            last = g
        nav.append(f'<a href="#{sid}">{title}</a>')
    content = "".join(f'<section class="doc-sec" id="{sid}">{body}</section>' for _, sid, _, body, _ in secs)
    content = content.replace("28 thành phần", f"{n_comp} thành phần")

    body = f'''
<header class="doc-header">
  <button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-btn--sm doc-menu-btn" aria-label="Mở mục lục" aria-expanded="false">{lib.ic("bars")}</button>
  <a class="doc-header__brand" href="#overview"><span class="rd-brand__mark">{lib.ic("road")}</span>Smart Road Eyes</a>
  <span class="doc-header__ver">Design System v1.2</span>
  <span class="doc-header__spacer"></span>
  <span class="doc-header__hide-sm">{lib.SIM}</span>
  <div class="rd-seg" role="group" aria-label="Chế độ màu">
    <button type="button" data-theme-btn="light" aria-pressed="true">{lib.ic("sun")}Sáng</button>
    <button type="button" data-theme-btn="dark" aria-pressed="false">{lib.ic("moon")}Tối</button>
  </div>
</header>
<div class="doc-layout">
  <nav class="doc-side" aria-label="Mục lục tài liệu">{"".join(nav)}</nav>
  <main class="doc-main"><div class="doc-content">{content}</div></main>
  <aside class="doc-toc" aria-label="Trên trang này"><div class="doc-toc__title">Trên trang này</div><div class="doc-toc__list"></div></aside>
</div>'''
    return body, fails, n_comp, len(secs)


def main():
    body, fails, n_comp, n_secs = build_body()
    head_common = ('<title>Smart Road Eyes Design System</title>\n'
                   '<meta name="description" content="Tài liệu design system: foundation, components, patterns cho Citizen App và Dashboard/CMS.">\n'
                   f'<link rel="stylesheet" href="{FONTS}">\n')

    if "--artifact" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--artifact") + 1])
        css = "\n".join([
            (DS / "tokens.css").read_text(encoding="utf-8"),
            re.sub(r"^@import[^\n]*\n", "", (DS / "components" / "bundle.css").read_text(encoding="utf-8")),
            (DS / "docs.css").read_text(encoding="utf-8"),
        ])
        img = "data:image/jpeg;base64," + base64.b64encode(IMG_PATH.read_bytes()).decode()
        html = (head_common.replace("<title>", '<meta name="claude:viewport-fit-sides" content="cover">\n<title>', 1)
                + f"<style>\n{css}\n</style>\n<script>(function(){{try{{var t=localStorage.getItem('sre-ds-theme');}}catch(e){{}}var r=document.documentElement;if(t)r.setAttribute('data-theme',t);else if(!r.getAttribute('data-theme')&&window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)r.setAttribute('data-theme','dark');}})();</script>\n"
                + body.replace(lib.IMG, img) + f'\n<script src="{FA}"></script>\n<script>{JS}</script>\n')
    else:
        out = DS / "docs.html"
        img = "../prototype/assets/images/" + IMG_PATH.name
        html = ('<!doctype html>\n<html lang="vi" data-theme="light">\n<head>\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + head_common +
                '<link rel="stylesheet" href="tokens.css">\n<link rel="stylesheet" href="components/bundle.css">\n<link rel="stylesheet" href="docs.css">\n'
                "<!-- Sinh tự động bởi scripts/ds_docs/build.py. Không sửa tay. -->\n</head>\n<body>"
                + body.replace(lib.IMG, img) + f'\n<script src="{FA}"></script>\n<script>{JS}</script>\n</body>\n</html>\n')
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} · {n_secs} mục · {n_comp} thành phần · {len(html) // 1024} KB")
    for f in fails:
        print("  CONTRAST FAIL:", f)


if __name__ == "__main__":
    main()
