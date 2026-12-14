"""Phần Giới thiệu và Foundation, sinh từ tokens.json."""
import re
from lib import add, tags, ul, table, code, note, prev, ic, h3, esc, sev, status, cls_tag, SIM

COLOR_GROUPS = [
    ("Neutral", "Nền, bề mặt, viền và chữ. Dùng cho mọi màn hình.",
     ["bg", "surface", "surface-2", "surface-3", "border", "border-strong", "ink", "ink-muted", "ink-subtle"]),
    ("Brand", "Chỉ cho hành động và điều hướng: nút chính, liên kết, mục đang chọn, vòng focus.",
     ["brand", "brand-hover", "brand-soft", "brand-ink", "on-brand", "focus"]),
    ("Mức độ nghiêm trọng", "Ba mức, độ sáng giảm dần. Luôn đi kèm 1–3 vạch và chữ.",
     ["sev-1", "on-sev-1", "sev-2", "on-sev-2", "sev-3", "on-sev-3"]),
    ("Trạng thái ổ gà", "Năm trạng thái vòng đời. Luôn đi kèm biểu tượng và chữ.",
     ["st-pending", "st-pending-bg", "st-verified", "st-verified-bg", "st-assigned", "st-assigned-bg",
      "st-fixed", "st-fixed-bg", "st-reopened", "st-reopened-bg"]),
    ("Loại đối tượng", "`cls-*` cho giao diện, `box-*` cho hộp vẽ trên ảnh (cố định mọi chế độ).",
     ["cls-pothole", "cls-crack", "cls-manhole", "box-pothole", "box-crack", "box-manhole", "box-ink"]),
    ("Phản hồi và độ tin cậy", "Thành công, cảnh báo, lỗi; ba vùng của thanh độ tin cậy.",
     ["success", "warning", "danger", "on-danger", "live", "conf-accept", "conf-review", "conf-reject", "conf-track"]),
    ("Cảnh báo lái xe", "Chỉ dùng cho lớp phủ A2 trên app.", ["alert-bg", "alert-ink", "alert-rim"]),
    ("Bản đồ và heatmap", "Nền bản đồ trung tính và dải mật độ 5 bậc.",
     ["map-land", "map-road", "map-water", "heat-1", "heat-2", "heat-3", "heat-4", "heat-5"]),
    ("Lớp phủ", "Nền sau hộp thoại, thẻ trong suốt, toast đảo màu.", ["scrim", "glass", "toast-bg", "toast-ink"]),
]

CONTRAST_PAIRS = [
    ("ink", "bg", 4.5), ("ink", "surface", 4.5), ("ink", "surface-2", 4.5), ("ink-muted", "surface", 4.5),
    ("ink-muted", "surface-2", 4.5), ("ink-subtle", "surface", 4.5), ("ink-subtle", "bg", 4.5),
    ("on-brand", "brand", 4.5), ("brand", "surface", 4.5), ("brand-ink", "brand-soft", 4.5),
    ("on-sev-1", "sev-1", 4.5), ("on-sev-2", "sev-2", 4.5), ("on-sev-3", "sev-3", 4.5),
    ("st-pending", "st-pending-bg", 4.5), ("st-verified", "st-verified-bg", 4.5), ("st-assigned", "st-assigned-bg", 4.5),
    ("st-fixed", "st-fixed-bg", 4.5), ("st-reopened", "st-reopened-bg", 4.5),
    ("cls-pothole", "surface", 3), ("cls-crack", "surface", 3), ("cls-manhole", "surface", 3),
    ("success", "surface", 4.5), ("warning", "surface", 4.5), ("danger", "surface", 4.5), ("on-danger", "danger", 4.5),
    ("toast-ink", "toast-bg", 4.5), ("alert-ink", "alert-bg", 7), ("box-ink", "box-pothole", 4.5), ("box-ink", "box-crack", 4.5),
    ("border-strong", "surface", 3), ("focus", "bg", 3), ("focus", "surface", 3),
]


