"""Sinh tệp GPX mẫu cho màn A4 (nhập video dashcam + GPX).

Tuyến đi qua vị trí của 6 báo cáo mẫu có ổ gà (cùng 6 ảnh máy chủ cho phép dùng công khai), 1 điểm mỗi 2 giây ở 30 km/h.
Toạ độ báo cáo là giả lập, nên tuyến cũng là giả lập.

Cách chạy (từ thư mục road_damage_project):
    python scripts/build_sample_gpx.py
"""
import json
import math
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo" / "prototype" / "assets"
reports = json.loads((ROOT / "demo" / "mock_reports.json").read_text(encoding="utf-8"))["reports"]
samples = [r for r in reports if any(d["class_name"] == "pothole" for d in r["detections"])][:6]


def dist(a, b):
    R = 6371000
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dl, dg = p2 - p1, math.radians(b[1] - a[1])
    x = math.sin(dl / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dg / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))


# Thứ tự đi: láng giềng gần nhất bắt đầu từ báo cáo đầu tiên
order = [samples[0]]
rest = samples[1:]
while rest:
    nxt = min(rest, key=lambda r: dist((order[-1]["lat"], order[-1]["lng"]), (r["lat"], r["lng"])))
    order.append(nxt)
    rest.remove(nxt)

speed, step_s = 30 / 3.6, 2
t = datetime(2026, 11, 18, 7, 30, 0)
pts = []
for a, b in zip(order, order[1:]):
    pa, pb = (a["lat"], a["lng"]), (b["lat"], b["lng"])
    n = max(1, int(dist(pa, pb) / (speed * step_s)))
    for i in range(n):
        f = i / n
        pts.append((pa[0] + (pb[0] - pa[0]) * f, pa[1] + (pb[1] - pa[1]) * f, t))
        t += timedelta(seconds=step_s)
pts.append((order[-1]["lat"], order[-1]["lng"], t))

gpx = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<gpx version="1.1" creator="Smart Road Eyes prototype (du lieu mo phong)" xmlns="http://www.topografix.com/GPX/1/1">',
       '<trk><name>Tuyến mẫu TP.HCM (mô phỏng)</name><trkseg>']
gpx += [f'<trkpt lat="{la:.6f}" lon="{lo:.6f}"><time>{tt.strftime("%Y-%m-%dT%H:%M:%S")}+07:00</time></trkpt>' for la, lo, tt in pts]
gpx += ["</trkseg></trk></gpx>"]
text = "\n".join(gpx) + "\n"
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "sample_track.gpx").write_text(text, encoding="utf-8")
(OUT / "sample_track.js").write_text("/* Sinh bởi scripts/build_sample_gpx.py. Tuyến mô phỏng. */\nwindow.SRE_SAMPLE_GPX = " + json.dumps(text, ensure_ascii=False) + ";\n", encoding="utf-8")
total = (pts[-1][2] - pts[0][2]).total_seconds()
print(f"{len(pts)} điểm · {total / 60:.1f} phút · đi qua {len(order)} vị trí mẫu")
