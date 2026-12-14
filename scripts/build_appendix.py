"""Build the report appendix (Phụ lục A and B) as Markdown and Word.

Numbers come from results/chapter3/train_results.json and results/chapter3/runs/*/args.yaml.
Markup in text:  `code`  and  [[placeholder that still needs the author's input]] (yellow in Word).
Run:  .venv/Scripts/python scripts/build_appendix.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "chapter3"
RUNS = ["YOLOv8n", "YOLOv8s", "YOLO11n", "YOLO11n_imgsz960"]
LABEL = {"YOLOv8n": "YOLOv8n", "YOLOv8s": "YOLOv8s", "YOLO11n": "YOLO11n", "YOLO11n_imgsz960": "YOLO11n (imgsz 960)"}

J = json.loads((RES / "train_results.json").read_text(encoding="utf-8"))
ARGS = {r: yaml.safe_load((RES / "runs" / r / "args.yaml").read_text(encoding="utf-8")) for r in RUNS}
ENV, TRAIN = J["moi_truong"], J["huan_luyen"]
RUNS_MB = round(sum(f.stat().st_size for f in (RES / "runs").rglob("*") if f.is_file()) / 1e6)
vn = lambda x, nd=1: f"{x:.{nd}f}".replace(".", ",")

# ---------------------------------------------------------------- hyper-parameter descriptions
SET_IN_NOTEBOOK = {"data", "epochs", "imgsz", "batch", "seed", "deterministic", "patience", "project", "name", "exist_ok", "plots", "workers",
                   "fliplr", "flipud", "degrees", "hsv_h", "hsv_s", "hsv_v", "scale", "translate", "mosaic", "mixup"}
GROUPS = [
    ("Cấu hình huấn luyện chính", ["task", "mode", "data", "epochs", "time", "patience", "batch", "workers", "seed", "deterministic", "pretrained", "amp",
                                   "close_mosaic", "cache", "device", "save", "save_period", "resume", "fraction", "freeze", "val", "split", "single_cls",
                                   "rect", "multi_scale", "compile", "channels_last", "dropout", "plots", "profile", "project", "exist_ok", "verbose", "cls_remap"]),
    ("Tối ưu hóa và tốc độ học", ["optimizer", "lr0", "lrf", "momentum", "weight_decay", "warmup_epochs", "warmup_momentum", "warmup_bias_lr", "cos_lr", "nbs"]),
    ("Hàm mất mát", ["box", "cls", "cls_pw", "dfl"]),
    ("Tăng cường dữ liệu (chỉ trên tập train)", ["hsv_h", "hsv_s", "hsv_v", "degrees", "translate", "scale", "shear", "perspective", "flipud", "fliplr", "bgr",
                                                 "mosaic", "mixup", "cutmix", "copy_paste", "copy_paste_mode", "auto_augment", "erasing"]),
    ("Suy luận, kiểm định và hiển thị (không ảnh hưởng quá trình học)", ["conf", "iou", "max_det", "nms", "augment", "agnostic_nms", "classes", "vid_stride",
                                                                          "stream_buffer", "visualize", "show", "save_frames", "save_txt", "save_conf", "save_crop",
                                                                          "show_labels", "show_conf", "show_boxes", "line_width", "retina_masks", "embed", "source",
                                                                          "tile", "save_json", "dnn", "quantize"]),
    ("Xuất mô hình (không dùng khi huấn luyện)", ["format", "optimize", "dynamic", "simplify", "opset", "workspace"]),
    ("Tham số của tác vụ khác (phân đoạn, tư thế, chưng cất...), không dùng cho bài toán phát hiện", ["overlap_mask", "mask_ratio", "pose", "kobj", "rle",
                                                                                                  "angle", "distill_model", "dis", "dlog", "dgrad", "dlam", "cfg", "tracker"]),
]
DESC = {
    "task": "Loại tác vụ: phát hiện đối tượng", "mode": "Chế độ: huấn luyện", "data": "Tệp data.yaml khai báo ba tập dữ liệu và tên lớp",
    "epochs": "Số epoch tối đa", "time": "Giới hạn thời gian huấn luyện (không đặt)", "patience": "Dừng sớm nếu mAP trên tập val không tăng sau 15 epoch",
    "batch": "Số ảnh mỗi bước cập nhật", "workers": "Số luồng nạp dữ liệu", "seed": "Hạt giống ngẫu nhiên để tái lập kết quả",
    "deterministic": "Bật chế độ tất định", "pretrained": "Khởi tạo từ trọng số đã huấn luyện sẵn (học chuyển giao)",
    "amp": "Huấn luyện độ chính xác hỗn hợp", "close_mosaic": "Tắt tăng cường mosaic ở 10 epoch cuối", "cache": "Không nạp trước ảnh vào bộ nhớ",
    "device": "Để trống: tự chọn GPU", "save": "Lưu điểm kiểm tra", "save_period": "-1: không lưu định kỳ, chỉ lưu best.pt và last.pt",
    "resume": "Không tiếp tục từ lần chạy trước", "fraction": "Dùng toàn bộ dữ liệu huấn luyện", "freeze": "Không đóng băng lớp nào",
    "val": "Đánh giá trên tập val sau mỗi epoch", "split": "Tập dùng để đánh giá: val", "single_cls": "Giữ nguyên ba lớp",
    "rect": "Không dùng lô ảnh chữ nhật", "multi_scale": "Không đổi kích thước ảnh ngẫu nhiên", "compile": "Không biên dịch mô hình",
    "channels_last": "Không đổi bố cục bộ nhớ", "dropout": "Tỉ lệ dropout (chỉ dùng khi phân loại)", "plots": "Vẽ biểu đồ kết quả",
    "profile": "Không đo hiệu năng ONNX/TensorRT", "project": "Thư mục lưu kết quả trên Google Drive", "exist_ok": "Cho phép ghi đè thư mục kết quả cùng tên",
    "verbose": "In chi tiết quá trình huấn luyện", "cls_remap": "Tham số của thư viện, giữ giá trị ghi trong cấu hình",
    "optimizer": "Thư viện tự chọn thuật toán tối ưu. Với 4.400 vòng lặp (1.402 ảnh, batch 16, 50 epoch; dưới 10.000), tốc độ học thực tế cao nhất trong results.csv là 0,001367 (epoch 3), phù hợp với AdamW (lr0 ≈ 0,00143), không phải SGD 0,01. Đây là suy ra từ nhật ký, args.yaml chỉ ghi 'auto'",
    "lr0": "Tốc độ học ban đầu ghi trong cấu hình. Khi optimizer = auto, thư viện tính lại (xem dòng optimizer)",
    "lrf": "Hệ số tốc độ học cuối (lr cuối = lr0 × lrf)", "momentum": "Động lượng (hoặc beta1 của AdamW)", "weight_decay": "Hệ số phạt trọng số",
    "warmup_epochs": "Số epoch khởi động tốc độ học", "warmup_momentum": "Động lượng ban đầu khi khởi động", "warmup_bias_lr": "Tốc độ học của hệ số chệch khi khởi động",
    "cos_lr": "Giảm tốc độ học tuyến tính (không dùng dạng cosine)", "nbs": "Cỡ lô danh nghĩa để chuẩn hóa weight_decay",
    "box": "Trọng số hàm mất mát khung bao", "cls": "Trọng số hàm mất mát phân loại", "cls_pw": "Lũy thừa trọng số lớp (không dùng)", "dfl": "Trọng số hàm mất mát DFL",
    "hsv_h": "Biến thiên sắc độ (Hue)", "hsv_s": "Biến thiên độ bão hòa (Saturation)", "hsv_v": "Biến thiên độ sáng (Value)", "degrees": "Xoay ảnh: không dùng",
    "translate": "Dịch chuyển ảnh tối đa 10%", "scale": "Thu phóng ảnh ±50%", "shear": "Biến dạng nghiêng: không dùng", "perspective": "Biến đổi phối cảnh: không dùng",
    "flipud": "Lật dọc: không dùng", "fliplr": "Lật ngang với xác suất 50%", "bgr": "Đảo kênh màu: không dùng", "mosaic": "Ghép 4 ảnh (xác suất 100%, tắt ở 10 epoch cuối)",
    "mixup": "Trộn hai ảnh: không dùng", "cutmix": "Cắt dán vùng ảnh: không dùng", "copy_paste": "Sao chép dán đối tượng: không dùng", "copy_paste_mode": "Chế độ sao chép dán (không dùng)",
    "auto_augment": "Chính sách tự động, chỉ áp dụng cho bài toán phân loại", "erasing": "Xóa ngẫu nhiên vùng ảnh, chỉ áp dụng cho bài toán phân loại",
}
GENERIC = {4: "Tham số suy luận hoặc hiển thị", 5: "Tham số xuất mô hình", 6: "Tham số của tác vụ khác, không dùng"}

# ---------------------------------------------------------------- build the document model
def fmt(v) -> str:
    return '""' if v == "" else ("None" if v is None else str(v))


def pretty_value(k, v) -> str:
    return fmt(v).replace("True", "True").replace("False", "False")


common = {k: v for k, v in ARGS["YOLOv8n"].items() if len({str(ARGS[r].get(k)) for r in RUNS}) == 1}
assert sum(len(g[1]) for g in GROUPS) >= len(common) - 0, "group lists must cover every common parameter"
missing = [k for k in common if k not in {x for _, ks in GROUPS for x in ks}]
assert not missing, f"parameters not placed in a group: {missing}"
iters = -(-1402 // 16) * 50

S: list = []   # (kind, payload...)
S.append(("h2", "Phụ lục A: Link notebook Colab và hướng dẫn chạy"))
S.append(("h3", "A.1. Danh sách notebook"))
S.append(("p", "Toàn bộ thực nghiệm được viết thành bốn notebook chạy trên Google Colab. Bảng A.1 cho biết vai trò của từng notebook; tên tệp tương ứng với thư mục `notebooks/` của mã nguồn đi kèm."))
S.append(("caption", "Bảng A.1. Các notebook của đồ án"))
S.append(("table", ["Notebook", "Mục báo cáo", "Chức năng", "GPU", "Liên kết Colab"], [
    ["`chuong2_EDA.ipynb`", "Chương 2 (2.1-2.3)", "Tải dữ liệu, thống kê mô tả, làm sạch, chuyển đổi nhãn, chia tập", "Không cần", "[[liên kết]]"],
    ["`chuong3_huan_luyen.ipynb`", "3.1-3.4.1", "Huấn luyện ba mô hình, tinh chỉnh imgsz 960, đánh giá trên tập val và test", "T4", "[[liên kết]]"],
    ["`chuong3_do_lai_FPS.ipynb`", "3.3.1 (Bảng 3.6)", "Đo lại tốc độ xử lý của bốn mô hình (3 lượt, lấy trung vị)", "T4", "[[liên kết]]"],
    ["`chuong3_video.ipynb`", "3.4.2", "Chạy thử mô hình cuối cùng trên video đường thực tế", "T4", "[[liên kết]]"],
], [4.2, 2.6, 5.6, 1.6, 2.4]))
S.append(("p", "Để có liên kết Colab, tải tệp `.ipynb` lên Google Drive, mở bằng Google Colab, chọn Chia sẻ, đặt quyền \"Bất kỳ ai có đường liên kết\" ở vai trò Người xem, rồi dán đường liên kết vào cột cuối của Bảng A.1."))

S.append(("h3", "A.2. Yêu cầu và chuẩn bị"))
S.append(("p", "(1) Tài khoản Google có Google Drive. Thư mục kết quả huấn luyện `runs/` chiếm khoảng " + str(RUNS_MB) + " MB."))
S.append(("p", f"(2) GPU: ba notebook huấn luyện, đo FPS và chạy video cần GPU {ENV['gpu']} (Runtime, Change runtime type, T4 GPU). Notebook Chương 2 không cần GPU."))
S.append(("p", f"(3) Thư viện: các notebook cài bằng `pip install ultralytics` nên sẽ lấy bản mới nhất. Báo cáo dùng Ultralytics {ENV['ultralytics']} và PyTorch {ENV['torch']}; để tái lập đúng, cài cố định phiên bản bằng lệnh sau ở ô cài đặt đầu tiên."))
S.append(("code", f"!pip install -q ultralytics=={ENV['ultralytics']} kagglehub"))
S.append(("p", "(4) Dữ liệu: ảnh được tải tự động từ Kaggle bằng thư viện `kagglehub` (bộ `lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes`, khoảng 190 MB), không cần tải thủ công. Nếu Colab yêu cầu xác thực Kaggle, tạo API token trong Kaggle (Settings, Create New Token) và đặt hai biến môi trường `KAGGLE_USERNAME` và `KAGGLE_KEY`."))

S.append(("h3", "A.3. Trình tự chạy"))
S.append(("p", "(1) Chạy `chuong2_EDA.ipynb` (Runtime, Run all). Kết quả là tệp `ket_qua_chuong2.zip` gồm hình, `eda_results.json`, nhãn đã làm sạch `labels_sach/` và danh sách chia tập `splits/`."))
S.append(("p", "(2) Chép `ket_qua_chuong2.zip` vào `MyDrive/KHDLUD_chuong3/`. Notebook huấn luyện tìm tệp này theo thứ tự: `/content/`, thư mục Drive trên, rồi mới hỏi tải lên."))
S.append(("p", f"(3) Chạy `chuong3_huan_luyen.ipynb` với GPU T4. Bốn lần huấn luyện mất tổng cộng khoảng {vn(sum(v['thoi_gian_phut'] for v in TRAIN.values()), 0)} phút (Bảng B.2). Nếu Colab bị ngắt giữa chừng, chạy lại từ đầu: mô hình đã xong được bỏ qua, mô hình đang dở tiếp tục từ `last.pt`."))
S.append(("p", "(4) Chạy `chuong3_do_lai_FPS.ipynb` (khoảng 5-10 phút, không chạy việc khác trên Colab trong lúc đo vì GPU dùng chung làm tốc độ dao động)."))
S.append(("p", "(5) Đặt video thử nghiệm (.mp4 hoặc .mov) vào `MyDrive/KHDLUD_chuong3/` rồi chạy `chuong3_video.ipynb`."))
S.append(("caption", "Bảng A.2. Vị trí lưu kết quả trên Google Drive"))
S.append(("table", ["Kết quả", "Vị trí trong MyDrive/KHDLUD_chuong3/"], [
    ["Trọng số của từng lần huấn luyện", "`runs/<tên mô hình>/weights/best.pt`"],
    ["Mô hình cuối cùng (YOLO11n, imgsz 960)", "`best_final.pt`"],
    ["Số liệu tổng hợp", "`train_results.json`, `bang_so_sanh_val.csv`, `bang_toc_do_do_lai.csv`"],
    ["Hình dùng trong báo cáo", "`figures/`"],
    ["Kết quả chạy video", "`video/`"],
], [6.2, 10.2]))

S.append(("h3", "A.4. Lưu ý khi chạy lại"))
S.append(("p", "(1) Hạt giống cố định (seed = 42) và chế độ tất định được bật, nhưng kết quả vẫn có thể lệch nhẹ giữa các lần chạy hoặc giữa các phiên bản thư viện."))
S.append(("p", "(2) Tốc độ FPS phụ thuộc GPU của phiên Colab, nên các con số ở Bảng 3.6 lấy từ notebook đo lại, không lấy từ lần huấn luyện."))
S.append(("p", "(3) Notebook huấn luyện đọc danh sách chia tập trong `ket_qua_chuong2.zip`, tức bộ chia ngẫu nhiên đã phân tích ở mục 3.5. Bộ chia theo chuỗi ảnh (không rò rỉ) nằm ở `data/splits_seq120/` của mã nguồn và chưa được dùng để huấn luyện lại."))

S.append(("h3", "A.5. Mã nguồn kèm theo và cách kiểm thử"))
S.append(("p", "Ngoài các notebook, mã nguồn gồm các mô-đun xử lý kết quả nhận diện trong `src/roaddamage/` (gộp theo vị trí, mức độ nghiêm trọng, chính sách duyệt, chia tập theo chuỗi ảnh), máy chủ Smart Road Eyes trong `server/`, các tệp cấu hình trong `configs/` và các kịch bản trong `scripts/`."))
S.append(("p", "Kiểm thử các mô-đun xử lý (90 kiểm thử đạt, 1 kiểm thử đánh dấu xfail để ghi nhận lỗi rò rỉ đã biết của bộ chia cũ), chạy từ thư mục `road_damage_project`:"))
S.append(("code", "pip install pytest pyyaml\npython -m pytest"))
S.append(("p", "Kiểm thử máy chủ (27 kiểm thử về đăng nhập, phiên, phân quyền; đều đạt):"))
S.append(("code", "python -m unittest discover -s tests/server -t ."))
S.append(("p", "Chạy máy chủ Smart Road Eyes (Python 3.10 trở lên, chỉ dùng thư viện chuẩn và `pyyaml`); trình duyệt mở tại `http://smartroadeyes.localhost/`. Lần chạy đầu tiên tạo cơ sở dữ liệu, nạp 42 báo cáo mô phỏng và tạo ba tài khoản ban đầu với mật khẩu ngẫu nhiên ghi trong tệp `server/instance/initial_passwords.txt`:"))
S.append(("code", "python -m server run"))

S.append(("h2", "Phụ lục B: Bảng siêu tham số đầy đủ của các lần huấn luyện"))
S.append(("p", "Phụ lục này liệt kê toàn bộ tham số huấn luyện Ultralytics của bốn lần chạy, lấy trực tiếp từ tệp `args.yaml` mà thư viện ghi trong từng thư mục kết quả. Cả bốn lần chỉ khác nhau ở trọng số khởi tạo và kích thước ảnh (Bảng B.2); "
              f"{len(common)} tham số còn lại giống hệt nhau (Bảng B.3 đến B.9)."))
S.append(("caption", "Bảng B.1. Môi trường thực nghiệm"))
S.append(("table", ["Thành phần", "Giá trị"], [
    ["Nền tảng", "Google Colab"], ["GPU", ENV["gpu"]], ["Thư viện huấn luyện", f"Ultralytics {ENV['ultralytics']}"], ["PyTorch", ENV["torch"]],
    ["Lưu trữ kết quả", "Google Drive (`MyDrive/KHDLUD_chuong3/runs/`)"],
    ["Dữ liệu", "1.402 ảnh train, 401 ảnh val, 201 ảnh test (bộ chia mục 3.1.1)"],
    ["Số vòng lặp mỗi epoch", f"{-(-1402 // 16)} (1.402 ảnh chia cho batch 16); {iters:,} vòng lặp sau 50 epoch".replace(",", ".")],
], [5.0, 11.4]))
S.append(("caption", "Bảng B.2. Phần khác nhau giữa bốn lần huấn luyện"))
rows = [["Trọng số khởi tạo"] + [f"`{TRAIN[r]['weights']}`" for r in RUNS],
        ["Kích thước ảnh (imgsz)"] + [str(TRAIN[r]["imgsz"]) for r in RUNS],
        ["Số tham số (triệu)"] + [vn(TRAIN[r]["so_tham_so_trieu"], 2) for r in RUNS],
        ["Số epoch đã chạy"] + [str(TRAIN[r]["so_epoch_chay"]) for r in RUNS],
        ["Epoch có mAP50-95 (val) cao nhất"] + [str(TRAIN[r]["epoch_tot_nhat"]) for r in RUNS],
        ["Thời gian huấn luyện (phút)"] + [vn(TRAIN[r]["thoi_gian_phut"], 1) for r in RUNS],
        ["Thư mục kết quả (name)"] + [f"`{ARGS[r]['name']}`" for r in RUNS]]
S.append(("table", ["Chỉ tiêu"] + [LABEL[r] for r in RUNS], rows, [4.6, 2.9, 2.9, 2.9, 3.1]))

n = 3
for gi, (gname, keys) in enumerate(GROUPS):
    keys = [k for k in keys if k in common]
    S.append(("caption", f"Bảng B.{n}. {gname}")); n += 1
    rws = []
    for k in keys:
        src = "Đặt trong notebook" if k in SET_IN_NOTEBOOK else "Mặc định"
        rws.append([f"`{k}`", f"`{pretty_value(k, common[k])}`", src, DESC.get(k, GENERIC.get(gi, ""))])
    S.append(("table", ["Tham số", "Giá trị", "Nguồn", "Ý nghĩa"], rws, [2.9, 3.4, 2.3, 7.8]))
S.append(("p", "Ghi chú: cột Nguồn là \"Đặt trong notebook\" cho những tham số được truyền tường minh trong lời gọi huấn luyện của `chuong3_huan_luyen.ipynb`; \"Mặc định\" là giá trị mặc định của phiên bản Ultralytics đã dùng. "
              "Tham số tăng cường dữ liệu trùng với Bảng 2.8."))

# ---------------------------------------------------------------- renderers
def md_inline(t: str) -> str:
    return re.sub(r"\[\[(.*?)\]\]", r"**[CẦN BỔ SUNG: \1]**", t)


def to_md() -> str:
    out = ["# Phụ lục", "", "> Sinh bởi `scripts/build_appendix.py` từ `results/chapter3/`. Bản Word: `appendix.docx`.", ""]
    for s in S:
        k = s[0]
        if k == "h2": out += [f"## {s[1]}", ""]
        elif k == "h3": out += [f"### {s[1]}", ""]
        elif k == "p": out += [md_inline(s[1]), ""]
        elif k == "code": out += ["```", s[1], "```", ""]
        elif k == "caption": out += [f"**{s[1]}**", ""]
        elif k == "table":
            out += ["| " + " | ".join(s[1]) + " |", "|" + "---|" * len(s[1])]
            out += ["| " + " | ".join(md_inline(c).replace("|", "/") for c in r) + " |" for r in s[2]] + [""]
    return "\n".join(out)


TOK = re.compile(r"(`[^`]+`|\[\[.*?\]\])")


def font(run, size=13, mono=False, bold=None):
    name = "Courier New" if mono else "Times New Roman"
    run.font.name = name; run.font.size = Pt(size)
    if bold is not None: run.bold = bold
    rpr = run._element.get_or_add_rPr(); f = rpr.find(qn("w:rFonts"))
    if f is None: f = OxmlElement("w:rFonts"); rpr.append(f)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): f.set(qn(a), name)


def runs(par, text, size=13, bold=None):
    for part in TOK.split(text):
        if not part: continue
        if part.startswith("`"): font(par.add_run(part[1:-1]), size - 1, mono=True, bold=bold)
        elif part.startswith("[["):
            r = par.add_run("[CẦN BỔ SUNG: " + part[2:-2] + "]"); font(r, size, bold=bold); r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        else: font(par.add_run(part), size, bold=bold)


def shade(cell, fill):
    tcpr = cell._element.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill); tcpr.append(shd)


def to_docx(path: Path) -> None:
    doc = Document()
    sec = doc.sections[0]; sec.left_margin = sec.right_margin = Cm(2.5); sec.top_margin = sec.bottom_margin = Cm(2.5)
    doc.styles["Normal"].font.name = "Times New Roman"; doc.styles["Normal"].font.size = Pt(13)
    for s in S:
        k = s[0]
        if k in ("h2", "h3"):
            p = doc.add_paragraph(style="Heading 2" if k == "h2" else "Heading 3"); p.clear()
            r = p.add_run(s[1]); font(r, 14 if k == "h2" else 13, bold=True); r.font.color.rgb = RGBColor(0, 0, 0)
        elif k == "caption":
            p = doc.add_paragraph(style="Heading 5"); p.clear(); p.paragraph_format.keep_with_next = True
            r = p.add_run(s[1]); font(r, 12, bold=True); r.font.color.rgb = RGBColor(0, 0, 0)
        elif k == "p":
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; runs(p, s[1])
        elif k == "code":
            for line in s[1].splitlines():
                p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1); p.paragraph_format.space_after = Pt(0)
                font(p.add_run(line), 11, mono=True)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif k == "table":
            header, rows, widths = s[1], s[2], s[3]
            t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
            for i, h in enumerate(header):
                c = t.rows[0].cells[i]; c.text = ""; runs(c.paragraphs[0], h, 10.5, bold=True); shade(c, "D9E2F3")
                c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            trpr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trpr.append(th)   # repeat header row
            for r in rows:
                cells = t.add_row().cells
                for i, v in enumerate(r):
                    cells[i].text = ""; runs(cells[i].paragraphs[0], v, 10.5)
            for row in t.rows:
                for i, w in enumerate(widths): row.cells[i].width = Cm(w)
            doc.add_paragraph().paragraph_format.space_after = Pt(4)
    doc.save(path)


if __name__ == "__main__":
    (ROOT / "report" / "appendix.md").write_text(to_md(), encoding="utf-8")
    to_docx(ROOT / "report" / "appendix.docx")
    print("wrote report/appendix.md and report/appendix.docx |", len(common), "common params |", n - 3, "parameter tables | runs MB:", RUNS_MB)