def resolve(tokens):
    themes = [t["id"] for t in tokens["color"]["themes"]]
    raw = {t["name"]: t["value"] for t in tokens["color"]["tokens"]}

    def val(name, th, depth=0):
        v = raw[name]
        v = v if isinstance(v, str) else v.get(th, v.get(themes[0]))
        m = re.fullmatch(r"\{([^}]+)\}", v)
        return val(m.group(1), th, depth + 1) if m and depth < 16 else v
    return themes, {n: {th: val(n, th) for th in themes} for n in raw}


def lum(hexv):
    h = hexv.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)


def build(tokens):
    themes, C = resolve(tokens)
    usage = {t["name"]: t.get("usage", "") for t in tokens["color"]["tokens"]}

    # ---------------- Giới thiệu ----------------
    add("Bắt đầu", "overview", "Tổng quan", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>v1.2 · 18/11/2026</span></p>
<h1>Smart Road Eyes Design System</h1>
<p class="doc-lead">Bộ tiêu chuẩn thiết kế chung cho hệ thống phát hiện ổ gà, vết nứt và nắp cống bằng YOLO. Một bộ token, một thư viện thành phần, ba sản phẩm: app người dân, dashboard quản lý và CMS nằm trong dashboard.</p>
<div class="doc-grid">
  <a class="doc-link-card" href="#color"><b>{ic("palette")}Foundation</b><span>Màu sáng/tối, chữ, khoảng cách, bo góc, bóng, icon, lưới và responsive.</span></a>
  <a class="doc-link-card" href="#c-button"><b>{ic("cubes")}Components</b><span>28 thành phần, mỗi thành phần có anatomy, biến thể, trạng thái, Do &amp; Don't, accessibility và code.</span></a>
  <a class="doc-link-card" href="#p-form"><b>{ic("diagram-project")}Patterns</b><span>Form, tìm kiếm và lọc, bảng dữ liệu, thông báo, xác nhận, tương tác bản đồ.</span></a>
  <a class="doc-link-card" href="#product-citizen"><b>{ic("mobile-screen")}Sản phẩm</b><span>Quy tắc bố cục và mật độ riêng cho Citizen App và Dashboard/CMS.</span></a>
</div>
<h3 id="overview-files">Tệp nguồn</h3>
{table(["Tệp", "Vai trò", "Ai dùng"], [
    ["<code>tokens.json</code>", "Nguồn sự thật của mọi token (màu 2 chế độ, chữ, khoảng cách, bo góc, bóng, kích thước).", "Designer, Developer"],
    ["<code>tokens.css</code>", "Sinh từ tokens.json bằng <code>scripts/build_tokens_css.py</code>. Không sửa tay.", "Developer"],
    ["<code>components/bundle.css</code>", "Lớp CSS của mọi thành phần, tiền tố <code>rd-</code>.", "Developer"],
    ["<code>docs.html</code>", "Trang tài liệu này, sinh bằng <code>scripts/ds_docs/build.py</code>.", "Mọi người"],
    ["<code>README.md</code>", "Bản tóm tắt quy tắc dạng chữ.", "Mọi người"],
])}
<h3 id="overview-load">Cách nạp</h3>
<p>Nạp theo đúng thứ tự. Đặt <code>data-theme</code> trên <code>&lt;html&gt;</code>: app mặc định <code>dark</code>, dashboard mặc định <code>light</code>.</p>
{code("""
<html lang="vi" data-theme="light">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap">
<link rel="stylesheet" href="design_system/tokens.css">
<link rel="stylesheet" href="design_system/components/bundle.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/js/all.min.js"></script>
""")}
<h3 id="overview-tags">Nhãn trong tài liệu</h3>
{table(["Nhãn", "Ý nghĩa"], [
    [tags(["shared"]), "Dùng chung cho cả ba sản phẩm."],
    [tags(["citizen"]), "Chỉ dùng trên app người dân (mobile)."],
    [tags(["dash"]), "Chỉ dùng trên dashboard quản lý và CMS (desktop)."],
    [tags(["new"]), "Thành phần hoặc lớp thêm ở v1.1–v1.2 để đủ bộ bàn giao."],
    [tags(["prop"]), "Quy tắc chưa có trong nguồn, đưa ra để nhóm duyệt. Chưa được coi là chuẩn."],
])}
''')

    add("Bắt đầu", "principles", "Nguyên tắc", f'''
<p class="doc-eyebrow">{tags(["shared"])}</p>
<h2>Nguyên tắc</h2>
<p class="doc-lead">Bốn nguyên tắc kế thừa từ brief và README. Khi một quyết định thiết kế chưa có quy tắc, chọn phương án phục vụ nguyên tắc đứng trước.</p>
{table(["#", "Nguyên tắc", "Hệ quả trên giao diện"], [
    ["1", "<b>Lái xe là an toàn trước</b>", "Chế độ lái: chạm tối đa một lần, vùng chạm ≥ <code>touch-drive</code> 56px, không ô nhập chữ, cảnh báo đọc được dưới 2 giây và tự ẩn."],
    ["2", "<b>Trung thực về mô hình</b>", "Luôn hiện độ tin cậy bằng số; dùng \"phát hiện\", \"nghi ngờ\", không bao giờ \"chắc chắn\". Màn hình dùng dữ liệu mẫu luôn có huy hiệu <code>rd-sim</code>."],
    ["3", "<b>Chỗ nào cần sửa trước</b>", "Màn hình quản lý sắp theo điểm ưu tiên và mức độ; chi tiết ổ gà luôn giải thích vì sao điểm cao."],
    ["4", "<b>Không chỉ dựa vào màu</b>", "Mức độ có vạch, trạng thái có biểu tượng và chữ, loại có biểu tượng riêng. Nắp cống luôn mờ và không vào cảnh báo hay điểm ưu tiên."],
])}
<h3 id="principles-voice">Giọng văn</h3>
{ul(["Tiếng Việt có dấu, câu ngắn, xưng \"bạn\", không hù doạ. Viết hoa chữ đầu câu, không viết hoa mọi từ.",
     "Nhãn nút là động từ chỉ đúng việc: \"Xác minh\", \"Giao việc\", \"Lưu thay đổi\", \"Thử lại\". Không dùng \"OK\".",
     "App người dân không có thuật ngữ ML (mAP, NMS, confidence). Dashboard/CMS dùng \"độ tin cậy\" kèm phần trăm.",
     "Số kiểu Việt Nam: <code>0,50</code>, <code>1.284</code>, ngày <code>dd/mm/yyyy</code>, giờ <code>hh:mm:ss</code>.",
     "Không emoji. Mã dữ liệu (<code>Nhe</code>, <code>cho_xac_minh</code>) chỉ ở mã nguồn; giao diện hiện nhãn có dấu."])}
''')

    # ---------------- Màu ----------------
    parts = [f'<p class="doc-eyebrow">{tags(["shared"])}<span>Foundation</span></p><h2>Color</h2>'
             '<p class="doc-lead">Mọi màu là token có giá trị cho hai chế độ Sáng và Tối. Không viết mã màu trực tiếp trong thành phần. '
             'Màu thương hiệu tách hẳn khỏi màu ngữ nghĩa: <code>brand</code> không bao giờ mang nghĩa mức độ hay trạng thái.</p>']
    for title, desc, names in COLOR_GROUPS:
        gid = "color-" + re.sub(r"[^a-z]+", "-", names[0])
        rows = []
        for n in names:
            vl, vd = C[n]["light"], C[n]["dark"]
            vals = f'<span class="doc-val">{esc(vl)}</span>' + ("" if vl == vd else f'<br><span class="doc-val">{esc(vd)}</span>')
            sw = (f'<span class="doc-sw-pair"><span data-theme="light"><span class="doc-sw" style="background:var(--{n})" title="Sáng"></span></span>'
                  f'<span data-theme="dark"><span class="doc-sw" style="background:var(--{n})" title="Tối"></span></span></span>')
            rows.append([sw, f"<code>--{n}</code>", vals, usage[n].replace("`", "")])
        parts.append(f'<h3 id="{gid}">{title}</h3><p>{desc.replace("`", "")}</p>' + table(["Sáng · Tối", "Token", "Giá trị", "Dùng cho"], rows))

    rows, fails = [], []
    for fg, bg, need in CONTRAST_PAIRS:
        cells = []
        for th in themes:
            a, b = C[fg][th], C[bg][th]
            if not a.startswith("#") or not b.startswith("#"):
                cells.append("—")
                continue
            r = ratio(a, b)
            ok = r >= need
            if not ok:
                fails.append(f"{fg} trên {bg} ({th}): {r:.2f}:1, cần {need}:1")
            cells.append(f'<span class="{"doc-pass" if ok else "doc-fail"}">{r:.2f}:1 {"Đạt" if ok else "Chưa đạt"}</span>')
        rows.append([f"<code>{fg}</code> trên <code>{bg}</code>", f"{need}:1", *cells])
    parts.append('<h3 id="color-contrast">Độ tương phản (tính từ tokens.json)</h3>'
                 '<p>Ngưỡng WCAG 2.1: 4,5:1 cho chữ thường, 3:1 cho viền điều khiển, vòng focus, biểu tượng mang nghĩa; cảnh báo A2 yêu cầu 7:1 (AAA). Bảng tự tính lại mỗi lần build.</p>'
                 + table(["Cặp màu", "Yêu cầu", "Sáng", "Tối"], rows))
    parts.append('<h3 id="color-rules">Quy tắc</h3>' + ul([
        "Chữ trên nền nào thì dùng đúng cặp đã ghi ở cột \"Dùng cho\"; cặp chưa có trong bảng tương phản phải kiểm tra trước khi dùng.",
        "Ưu tiên Cao / Trung bình / Thấp dùng lại <code>sev-3</code> / <code>sev-2</code> / <code>surface-3</code> vì cùng nghĩa \"gấp tới đâu\", nhưng luôn hiện dạng ô số, không dạng vạch.",
        "Các token <code>sev-*</code>, <code>box-*</code>, <code>alert-*</code>, <code>heat-*</code> giữ nguyên ở hai chế độ để người dùng nhớ màu.",
        "Ba mức độ phải phân biệt được khi chuyển sang thang xám. Kiểm tra lại mỗi khi đổi <code>sev-*</code>.",
    ]))
    add("Foundation", "color", "Color", "".join(parts))

    # ---------------- Chữ ----------------
    fam = tokens["type"]["families"]
    rows = []
    for g in tokens["type"]["groups"]:
        rows.append(f'<h4>{g["name"]}</h4>')
        for s in g["styles"]:
            ls = f' · {s["letterSpacing"]}' if "letterSpacing" in s else ""
            sample = s.get("sample", "")
            upper = ' style="text-transform:uppercase"' if s["name"] == "t-overline" else ""
            rows.append(f'<div class="doc-type-row"><div class="doc-type-meta"><b>.{s["name"]}</b>{s["fontSize"]} / {s["lineHeight"]} · {s["fontWeight"]}{ls}</div>'
                        f'<div class="{s["name"]}"{upper} style="min-width:0;overflow-wrap:anywhere">{esc(sample)}</div></div>')
    add("Foundation", "typography", "Typography", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>Foundation</span></p><h2>Typography</h2>
<p class="doc-lead">Be Vietnam Pro cho mọi chữ: vẽ riêng cho tiếng Việt nên dấu chồng (ặ, ườ, ổ) không đè dòng. JetBrains Mono chỉ cho mã và toạ độ.</p>
{table(["Họ chữ", "Token", "Giá trị", "Dùng cho"], [
    ["Be Vietnam Pro", "<code>--font-sans</code>", f'<span class="doc-val">{esc(fam["sans"])}</span>', "Toàn bộ chữ giao diện. Trọng số 400, 500, 600, 700, 800."],
    ["JetBrains Mono", "<code>--font-mono</code>", f'<span class="doc-val">{esc(fam["mono"])}</span>', "Mã ổ gà (P-0007), mã xe (XE-009), toạ độ, đoạn code."],
])}
<h3 id="typography-scale">Thang chữ</h3>
<p>Dùng lớp <code>.t-*</code> hoặc đúng bộ giá trị tương ứng. Không tạo cỡ chữ ngoài thang.</p>
<div class="doc-preview"><div class="doc-preview__bar"><span>Thang chữ</span></div><div class="doc-stage" style="background:var(--surface)">{"".join(rows)}</div></div>
<h3 id="typography-rules">Quy tắc</h3>
{ul(["Số trong bảng, KPI, thời gian dùng <code>font-variant-numeric: tabular-nums</code> (lớp <code>rd-tnum</code>); cột số căn phải.",
     "Không dùng chữ dưới 12px. Chữ phụ tối thiểu <code>t-caption</code>.",
     "Tiêu đề dùng <code>text-wrap: balance</code>; đoạn văn tối đa khoảng 72 ký tự mỗi dòng.",
     "Dashboard dùng tối đa đến <code>t-h1</code> trong trang; <code>t-display</code> chỉ cho trang giới thiệu hoặc bìa báo cáo.",
     "Chế độ lái chỉ dùng <code>t-alert-title</code>, <code>t-alert-distance</code>, <code>t-drive-label</code> cho thông tin chính."])}
''')

    # ---------------- Spacing ----------------
    sp = tokens["spacing"]["tokens"]
    srows = [[f"<code>--{t['name']}</code>", f'<span class="doc-val">{t["value"]}</span>',
              f'<div class="doc-space-bar" style="width:{t["value"]}"></div>', t["usage"]] for t in sp]
    add("Foundation", "spacing", "Spacing", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>Foundation</span></p><h2>Spacing</h2>
<p class="doc-lead">Lưới 4px. Mọi khoảng đệm và khoảng cách giữa phần tử lấy từ thang dưới đây. Sắp xếp phần tử cùng cấp bằng <code>gap</code> của flex/grid, không dùng margin lẻ.</p>
{table(["Token", "Giá trị", "Minh hoạ", "Dùng cho"], srows)}
{table(["Ngữ cảnh", "Citizen App", "Dashboard/CMS"], [
    ["Lề màn hình", "<code>space-4</code> 16px", "<code>space-8</code> 32px (1440) · <code>space-6</code> 24px (&lt;1440)"],
    ["Khoảng giữa khối", "<code>space-4</code> 16px", "<code>space-6</code> 24px"],
    ["Đệm thẻ", "<code>space-4</code> 16px", "<code>space-4</code>/<code>space-5</code> 16/20px"],
    ["Đệm ô bảng", "—", "8px dọc · <code>space-3</code> 12px ngang"],
    ["Khoảng giữa nút trong nhóm", "<code>space-3</code> 12px", "<code>space-2</code> 8px"],
])}
''')

    # ---------------- Radius ----------------
    rr = tokens["radius"]["tokens"]
    add("Foundation", "radius", "Border Radius", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>Foundation</span></p><h2>Border Radius</h2>
<p class="doc-lead">Năm bậc bo góc, gán theo vai trò. Nút không bao giờ bo dạng viên thuốc; <code>radius-pill</code> chỉ cho huy hiệu trạng thái, chip lọc, công tắc và huy hiệu \"Dữ liệu mô phỏng\".</p>
{table(["Token", "Giá trị", "Minh hoạ", "Dùng cho"], [[f"<code>--{t['name']}</code>", f'<span class="doc-val">{t["value"]}</span>', f'<div class="doc-radius-box" style="border-radius:var(--{t["name"]})"></div>', t["usage"]] for t in rr])}
''')

    # ---------------- Shadow ----------------
    sh = tokens["shadow"]["tokens"]
    boxes = "".join(f'<div class="doc-col" style="align-items:center"><div class="doc-shadow-box" style="box-shadow:var(--{t["name"]})"></div><span class="doc-cap">{t["name"]}</span></div>' for t in sh)
    add("Foundation", "shadow", "Shadow", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>Foundation</span></p><h2>Shadow</h2>
<p class="doc-lead">Phân lớp bằng viền <code>border</code> là chính. Bóng chỉ dành cho thứ nổi lên trên nội dung. Thẻ, bảng, KPI không có bóng.</p>
{prev(f'<div class="doc-row" style="gap:40px;justify-content:center;padding:12px 0">{boxes}</div>', "Ba bậc bóng", split=True)}
{table(["Token", "Dùng cho", "Không dùng cho"], [
    ["<code>--shadow-1</code>", "Nút phân đoạn đang chọn, điểm đánh dấu và cụm trên bản đồ, núm công tắc.", "Thẻ, nút thường."],
    ["<code>--shadow-2</code>", "Menu thả xuống, chú giải và điều khiển nổi trên bản đồ, popup bản đồ, toast.", "Thẻ KPI, bảng."],
    ["<code>--shadow-3</code>", "Hộp thoại, ngăn kéo chi tiết.", "Mọi thứ nằm trong luồng trang."],
])}
''')

    # ---------------- Iconography ----------------
    icons = [("road-circle-exclamation", "Ổ gà"), ("bolt", "Vết nứt"), ("circle-dot", "Nắp cống"),
             ("hourglass-half", "Chờ xác minh"), ("circle-check", "Đã xác minh"), ("helmet-safety", "Đã giao việc"),
             ("check-double", "Đã sửa"), ("rotate-left", "Mở lại"), ("flask", "Dữ liệu mô phỏng"),
             ("gauge-high", "Tổng quan"), ("map-location-dot", "Bản đồ"), ("list", "Danh sách"), ("chart-column", "Thống kê"),
             ("inbox", "Hàng chờ duyệt"), ("sliders", "Cấu hình"), ("users", "Người dùng"), ("bullhorn", "Thông báo"),
             ("clock-rotate-left", "Nhật ký / Lịch sử"), ("car-side", "Lái xe"), ("camera", "Chụp"), ("film", "Video dashcam"),
             ("gear", "Cài đặt"), ("play", "Bắt đầu"), ("stop", "Dừng"), ("volume-high", "Giọng đọc"),
             ("location-crosshairs", "GPS / Về vị trí"), ("cloud-arrow-up", "Ngoại tuyến, chờ gửi"), ("magnifying-glass", "Tìm"),
             ("filter", "Lọc"), ("file-export", "Xuất"), ("xmark", "Đóng / Loại"), ("plus", "Thêm"), ("fire", "Lớp heatmap"),
             ("location-dot", "Lớp điểm"), ("circle-nodes", "Lớp cụm"), ("triangle-exclamation", "Cảnh báo / Lỗi"), ("circle-info", "Thông tin")]
    grid = "".join(f'<div class="doc-icon-cell">{ic(n)}<b>{l}</b><code>fa-{n}</code></div>' for n, l in icons)
    add("Foundation", "iconography", "Iconography", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>Foundation</span></p><h2>Iconography</h2>
<p class="doc-lead">Font Awesome 6 Free, kiểu Solid, phiên bản 6.5.2. Một ý nghĩa một biểu tượng, dùng thống nhất ở cả ba sản phẩm. Không emoji.</p>
<div class="doc-icon-grid">{grid}</div>
<h3 id="iconography-sizes">Kích thước</h3>
{table(["Ngữ cảnh", "Cỡ", "Màu"], [
    ["Trong huy hiệu", "11px", "Theo chữ của huy hiệu"],
    ["Trong nút, ô nhập, bảng", "14–16px", "<code>currentColor</code>; biểu tượng trong ô nhập dùng <code>ink-subtle</code>"],
    ["Menu bên trái (web)", "18px, khung rộng 18px để chữ thẳng hàng", "Theo mục menu"],
    ["Thanh dưới (app)", "20px", "Theo mục"],
    ["Trạng thái rỗng / lỗi", "22px trong vòng tròn 56px", "<code>ink-muted</code>, <code>danger</code>, <code>warning</code>"],
    ["Cảnh báo A2", "64px", "<code>alert-ink</code>"],
])}
<h3 id="iconography-rules">Quy tắc</h3>
{ul(["Biểu tượng luôn đi kèm chữ, trừ nút biểu tượng; nút biểu tượng bắt buộc có <code>aria-label</code>.",
     "Biểu tượng trang trí đặt <code>aria-hidden=\"true\"</code>.",
     "Font Awesome không có biểu tượng vết nứt hay nắp cống riêng: <code>fa-bolt</code> (đường gãy khúc) và <code>fa-circle-dot</code> (nắp tròn) là lựa chọn gần nhất.",
     "Cảnh báo A2 dùng <code>fa-triangle-exclamation</code> (hình biển báo) vì <code>fa-road-circle-exclamation</code> khó nhận ra ở khoảng cách xa.",
     "Logo chưa có: dùng ô <code>brand</code> bo <code>radius-md</code> chứa <code>fa-road</code> cạnh tên viết Be Vietnam Pro 700."])}
''')

    # ---------------- Layout ----------------
    size = tokens["size"]["tokens"]
    add("Foundation", "layout", "Grid, Layout & Responsive", f'''
<p class="doc-eyebrow">{tags(["shared", "prop"])}<span>Foundation</span></p><h2>Grid, Layout &amp; Responsive</h2>
<p class="doc-lead">Kích thước khung lấy từ token <code>size</code> (đã có). Breakpoint, lưới cột, z-index và chuyển động chưa có trong nguồn; bảng dưới là đề xuất để nhóm duyệt.</p>
<h3 id="layout-size">Token kích thước (đã có)</h3>
{table(["Token", "Giá trị", "Dùng cho"], [[f"<code>--{t['name']}</code>", f'<span class="doc-val">{t["value"]}</span>', t["usage"]] for t in size])}
<h3 id="layout-breakpoints">Breakpoint {tags(["prop"])}</h3>
{table(["Tên", "Độ rộng", "Sản phẩm", "Lưới", "Hành vi"], [
    ["<code>app</code>", "&lt; 600px", "Citizen App", "4 cột · gutter 16 · lề 16", "Một cột, thanh điều hướng dưới. Khung thiết kế 390×844."],
    ["<code>tablet</code>", "600–1023px", "Citizen App", "8 cột · gutter 16 · lề 24", "A4, A5 có thể chia hai cột. Dashboard hiện thông báo nên dùng máy tính."],
    ["<code>desktop-s</code>", "1024–1279px", "Dashboard/CMS", "12 cột · gutter 16 · lề 24", "Thanh bên thu về 72px chỉ còn biểu tượng; ngăn kéo chi tiết phủ lên nội dung."],
    ["<code>desktop</code>", "1280–1439px", "Dashboard/CMS", "12 cột · gutter 24 · lề 24", "Thanh bên đầy đủ <code>sidebar-w</code>."],
    ["<code>desktop-l</code>", "≥ 1440px", "Dashboard/CMS", "12 cột · gutter 24 · lề 32", "Khung chuẩn 1440×900. Nội dung không giới hạn chiều rộng; bảng giãn theo màn hình."],
])}
<h3 id="layout-z">Z-index {tags(["prop"])}</h3>
{table(["Lớp", "Giá trị", "Ví dụ"], [["Nội dung", "0", "Thẻ, bảng"], ["Dính", "10", "Thanh trên, tiêu đề bảng"], ["Bản đồ nổi", "15", "Chú giải, điều khiển bản đồ"],
    ["Menu", "20", "Dropdown, popup bản đồ"], ["Ngăn kéo", "30", "DetailDrawer + scrim"], ["Hộp thoại", "40", "ConfirmDialog + scrim"],
    ["Toast", "50", "Toast"], ["Tooltip", "60", "Tooltip"], ["Cảnh báo lái xe", "100", "DriveAlert (chỉ app)"]])}
<h3 id="layout-motion">Chuyển động {tags(["prop"])}</h3>
{table(["Loại", "Thời lượng", "Đường cong", "Ví dụ"], [
    ["Phản hồi nhỏ", "150ms", "ease-out", "Hover, đổi màu nút, công tắc"],
    ["Vào/ra lớp phủ", "200ms", "ease-out vào · ease-in ra", "Ngăn kéo trượt, hộp thoại hiện"],
    ["Liên tục", "1,4–2s lặp", "linear / ease-out", "Skeleton, chấm cập nhật, điểm mới trên bản đồ"],
    ["Đếm giờ", "5s", "linear", "Thanh tự ẩn của cảnh báo A2"],
])}
<p>Mọi hoạt ảnh lặp tắt khi <code>prefers-reduced-motion: reduce</code>. Không dùng hiệu ứng nảy, phát sáng hay chuyển màu chuyển tiếp.</p>
''')
    return fails
