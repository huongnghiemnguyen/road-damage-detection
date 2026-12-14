"""Sinh demo/prototype/data.js từ demo/mock_reports.json và configs/*.yaml.

Trình duyệt mở file:// không đọc được JSON bằng fetch, nên dữ liệu được gói vào một tệp JS.
Đường dẫn ảnh trong JSON (images/...) được ánh xạ sang data/raw/images/.

Cách chạy (từ thư mục road_damage_project):
    python scripts/build_prototype_data.py
"""
import json
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
mock = json.loads((ROOT / "demo" / "mock_reports.json").read_text(encoding="utf-8"))
decision = yaml.safe_load((ROOT / "configs" / "decision.yaml").read_text(encoding="utf-8"))
severity = yaml.safe_load((ROOT / "configs" / "severity.yaml").read_text(encoding="utf-8"))

missing = []
# data/raw/ không đưa lên git, nên chép riêng các ảnh prototype dùng vào assets/images/
# để bản mở từ tệp hoặc trên GitHub Pages vẫn có ảnh.
img_dst = ROOT / "demo" / "prototype" / "assets" / "images"
img_dst.mkdir(parents=True, exist_ok=True)
for r in mock["reports"]:
    name = Path(r["image_url"]).name
    src = ROOT / "data" / "raw" / "images" / name
    if not src.exists():
        missing.append(name)
    elif not (img_dst / name).exists():
        shutil.copy2(src, img_dst / name)
    r["image"] = name  # tên tệp; giao diện tự ghép đường dẫn

out = {
    "reports": mock["reports"],
    "config": {
        "accept": decision["confidence"]["accept"],
        "review": decision["confidence"]["review"],
        "min_sightings": decision["alert"]["min_sightings"],
        "radius_m": 15,
        "thresholds": severity["thresholds_area_ratio"],
        "weights": severity["class_weights"],
    },
}
dst = ROOT / "demo" / "prototype" / "data.js"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text("/* Sinh tự động bởi scripts/build_prototype_data.py. Dữ liệu mô phỏng. */\n"
               "window.SRE_DATA = " + json.dumps(out, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"wrote {dst} · {len(out['reports'])} báo cáo · thiếu ảnh: {missing or 'không'}")
