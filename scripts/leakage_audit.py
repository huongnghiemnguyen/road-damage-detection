"""Audit train/val/test leakage of the original split and the sequence-based re-split.

Writes:
  results/split_audit/leakage_audit.json
  results/split_audit/leakage_old_vs_new.png
  report/limitation_data_leakage.md   (Vietnamese section for the report, numbers filled from the JSON)

Run from the project root:  PYTHONPATH=src .venv/Scripts/python scripts/leakage_audit.py
"""
from __future__ import annotations

import bisect
import csv
import json
import random
import statistics
from collections import Counter
from pathlib import Path

from roaddamage.splits import leakage_report, parse_capture_time, parse_counter

ROOT = Path(__file__).resolve().parents[1]
KEYS = ("train", "val", "test")
GAPS = (10, 30, 60, 120)
CLASSES = ["pothole", "crack", "manhole"]
OUT = ROOT / "results" / "split_audit"


def read_split(folder: str) -> dict[str, list[str]]:
    d = ROOT / "data" / folder
    return {k: (d / f"{k}.txt").read_text(encoding="utf-8").split() for k in KEYS}


def nearest_gaps(split: dict[str, list[str]]) -> dict:
    """Distance of each val/test image to its closest train image (seconds, or counter steps)."""
    train_t = sorted(t for n in split["train"] if (t := parse_capture_time(n)))
    train_c = sorted(c for n in split["train"] if (c := parse_counter(n)) is not None)
    out = {}
    for key in ("val", "test"):
        secs, steps, examples = [], [], []
        for n in split[key]:
            t = parse_capture_time(n)
            if t is not None and train_t:
                i = bisect.bisect_left(train_t, t)
                cand = [train_t[j] for j in (i - 1, i) if 0 <= j < len(train_t)]
                best = min(cand, key=lambda x: abs((x - t).total_seconds()))
                secs.append(abs((best - t).total_seconds()))
                examples.append((n, best, secs[-1]))
                continue
            c = parse_counter(n)
            if c is not None and train_c:
                steps.append(min(abs(c - x) for x in train_c))
        out[key] = {"secs": secs, "steps": steps, "examples": examples}
    return out


def style(name: str) -> str:
    """Filename family, used to describe where each split's images come from."""
    if parse_counter(name) is not None:
        return "vlcsnap_counter"
    if parse_capture_time(name) is not None:
        return "phone_time" if name[:8].isdigit() else "vlc_time"
    return "other"


def gap_stats(values: list[float], thresholds) -> dict:
    if not values:
        return {"n": 0}
    return {"n": len(values), "median": statistics.median(values), "min": min(values),
            **{f"within_{t}": sum(v <= t for v in values) / len(values) for t in thresholds}}


def object_counts(split: dict[str, list[str]]) -> dict:
    res = {}
    for k, names in split.items():
        c = Counter()
        for n in names:
            for line in (ROOT / "data/clean" / f"{n}.txt").read_text(encoding="utf-8").splitlines():
                if line.strip():
                    c[CLASSES[int(line.split()[0])]] += 1
        res[k] = {"images": len(names), **{cl: c[cl] for cl in CLASSES}}
    return res


