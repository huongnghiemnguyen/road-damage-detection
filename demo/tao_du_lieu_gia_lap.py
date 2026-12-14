"""
Sinh du lieu GIA LAP bao cao hu hong mat duong cho demo app/dashboard.
- Loai hu hong, kich thuoc khung, anh: lay mau tu bo du lieu that (annotations_coco.json)
- GPS, ma xe, thoi gian, do tin cay: sinh ngau nhien (MO PHONG)
Chay: python tao_du_lieu_gia_lap.py duong_dan/annotations_coco.json
"""
import json, random, sys, uuid, math
from datetime import datetime, timedelta

random.seed(42)
coco = json.load(open(sys.argv[1], encoding="utf-8"))
imgs = {i["id"]: i for i in coco["images"]}
names = {0: "pothole", 1: "crack", 2: "manhole"}

# Ty le dien tich khung theo lop -> nguong P33, P66 (tam tinh tren toan bo du lieu)
ratios = {0: [], 1: [], 2: []}
for a in coco["annotations"]:
    im = imgs[a["image_id"]]
    ratios[a["category_id"]].append(a["bbox"][2]*a["bbox"][3]/(im["width"]*im["height"]))
def pct(xs, q):
    xs = sorted(xs); k = (len(xs)-1)*q; f = math.floor(k); c = min(f+1, len(xs)-1)
    return xs[f] + (xs[c]-xs[f])*(k-f)
P = {c: (pct(v, .33), pct(v, .66)) for c, v in ratios.items()}
W = {0: 1.0, 1: 0.5, 2: 0.0}

def severity(c, r):
    p33, p66 = P[c]
    return (1, "Nhe") if r < p33 else (2, "Trung binh") if r < p66 else (3, "Nang")

# 12 "diem nong" o TP.HCM (toa do gan dung, mo phong), moi diem co 1-6 bao cao
hotspots = [(10.7290,106.7180),(10.7955,106.7215),(10.8510,106.7720),(10.7620,106.6600),
            (10.7400,106.6050),(10.8230,106.6300),(10.8700,106.8030),(10.7770,106.7010),
            (10.8010,106.6650),(10.7550,106.6900),(10.8380,106.6650),(10.7180,106.7400)]
vehicles = [f"XE-{i:03d}" for i in range(1, 21)]
by_img = {}
for a in coco["annotations"]:
    by_img.setdefault(a["image_id"], []).append(a)
img_ids = list(by_img)
start = datetime(2026, 11, 1, 6, 0)

reports = []
for hs in hotspots:
    for _ in range(random.randint(1, 6)):
        iid = random.choice(img_ids); im = imgs[iid]
        dets = []
        for a in by_img[iid]:
            x, y, w, h = a["bbox"]; Wd, Ht = im["width"], im["height"]
            c = a["category_id"]; r = w*h/(Wd*Ht)
            conf = round(random.uniform(0.40, 0.95), 2)
            m, lvl = severity(c, r)
            dets.append({"class_id": c, "class_name": names[c], "confidence": conf,
                         "bbox": {"x_center": round((x+w/2)/Wd,4), "y_center": round((y+h/2)/Ht,4),
                                  "width": round(w/Wd,4), "height": round(h/Ht,4)},
                         "area_ratio": round(r,5), "severity": lvl, "score": round(W[c]*m*conf,3)})
        reports.append({
            "report_id": str(uuid.uuid4()),
            "vehicle_id": random.choice(vehicles),
            "timestamp": (start + timedelta(minutes=random.randint(0, 11*24*60))).isoformat(),
            "lat": round(hs[0] + random.uniform(-0.0002, 0.0002), 6),
            "lng": round(hs[1] + random.uniform(-0.0002, 0.0002), 6),
            "image_url": f"images/{im['file_name']}",
            "status": random.choice(["cho_xac_minh"]*3 + ["da_xac_minh", "da_sua"]),
            "detections": dets,
            "is_simulated": True})

out = {"note": "DU LIEU MO PHONG phuc vu demo. GPS, ma xe, thoi gian, do tin cay la ngau nhien; "
               "loai hu hong, khung bao, anh lay tu Road Damage Dataset (Kaggle).",
       "thresholds_area_ratio_P33_P66_tam_tinh": {names[c]: [round(a,5), round(b,5)] for c,(a,b) in P.items()},
       "class_weights": {names[c]: W[c] for c in W},
       "reports": reports}
json.dump(out, open("mock_reports.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(reports), "bao cao;", sum(len(r["detections"]) for r in reports), "hu hong")
print("P33/P66:", out["thresholds_area_ratio_P33_P66_tam_tinh"])
