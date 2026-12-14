"""Lọc ranh giới 22 quận/huyện TP.HCM (trước 01/07/2025) từ geoBoundaries và sinh demo/prototype/districts.js.

Nguồn: geoBoundaries gbOpen VNM ADM2 (OCHA ROAP, Government of Viet Nam), năm 2020, CC BY 3.0 IGO.
Dữ liệu năm 2020 còn Quận 2, Quận 9, quận Thủ Đức; script gộp ba quận này thành TP Thủ Đức (thành lập 01/2021).
Đường ranh nội bộ giữa ba quận cũ được loại bằng cách bỏ các cạnh dùng chung.

Cách chạy (từ thư mục road_damage_project):
    python scripts/build_districts.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "external" / "geoboundaries_vnm_adm2" / "geoBoundaries-VNM-ADM2_simplified.geojson"
DST = ROOT / "demo" / "prototype" / "districts.js"

NAMES = {  # shapeName (không dấu) -> (tên hiển thị, loại)
    "Quan 1": ("Quận 1", "quan"), "Quan 3": ("Quận 3", "quan"), "Quan 4": ("Quận 4", "quan"), "Quan 5": ("Quận 5", "quan"),
    "Quan 6": ("Quận 6", "quan"), "Quan 7": ("Quận 7", "quan"), "Quan 8": ("Quận 8", "quan"), "Quan 10": ("Quận 10", "quan"),
    "Quan 11": ("Quận 11", "quan"), "Quan 12": ("Quận 12", "quan"), "Binh Tan": ("Bình Tân", "quan"), "Binh Thanh": ("Bình Thạnh", "quan"),
    "Go Vap": ("Gò Vấp", "quan"), "Phu Nhuan": ("Phú Nhuận", "quan"), "Tan Binh": ("Tân Bình", "quan"), "Tan Phu": ("Tân Phú", "quan"),
    "Quan 2": ("TP Thủ Đức", "tp"), "Quan 9": ("TP Thủ Đức", "tp"), "Thu Duc": ("TP Thủ Đức", "tp"),
    "Binh Chanh": ("Bình Chánh", "huyen"), "Can Gio": ("Cần Giờ", "huyen"), "Cu Chi": ("Củ Chi", "huyen"),
    "Hoc Mon": ("Hóc Môn", "huyen"), "Nha Be": ("Nhà Bè", "huyen"),
}
BBOX = (106.3, 10.3, 107.1, 11.2)  # loại các huyện trùng tên ở tỉnh khác


def polys(geom):
    return [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]


def inside_bbox(geom):
    pts = [p for poly in polys(geom) for ring in poly for p in ring]
    return min(p[0] for p in pts) > BBOX[0] and max(p[0] for p in pts) < BBOX[2] and min(p[1] for p in pts) > BBOX[1] and max(p[1] for p in pts) < BBOX[3]


def rnd(p):
    return [round(p[0], 5), round(p[1], 5)]


def ring_area(r):
    return sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1)) / 2


def centroid(r):
    a = ring_area(r) or 1e-12
    cx = sum((r[i][0] + r[i + 1][0]) * (r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1]) for i in range(len(r) - 1)) / (6 * a)
    cy = sum((r[i][1] + r[i + 1][1]) * (r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1]) for i in range(len(r) - 1)) / (6 * a)
    return [round(cx, 5), round(cy, 5)]


def outline(poly_list):
    """Các cạnh không dùng chung giữa các đa giác (đường bao ngoài sau khi gộp)."""
    count = {}
    for poly in poly_list:
        for ring in poly:
            for a, b in zip(ring, ring[1:]):
                k = tuple(sorted([tuple(a), tuple(b)]))
                count[k] = count.get(k, 0) + 1
    return [[list(k[0]), list(k[1])] for k, n in count.items() if n == 1]


def main():
    src = json.loads(SRC.read_text(encoding="utf-8"))
    groups = {}
    for f in src["features"]:
        n = f["properties"]["shapeName"]
        if n in NAMES and inside_bbox(f["geometry"]):
            name, kind = NAMES[n]
            g = groups.setdefault(name, {"kind": kind, "polys": []})
            g["polys"] += [[[rnd(p) for p in ring] for ring in poly] for poly in polys(f["geometry"])]
    feats = []
    for name, g in groups.items():
        biggest = max(g["polys"], key=lambda p: abs(ring_area(p[0])))
        props = {"name": name, "kind": g["kind"], "center": centroid(biggest[0])}
        if len(g["polys"]) > 1 and name == "TP Thủ Đức":
            props["outline"] = outline(g["polys"])
        feats.append({"type": "Feature", "properties": props, "geometry": {"type": "MultiPolygon", "coordinates": g["polys"]}})
    feats.sort(key=lambda f: f["properties"]["name"])
    out = {"type": "FeatureCollection", "source": "geoBoundaries gbOpen VNM ADM2 (2020), CC BY 3.0 IGO; gộp Quận 2, 9, Thủ Đức thành TP Thủ Đức", "features": feats}
    DST.write_text("/* Sinh tự động bởi scripts/build_districts.py. Ranh giới 22 quận/huyện TP.HCM trước 01/07/2025. */\n"
                   "window.SRE_DISTRICTS = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"wrote {DST} · {len(feats)} đơn vị · {DST.stat().st_size // 1024} KB")
    missing = sorted(set(v[0] for v in NAMES.values()) - set(groups))
    if missing:
        print("THIẾU:", missing)


if __name__ == "__main__":
    main()