def old_metrics() -> dict:
    j = json.loads((ROOT / "results/chapter3/train_results.json").read_text(encoding="utf-8"))
    val = {}
    with (ROOT / "results/chapter3/bang_so_sanh_val.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            name = list(row.values())[0]
            val[name] = {k: float(row[k]) for k in ("P", "R", "mAP50", "mAP50-95")}
    test = {n: {k: float(v[k]) for k in ("P", "R", "mAP50", "mAP50-95")} for n, v in j.get("test", {}).items()}
    return {"val": val, "test": test, "final_model": j.get("mo_hinh_cuoi_cung", {}).get("ten")}


def main() -> None:
    old, new = read_split("splits"), read_split("splits_seq120")
    names_old = {n for v in old.values() for n in v}
    assert names_old == {n for v in new.values() for n in v}, "the two splits must cover the same images"

    result: dict = {"images_total": len(names_old),
                    "sizes": {"old": {k: len(v) for k, v in old.items()}, "new_seq120": {k: len(v) for k, v in new.items()}}}
    result["leakage_by_gap"] = {
        str(g): {"old": {k: leakage_report(old, gap_s=g)[k] for k in ("val", "test")},
                 "new_seq120": {k: leakage_report(new, gap_s=g)[k] for k in ("val", "test")}} for g in GAPS}
    old_train = set(old["train"])
    result["new_eval_images_seen_in_old_training"] = {
        k: {"total": len(new[k]), "seen": len(set(new[k]) & old_train)} for k in ("val", "test")}

    ng_old, ng_new = nearest_gaps(old), nearest_gaps(new)
    result["nearest_train_gap"] = {}
    for label, ng in (("old", ng_old), ("new_seq120", ng_new)):
        result["nearest_train_gap"][label] = {
            k: {"seconds": gap_stats(ng[k]["secs"], (10, 30, 120)), "counter_steps": gap_stats(ng[k]["steps"], (3,))}
            for k in ("val", "test")}
    rng = random.Random(7)
    pool = [e for e in ng_old["test"]["examples"] if e[2] <= 10]
    result["examples_old_test"] = [{"test_image": n, "nearest_train_image_time": t.isoformat(), "gap_seconds": s}
                                   for n, t, s in rng.sample(pool, min(5, len(pool)))]
    result["objects"] = {"old": object_counts(old), "new_seq120": object_counts(new)}
    result["naming_style"] = {label: {k: dict(Counter(style(n) for n in v[k])) for k in KEYS}
                              for label, v in (("old", old), ("new_seq120", new))}
    result["old_metrics"] = old_metrics()

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "leakage_audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    make_figure(result, ng_old, OUT / "leakage_old_vs_new.png")
    write_markdown(result)
    print("wrote", OUT / "leakage_audit.json")


def make_figure(result: dict, ng_old: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    import numpy as np

    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.4))
    x = np.arange(len(GAPS)); w = 0.2
    series = [("Bộ chia cũ – val", "old", "val", "#c0392b"), ("Bộ chia cũ – test", "old", "test", "#e67e22"),
              ("Bộ chia mới – val", "new_seq120", "val", "#2e86c1"), ("Bộ chia mới – test", "new_seq120", "test", "#1abc9c")]
    for i, (lab, which, key, col) in enumerate(series):
        vals = [100 * result["leakage_by_gap"][str(g)][which][key]["fraction"] for g in GAPS]
        bars = a.bar(x + (i - 1.5) * w, vals, w, label=lab, color=col)
        for r, v in zip(bars, vals):
            a.text(r.get_x() + r.get_width() / 2, v + 1.5, f"{v:.0f}", ha="center", fontsize=8)
    a.set_xticks(x, [f"{g} s" for g in GAPS]); a.set_ylim(0, 135)
    a.set_xlabel("Hai ảnh được coi là cùng chuỗi nếu cách nhau không quá"); a.set_ylabel("% ảnh val/test cùng chuỗi với ảnh train")
    a.set_title("Mức rò rỉ giữa các tập"); a.legend(fontsize=8, loc="upper center", ncol=2); a.spines[["top", "right"]].set_visible(False)

    secs = np.clip(ng_old["val"]["secs"] + ng_old["test"]["secs"], 1, None)
    b.hist(secs, bins=np.logspace(0, np.log10(max(secs.max(), 10) * 1.2), 28), color="#c0392b", alpha=0.85)
    b.set_xscale("log"); b.xaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter()); b.set_xlabel("Khoảng cách tới ảnh train gần nhất (giây, thang log)"); b.set_ylabel("Số ảnh val/test")
    med = float(np.median(secs)); b.axvline(med, color="k", ls="--", lw=1)
    b.text(med * 1.15, b.get_ylim()[1] * 0.9, f"trung vị {med:.0f} s", fontsize=9)
    b.set_title("Bộ chia cũ: ảnh val/test nằm sát ảnh train"); b.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def vn(x: float, nd: int = 3) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def dur(seconds: float) -> str:
    """Human-readable duration in Vietnamese."""
    if seconds < 120:
        return f"{seconds:.0f} giây"
    if seconds < 7200:
        return f"{seconds / 60:.0f} phút"
    if seconds < 172800:
        return f"{vn(seconds / 3600, 1)} giờ"
    return f"{vn(seconds / 86400, 1)} ngày"


def pct(x: float) -> str:
    return f"{100 * x:.0f}%".replace(".", ",")


