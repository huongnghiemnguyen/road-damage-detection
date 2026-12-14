"""Phần Patterns, Sản phẩm và Audit."""
from lib import add, prev, table, ul, ol, code, dd, note, ic, tags, sev, status, cls_tag, SIM, conf, prio, detect_img, IMG


def pat(sid, name, tg, lead, body):
    return f'<p class="doc-eyebrow">{tags(tg)}<span>Pattern</span></p><h2>{name}</h2><p class="doc-lead">{lead}</p>{body}'


def build(contrast_fails):
    # ======================= FORM =======================
    form = ('<form class="rd-card" style="max-width:640px" onsubmit="event.preventDefault()"><div class="rd-card__head"><div style="flex:1"><h4 class="rd-card__title" style="margin:0">Chính sách duyệt báo cáo</h4><div class="rd-card__sub">Áp dụng cho Ổ gà</div></div></div>'
            '<div class="rd-card__body" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:20px">'
            '<div class="rd-field"><label class="rd-label" for="pf1">Ngưỡng nhận tự động</label><input id="pf1" class="rd-input rd-tnum" value="0,60" inputmode="decimal"><span class="rd-help">Mặc định 0,50</span></div>'
            '<div class="rd-field"><label class="rd-label" for="pf2">Ngưỡng chờ duyệt</label><input id="pf2" class="rd-input rd-tnum" value="0,30" inputmode="decimal"><span class="rd-help">Mặc định 0,25</span></div>'
            '<div class="rd-field"><label class="rd-label" for="pf3">Số lần thấy tối thiểu để cảnh báo</label><input id="pf3" class="rd-input rd-tnum" value="2" inputmode="numeric"></div>'
            '<div class="rd-field"><label class="rd-label" for="pf4">Bán kính gộp ổ gà chuẩn</label><input id="pf4" class="rd-input rd-tnum" value="15 m"></div></div>'
            '<div class="rd-card__foot" style="justify-content:space-between"><button type="button" class="rd-link">Khôi phục mặc định</button><div class="doc-row" style="gap:8px"><button type="button" class="rd-btn rd-btn--ghost">Huỷ</button><button class="rd-btn rd-btn--primary">Lưu thay đổi</button></div></div></form>')
    add("Patterns", "p-form", "Form", pat("p-form", "Form", ["shared"],
        "Biểu mẫu nhập và cấu hình. Áp dụng cho C2 (ngưỡng), C3 (người dùng), C4 (thông báo) và A3 (gửi báo cáo trên app).",
        prev(form, "C2 · Cấu hình ngưỡng") +
        '<h3 id="p-form-rules">Quy tắc</h3>' + ul([
            "Một cột trên app; tối đa 2–3 cột trên web, các trường liên quan đứng cạnh nhau.",
            "Nhãn trên ô, chú thích dưới ô ghi giá trị mặc định khi là cấu hình.",
            "Nút: Huỷ (Ghost) + Lưu (Primary) ở chân, căn phải; \"Khôi phục mặc định\" là liên kết bên trái.",
            "Kiểm tra khi rời ô và khi bấm Lưu. Lưu thất bại: focus vào trường lỗi đầu tiên, không xoá dữ liệu đã nhập.",
            "Cấu hình ảnh hưởng toàn hệ thống luôn qua ConfirmDialog có bảng cũ → mới.",
            "Rời trang khi có thay đổi chưa lưu: hỏi \"Bỏ các thay đổi chưa lưu?\".",
            "App: gửi báo cáo (A3) không có ô bắt buộc nào ngoài ảnh; vị trí và thời gian tự điền.",
        ]) + dd([(('<div class="rd-field" style="width:220px"><label class="rd-label">Ngưỡng nhận</label><input class="rd-input rd-tnum" value="0,50" aria-label="Ngưỡng nhận"><span class="rd-help">Mặc định 0,50</span></div>', "Ghi giá trị mặc định để người cấu hình biết đã đổi bao nhiêu."),
                 ('<div style="width:220px"><input class="rd-input" value="0.5" aria-label="Ngưỡng"></div>', "Không nhãn, dấu chấm thập phân, không biết mặc định."))])))

    # ======================= SEARCH & FILTER =======================
    sf = ('<div class="doc-col"><div class="doc-row" style="justify-content:space-between"><div class="rd-control" style="width:300px"><i class="fa-solid fa-magnifying-glass rd-control__icon" aria-hidden="true"></i><input type="search" class="rd-input" placeholder="Tìm mã ổ gà, tên đường" aria-label="Tìm trong danh sách"></div>'
          '<div class="doc-row" style="gap:8px"><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm">' + ic("file-export") + 'Xuất CSV</button></div></div>'
          '<div class="rd-filterbar"><button type="button" class="rd-chip" aria-pressed="true">Mức độ: Nặng<span class="rd-chip__x" aria-label="Bỏ lọc">' + ic("xmark") + '</span></button>'
          '<button type="button" class="rd-chip" aria-pressed="true">Trạng thái: Chờ xác minh<span class="rd-chip__x" aria-label="Bỏ lọc">' + ic("xmark") + '</span></button>'
          '<button type="button" class="rd-chip">' + ic("plus") + 'Loại</button><button type="button" class="rd-chip">' + ic("plus") + 'Khu vực</button><button type="button" class="rd-chip">' + ic("plus") + 'Độ tin cậy</button>'
          '<button type="button" class="rd-link">Xoá bộ lọc</button><span class="rd-filterbar__count">8 / 31 ổ gà</span></div></div>')
    add("Patterns", "p-filter", "Search & Filter", pat("p-filter", "Search &amp; Filter", ["dash"],
        "Tìm và lọc trên danh sách (B3), bản đồ (B2) và hàng chờ duyệt (C1). Luồng 4 của brief: lọc \"Nặng + Chờ xác minh\" rồi mở chi tiết.",
        prev(sf, "Thanh tìm và lọc trên B3") +
        '<h3 id="p-filter-flow">Luồng</h3>' + ol(["Người dùng gõ vào ô tìm hoặc bấm chip \"+ Tên bộ lọc\".", "Chọn giá trị trong menu; kết quả cập nhật ngay, số kết quả đổi.",
                                                   "Chip đang lọc hiện \"Tên: giá trị\"; bấm × để bỏ riêng, \"Xoá bộ lọc\" để bỏ hết.",
                                                   "Bộ lọc lưu vào URL; chuyển giữa Bản đồ và Danh sách giữ nguyên bộ lọc."]) +
        '<h3 id="p-filter-rules">Quy tắc</h3>' + ul(["Thứ tự chip cố định: Thời gian · Loại · Mức độ · Trạng thái · Khu vực · Độ tin cậy.",
                                                      "Mặc định: 7 ngày qua, ẩn nắp cống, ẩn \"Đã sửa\" trên bản đồ.",
                                                      "Không kết quả: StateBlock rỗng \"Không có ổ gà khớp bộ lọc.\" kèm nút \"Xoá bộ lọc\".",
                                                      "Lọc trên bản đồ theo phạm vi đang xem là tuỳ chọn \"Chỉ trong vùng bản đồ\", tắt mặc định."])))

    # ======================= DATA TABLE PATTERN =======================
    add("Patterns", "p-table", "Data Table", pat("p-table", "Data Table", ["dash"],
        "Cách dùng bảng cho danh sách, duyệt hàng loạt và nhật ký. Thành phần chi tiết xem Data Table trong Components.",
        '<h3 id="p-table-bulk">Duyệt hàng loạt (C1)</h3>' + ol([
            "Chọn dòng bằng ô chọn hoặc Shift+bấm để chọn khoảng.",
            "Thanh hành động hiện thay tiêu đề: \"Đã chọn 3 · Nhận · Loại · Đổi loại\".",
            "Bấm Nhận/Loại: dòng biến mất khỏi hàng chờ, Toast \"Đã loại 3 báo cáo. Còn 21 báo cáo cần duyệt.\" kèm Hoàn tác 8 giây.",
            "Quay lại Dashboard: KPI \"Chờ xác minh\" giảm tương ứng (luồng 5)."]) +
        '<h3 id="p-table-keys">Phím tắt C1</h3>' + table(["Phím", "Việc"], [["<span class=\"rd-kbd\">J</span> / <span class=\"rd-kbd\">K</span>", "Dòng sau / trước"], ["<span class=\"rd-kbd\">N</span>", "Nhận báo cáo đang chọn"],
                                                                          ["<span class=\"rd-kbd\">L</span>", "Loại báo cáo đang chọn"], ["<span class=\"rd-kbd\">Enter</span>", "Mở chi tiết"], ["<span class=\"rd-kbd\">Ctrl</span>+<span class=\"rd-kbd\">Z</span>", "Hoàn tác thao tác cuối"]]) +
        '<h3 id="p-table-rules">Quy tắc</h3>' + ul(["Sắp xếp mặc định: B3 theo Ưu tiên giảm dần; C1 theo thời gian cũ nhất trước; C5 theo thời gian mới nhất trước.",
                                                     "Cột đầu là định danh (Mã) và luôn hiện; cột hành động luôn ở cuối.",
                                                     "Số căn phải, chữ căn trái, huy hiệu căn trái.", "Xuất CSV xuất đúng tập đang lọc (B6)."])))

    # ======================= NOTIFICATION =======================
    add("Patterns", "p-notify", "Notification", pat("p-notify", "Notification", ["shared"],
        "Chọn đúng kênh thông báo theo mức độ cần chú ý. Từ thấp đến cao: chỉ báo trạng thái, Toast, Banner, Dialog, cảnh báo lái xe.",
        table(["Kênh", "Chặn thao tác?", "Tự ẩn?", "Dùng cho", "Ví dụ"], [
            ["LiveIndicator", "Không", "Luôn hiện", "Trạng thái hệ thống", "\"Cập nhật lúc 14:32:08\""],
            ["Toast", "Không", "5–8 giây", "Kết quả thao tác, dữ liệu mới", "\"Đã loại 3 báo cáo\" + Hoàn tác"],
            ["Banner", "Không", "Không, tới khi hết điều kiện", "Tình trạng kéo dài", "\"Tín hiệu GPS yếu. Cảnh báo có thể chậm.\""],
            ["Dialog", "Có", "Không", "Cần xác nhận trước khi làm", "\"Lưu thay đổi ngưỡng?\""],
            ["Drive Alert", "Không (không cần chạm)", "5 giây", "Nguy hiểm phía trước khi lái", "\"Chú ý: phía trước có ổ gà\""],
            ["Thông báo app (A7)", "Không", "Không", "Tin từ quản lý gửi qua C4", "\"Đường Nguyễn Văn Linh đang sửa từ 20/11\""],
        ]) + '<h3 id="p-notify-rules">Quy tắc</h3>' + ul(["Mỗi sự kiện một kênh; không vừa Toast vừa Banner cho cùng việc.",
                                                          "Câu thông báo nói điều đã xảy ra và con số liên quan; không xin lỗi, không hù doạ.",
                                                          "Trên app khi đang lái: chỉ Drive Alert và âm thanh; mọi thông báo khác chờ tới khi dừng."])))

    # ======================= CONFIRMATION =======================
    add("Patterns", "p-confirm", "Confirmation", pat("p-confirm", "Confirmation", ["dash"],
        "Chọn giữa xác nhận trước và hoàn tác sau. Mặc định ưu tiên hoàn tác vì nhanh hơn; chỉ xác nhận trước khi việc khó đảo ngược hoặc ảnh hưởng người khác.",
        table(["Thao tác", "Cách", "Lý do"], [
            ["Nhận / Loại báo cáo (C1)", "Làm ngay + Toast Hoàn tác 8 giây", "Lặp lại nhiều lần, đảo ngược được."],
            ["Đổi trạng thái ổ gà (B4)", "Làm ngay + Toast Hoàn tác", "Đảo ngược được, có nhật ký."],
            ["Lưu ngưỡng, trọng số, công thức ưu tiên (C2)", "ConfirmDialog có bảng cũ → mới + tác động", "Ảnh hưởng toàn hệ thống."],
            ["Khoá tài khoản (C3)", "ConfirmDialog Destructive", "Ảnh hưởng người khác."],
            ["Gửi thông báo cho app (C4)", "Xem trước + ConfirmDialog nêu phạm vi nhận", "Không thu hồi được sau khi gửi."],
        ]) + '<h3 id="p-confirm-rules">Quy tắc</h3>' + ul(["Tiêu đề hộp thoại là câu hỏi nêu đúng việc; nút chính lặp động từ.",
                                                           "Mọi xác nhận đều ghi vào Nhật ký (C5): ai, đổi gì, cũ → mới, khi nào.",
                                                           "Có đường \"Khôi phục mặc định\" cho mọi cấu hình."])))

    # ======================= MAP =======================
    heat = ('<div class="rd-map" style="height:440px"><svg viewBox="0 0 880 440" preserveAspectRatio="xMidYMid slice" style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true"><defs>'
            '<radialGradient id="dh1"><stop offset="0" style="stop-color:var(--heat-5);stop-opacity:.85"/><stop offset=".35" style="stop-color:var(--heat-4);stop-opacity:.7"/><stop offset=".65" style="stop-color:var(--heat-3);stop-opacity:.45"/><stop offset="1" style="stop-color:var(--heat-1);stop-opacity:0"/></radialGradient>'
            '<radialGradient id="dh2"><stop offset="0" style="stop-color:var(--heat-3);stop-opacity:.75"/><stop offset=".5" style="stop-color:var(--heat-2);stop-opacity:.5"/><stop offset="1" style="stop-color:var(--heat-1);stop-opacity:0"/></radialGradient></defs>'
            '<path d="M-20 280 C 200 240 360 310 520 260 S 800 180 900 210" style="fill:none;stroke:var(--map-water);stroke-width:24"/>'
            '<g style="fill:none;stroke:var(--map-road);stroke-width:7;stroke-linecap:round"><path d="M0 110 L880 160"/><path d="M0 370 L880 330"/><path d="M170 0 L220 440"/><path d="M480 0 L430 440"/><path d="M700 0 L750 440"/><path d="M0 210 Q 440 165 880 80"/></g>'
            '<circle cx="270" cy="150" r="110" style="fill:url(#dh1)"/><circle cx="520" cy="330" r="90" style="fill:url(#dh2)"/><circle cx="720" cy="130" r="72" style="fill:url(#dh2)"/></svg>'
            '<span class="rd-cluster rd-cluster--md" style="position:absolute;left:250px;top:128px" aria-label="Cụm 12 ổ gà">12</span>'
            '<span class="rd-marker rd-marker--pothole rd-marker--new" style="position:absolute;left:600px;top:250px" aria-label="Ổ gà mới P-0031">' + ic("road-circle-exclamation") + '</span>'
            '<span class="rd-marker rd-marker--crack" style="position:absolute;left:400px;top:300px" aria-label="Vết nứt P-0012">' + ic("bolt") + '</span>'
            '<div class="rd-popup" style="position:absolute;left:470px;top:20px"><img class="rd-popup__img" src="' + IMG + '" alt="Ảnh P-0031"><div class="rd-popup__body"><div class="rd-popup__head"><span class="rd-id">P-0031</span>' + status("cho_xac_minh") + '</div>'
            '<div class="doc-row" style="gap:8px">' + cls_tag("pothole") + sev(3) + '</div><div class="rd-muted" style="font-size:12px;line-height:16px">Thấy 2 lần · lần cuối 14:31 · Quận 7</div><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm rd-btn--block">Xem chi tiết</button></div></div>'
            '<div style="position:absolute;top:16px;left:16px;display:flex;gap:8px;flex-wrap:wrap"><div class="rd-seg" role="group" aria-label="Lớp bản đồ" style="background:var(--surface);box-shadow:var(--shadow-2)"><button type="button" aria-pressed="true">' + ic("fire") + 'Heatmap</button><button type="button" aria-pressed="false">' + ic("location-dot") + 'Điểm</button><button type="button" aria-pressed="false">' + ic("circle-nodes") + 'Cụm</button></div></div>'
            '<div class="rd-map__ctl" style="right:16px;bottom:16px"><button type="button" aria-label="Phóng to">' + ic("plus") + '</button><button type="button" aria-label="Thu nhỏ">' + ic("minus") + '</button><button type="button" aria-label="Về vị trí mặc định">' + ic("location-crosshairs") + '</button></div>'
            '<div class="rd-legend" style="position:absolute;left:16px;bottom:16px"><span class="rd-legend__title">Mật độ hư hỏng</span><div class="rd-legend__ramp"></div><div class="rd-legend__scale"><span>Ít</span><span>Nhiều</span></div>'
            '<div class="rd-legend__row"><span class="rd-marker rd-marker--pothole" style="width:20px;height:20px;font-size:9px">' + ic("road-circle-exclamation") + '</span>Ổ gà</div>'
            '<div class="rd-legend__row"><span class="rd-marker rd-marker--crack" style="width:20px;height:20px;font-size:9px">' + ic("bolt") + '</span>Vết nứt</div>'
            '<div class="rd-legend__row"><span class="rd-cluster" style="width:20px;height:20px;border-width:2px;font-size:9px">3</span>Cụm nhiều điểm</div></div>'
            '<div style="position:absolute;top:66px;left:16px">' + SIM + '</div></div>')
    map_parts = table(["Phần", "Lớp", "Đặc tả"], [
        ["Map Container", "<code>rd-map</code>", "Viền <code>border</code>, bo <code>radius-lg</code>, nền <code>map-land</code>. Bản đồ nền trung tính (<code>map-road</code>, <code>map-water</code>), không ảnh vệ tinh mặc định. Vùng mặc định TP.HCM: vĩ độ 10,718–10,870, kinh độ 106,605–106,803."],
        ["Marker", "<code>rd-marker rd-marker--pothole|crack</code>", "Tròn 28px, màu <code>box-*</code>, viền 2px <code>surface</code>, biểu tượng loại. Nắp cống ẩn mặc định. Điểm mới thêm <code>rd-marker--new</code> (vòng nhịp 1,6s, tắt khi giảm chuyển động)."],
        ["Cluster " + tags(["new"]), "<code>rd-cluster</code> · <code>--md</code> · <code>--lg</code>", "Nền <code>ink</code> trung tính để không ngụ ý mức độ; số đếm <code>tabular-nums</code>. 36px (&lt; 10), 44px (10–99), 52px (≥ 100). Bấm để phóng tới vùng cụm."],
        ["Heatmap", "<code>heat-1</code> … <code>heat-5</code>", "Mật độ theo trọng số loại × mức độ; độ trong suốt tăng dần ra rìa để không che đường. Chỉ tính ổ gà và vết nứt."],
        ["Layer Switcher", "<code>rd-seg</code>", "Heatmap / Điểm / Cụm, góc trên trái. Heatmap mặc định ở B1; Điểm mặc định ở B2 khi phóng gần (zoom ≥ 15)."],
        ["Controls", "<code>rd-map__ctl</code>", "Phóng to, thu nhỏ, về vị trí mặc định; nút 44×44, góc dưới phải, bóng <code>shadow-2</code>."],
        ["Legend", "<code>rd-legend</code>", "Góc dưới trái, rộng 232px: dải heatmap Ít → Nhiều, ký hiệu marker, ký hiệu cụm. Ghi \"Nắp cống không tính vào heatmap\" khi cần."],
        ["Popup " + tags(["new"]), "<code>rd-popup</code>", "Rộng 272px: ảnh 16:9, mã, trạng thái, loại + mức độ, \"Thấy N lần · lần cuối\", nút \"Xem chi tiết\" mở DetailDrawer. Bản đồ công khai: không ảnh, toạ độ làm tròn."],
    ])
    add("Patterns", "p-map", "Map", pat("p-map", "Map Interaction", ["dash"],
        "Tài liệu hoá thành phần giao diện của bản đồ. Không tích hợp bản đồ thật trong tài liệu; khi dựng prototype dùng Leaflet hoặc MapLibre và đặt các lớp dưới đây lên trên.",
        prev(heat, "Bản đồ mẫu: heatmap, cụm, marker, popup, chuyển lớp, điều khiển, chú giải") +
        '<h3 id="p-map-parts">Thành phần</h3>' + map_parts +
        '<h3 id="p-map-interact">Tương tác</h3>' + table(["Hành động", "Kết quả"], [
            ["Bấm marker", "Mở Popup; bấm \"Xem chi tiết\" mở DetailDrawer kiểu Đẩy (B2) hoặc Đè (B1)."],
            ["Bấm cụm", "Phóng tới vùng bao các điểm trong cụm."],
            ["Rê chuột lên marker", "Tooltip mã + loại (chỉ web)."],
            ["Có báo cáo mới", "Marker mới nhấp nháy 3 chu kỳ, Toast \"Có 1 báo cáo mới\", LiveIndicator đổi giờ."],
            ["Đổi bộ lọc", "Heatmap, cụm và marker cập nhật; chú giải giữ nguyên thang."],
            ["Bàn phím", "Tab đi qua điều khiển rồi danh sách marker trong vùng nhìn; mũi tên di chuyển bản đồ; +/− phóng."],
        ]) + '<h3 id="p-map-a11y">Accessibility</h3>' + ul(["Bản đồ luôn đi kèm Danh sách (B3) chứa cùng dữ liệu; bản đồ không phải nguồn thông tin duy nhất.",
                                                            "Marker có <code>aria-label</code> \"Ổ gà P-0031, Nặng, Chờ xác minh\".", "Lớp phủ đọc được trên nền sáng và tối nhờ viền <code>surface</code> quanh marker."])))

    # ======================= PRODUCTS =======================
    add("Sản phẩm", "product-shared", "Shared Foundation", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>Sản phẩm</span></p><h2>Shared Foundation &amp; Components</h2>
<p class="doc-lead">Ba sản phẩm dùng chung một bộ token và một thư viện lớp. Khác nhau ở mật độ, kích thước chạm và chế độ màu mặc định.</p>
{table(["Thuộc tính", "Citizen App", "Dashboard", "CMS"], [
    ["Thiết bị", "Điện thoại dọc, thường đang lái", "Máy tính ≥ 1280px", "Máy tính ≥ 1280px (cùng ứng dụng với Dashboard)"],
    ["Khung thiết kế", "390×844", "1440×900", "1440×900"],
    ["Chế độ màu mặc định", "Tối", "Sáng", "Sáng"],
    ["Vùng chạm tối thiểu", "56px (<code>touch-drive</code>) ở chế độ lái, 44px ngoài chế độ lái", "44px", "44px"],
    ["Mật độ", "Thoáng: một việc mỗi màn hình", "Dày: KPI + bản đồ + bảng trên một màn hình", "Dày: bảng, biểu mẫu cấu hình"],
    ["Điều hướng", "Bottom Nav 4 mục", "Sidebar nhóm Giám sát", "Sidebar nhóm Quản lý"],
    ["Đăng nhập", "Không (ẩn danh bằng mã thiết bị)", "Có", "Có, theo vai trò"],
    ["Thuật ngữ ML", "Không dùng", "\"Độ tin cậy\" + %", "\"Độ tin cậy\" + %"],
    ["Thành phần riêng", "Drive Alert, Bottom Nav, Switch lg, nút drive", "KPI Card, Map, Drawer, Live Indicator", "Dialog xác nhận, Data Table hàng loạt, Form cấu hình"],
])}
<h3 id="product-shared-list">Dùng chung</h3>
{ul(["Toàn bộ token màu, chữ, khoảng cách, bo góc, bóng.", "Button, Input, Form Field, Select, Checkbox, Radio, Switch, Badge, Card, Toast, Loading/Empty/Error State.",
     "Huy hiệu \"Dữ liệu mô phỏng\" và quy tắc trung thực về mô hình.", "Bộ icon Font Awesome và bảng ánh xạ ý nghĩa."])}
''')

    phone = ('<div class="doc-phone" data-theme="dark"><div class="doc-phone__status"><span>14:32</span><span>' + ic("signal") + " " + ic("battery-three-quarters") + '</span></div>'
             '<div class="rd-drive" style="flex:1;padding:12px 16px">'
             '<div class="doc-row" style="justify-content:space-between"><span class="rd-live"><span class="rd-live__dot"></span>Đang theo dõi</span>' + SIM + '</div>'
             '<div class="rd-map" style="height:300px"><svg viewBox="0 0 358 300" style="position:absolute;inset:0;width:100%;height:100%" aria-hidden="true"><g style="fill:none;stroke:var(--map-road);stroke-width:8;stroke-linecap:round"><path d="M179 300 L179 0"/><path d="M0 120 L358 90"/></g>'
             '<circle cx="179" cy="230" r="9" style="fill:var(--brand);stroke:var(--surface);stroke-width:3"/></svg>'
             '<span class="rd-marker rd-marker--pothole" style="position:absolute;left:165px;top:60px">' + ic("road-circle-exclamation") + '</span></div>'
             '<div class="rd-banner rd-banner--warning">' + ic("location-crosshairs") + 'Tín hiệu GPS yếu. Cảnh báo có thể chậm.</div>'
             '<p class="t-drive-label" style="margin:0;text-align:center;color:var(--ink-muted)">Ổ gà đã xác nhận gần nhất: còn 640 m</p>'
             '<div class="doc-row" style="gap:12px;margin-top:auto"><button type="button" class="rd-btn rd-btn--danger rd-btn--drive" style="flex:1">' + ic("stop") + 'Dừng</button>'
             '<button type="button" class="rd-btn rd-btn--secondary rd-btn--drive" aria-label="Chụp báo cáo">' + ic("camera") + '</button></div></div></div>')
    add("Sản phẩm", "product-citizen", "Citizen App", f'''
<p class="doc-eyebrow">{tags(["citizen"])}<span>Sản phẩm</span></p><h2>Citizen App</h2>
<p class="doc-lead">PWA cho người đi xe máy và ô tô. Mobile-first, nền tối mặc định, chạm ít, nhìn lướt là hiểu. Màn hình P0: A1 Chế độ lái, A2 Cảnh báo, A3 Chụp báo cáo.</p>
{prev(phone, "A1 · Chế độ lái đang chạy (390×844)", stage="background:var(--surface-2)")}
<h3 id="product-citizen-layout">Bố cục</h3>
{ul(["Một cột, lề 16px, khoảng giữa khối 16px. Thanh Bottom Nav 4 mục, cao 72px + safe-area.",
     "Hành động chính đặt ở nửa dưới màn hình (vùng ngón cái); nút cao 56px.",
     "Màn hình luôn bật khi đang lái; Bottom Nav ẩn sau khi bấm Bắt đầu.",
     "Chế độ lái tối đa 3 thông tin: trạng thái theo dõi, bản đồ nhỏ, khoảng cách tới ổ gà gần nhất."])}
<h3 id="product-citizen-rules">Quy tắc</h3>
{table(["Chủ đề", "Quy tắc"], [
    ["An toàn", "Chạm tối đa một lần ở chế độ lái; không ô nhập chữ; cảnh báo tự ẩn sau 5 giây; nhắc \"Không thao tác điện thoại khi đang lái xe.\" ở A0."],
    ["Cảnh báo", "Chỉ cho ổ gà đã xác nhận (thấy ≥ 2 lần hoặc đã xác minh), không cho nắp cống, mỗi ổ gà một lần mỗi lượt."],
    ["Ngôn ngữ", "Không dùng \"confidence\", \"mAP\". Nói \"phát hiện\", \"ổ gà đã xác nhận\"."],
    ["Mạng", "Mất mạng: báo cáo vào hàng đợi (A5), banner \"Đang ngoại tuyến. Báo cáo sẽ tự gửi khi có mạng.\""],
    ["Quyền riêng tư", "Không tài khoản; ẩn danh bằng mã thiết bị. Chính sách ảnh (khuôn mặt, biển số) ở A6."],
    ["Thành phần", "Drive Alert, Bottom Nav, Button drive/lg, Switch lg, Radio, Toast, Banner, StateBlock, Progress (A4)."],
])}
''')

    dash = ('<div class="rd-shell" style="height:600px;border:1px solid var(--border);border-radius:6px;overflow:hidden;grid-template-columns:200px 1fr">'
            '<nav class="rd-sidebar" aria-label="Điều hướng mẫu"><div class="rd-brand"><span class="rd-brand__mark">' + ic("road") + '</span><span class="rd-brand__name">SRE</span></div><div class="rd-nav__group">Giám sát</div>'
            '<a class="rd-nav__item" href="#product-dash" aria-current="page">' + ic("gauge-high") + '<span class="rd-nav__label">Tổng quan</span></a><a class="rd-nav__item" href="#product-dash">' + ic("map-location-dot") + '<span class="rd-nav__label">Bản đồ</span></a><a class="rd-nav__item" href="#product-dash">' + ic("list") + '<span class="rd-nav__label">Danh sách</span></a>'
            '<div class="rd-nav__group">Quản lý</div><a class="rd-nav__item" href="#product-dash">' + ic("inbox") + '<span class="rd-nav__label">Hàng chờ</span><span class="rd-nav__count">24</span></a><a class="rd-nav__item" href="#product-dash">' + ic("sliders") + '<span class="rd-nav__label">Cấu hình</span></a></nav>'
            '<div class="rd-main"><header class="rd-topbar" style="padding:0 16px"><h4 class="rd-topbar__title" style="font-size:16px">Tổng quan</h4>' + SIM + '<span class="rd-topbar__spacer"></span><span class="rd-live"><span class="rd-live__dot"></span>14:32:08</span></header>'
            '<div class="rd-content" style="padding:16px;gap:16px"><div class="rd-grid-kpi" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:12px">'
            + "".join(f'<div class="rd-kpi" style="padding:12px 14px"><div class="rd-kpi__head" style="font-size:12px">{l}</div><div class="rd-kpi__value" style="font-size:24px;line-height:32px">{v}</div></div>' for l, v in [("Ổ gà chuẩn", "31"), ("Chờ xác minh", "24"), ("Mức Nặng", "32"), ("Đã sửa", "12")]) +
            '</div><div style="display:grid;grid-template-columns:2fr 1fr;gap:12px;min-height:0;flex:1"><div class="rd-skel" style="height:100%;min-height:220px;border-radius:14px" aria-label="Bản đồ"></div>'
            '<div class="rd-card"><div class="rd-card__head" style="padding:10px 14px"><span class="rd-card__title" style="font-size:14px">Ưu tiên cao</span></div><div class="rd-card__body" style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;font-size:13px">'
            + "".join(f'<div class="doc-row" style="justify-content:space-between"><span class="rd-id">{p}</span>{prio(s)}</div>' for p, s in [("P-0007", 86), ("P-0012", 61), ("P-0019", 58)]) + "</div></div></div></div></div></div>")
    add("Sản phẩm", "product-dash", "Dashboard / CMS", f'''
<p class="doc-eyebrow">{tags(["dash"])}<span>Sản phẩm</span></p><h2>Dashboard / CMS</h2>
<p class="doc-lead">Một ứng dụng web cho cán bộ quản lý. Desktop-first, ưu tiên dữ liệu: biết chỗ nào cần sửa trước và vì sao. CMS là nhóm Quản lý trong cùng thanh bên, hiện theo vai trò.</p>
{prev(dash, "B1 · Tổng quan (khung thu nhỏ)")}
<h3 id="product-dash-layout">Bố cục</h3>
{ul(["Sidebar 248px + Topbar 64px + nội dung, lề 32px ở 1440px.",
     "B1: hàng 4 KPI → bản đồ (2/3) + Ưu tiên cao / Hoạt động gần đây (1/3) → bảng ổ gà ưu tiên cao.",
     "B2: bản đồ toàn khung, thanh lọc phía trên, DetailDrawer kiểu Đẩy bên phải.",
     "B3, C1, C3, C5: thanh tìm và lọc → bảng → chân bảng có phân trang.",
     "C2: các Card cấu hình xếp dọc, mỗi Card một nhóm (Chính sách duyệt, Ngưỡng mức độ theo loại, Trọng số, Cảnh báo); nút Lưu ở chân mỗi Card."])}
<h3 id="product-dash-rules">Quy tắc</h3>
{table(["Chủ đề", "Quy tắc"], [
    ["Mật độ", "Dòng bảng 52px, KPI tối đa 4 một hàng, không thẻ lồng thẻ."],
    ["Tự cập nhật", "LiveIndicator luôn hiện; dữ liệu mới: Toast + marker nhấp nháy; không tự làm mới khi người dùng đang thao tác trong bảng."],
    ["Vai trò", "Quản trị: mọi quyền. Điều phối: duyệt, đổi trạng thái, gửi thông báo. Người xem: chỉ nhóm Giám sát."],
    ["Thay đổi nguy hiểm", "Cấu hình qua ConfirmDialog có cũ → mới, tác động ước tính, Khôi phục mặc định, ghi Nhật ký."],
    ["Trung thực", "Độ tin cậy dạng số ở mọi nơi có phát hiện; \"Dữ liệu mô phỏng\" trên Topbar, bản đồ, chân bảng."],
    ["Quyền riêng tư", "Ảnh gốc chỉ hiện sau đăng nhập; bản đồ công khai (nếu có) không ảnh, toạ độ làm tròn."],
])}
''')

    # ======================= AUDIT =======================
    fail_txt = ("Ban đầu <code>ink-subtle</code> trên <code>bg</code> (sáng) chỉ đạt 4,43:1. Nhóm duyệt đổi giá trị sáng <code>#66728a</code> → <code>#626e85</code>; usage mở rộng sang <code>bg</code> và <code>surface-2</code>. Kiểm tra lại: tất cả 32 cặp đều đạt." if not contrast_fails
                else "Các cặp chưa đạt: " + "; ".join(contrast_fails) + ". Usage hiện tại của <code>ink-subtle</code> chỉ cho phép trên <code>surface</code>, nên chưa sai quy tắc, nhưng dễ bị dùng nhầm trên <code>bg</code>. "
                     "Đề xuất làm đậm giá trị sáng của <code>ink-subtle</code> từ <code>#66728a</code> thành <code>#626e85</code> (≈ 4,7:1 trên <code>bg</code>). Tài liệu này đặt thanh mục lục trên <code>surface</code> để tránh cặp này.")
    fail_status = "Đã áp dụng" if not contrast_fails else "Chờ duyệt"
    add("Bắt đầu", "audit", "Audit & đề xuất", f'''
<p class="doc-eyebrow">{tags(["shared"])}<span>Kiểm tra nguồn · 18/11/2026</span></p><h2>Audit &amp; đề xuất</h2>
<p class="doc-lead">Kết quả đọc <code>README.md</code>, <code>tokens.json</code>, <code>tokens.css</code>, <code>components/bundle.css</code> và <code>gallery.html</code>. v1.1 chỉ thêm mới. v1.2 (18/11/2026) áp dụng các mục nhóm đã duyệt: A1, A6, A8, A13; A7 và A11 giữ nguyên theo quyết định của nhóm. Mục \"Chờ duyệt\" còn lại cần nhóm quyết định.</p>
{table(["#", "Phát hiện", "Đề xuất", "Trạng thái"], [
    ["A1", "Tên sản phẩm: <code>README.md</code>, <code>tokens.json</code> và artifact Design System ghi \"Mặt Đường\" (tên tạm).", "Đổi thành Smart Road Eyes trong tokens.json, tokens.css, README, bundle.css, preview AppShell và bìa artifact.", "Đã áp dụng"],
    ["A2", "Button chỉ có cỡ 44px và biến thể <code>drive</code>; chưa có cỡ nhỏ cho bảng và cỡ lớn cho app.", "Thêm <code>rd-btn--sm</code> (36px, vùng chạm 44px) và <code>rd-btn--lg</code> (56px). Thêm trạng thái pressed và loading.", "Đã áp dụng"],
    ["A3", "Thiếu Radio, Switch, Dropdown, Tooltip, Pagination, Card chung, Progress, Cluster và Popup bản đồ.", "Thêm lớp mới cuối <code>bundle.css</code>, mục \"Bổ sung v1.1\". Không sửa lớp cũ.", "Đã áp dụng"],
    ["A4", "Không có token hover/pressed cho Destructive.", "Tạm dùng lớp phủ tối 10%/18%. Đề xuất thêm <code>danger-hover</code> vào tokens.json.", "Chờ duyệt"],
    ["A5", "Chip lọc, nút trang, nút sm cao 36px, dưới mức 44px của brief.", "Giữ 36px để bảng gọn, mở rộng vùng chạm tới 44px bằng <code>::after</code>. Chỉ dùng trên web.", "Đã áp dụng"],
    ["A6", "README của AppShell nói thanh bên thu gọn dưới 1280px nhưng CSS chưa có; nhãn mục menu không bọc thẻ nên không ẩn riêng được.", "Bọc nhãn trong <code>rd-nav__label</code>, tên trong <code>rd-brand__name</code>, người dùng trong <code>rd-sidebar__who</code>. Thanh bên tự thu gọn 72px ở 1024–1279px; ép bằng <code>rd-shell--compact</code> hoặc <code>rd-shell--full</code>.", "Đã áp dụng"],
    ["A7", "LoginCard dùng nền trong suốt và làm mờ (<code>glass</code> + <code>backdrop-filter</code>).", "Nhóm quyết định giữ hiệu ứng này. Đây là ngoại lệ có chủ ý, chỉ áp dụng cho màn hình đăng nhập.", "Giữ nguyên"],
    ["A8", "Tiêu đề bảng <code>position: sticky</code> nằm trong khung <code>overflow-x: auto</code> nên không dính khi cuộn trang.", "Thêm <code>rd-table-wrap--sticky</code>: khung cuộn dọc trong <code>--table-max-h</code>, tiêu đề và chân bảng đứng yên.", "Đã áp dụng"],
    ["A9", "Chưa có breakpoint, lưới cột, z-index, chuyển động.", "Tài liệu hoá dạng đề xuất ở mục Grid, Layout &amp; Responsive; đưa vào tokens.json khi được duyệt.", "Chờ duyệt"],
    ["A10", "Điểm ưu tiên dùng lại <code>sev-3</code>/<code>sev-2</code>; có thể bị hiểu nhầm là mức độ.", "Giữ nguyên (đã có chủ ý), phân biệt bằng hình dạng: ưu tiên là ô số, mức độ là vạch. Ghi rõ trong Color và Badge.", "Giữ nguyên"],
    ["A11", "<code>fa-road-circle-exclamation</code> ở cỡ 14px trông giống ống nhòm.", "Nhóm quyết định không đổi. Giữ cho huy hiệu loại; cảnh báo A2 vẫn dùng <code>fa-triangle-exclamation</code>.", "Giữ nguyên"],
    ["A12", "<code>gallery.html</code> là bản sinh v1 và đã sửa tay một chỗ.", "Thay bằng <code>docs.html</code> sinh từ script; bản cũ chuyển vào <code>_archive/</code>.", "Đã áp dụng"],
    ["A13", "Độ tương phản tính tự động cho 32 cặp màu ở cả hai chế độ.", fail_txt, fail_status],
    ["A14", "Huy hiệu và chip dùng <code>radius-pill</code>; yêu cầu tránh nút dạng viên thuốc.", "Giữ pill cho huy hiệu, chip, công tắc. Nút không bao giờ dùng pill (ghi trong Radius và Button).", "Giữ nguyên"],
])}
''')
