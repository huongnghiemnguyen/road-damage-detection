"""Gói prototype thành MỘT tệp HTML tự chứa (CSS, JS, dữ liệu, ảnh nhúng base64) để chia sẻ hoặc đăng.

Cách chạy (từ thư mục road_damage_project):
    python scripts/build_prototype_data.py
    python scripts/build_prototype_artifact.py <đường_dẫn_ra.html>

Tệp ra không có <!doctype>/<html>/<head>/<body> riêng, dùng được cho trang artifact claude.ai.
Mở trực tiếp bằng trình duyệt vẫn chạy được.
"""
import base64
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PT = ROOT / "demo" / "prototype"
DS = ROOT / "demo" / "design_system"
IMG = ROOT / "data" / "raw" / "images"
FONTS = "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap"
FA = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/js/all.min.js"
JS = ["core.js", "server.js", "map.js", "dashboard.js", "stats.js", "citizen.js", "main.js"]


def main(out):
    data_js = (PT / "data.js").read_text(encoding="utf-8")
    districts_js = (PT / "districts.js").read_text(encoding="utf-8") + "\n" + (PT / "assets" / "sample_track.js").read_text(encoding="utf-8")
    login_bg = "data:image/jpeg;base64," + base64.b64encode((PT / "assets" / "login_bg.jpg").read_bytes()).decode()
    names = sorted(set(re.findall(r'"image": "([^"]+)"', data_js)))
    images = {n: "data:image/jpeg;base64," + base64.b64encode((IMG / n).read_bytes()).decode() for n in names}
    css = "\n".join([
        (DS / "tokens.css").read_text(encoding="utf-8"),
        re.sub(r"^@import[^\n]*\n", "", (DS / "components" / "bundle.css").read_text(encoding="utf-8")),
        (PT / "prototype.css").read_text(encoding="utf-8"),
    ])
    scripts = "\n".join(f"<script>\n{(PT / 'js' / f).read_text(encoding='utf-8')}\n</script>" for f in JS)
    html = ("<title>Smart Road Eyes Prototype</title>\n"
            f'<link rel="stylesheet" href="{FONTS}">\n'
            f"<style>\n{css}\n</style>\n"
            '<div id="pt-app" class="pt-root"></div>\n'
            f'<script src="{FA}"></script>\n'
            f"<script>\n{data_js}\n{districts_js}\nwindow.SRE_LOGIN_BG = {json.dumps(login_bg)};\nwindow.SRE_IMAGES = {json.dumps(images)};\n</script>\n"
            f"{scripts}\n")
    Path(out).write_text(html, encoding="utf-8")
    print(f"wrote {out} · {len(names)} ảnh · {len(html) // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1])
