"""Build the APA 7 reference list (Markdown + Word with hanging indent).

Markup inside entries:  *italic*   and   [[text that still needs the author's input]] (highlighted yellow in Word).
Run:  .venv/Scripts/python scripts/build_references.py
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]

# ---- Vietnamese-language sources (outlet used as author, matching the in-text citations of the report) ----
VI = [
    "Bộ Xây dựng. (2025, [[ngày tháng]]). *[[Tiêu đề bài trên moc.gov.vn]]*. [[URL]]",
    "Cổng thông tin điện tử Hà Tĩnh. (2026, 30 tháng 3). *Từ 1/4, triển khai thêm chức năng mới trên VNeID*. "
    "https://hatinh.gov.vn/vi/bai-viet/tu-14-trien-khai-them-chuc-nang-moi-tren-vneid",
    "Đại biểu Nhân dân. (2024, 25 tháng 9). *TP. Hồ Chí Minh: Kiến nghị xử phạt chủ đầu tư Dự án hầm chui nút giao Nguyễn Văn Linh – Nguyễn Hữu Thọ*. "
    "https://daibieunhandan.vn/tp-ho-chi-minh-kien-nghi-xu-phat-chu-dau-tu-du-an-ham-chui-nut-giao-nguyen-van-linh-nguyen-huu-tho-10347453.html",
    "Đại biểu Nhân dân. (2025, 19 tháng 10). *TP. Hồ Chí Minh: Yêu cầu khắc phục hư hỏng đường ĐT741 và tạo lực Bắc Tân Uyên – Phú Giáo – Bàu Bàng*. "
    "https://daibieunhandan.vn/tp-ho-chi-minh-yeu-cau-khac-phuc-hu-hong-duong-dt741-va-tao-luc-bac-tan-uyen-phu-giao-bau-bang-10390931.html",
    "Đại biểu Nhân dân. (2026, 29 tháng 5). *[[TP. Hồ Chí Minh: Yêu cầu khẩn trương khắc phục hư hỏng mặt đường nút giao Tân Vạn, kiểm tra tiêu đề và ngày]]*. "
    "https://daibieunhandan.vn/tp-ho-chi-minh-yeu-cau-khan-truong-khac-phuc-hu-hong-mat-duong-nut-giao-tan-van-10418507.html",
    "Lao Động. (n.d.). *[[Tiêu đề bài báo]]*. [[URL]]",
    "Nhà Đầu tư. (2024, [[ngày tháng]]). *[[Tiêu đề bài báo về iHanoi và 40 điểm camera giao thông]]*. [[URL]]",
    "Tạp chí Tòa án nhân dân. (2024, 26 tháng 6). *Quảng Trị: Tiềm ẩn nhiều rủi ro về giao thông trên tuyến đường gần cửa khẩu La Lay*. "
    "https://tapchitoaan.vn/quang-tri-tiem-an-nhieu-rui-ro-ve-giao-thong-tren-tuyen-duong-gan-cua-khau-la-lay11268.html",
    "Trần Đình Anh Huy. (n.d.). *Bài 1: Tổng quan về khoa học dữ liệu (P1)* [Bài giảng PowerPoint]. Học phần Khoa học dữ liệu ứng dụng, [[tên trường]].",
    "Tuổi Trẻ. (n.d.). *[[Tiêu đề bài báo về người đi xe máy sụp ổ gà tại quận Bình Tân]]*. [[URL]]",
    "Tuổi Trẻ. (2025, 4 tháng 10). *Đường Kha Vạn Cân xuống cấp: “Combo” ngập, bụi và xe khách dừng đỗ bát nháo*. "
    "https://tuoitre.vn/duong-kha-van-can-xuong-cap-combo-ngap-bui-va-xe-khach-dung-do-bat-nhao-20251003163507294.htm",
    "VietNamNet. (2026, [[ngày tháng]]). *[[Tiêu đề bài báo]]*. [[URL]]",
    "Znews. (2026, 17 tháng 7). *50 tính năng mới trên VNeID*. https://znews.vn/50-tinh-nang-moi-tren-vneid-post1669922.html",
]

# ---- English-language sources ----
EN = [
    "Arya, D., Maeda, H., Ghosh, S. K., Toshniwal, D., & Sekimoto, Y. (2024). RDD2022: A multi-national image dataset for automatic road damage detection. "
    "*Geoscience Data Journal, 11*(4), 846–862. https://doi.org/10.1002/gdj3.260",
    "Giordani, E., Arcioni, L., Gil-Martín, M., & Marini, M. R. (2025). *Road Damage Dataset: Potholes, Cracks and Manholes* (Version 0.1.0) [Data set]. "
    "Zenodo. https://doi.org/10.5281/zenodo.17834373",
    "Jocher, G., Qiu, J., & Chaurasia, A. (2023). *Ultralytics YOLO* (Version 8.0.0) [Computer software]. Ultralytics. https://github.com/ultralytics/ultralytics",
    "Khanam, R., & Hussain, M. (2024). *YOLOv11: An overview of the key architectural enhancements* (arXiv:2410.17725). arXiv. https://doi.org/10.48550/arXiv.2410.17725",
    "Lin, T.-Y., Maire, M., Belongie, S., Hays, J., Perona, P., Ramanan, D., Dollár, P., & Zitnick, C. L. (2014). Microsoft COCO: Common objects in context. "
    "In D. Fleet, T. Pajdla, B. Schiele, & T. Tuytelaars (Eds.), *Computer vision – ECCV 2014* (Lecture Notes in Computer Science, Vol. 8693, pp. 740–755). "
    "Springer. https://doi.org/10.1007/978-3-319-10602-1_48",
    "Liu, W., Anguelov, D., Erhan, D., Szegedy, C., Reed, S., Fu, C.-Y., & Berg, A. C. (2016). SSD: Single shot multibox detector. "
    "In B. Leibe, J. Matas, N. Sebe, & M. Welling (Eds.), *Computer vision – ECCV 2016* (Lecture Notes in Computer Science, Vol. 9905, pp. 21–37). "
    "Springer. https://doi.org/10.1007/978-3-319-46448-0_2",
    "Maeda, H., Sekimoto, Y., Seto, T., Kashiyama, T., & Omata, H. (2018). Road damage detection and classification using deep neural networks with smartphone images. "
    "*Computer-Aided Civil and Infrastructure Engineering, 33*(12), 1127–1141. https://doi.org/10.1111/mice.12387",
    "Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object detection. "
    "In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)* (pp. 779–788). IEEE. https://doi.org/10.1109/CVPR.2016.91",
    "Ren, S., He, K., Girshick, R., & Sun, J. (2015). Faster R-CNN: Towards real-time object detection with region proposal networks. "
    "In C. Cortes, N. Lawrence, D. Lee, M. Sugiyama, & R. Garnett (Eds.), *Advances in neural information processing systems* (Vol. 28, pp. 91–99). Curran Associates.",
    "Sapkota, R., & Karkee, M. (2025). *Ultralytics YOLO evolution: An overview of YOLO27, YOLO26, YOLO11, YOLOv8, and YOLOv5 object detectors for computer vision and pattern recognition* "
    "(arXiv:2510.09653). arXiv. https://doi.org/10.48550/arXiv.2510.09653",
    "VBear Media. (2024). *Motorbike rider falls into puddle on pothole-ridden road in Quảng Trị, Vietnam* [Video]. https://vbear.media/library/7237/",
]

TODO_TABLE = [
    ("Bộ Xây dựng (2025)", "Chưa xác định được bài. Ứng viên trên trang của Bộ: “TP.HCM sẽ sáp nhập Sở Giao thông Công chánh và Sở Xây dựng” "
     "(https://moc.gov.vn/vn/tin-tuc/1184/84679/tp-hcm-se-sap-nhap-so-giao-thong-cong-chanh-va-so-xay-dung.aspx) hoặc “TP. Hồ Chí Minh: Ông Trần Quang Lâm được giao quyền Giám đốc Sở Xây dựng” "
     "(https://moc.gov.vn/vn/tin-tuc/1184/85307/tp--ho-chi-minh--ong-tran-quang-lam-duoc-giao-quyen-giam-doc-so-xay-dung.aspx). Mình chưa mở hai bài này để đối chiếu câu “hoạt động từ 01/5/2025”. "
     "Phương án khác: dẫn Tuổi Trẻ, “Sở Xây dựng TP.HCM sau hợp nhất hoạt động từ ngày 1-5” (https://tuoitre.vn/so-xay-dung-tp-hcm-sau-hop-nhat-hoat-dong-tu-ngay-1-5-2025041812534276.htm), ngày đăng suy từ đường dẫn là 18/4/2025."),
    ("Đại biểu Nhân dân (2026)", "Ứng viên: bài 29/5/2026 về nút giao Tân Vạn và đường Nguyễn Xiển. Tiêu đề và ngày lấy từ kết quả tìm kiếm, chưa mở bài. Có thêm một bài khác có thể là bài bạn dùng: "
     "https://daibieunhandan.vn/tp-ho-chi-minh-van-tiem-an-nguy-co-mat-an-toan-giao-thong-tai-nhieu-tuyen-duong-10415752.html"),
    ("Lao Động (n.d.)", "Không tìm thấy bài về đường xã Húc Nghì. Bạn ghi chú sẽ mở bài để lấy ngày đăng: cần tiêu đề, ngày và đường dẫn."),
    ("Nhà Đầu tư (2024)", "Không tìm thấy bài nói iHanoi tích hợp 40 điểm camera giao thông. Có thể đây là đường dẫn vietnam.vn trong bản nháp cũ của bạn (bị chặn 403 nên mình không đọc được): "
     "https://www.vietnam.vn/can-canh-he-thong-camera-ai-giam-sat-tri-thoi-giao-thong-bua-au-tren-duong"),
    ("Tuổi Trẻ (n.d.), vụ ở quận Bình Tân", "Không xác định được bài Tuổi Trẻ. Mình chỉ thấy bài của Pháp Luật TP.HCM về cùng kiểu vụ việc (https://plo.vn/1-nguoi-tu-vong-do-sup-o-ga-tren-duong-so-gtvt-tphcm-chi-dao-kiem-tra-post707864.html), "
     "chưa chắc cùng vụ."),
    ("VietNamNet (2026)", "Không tìm thấy bài VietNamNet nói người dân phải tự chụp ảnh, bật định vị, nhập mô tả khi phản ánh. Cần đường dẫn."),
    ("Trần Đình Anh Huy (n.d.)", "Bài giảng “Bài 1: Tổng quan về khoa học dữ liệu (P1)”, slide 7 có đúng định nghĩa DSS và ví dụ GPS (file `bai1-_tong_quan_khdl (2).pptx`). "
     "Tập tin có ngày sửa 20/02/2025, nếu muốn có thể ghi (2025) thay cho n.d. Cần điền tên trường theo trang bìa báo cáo."),
]

TEXT_FIXES = [
    "“Maeda (2018)” (Lời giới thiệu/Mở đầu, mục 1) → “Maeda và cộng sự (2018)”: bài có 5 tác giả.",
    "“(Sapkota và cộng sự, 2025)” (2 chỗ ở Chương 1) → “(Sapkota & Karkee, 2025)”: bài chỉ có 2 tác giả.",
    "Bộ dữ liệu: “do Lorenzo Arcioni công bố trên Kaggle” (mục 2.1.1) → ghi nguồn là “Giordani và cộng sự (2025)”, vì bản Zenodo có 4 người tạo (Giordani, Arcioni, Gil-Martín, Marini); có thể nói thêm “đăng tải trên Kaggle bởi Lorenzo Arcioni”.",
    "“(Tạp chí Tòa án nhân dân, n.d.)” (mục 3.4.2) → “(Tạp chí Tòa án nhân dân, 2024)”. Lưu ý bài này nêu xe tải nặng đi qua xã Húc Nghì nhưng mô tả đoạn đường bị hư hỏng là đường Hồ Chí Minh nhánh Tây, không nêu rõ đường Húc Nghì.",
    "Câu “tải trọng xe lớn trên các trục kết nối khu công nghiệp như ĐT741 (Đại biểu Nhân dân, 2025)” (Chương 1): bài 19/10/2025 mình đọc không có ý này (chỉ nói ĐT741 là đường BOT hư hỏng chưa sửa). Bạn đối chiếu nguồn hoặc đổi sang bài khác.",
    "Tiêu đề bài Sapkota & Karkee đã đổi qua các phiên bản (bản hiện tại nhắc YOLO27). Danh mục dùng tiêu đề của bản mới nhất; nếu bạn đọc bản 2025 thì tiêu đề có thể khác và cần chỉnh theo bản bạn đã đọc.",
    "Khi một nguồn báo có tên tác giả, APA 7 ưu tiên ghi tác giả thay vì tên báo (ví dụ Quang Phương 2024, Văn Dũng 2025, Châu Tuấn 2025). Mình giữ tên báo làm tác giả để khớp trích dẫn hiện có trong báo cáo, bạn đổi nếu muốn.",
]


def to_markdown() -> str:
    def lst(items):
        return "\n\n".join(re.sub(r"\[\[(.*?)\]\]", r"**[CẦN BỔ SUNG: \1]**", it) for it in items)

    out = ["# Danh mục tài liệu tham khảo (APA 7)", "",
           "> File này do `scripts/build_references.py` sinh ra. Bản Word có thụt dòng treo: `references_apa.docx`.",
           "> Mục có chữ **[CẦN BỔ SUNG]** là chỗ mình chưa xác minh được nguồn, bạn cần điền hoặc đối chiếu.", "",
           "## Tài liệu tiếng Việt", "", lst(VI), "", "## Tài liệu tiếng Anh", "", lst(EN), "",
           "## Nguồn cần bạn xác nhận hoặc bổ sung", "", "| Nguồn | Tình trạng |", "|---|---|"]
    out += [f"| {a} | {b.replace('|', '/')} |" for a, b in TODO_TABLE]
    out += ["", "## Sửa trích dẫn trong văn bản cho khớp danh mục", ""] + [f"{i}. {t}" for i, t in enumerate(TEXT_FIXES, 1)]
    return "\n".join(out) + "\n"


TOKEN = re.compile(r"(\*[^*]+\*|\[\[.*?\]\])")


PLACEHOLDER = re.compile(r"(\[\[.*?\]\])")


def _emit(par, text: str, italic: bool) -> None:
    """Write text; [[...]] becomes a yellow-highlighted placeholder. italic applies to all pieces."""
    for piece in PLACEHOLDER.split(text):
        if not piece:
            continue
        todo = piece.startswith("[[")
        run = par.add_run("[CẦN BỔ SUNG: " + piece[2:-2] + "]" if todo else piece)
        run.italic = italic or None
        if todo:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        run.font.name = "Times New Roman"; run.font.size = Pt(13)
        rpr = run._element.get_or_add_rPr(); fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts"); rpr.append(fonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(attr), "Times New Roman")


def add_runs(par, text: str) -> None:
    for part in re.split(r"(\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("*") and part.endswith("*"):
            _emit(par, part[1:-1], italic=True)
        else:
            _emit(par, part, italic=False)


def to_docx(path: Path) -> None:
    doc = Document()
    sec = doc.sections[0]; sec.left_margin = sec.right_margin = Cm(3); sec.top_margin = sec.bottom_margin = Cm(2.5)
    for heading, items in (("Tài liệu tiếng Việt", VI), ("Tài liệu tiếng Anh", EN)):
        h = doc.add_paragraph(); h.paragraph_format.space_before = Pt(10); h.paragraph_format.space_after = Pt(6)
        r = h.add_run(heading); r.bold = True; r.font.name = "Times New Roman"; r.font.size = Pt(13)
        for it in items:
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(1.27); pf.first_line_indent = Cm(-1.27)   # APA hanging indent
            pf.space_after = Pt(6); pf.line_spacing = 1.3
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_runs(p, it)
    doc.save(path)


if __name__ == "__main__":
    (ROOT / "report" / "references_apa.md").write_text(to_markdown(), encoding="utf-8")
    to_docx(ROOT / "report" / "references_apa.docx")
    print("wrote report/references_apa.md and report/references_apa.docx |", len(VI), "Vietnamese,", len(EN), "English entries")