def write_markdown(r: dict) -> None:
    lb, ng = r["leakage_by_gap"], r["nearest_train_gap"]
    om = r["old_metrics"]
    seen = r["new_eval_images_seen_in_old_training"]
    s = r["sizes"]

    def leak_row(g):
        o, n = lb[str(g)]["old"], lb[str(g)]["new_seq120"]
        cell = lambda d: f"{d['leaked_images']}/{d['total']} ({pct(d['fraction'])})"
        return f"| {g} giây | {cell(o['val'])} | {cell(o['test'])} | {cell(n['val'])} | {cell(n['test'])} |"

    def gap_row(label, which, key):
        d = ng[which][key]["seconds"]
        if d["n"] == 0:
            return f"| {label} | 0 | – | – | – | – |"
        return (f"| {label} | {d['n']} | {dur(d['median'])} | {pct(d['within_10'])} | {pct(d['within_30'])} | "
                f"{pct(d['within_120'])} |")

    def metric_rows(split):
        rows = []
        for name, m in om[split].items():
            rows.append(f"| {name} | {vn(m['P'])} | {vn(m['R'])} | {vn(m['mAP50'])} | {vn(m['mAP50-95'])} |")
        return "\n".join(rows)

    no_time_note = ""
    for lab, which in (("val", "new_seq120"), ("test", "new_seq120")):
        if ng[which][lab]["seconds"]["n"] == 0:
            no_time_note += (f"\nGhi chú: tập {lab} của bộ mới chỉ gồm ảnh đánh số `vlcsnap-NNNNN`, không có thời điểm chụp "
                             "trong tên nên không tính được khoảng cách theo giây (dấu \"–\").\n")
    names_vn = {"vlc_time": "ảnh VLC có thời điểm chụp", "vlcsnap_counter": "ảnh VLC đánh số", "phone_time": "ảnh điện thoại", "other": "khác"}
    comp = lambda d: "; ".join(f"{k}: " + ", ".join(f"{v} {names_vn[t]}" for t, v in d[k].items()) for k in KEYS)
    ex = "\n".join(f"- `{e['test_image']}` (tập test) và một ảnh train chụp lúc {e['nearest_train_image_time'].replace('T', ' ')}"
                   f", cách nhau {e['gap_seconds']:.0f} giây" for e in r["examples_old_test"])
    obj_new = r["objects"]["new_seq120"]

    md = f"""# Hạn chế: rò rỉ dữ liệu giữa các tập train, validation và test

> Mục này được sinh tự động bởi `scripts/leakage_audit.py` từ dữ liệu thật; mọi con số đều lấy từ
> `results/split_audit/leakage_audit.json`. Hình minh hoạ: `results/split_audit/leakage_old_vs_new.png`.

## 1. Vấn đề

Phần lớn ảnh trong bộ dữ liệu (tên dạng `vlcsnap-...`) là ảnh chụp màn hình từ video quay đường, nên những ảnh chụp liền kề trong cùng một đoạn gần như giống hệt nhau.
Ở Chương 2, bộ dữ liệu ({r['images_total']} ảnh sau làm sạch) được chia **ngẫu nhiên theo từng ảnh** thành
{s['old']['train']} ảnh train, {s['old']['val']} ảnh val và {s['old']['test']} ảnh test. Cách chia này cho phép các ảnh cùng một chuỗi rơi vào cả tập huấn luyện
lẫn tập đánh giá. Khi đó mô hình được chấm trên những cảnh nó gần như đã nhìn thấy khi học, nên điểm đánh giá cao hơn khả năng tổng quát hoá thực tế.

## 2. Cách đo

Tên file ảnh chứa thời điểm chụp (ảnh từ VLC và ảnh điện thoại) hoặc số thứ tự chụp. Hai ảnh được coi là **cùng một chuỗi** nếu cách nhau không quá một ngưỡng
thời gian; chuỗi được nối liên tiếp qua các ảnh trung gian. Thời điểm trong tên ảnh VLC là lúc bấm chụp, không phải mốc thời gian trong video,
nên việc "cùng chuỗi" là **suy ra từ tên file**, chưa xác nhận bằng nguồn video. Vì vậy mức rò rỉ được đo ở nhiều ngưỡng (10, 30, 60, 120 giây).

## 3. Kết quả đo

**Bảng 1. Số ảnh val/test cùng chuỗi với ít nhất một ảnh train.**

| Ngưỡng cùng chuỗi | Bộ cũ – val | Bộ cũ – test | Bộ mới – val | Bộ mới – test |
|---|---|---|---|---|
{chr(10).join(leak_row(g) for g in GAPS)}

![Hình. Mức rò rỉ giữa các tập theo ngưỡng cùng chuỗi (trái) và khoảng cách từ ảnh val/test tới ảnh train gần nhất trong bộ chia cũ (phải).](../results/split_audit/leakage_old_vs_new.png)

**Bảng 2. Khoảng cách từ ảnh val/test tới ảnh train gần nhất (ảnh có thời điểm chụp trong tên).**

| Tập | Số ảnh | Trung vị | ≤ 10 giây | ≤ 30 giây | ≤ 120 giây |
|---|---|---|---|---|---|
{gap_row('Bộ cũ – val', 'old', 'val')}
{gap_row('Bộ cũ – test', 'old', 'test')}
{gap_row('Bộ mới – val', 'new_seq120', 'val')}
{gap_row('Bộ mới – test', 'new_seq120', 'test')}
{no_time_note}

Ví dụ trong bộ chia cũ (5 ảnh test chọn ngẫu nhiên với seed cố định trong số các ảnh có ảnh train cách không quá 10 giây):

{ex}

Với {r['nearest_train_gap']['old']['val']['counter_steps'].get('n', 0) + r['nearest_train_gap']['old']['test']['counter_steps'].get('n', 0)} ảnh đặt tên theo số thứ tự
(`vlcsnap-NNNNN`), các ảnh val/test cũng xen kẽ với ảnh train ở số thứ tự liền kề.

## 4. Ảnh hưởng đến kết quả Chương 3

Các mô hình ở Chương 3 được huấn luyện và đánh giá trên **bộ chia cũ**. Vì vậy các số bên dưới nên được hiểu là **cận trên lạc quan**
của khả năng tổng quát hoá, dùng để so sánh tương đối giữa các mô hình, không phải độ chính xác kỳ vọng trên đường phố mới.

**Bảng 3. Kết quả trên tập val (bộ chia cũ).**

| Mô hình | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
{metric_rows('val')}

**Bảng 4. Kết quả trên tập test (bộ chia cũ), mô hình cuối: {om['final_model']}.**

| Mô hình | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
{metric_rows('test')}

Mức giảm điểm khi bỏ rò rỉ **chưa được đo**, vì các mô hình chưa được huấn luyện lại trên bộ chia mới.
Nên không thể nói số điểm cũ sai bao nhiêu, chỉ có thể nói chúng không đáng tin như một ước lượng độc lập.

## 5. Biện pháp đã thực hiện

- Viết hàm `split_by_group` (trong `src/roaddamage/splits.py`): chia lại theo chuỗi, mỗi chuỗi nằm trọn trong một tập.
- Sinh hai bộ chia mới: `data/splits_seq30/` và `data/splits_seq120/` (khoảng cách chuỗi 30 và 120 giây).
  Bộ 120 giây: {s['new_seq120']['train']} train, {s['new_seq120']['val']} val, {s['new_seq120']['test']} test; không còn ảnh val/test nào cùng chuỗi với ảnh train ở cả bốn ngưỡng đã đo (Bảng 1).
- Viết bộ test tự động (thư mục `tests/unit/`) kiểm tra hàm chia, việc không rò rỉ và việc giữ nguyên toàn bộ ảnh.
- Lưu ý: {seen['test']['seen']}/{seen['test']['total']} ảnh test mới và {seen['val']['seen']}/{seen['val']['total']} ảnh val mới
  nằm trong tập train cũ, nên **không thể dùng mô hình cũ để đánh giá trên bộ chia mới**.
- Bộ mới có số đối tượng: train {obj_new['train']['pothole']}/{obj_new['train']['crack']}/{obj_new['train']['manhole']},
  val {obj_new['val']['pothole']}/{obj_new['val']['crack']}/{obj_new['val']['manhole']},
  test {obj_new['test']['pothole']}/{obj_new['test']['crack']}/{obj_new['test']['manhole']} (ổ gà/vết nứt/nắp cống). Tập test nhỏ và gồm ít chuỗi lớn nên điểm đánh giá sẽ dao động nhiều.
- **Thành phần các tập của bộ mới (theo kiểu tên file):** {comp(r['naming_style']['new_seq120'])}.
  Tập test mới gồm toàn bộ nhóm ảnh đặt tên `vlcsnap-NNNNN`, tức một loạt ảnh liên tiếp (rất có thể từ một video). Tập này không rò rỉ nhưng **ít đa dạng cảnh**,
  nên điểm trên đó chỉ đại diện cho loạt ảnh đó chứ chưa chắc đại diện cho mọi đường phố. Đây là sự đánh đổi của việc chia theo chuỗi với ít chuỗi lớn.

## 6. Hướng khắc phục tiếp

Huấn luyện lại các mô hình trên `data/splits_seq120/` (mỗi mô hình khoảng 20–25 phút trên Colab T4), chạy nhiều seed và báo cáo mean ± std,
sau đó so sánh với Bảng 3 và 4 để xác định mức rò rỉ đã làm tăng điểm bao nhiêu. Do thời gian nộp bài, việc này **chưa được thực hiện** trong báo cáo này.

## Gợi ý trả lời khi bảo vệ

"Em phát hiện ảnh được cắt từ video nên chia ngẫu nhiên làm ảnh cùng chuỗi nằm ở cả train và test. Em đã đo mức rò rỉ, viết lại cách chia theo chuỗi,
nhưng do thời gian chưa huấn luyện lại, nên kết quả em báo cáo là cận trên lạc quan, dùng để so sánh tương đối giữa các mô hình."
"""
    (ROOT / "report" / "limitation_data_leakage.md").write_text(md, encoding="utf-8")


if __name__ == "__main__":
    main()
