"""Phần Components."""
from lib import (add, comp, prev, table, ul, code, dd, note, ic, tags, sev, status, cls_tag, SIM, conf, prio,
                 detect_img, STATUS)

G = "Components"
G2 = "Thành phần nghiệp vụ"


def build():
    # ======================= BUTTON =======================
    def btn(v, label, icon=None, extra="", attrs=""):
        i = ic(icon) if icon else ""
        return f'<button type="button" class="rd-btn rd-btn--{v}{extra}"{attrs}>{i}{label}</button>'

    variants = [("primary", "Primary", "circle-check", "Xác minh"), ("secondary", "Secondary", "file-export", "Xuất CSV"),
                ("ghost", "Ghost", None, "Huỷ"), ("danger", "Destructive", "xmark", "Loại báo cáo")]
    state_rows = []
    for v, name, icon, label in variants:
        cells = [
            (btn(v, label, icon), "Mặc định"),
            (btn(v, label, icon, " is-hover"), "Hover"),
            (btn(v, label, icon, " is-focus"), "Focus"),
            (btn(v, label, icon, " is-active" if v in ("secondary", "ghost") else " is-hover"), "Pressed"),
            (btn(v, label, icon, "", " disabled"), "Disabled"),
            (f'<button type="button" class="rd-btn rd-btn--{v}" aria-busy="true"><span class="rd-spinner"></span>Đang xử lý</button>', "Loading"),
        ]
        state_rows.append(f'<div class="doc-state-grid">' + "".join(f'<div>{c}<span class="doc-cap">{name} · {s}</span></div>' for c, s in cells) + "</div>")
    states_html = prev('<div class="doc-col" style="gap:24px">' + "".join(state_rows) + "</div>", "Trạng thái của 4 biến thể")

    anat = ('<div class="doc-stage" style="background:var(--bg);padding:28px;border:1px solid var(--border);border-radius:8px;margin:12px 0">'
            '<span class="doc-anat"><button type="button" class="rd-btn rd-btn--primary">' + ic("circle-check") + 'Xác minh</button>'
            '<span class="doc-pin" style="left:-9px;top:-9px">1</span><span class="doc-pin" style="left:14px;bottom:-12px">2</span>'
            '<span class="doc-pin" style="left:62px;bottom:-12px">3</span><span class="doc-pin" style="right:-9px;top:-9px">4</span></span></div>'
            + '<ol class="doc-pin-list"><li><b>Khung</b>: nền, viền 1px (trong suốt ở Primary/Ghost/Destructive), bo <code>radius-md</code>.</li>'
              '<li><b>Biểu tượng</b> (tuỳ chọn): đặt trước nhãn, 16px, cách nhãn <code>space-2</code>.</li>'
              '<li><b>Nhãn</b>: động từ, 600, một dòng, không viết hoa toàn bộ.</li>'
              '<li><b>Vùng chạm</b>: tối thiểu 44px trên web, 56px ở chế độ lái; nút <code>sm</code> mở rộng vùng chạm bằng <code>::after</code>.</li></ol>')

    spec = table(["Thuộc tính", "Primary", "Secondary", "Ghost", "Destructive"], [
        ["Lớp", "<code>rd-btn--primary</code>", "<code>rd-btn--secondary</code>", "<code>rd-btn--ghost</code>", "<code>rd-btn--danger</code>"],
        ["Nền", "<code>brand</code>", "<code>surface</code>", "trong suốt", "<code>danger</code>"],
        ["Chữ", "<code>on-brand</code>", "<code>ink</code>", "<code>ink-muted</code>", "<code>on-danger</code>"],
        ["Viền", "—", "1px <code>border-strong</code>", "—", "—"],
        ["Hover", "<code>brand-hover</code>", "<code>surface-2</code>", "<code>surface-2</code> + chữ <code>ink</code>", "phủ tối 10%"],
        ["Pressed", "<code>brand-hover</code>", "<code>surface-3</code>", "<code>surface-3</code>", "phủ tối 18%"],
        ["Focus", "viền ngoài 2px <code>focus</code>, cách 2px", "như trên", "như trên", "như trên"],
        ["Disabled", "độ mờ 45%, con trỏ not-allowed", "như trên", "như trên", "như trên"],
        ["Dùng khi", "Hành động chính duy nhất của màn hình", "Hành động phụ, xuất, lọc", "Huỷ, đóng, thao tác ít quan trọng", "Loại, xoá, khoá tài khoản"],
    ])
    sizes = (prev('<div class="doc-row" style="align-items:flex-end;gap:16px">'
                  + "".join(f'<div>{b}<span class="doc-cap">{c}</span></div>' for b, c in [
                      (btn("primary", "Xác minh", "circle-check", " rd-btn--sm"), "sm · 36"),
                      (btn("primary", "Xác minh", "circle-check"), "md · 44"),
                      (btn("primary", "Xác minh", "circle-check", " rd-btn--lg"), "lg · 56"),
                      (btn("primary", "Bắt đầu lái", "play", " rd-btn--drive"), "drive · 56"),
                      ('<button type="button" class="rd-btn rd-btn--secondary rd-btn--icon rd-btn--sm" aria-label="Lọc">' + ic("filter") + "</button>", "icon sm"),
                      ('<button type="button" class="rd-btn rd-btn--secondary rd-btn--icon" aria-label="Lọc">' + ic("filter") + "</button>", "icon md"),
                      ('<button type="button" class="rd-btn rd-btn--secondary rd-btn--icon rd-btn--lg" aria-label="Chụp báo cáo">' + ic("camera") + "</button>", "icon lg"),
                  ]) + "</div>", "Kích thước")
             + table(["Cỡ", "Lớp", "Cao", "Đệm ngang", "Chữ", "Icon", "Gap", "Bo góc", "Vùng chạm", "Dùng ở"], [
                 ["sm " + tags(["new"]), "<code>rd-btn--sm</code>", "36px", "12px", "13/18 · 600", "14px", "6px", "<code>radius-md</code>", "44px (::after)", "Thanh công cụ bảng, dòng bảng"],
                 ["md", "mặc định", "44px", "16px", "14/20 · 600", "16px", "8px", "<code>radius-md</code>", "44px", "Mặc định trên web"],
                 ["lg " + tags(["new"]), "<code>rd-btn--lg</code>", "56px", "24px", "16/24 · 600", "18px", "8px", "<code>radius-md</code>", "56px", "Nút chính trên app ngoài chế độ lái"],
                 ["drive", "<code>rd-btn--drive</code>", "56px", "24px", "18/24 · 600", "18px", "8px", "<code>radius-xl</code>", "56px", "Chỉ chế độ lái (A1)"],
                 ["icon", "<code>rd-btn--icon</code> + cỡ", "36 / 44 / 56", "0 (vuông)", "—", "16px", "—", "<code>radius-md</code>", "≥ 44px", "Đóng, lọc, thông báo; bắt buộc <code>aria-label</code>"],
             ]))
    add(G, "c-button", "Button", comp("c-button", "Button", ["shared"],
        "Kích hoạt một hành động. Mỗi màn hình có tối đa một nút Primary; các hành động khác dùng Secondary hoặc Ghost.",
        prev('<div class="doc-row">' + "".join(btn(v, l, i) for v, _, i, l in variants)
             + '<button type="button" class="rd-btn rd-btn--secondary rd-btn--icon" aria-label="Lọc">' + ic("filter") + "</button></div>", "Bốn biến thể và nút biểu tượng", split=True),
        anatomy=anat, variants=spec, sizes=sizes, states=states_html,
        usage=ul(["Nhãn là động từ nói đúng điều sẽ xảy ra: \"Xác minh\", \"Giao việc\", \"Lưu thay đổi\". Không dùng \"OK\", \"Đồng ý\".",
                  "Thứ tự trong nhóm: hành động phụ bên trái, Primary ở cuối bên phải. Trong hộp thoại, \"Khôi phục mặc định\" tách sang trái.",
                  "Destructive không đứng cạnh Primary cùng nhóm. Hành động Loại trong hàng chờ duyệt phải hoàn tác được bằng Toast.",
                  "Trạng thái Loading giữ nguyên chiều rộng nút, thay biểu tượng bằng <code>rd-spinner</code>, đặt <code>aria-busy=\"true\"</code> và chặn bấm lặp.",
                  "Không bo nút dạng viên thuốc, không dùng gradient hay bóng cho nút."]),
        dos=dd([(((btn("ghost", "Huỷ") + btn("primary", "Lưu thay đổi")), "Một Primary, đặt cuối nhóm, nhãn nói rõ việc."),
                (btn("primary", "Huỷ") + btn("primary", "OK"), "Hai Primary cạnh nhau, nhãn chung chung.")),
               (((btn("danger", "Loại 3 báo cáo", "xmark")), "Destructive nêu rõ đối tượng và số lượng."),
                (btn("danger", "Xác minh", "circle-check"), "Dùng màu Destructive cho hành động không nguy hiểm."))]),
        a11y=ul(["Dùng phần tử <code>&lt;button&gt;</code>; liên kết điều hướng dùng <code>&lt;a&gt;</code> có thể mang lớp <code>rd-btn</code>.",
                 "Nút chỉ có biểu tượng bắt buộc <code>aria-label</code>; biểu tượng bên trong đặt <code>aria-hidden</code>.",
                 "Vòng focus 2px <code>focus</code> đạt ≥ 3:1 trên mọi nền; không tắt <code>outline</code>.",
                 "Disabled dùng thuộc tính <code>disabled</code>; nếu cần giải thích lý do, dùng <code>aria-disabled=\"true\"</code> kèm Tooltip.",
                 "Chữ trên nút Primary và Destructive đạt ≥ 4,5:1 ở cả hai chế độ (xem bảng tương phản)."]),
        snippet=code('''
<button type="button" class="rd-btn rd-btn--primary"><i class="fa-solid fa-circle-check" aria-hidden="true"></i>Xác minh</button>
<button type="button" class="rd-btn rd-btn--secondary rd-btn--sm">Xuất CSV</button>
<button type="button" class="rd-btn rd-btn--secondary rd-btn--icon" aria-label="Lọc"><i class="fa-solid fa-filter" aria-hidden="true"></i></button>
<button type="button" class="rd-btn rd-btn--primary" aria-busy="true"><span class="rd-spinner"></span>Đang lưu</button>''')))

    # ======================= INPUT =======================
    add(G, "c-input", "Input", comp("c-input", "Input", ["shared"],
        "Ô nhập một dòng hoặc nhiều dòng cho tìm kiếm, cấu hình ngưỡng, ghi chú khi duyệt. Không có ô nhập chữ nào ở chế độ lái.",
        prev('<div class="doc-col" style="max-width:360px">'
             '<input class="rd-input" placeholder="Mã ổ gà, mã xe, khu vực" aria-label="Ví dụ ô nhập">'
             '<div class="rd-control"><i class="fa-solid fa-user rd-control__icon" aria-hidden="true"></i><input class="rd-input" placeholder="ten.dangnhap" aria-label="Ví dụ có biểu tượng"></div>'
             '<textarea class="rd-input" aria-label="Ví dụ nhiều dòng" placeholder="Ghi chú khi loại báo cáo"></textarea></div>', "Một dòng, có biểu tượng, nhiều dòng", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Khung</b>: cao 44px, viền 1px <code>border-strong</code>, nền <code>surface</code>, bo <code>radius-md</code>.</li><li><b>Biểu tượng đầu</b> (tuỳ chọn): 16px, <code>ink-subtle</code>, cách lề 12px; ô lùi chữ vào 38px.</li><li><b>Giá trị / placeholder</b>: 14/20, placeholder <code>ink-subtle</code>.</li><li><b>Hành động cuối</b> (tuỳ chọn): nút biểu tượng Ghost (xoá, hiện mật khẩu) trong <code>rd-control__action</code>.</li></ol>',
        variants=table(["Biến thể", "Cấu trúc", "Dùng khi"], [
            ["Text", "<code>input.rd-input</code>", "Nhập chữ ngắn."],
            ["Có biểu tượng", "<code>.rd-control</code> &gt; <code>.rd-control__icon</code> + <code>input.rd-input</code>", "Tìm kiếm, tên đăng nhập, mật khẩu."],
            ["Số / ngưỡng", "<code>input.rd-input.rd-tnum</code> với <code>inputmode=\"decimal\"</code>", "Ngưỡng độ tin cậy ở C2. Dấu phẩy thập phân."],
            ["Nhiều dòng " + tags(["new"]), "<code>textarea.rd-input</code>", "Ghi chú, nội dung thông báo (C4). Cao tối thiểu 96px."],
        ]),
        sizes=table(["Cỡ", "Cao", "Chữ", "Ghi chú"], [["md (duy nhất)", "44px", "14/20", "Web và app (ngoài chế độ lái) dùng chung một cỡ để thẳng hàng với nút md."]]),
        states=prev('<div class="doc-state-grid" style="grid-template-columns:repeat(auto-fill,minmax(180px,1fr))">'
                    '<div><input class="rd-input" placeholder="Tìm mã ổ gà" aria-label="Mặc định"><span class="doc-cap">Mặc định</span></div>'
                    '<div><input class="rd-input is-focus" value="P-00" aria-label="Focus"><span class="doc-cap">Focus</span></div>'
                    '<div><input class="rd-input rd-tnum" value="0,50" aria-label="Đã nhập"><span class="doc-cap">Đã nhập</span></div>'
                    '<div class="rd-field--error"><input class="rd-input rd-tnum" value="0,62" aria-invalid="true" aria-label="Lỗi"><span class="doc-cap">Lỗi</span></div>'
                    '<div><input class="rd-input" value="admin.quan7" disabled aria-label="Disabled" style="opacity:.45"><span class="doc-cap">Disabled</span></div>'
                    '<div><input class="rd-input" value="P-0007" readonly aria-label="Chỉ đọc" style="background:var(--surface-2)"><span class="doc-cap">Chỉ đọc</span></div></div>', "Trạng thái"),
        usage=ul(["Luôn có nhãn hiện (dùng trong FormField). Placeholder chỉ là gợi ý định dạng, không thay nhãn.",
                  "Ô số dùng dấu phẩy thập phân và <code>rd-tnum</code>; kiểm tra giá trị khi rời ô, không chặn khi đang gõ.",
                  "Ô mật khẩu có nút hiện/ẩn (<code>fa-eye-slash</code> / <code>fa-eye</code>)."]),
        dos=dd([(('<input class="rd-input rd-tnum" value="0,50" aria-label="Ngưỡng" style="max-width:160px">', "Định dạng số Việt Nam, chữ số cố định độ rộng."),
                ('<input class="rd-input" placeholder="Ngưỡng nhận tự động (0-1)" aria-label="Ngưỡng" style="max-width:240px">', "Đưa nhãn vào placeholder; nhãn biến mất khi gõ."))]),
        a11y=ul(["Mỗi ô có <code>&lt;label for&gt;</code> hoặc <code>aria-label</code>.", "Lỗi: <code>aria-invalid=\"true\"</code> và <code>aria-describedby</code> trỏ tới dòng lỗi.",
                 "Viền <code>border-strong</code> đạt ≥ 3:1 trên <code>surface</code>; vòng focus thay viền khi ô được chọn.",
                 "Đặt <code>autocomplete</code> đúng (username, current-password)."]),
        snippet=code('''
<div class="rd-control">
  <i class="fa-solid fa-magnifying-glass rd-control__icon" aria-hidden="true"></i>
  <input id="q" class="rd-input" placeholder="Mã ổ gà, mã xe, khu vực">
</div>
<textarea class="rd-input" id="note"></textarea>''')))

    # ======================= FORM FIELD =======================
    add(G, "c-formfield", "Form Field", comp("c-formfield", "Form Field", ["shared"],
        "Bọc một điều khiển với nhãn, chú thích và thông báo lỗi. Mọi ô nhập, ô chọn, nhóm lựa chọn đều đặt trong Form Field.",
        prev('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:20px">'
             '<div class="rd-field"><label class="rd-label" for="ff1">Ngưỡng nhận tự động <span class="rd-muted">(bắt buộc)</span></label><input id="ff1" class="rd-input rd-tnum" value="0,50" aria-describedby="ff1h"><span class="rd-help" id="ff1h">Báo cáo có độ tin cậy từ mức này trở lên được nhận tự động.</span></div>'
             '<div class="rd-field rd-field--error"><label class="rd-label" for="ff2">Ngưỡng chờ duyệt</label><input id="ff2" class="rd-input rd-tnum" value="0,62" aria-invalid="true" aria-describedby="ff2h"><span class="rd-help" id="ff2h">' + ic("circle-exclamation") + ' Phải nhỏ hơn ngưỡng nhận (0,50).</span></div></div>', "Bình thường và lỗi"),
        anatomy='<ol class="doc-pin-list"><li><b>Nhãn</b> <code>rd-label</code>: 13/18 · 600 · <code>ink</code>. Trường không bắt buộc ghi \"(không bắt buộc)\"; nếu đa số là không bắt buộc thì đánh dấu \"(bắt buộc)\".</li><li><b>Điều khiển</b>: Input, Select, Textarea, nhóm Checkbox/Radio.</li><li><b>Chú thích</b> <code>rd-help</code>: 12/16 · <code>ink-muted</code>. Nói ý nghĩa hoặc định dạng.</li><li><b>Lỗi</b>: thay chú thích, màu <code>danger</code>, có biểu tượng, nói cách sửa.</li></ol>',
        variants=table(["Bố cục", "Dùng khi"], [["Dọc (mặc định): nhãn trên điều khiển, khoảng 6px", "Mọi biểu mẫu."],
                                                 ["Lưới 2–3 cột ở web", "C2 cấu hình theo loại (Ổ gà, Vết nứt); mỗi cột một Form Field."]]),
        states=table(["Trạng thái", "Hiển thị"], [["Mặc định", "Nhãn + điều khiển + chú thích."], ["Focus", "Vòng focus trên điều khiển."],
                                                   ["Lỗi", "<code>rd-field--error</code>: viền <code>danger</code>, dòng lỗi thay chú thích."], ["Disabled", "Cả nhãn và điều khiển mờ 45%."]]),
        usage=ul(["Kiểm tra khi rời ô hoặc khi bấm lưu; không báo lỗi khi người dùng chưa nhập xong.",
                  "Câu lỗi nói điều sai và cách sửa: \"Phải nhỏ hơn ngưỡng nhận (0,50).\" Không viết \"Giá trị không hợp lệ\"."]),
        a11y=ul(["Nhãn nối với điều khiển bằng <code>for</code>/<code>id</code>.", "Chú thích và lỗi nối bằng <code>aria-describedby</code>.",
                 "Khi lưu thất bại, focus chuyển tới trường lỗi đầu tiên."]),
        snippet=code('''
<div class="rd-field rd-field--error">
  <label class="rd-label" for="review">Ngưỡng chờ duyệt</label>
  <input id="review" class="rd-input rd-tnum" value="0,62" aria-invalid="true" aria-describedby="review-help">
  <span class="rd-help" id="review-help">Phải nhỏ hơn ngưỡng nhận (0,50).</span>
</div>''')))

    # ======================= SELECT =======================
    add(G, "c-select", "Select", comp("c-select", "Select", ["shared"],
        "Chọn một giá trị trong danh sách ngắn, cố định (dưới khoảng 10 lựa chọn). Dùng phần tử select gốc để có bàn phím và trình đọc màn hình sẵn.",
        prev('<div class="doc-row" style="align-items:flex-start">'
             '<div class="rd-field" style="width:240px"><label class="rd-label" for="se1">Trạng thái</label><select id="se1" class="rd-input"><option>Tất cả trạng thái</option><option>Chờ xác minh</option><option>Đã xác minh</option><option>Đã giao việc</option><option>Đã sửa</option><option>Mở lại</option></select></div>'
             '<div class="rd-field" style="width:240px"><label class="rd-label" for="se2">Giọng đọc cảnh báo</label><select id="se2" class="rd-input"><option>Tiếng Việt</option><option>Tiếng Anh (dự phòng)</option><option>Chỉ phát bíp</option></select></div></div>', "Select gốc"),
        variants=table(["Biến thể", "Dùng khi"], [["Select gốc <code>select.rd-input</code>", "Danh sách ngắn, cố định: trạng thái, giọng đọc, khu vực."],
                                                   ["Dropdown menu", "Cần biểu tượng, nhóm, hành động (xem Dropdown)."],
                                                   ["Chip lọc", "Lọc nhanh trên danh sách (xem Filter)."]]),
        sizes=table(["Cỡ", "Cao"], [["md", "44px, mũi tên vẽ bằng CSS ở bên phải, chữ lùi phải 36px."]]),
        states=table(["Trạng thái", "Hiển thị"], [["Mặc định / Focus / Lỗi / Disabled", "Giống Input."]]),
        usage=ul(["Lựa chọn đầu là giá trị mặc định có nghĩa (\"Tất cả trạng thái\"), không để trống.",
                  "Trên 10 lựa chọn hoặc cần tìm: dùng Search kết hợp danh sách.", "Hai lựa chọn: dùng Switch hoặc Radio thay vì Select."]),
        a11y=ul(["Luôn có nhãn.", "Không thay select gốc bằng div tự vẽ nếu không có đầy đủ hành vi bàn phím (mũi tên, Home/End, gõ chữ để nhảy)."]),
        snippet=code('''
<label class="rd-label" for="status">Trạng thái</label>
<select id="status" class="rd-input">
  <option value="">Tất cả trạng thái</option>
  <option value="cho_xac_minh">Chờ xác minh</option>
</select>''')))

    # ======================= DROPDOWN =======================
    menu = ('<div class="rd-menu" role="menu" aria-label="Hành động cho P-0007">'
            '<div class="rd-menu__label">Đổi trạng thái</div>'
            f'<button type="button" class="rd-menu__item" role="menuitemradio" aria-checked="true">{ic("hourglass-half")}Chờ xác minh</button>'
            f'<button type="button" class="rd-menu__item is-hover" role="menuitemradio" aria-checked="false">{ic("circle-check")}Đã xác minh</button>'
            f'<button type="button" class="rd-menu__item" role="menuitemradio" aria-checked="false">{ic("helmet-safety")}Đã giao việc</button>'
            '<div class="rd-menu__sep" role="separator"></div>'
            f'<button type="button" class="rd-menu__item" role="menuitem">{ic("file-export")}Xuất ảnh</button>'
            f'<button type="button" class="rd-menu__item" role="menuitem" aria-disabled="true">{ic("pen")}Sửa toạ độ</button>'
            f'<button type="button" class="rd-menu__item rd-menu__item--danger" role="menuitem">{ic("xmark")}Loại báo cáo</button></div>')
    add(G, "c-dropdown", "Dropdown", comp("c-dropdown", "Dropdown", ["dash", "new"],
        "Menu thả xuống mở từ một nút, chứa hành động hoặc lựa chọn kèm biểu tượng. Dùng cho menu hành động của dòng bảng, menu tài khoản, đổi trạng thái nhanh.",
        prev('<div class="doc-col" style="align-items:flex-start;gap:6px"><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm" aria-haspopup="menu" aria-expanded="true">Hành động ' + ic("chevron-down") + '</button>' + menu + "</div>", "Menu hành động của một ổ gà", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Nút kích hoạt</b>: Secondary/Ghost có <code>fa-chevron-down</code>, hoặc nút biểu tượng <code>fa-ellipsis</code> trong dòng bảng.</li><li><b>Khung menu</b> <code>rd-menu</code>: nền <code>surface</code>, viền <code>border</code>, bo <code>radius-md</code>, bóng <code>shadow-2</code>, rộng tối thiểu 220px.</li><li><b>Nhãn nhóm</b> <code>rd-menu__label</code> (tuỳ chọn).</li><li><b>Mục</b> <code>rd-menu__item</code>: cao 40px, biểu tượng 16px <code>ink-muted</code>.</li><li><b>Đường chia</b> <code>rd-menu__sep</code> giữa các nhóm.</li></ol>',
        variants=table(["Biến thể mục", "Lớp / thuộc tính"], [["Hành động", "<code>role=\"menuitem\"</code>"], ["Lựa chọn (đánh dấu ✓)", "<code>role=\"menuitemradio\"</code> + <code>aria-checked</code>"],
                                                               ["Nguy hiểm", "<code>rd-menu__item--danger</code>, luôn đặt cuối, sau đường chia"], ["Không khả dụng", "<code>aria-disabled=\"true\"</code>"]]),
        sizes=table(["Phần", "Giá trị"], [["Cao mục", "40px (menu dày; trên app dùng Bottom sheet thay menu)"], ["Đệm khung", "4px"], ["Khoảng cách với nút", "4–6px"]]),
        states=table(["Trạng thái mục", "Hiển thị"], [["Hover / focus bàn phím", "Nền <code>surface-2</code>"], ["Đã chọn", "Dấu ✓ màu <code>brand</code> bên phải"], ["Disabled", "Mờ 45%"]]),
        usage=ul(["Tối đa khoảng 8 mục; nhiều hơn thì chia nhóm hoặc chuyển sang trang riêng.", "Hành động thường dùng nhất đặt ngoài menu thành nút riêng.",
                  "Hành động nguy hiểm trong menu vẫn phải qua ConfirmDialog hoặc có Hoàn tác."]),
        dos=dd([(('<button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-btn--sm" aria-label="Hành động khác">' + ic("ellipsis") + '</button>', "Nút \"…\" ở cuối dòng bảng gom các hành động phụ."),
                ('<button type="button" class="rd-btn rd-btn--secondary rd-btn--sm">' + ic("chevron-down") + '</button>', "Nút chỉ có mũi tên, không có nhãn hay <code>aria-label</code>."))]),
        a11y=ul(["Nút có <code>aria-haspopup=\"menu\"</code> và <code>aria-expanded</code>.", "Mũi tên lên/xuống di chuyển giữa mục; Enter chọn; Esc đóng và trả focus về nút.",
                 "Bấm ra ngoài đóng menu."]),
        snippet=code('''
<button class="rd-btn rd-btn--secondary rd-btn--sm" aria-haspopup="menu" aria-expanded="false">Hành động</button>
<div class="rd-menu" role="menu">
  <button class="rd-menu__item" role="menuitem"><i class="fa-solid fa-file-export"></i>Xuất ảnh</button>
  <div class="rd-menu__sep" role="separator"></div>
  <button class="rd-menu__item rd-menu__item--danger" role="menuitem"><i class="fa-solid fa-xmark"></i>Loại báo cáo</button>
</div>''')))

    # ======================= CHECKBOX / RADIO / SWITCH =======================
    add(G, "c-checkbox", "Checkbox", comp("c-checkbox", "Checkbox", ["shared"],
        "Chọn một hoặc nhiều mục độc lập: chọn nhiều dòng trong bảng để duyệt hàng loạt, chọn nhiều loại khi lọc.",
        prev('<fieldset class="rd-choice-group"><legend>Loại hư hỏng</legend>'
             '<label class="rd-choice"><input type="checkbox" checked>Ổ gà</label><label class="rd-choice"><input type="checkbox" checked>Vết nứt</label>'
             '<label class="rd-choice"><input type="checkbox">Nắp cống<small>Không phải hư hỏng, chỉ để tham khảo</small></label>'
             '<label class="rd-choice"><input type="checkbox" disabled>Hằn lún (chưa hỗ trợ)</label></fieldset>', "Nhóm checkbox", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Ô chọn</b> 18×18, màu <code>brand</code> qua <code>accent-color</code>.</li><li><b>Nhãn</b> 14/20, bấm vào nhãn cũng chọn.</li><li><b>Mô tả</b> (tuỳ chọn) 12/16 <code>ink-muted</code>.</li></ol>',
        variants=table(["Biến thể", "Lớp", "Dùng khi"], [["Trong nhóm " + tags(["new"]), "<code>rd-choice</code> trong <code>fieldset.rd-choice-group</code>", "Biểu mẫu, bộ lọc. Vùng chạm 44px."],
                                                         ["Trong bảng", "<code>rd-check</code>", "Cột chọn dòng; có ô \"Chọn tất cả\" ở tiêu đề."]]),
        states=table(["Trạng thái", "Hiển thị"], [["Chưa chọn / Đã chọn / Không xác định", "Ô gốc của trình duyệt; \"Chọn tất cả\" dùng <code>indeterminate</code> khi chọn một phần."],
                                                   ["Focus", "Vòng focus 2px."], ["Disabled", "Cả dòng mờ 45%."]]),
        usage=ul(["Nhãn nói điều được bật, viết khẳng định.", "Chọn dòng trong bảng làm hiện thanh hành động hàng loạt (\"Đã chọn 3 · Nhận · Loại\")."]),
        a11y=ul(["Nhóm dùng <code>fieldset</code> + <code>legend</code>.", "Không thay bằng div tự vẽ; dùng input gốc để giữ hành vi phím Space."]),
        snippet=code('''
<fieldset class="rd-choice-group">
  <legend>Loại hư hỏng</legend>
  <label class="rd-choice"><input type="checkbox" name="cls" value="pothole" checked>Ổ gà</label>
</fieldset>''')))

    add(G, "c-radio", "Radio", comp("c-radio", "Radio", ["shared", "new"],
        "Chọn đúng một trong 2–5 lựa chọn loại trừ nhau, khi người dùng cần thấy hết lựa chọn cùng lúc.",
        prev('<fieldset class="rd-choice-group"><legend>Giọng đọc cảnh báo</legend>'
             '<label class="rd-choice"><input type="radio" name="voice-x" checked>Tiếng Việt<small>\"Chú ý, phía trước có ổ gà\"</small></label>'
             '<label class="rd-choice"><input type="radio" name="voice-x">Tiếng Anh<small>Dùng khi máy không có giọng Việt</small></label>'
             '<label class="rd-choice"><input type="radio" name="voice-x">Chỉ phát bíp</label></fieldset>', "Nhóm radio (A6 Cài đặt)"),
        anatomy='<ol class="doc-pin-list"><li><b>Nút tròn</b> 18×18, <code>accent-color: brand</code>.</li><li><b>Nhãn</b> và <b>mô tả</b> như Checkbox.</li></ol>',
        variants=table(["Biến thể", "Dùng khi"], [["Danh sách dọc (mặc định)", "Mọi trường hợp."], ["Nút phân đoạn <code>rd-seg</code>", "2–3 lựa chọn ngắn, đổi chế độ xem (Heatmap/Điểm/Cụm)."]]),
        states=table(["Trạng thái", "Hiển thị"], [["Chọn / Không chọn / Focus / Disabled", "Như Checkbox."]]),
        usage=ul(["Luôn có một lựa chọn mặc định được chọn sẵn.", "Trên 5 lựa chọn: dùng Select."]),
        a11y=ul(["Cùng <code>name</code> cho cả nhóm; mũi tên chuyển lựa chọn.", "Nhóm dùng <code>fieldset</code> + <code>legend</code>."]),
        snippet=code('''
<label class="rd-choice"><input type="radio" name="voice" value="vi" checked>Tiếng Việt</label>''')))

    add(G, "c-switch", "Switch", comp("c-switch", "Switch", ["shared", "new"],
        "Bật/tắt một thiết lập có hiệu lực ngay, không cần bấm Lưu. Dùng ở Cài đặt app (A6) và vài thiết lập của CMS.",
        prev('<div class="doc-col">'
             '<label class="rd-switch"><input type="checkbox" role="switch" checked>Giữ màn hình luôn sáng khi lái</label>'
             '<label class="rd-switch"><input type="checkbox" role="switch">Chỉ phát bíp, không đọc</label>'
             '<label class="rd-switch"><input type="checkbox" role="switch" checked disabled>Gửi vị trí GPS kèm báo cáo (bắt buộc)</label>'
             '<label class="rd-switch rd-switch--lg"><input type="checkbox" role="switch" checked>Chế độ tối (cỡ lớn cho app)</label></div>', "Switch", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Rãnh</b> 40×24 (lg 52×32), bo <code>radius-pill</code>; tắt <code>border-strong</code>, bật <code>brand</code>.</li><li><b>Núm</b> 18px (lg 26px), <code>surface</code>, bóng <code>shadow-1</code>.</li><li><b>Nhãn</b> bên phải, 14/20.</li></ol>',
        sizes=table(["Cỡ", "Rãnh", "Vùng chạm", "Dùng ở"], [["md", "40×24", "44px (cả dòng)", "Web, CMS"], ["lg", "52×32", "56px", "App"]]),
        states=table(["Trạng thái", "Hiển thị"], [["Tắt / Bật", "Rãnh <code>border-strong</code> / <code>brand</code>, núm trượt 150ms."], ["Focus", "Vòng focus quanh rãnh."], ["Disabled", "Mờ 45%."]]),
        usage=ul(["Nhãn mô tả trạng thái bật (\"Giữ màn hình luôn sáng\"), không viết \"Bật/Tắt …\".",
                  "Thiết lập cần xác nhận hoặc ảnh hưởng toàn hệ thống (ngưỡng ở C2) không dùng Switch; dùng Form + Lưu + ConfirmDialog."]),
        a11y=ul(["<code>input type=\"checkbox\" role=\"switch\"</code> để trình đọc màn hình đọc \"bật/tắt\".", "Phím Space đổi trạng thái."]),
        snippet=code('''
<label class="rd-switch"><input type="checkbox" role="switch" checked>Giữ màn hình luôn sáng khi lái</label>''')))

    # ======================= BADGE =======================
    add(G, "c-badge", "Badge", comp("c-badge", "Badge", ["shared"],
        "Huy hiệu cho năm loại thông tin nghiệp vụ. Mỗi loại một hình dạng riêng để không lẫn với nhau, và không loại nào chỉ dựa vào màu.",
        prev('<div class="doc-col" style="gap:14px"><div class="doc-row">' + sev(1) + sev(2) + sev(3) + '</div><div class="doc-row">'
             + "".join(status(s) for s in STATUS) + '</div><div class="doc-row" style="gap:20px">' + cls_tag("pothole") + cls_tag("crack") + cls_tag("manhole")
             + '</div><div class="doc-row" style="gap:20px">' + SIM + prio(86) + prio(52) + prio(18) + "</div></div>", "Mức độ, trạng thái, loại, dữ liệu mô phỏng, ưu tiên", split=True),
        variants=table(["Loại", "Lớp", "Hình dạng", "Ánh xạ dữ liệu"], [
            ["Mức độ", "<code>rd-sev rd-sev--1|2|3</code>", "Ô bo <code>radius-sm</code>, nền đặc, 1–3 vạch + chữ", "<code>Nhe</code>→1, <code>Trung binh</code>→2, <code>Nang</code>→3"],
            ["Trạng thái", "<code>rd-badge rd-status--&lt;mã&gt;</code>", "Viên thuốc nền nhạt, biểu tượng + chữ", "Dùng thẳng mã: <code>cho_xac_minh</code>, <code>da_xac_minh</code>, <code>da_giao</code>, <code>da_sua</code>, <code>mo_lai</code>"],
            ["Trạng thái đề xuất", "+ <code>rd-badge--proposed</code>", "Viền nét đứt", "<code>da_giao</code>, <code>mo_lai</code> cho tới khi nhóm chốt"],
            ["Loại", "<code>rd-cls rd-cls--&lt;class_name&gt;</code>", "Biểu tượng màu + chữ, không nền", "<code>pothole</code>, <code>crack</code>, <code>manhole</code>"],
            ["Dữ liệu mô phỏng", "<code>rd-sim</code>", "Viên thuốc viền nét đứt, <code>fa-flask</code>", "<code>is_simulated: true</code>"],
            ["Điểm ưu tiên", "<code>rd-prio rd-prio--high|med|low</code>", "Ô số 0–100 + nhóm chữ", "Cao ≥ 70 · Trung bình 40–69 · Thấp &lt; 40 (đề xuất)"],
        ]),
        sizes=table(["Phần", "Giá trị"], [["Cao", "24px (ô ưu tiên 26px)"], ["Chữ", "12/16 · 600–700"], ["Biểu tượng", "11px"], ["Đệm ngang", "8–10px"]]),
        usage=ul(["Nắp cống luôn hiển thị mờ (<code>ink-muted</code>), không có huy hiệu mức độ hay điểm ưu tiên; ô tương ứng hiện \"—\".",
                  "Một dòng bảng có tối đa một huy hiệu mỗi loại.", "Huy hiệu không bấm được; muốn lọc theo trạng thái dùng chip lọc.",
                  "Màn hình dùng dữ liệu mẫu luôn có <code>rd-sim</code> ở thanh trên, chân bảng, góc bản đồ và góc ảnh."]),
        dos=dd([((sev(3), "Mức độ có vạch và chữ: đọc được khi in đen trắng."),
                ('<span class="rd-badge" style="background:var(--sev-3);color:var(--on-sev-3)">&nbsp;</span>', "Chấm màu không chữ: người mù màu không phân biệt được.")),
               (((cls_tag("manhole") + '<span class="rd-muted">—</span>'), "Nắp cống mờ, không có mức độ."),
                (cls_tag("manhole") + sev(3), "Gán mức độ Nặng cho nắp cống."))]),
        a11y=ul(["Chữ trên mọi huy hiệu đạt ≥ 4,5:1 ở cả hai chế độ (bảng tương phản).", "Biểu tượng trong huy hiệu có <code>aria-hidden</code>; nghĩa nằm ở chữ.",
                 "Ba mức độ khác nhau về độ sáng nên vẫn phân biệt khi chuyển thang xám."]),
        snippet=code('''
<span class="rd-sev rd-sev--3"><span class="rd-sev__bars"><i></i><i></i><i></i></span>Nặng</span>
<span class="rd-badge rd-status--cho_xac_minh"><i class="fa-solid fa-hourglass-half"></i>Chờ xác minh</span>
<span class="rd-cls rd-cls--pothole"><i class="fa-solid fa-road-circle-exclamation"></i>Ổ gà</span>
<span class="rd-sim"><i class="fa-solid fa-flask"></i>Dữ liệu mô phỏng</span>''')))

    # ======================= CARD =======================
    kpi = ('<div class="rd-kpi"><div class="rd-kpi__head"><span class="rd-kpi__icon">' + ic("road-circle-exclamation") + '</span>Ổ gà chuẩn</div>'
           '<div class="rd-kpi__value">31</div><div class="rd-kpi__foot">' + ic("arrow-up") + '<strong>+3</strong> trong 24 giờ</div></div>'
           '<div class="rd-kpi rd-kpi--attention"><div class="rd-kpi__head"><span class="rd-kpi__icon">' + ic("inbox") + '</span>Chờ xác minh</div>'
           '<div class="rd-kpi__value">24</div><div class="rd-kpi__foot">Cũ nhất 6 ngày</div></div>')
    card = ('<div class="rd-card"><div class="rd-card__head"><div style="flex:1;min-width:0"><h4 class="rd-card__title" style="margin:0">Hoạt động gần đây</h4><div class="rd-card__sub">Cập nhật lúc 14:32:08</div></div>'
            '<button type="button" class="rd-btn rd-btn--ghost rd-btn--sm">Xem tất cả</button></div><div class="rd-card__body" style="display:flex;flex-direction:column;gap:12px;font-size:14px">'
            '<div class="doc-row" style="justify-content:space-between"><span><span class="rd-id">P-0031</span> · Ổ gà mới ở Quận 7</span>' + status("cho_xac_minh") + '</div>'
            '<div class="doc-row" style="justify-content:space-between"><span><span class="rd-id">P-0003</span> · Đã sửa</span>' + status("da_sua") + '</div></div></div>')
    add(G, "c-card", "Card", comp("c-card", "Card", ["shared"],
        "Khung gom một nhóm nội dung liên quan. KPI Card là biến thể hiển thị một con số tổng quan ở đầu Dashboard.",
        prev('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;align-items:start">' + kpi + "</div><div style=\"margin-top:16px\">" + card + "</div>", "KPI Card và Card nội dung", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Khung</b>: <code>surface</code>, viền 1px <code>border</code>, bo <code>radius-lg</code>, không bóng.</li><li><b>Đầu thẻ</b> <code>rd-card__head</code> (tuỳ chọn): tiêu đề 16/24 · 600, phụ đề, hành động Ghost sm.</li><li><b>Thân</b> <code>rd-card__body</code>: đệm 20px.</li><li><b>Chân</b> <code>rd-card__foot</code> (tuỳ chọn): hành động căn phải.</li></ol>',
        variants=table(["Biến thể", "Lớp", "Dùng khi"], [
            ["Card nội dung " + tags(["new"]), "<code>rd-card</code>", "Khối Hoạt động gần đây, biểu đồ thống kê (B5), nhóm cấu hình (C2)."],
            ["Card bấm được " + tags(["new"]), "<code>a.rd-card</code> / <code>rd-card--interactive</code>", "Cả thẻ dẫn tới một trang; hover đổi viền sang <code>border-strong</code>."],
            ["KPI Card", "<code>rd-kpi</code>", "Một con số tổng quan; tối đa 4 thẻ một hàng."],
            ["KPI cần chú ý", "<code>rd-kpi--attention</code>", "Số cần hành động (hàng chờ duyệt); biểu tượng nền <code>st-pending-bg</code>."],
        ]),
        usage=ul(["Không lồng thẻ trong thẻ. Không dùng thẻ cho mỗi dòng danh sách; dùng bảng.",
                  "KPI: tăng/giảm hiện bằng mũi tên và chữ trung tính, không tô xanh/đỏ (số ổ gà tăng không phải tin tốt).",
                  "Số trong KPI dùng dấu chấm ngăn nghìn và <code>tabular-nums</code>.", "Không thêm thẻ chỉ để lấp hàng."]),
        dos=dd([((('<div class="rd-kpi" style="width:180px"><div class="rd-kpi__head">Chờ xác minh</div><div class="rd-kpi__value">24</div></div>'), "Viền mảnh, không bóng, bo vừa."),
                (('<div class="rd-kpi" style="width:180px;border-radius:24px;box-shadow:0 12px 32px rgba(0,0,0,.25);border-color:transparent"><div class="rd-kpi__head">Chờ xác minh</div><div class="rd-kpi__value">24</div></div>'), "Bo góc lớn, bóng đậm: trang trí, lẫn với lớp phủ."))]),
        a11y=ul(["Card bấm được là một <code>&lt;a&gt;</code> duy nhất; không lồng nút khác bên trong.", "Tiêu đề thẻ dùng thẻ heading đúng cấp."]),
        snippet=code('''
<section class="rd-card">
  <header class="rd-card__head"><h3 class="rd-card__title">Hoạt động gần đây</h3></header>
  <div class="rd-card__body">…</div>
</section>''')))

    # ======================= DATA TABLE =======================
    rows = [("P-0007", "pothole", 3, "cho_xac_minh", .91, 6, "12/11 08:14", 86, False, False),
            ("P-0012", "crack", 3, "da_xac_minh", .79, 4, "11/11 17:40", 61, True, False),
            ("P-0003", "pothole", 2, "da_sua", .55, 2, "09/11 10:02", 34, False, True),
            ("P-0021", "manhole", None, "cho_xac_minh", .72, 3, "08/11 21:15", None, False, False)]
    trs = "".join(
        f'<tr{" class=\"rd-row--muted\"" if c == "manhole" else ""}{" aria-selected=\"true\"" if sel else ""}{" class=\"is-hover\"" if hov else ""}>'
        f'<td><input type="checkbox" class="rd-check" aria-label="Chọn {pid}"{" checked" if sel else ""}></td><td><span class="rd-id">{pid}</span></td>'
        f'<td>{cls_tag(c)}</td><td>{sev(s) if s else "—"}</td><td>{status(st)}</td><td>{conf(cf)}</td><td class="rd-num">{seen}</td>'
        f'<td class="rd-num">{last}</td><td>{prio(pr) if pr is not None else "—"}</td>'
        f'<td><button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-btn--sm" aria-label="Hành động cho {pid}">{ic("ellipsis")}</button></td></tr>'
        for pid, c, s, st, cf, seen, last, pr, sel, hov in rows)
    tbl = ('<div class="rd-table-wrap"><div class="doc-row" style="justify-content:space-between;padding:10px 12px;border-bottom:1px solid var(--border);background:var(--brand-soft);color:var(--brand-ink);font-size:13px;font-weight:600">'
           '<span>Đã chọn 1 ổ gà</span><span class="doc-row" style="gap:8px"><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm">' + ic("helmet-safety") + 'Giao việc</button><button type="button" class="rd-btn rd-btn--ghost rd-btn--sm">Bỏ chọn</button></span></div>'
           '<table class="rd-table"><thead><tr><th><input type="checkbox" class="rd-check" aria-label="Chọn tất cả"></th><th>Mã</th><th>Loại</th><th>Mức độ</th><th>Trạng thái</th><th>Độ tin cậy</th>'
           '<th class="rd-num">Số lần thấy</th><th class="rd-num">Lần cuối</th><th aria-sort="descending"><button type="button">Ưu tiên' + ic("arrow-down") + '</button></th><th><span class="rd-visually-hidden">Hành động</span></th></tr></thead>'
           f'<tbody>{trs}</tbody></table><div class="rd-table__foot"><span>1–4 trong 31</span>' + SIM + "</div></div>")
    add(G, "c-table", "Data Table", comp("c-table", "Data Table", ["dash"],
        "Bảng dữ liệu dày cho danh sách ổ gà chuẩn (B3), hàng chờ duyệt (C1), người dùng (C3) và nhật ký (C5). Sắp xếp, chọn nhiều dòng, mở chi tiết.",
        prev(tbl, "Danh sách ổ gà chuẩn (B3)", flush=False),
        anatomy='<ol class="doc-pin-list"><li><b>Thanh hành động hàng loạt</b>: hiện khi có dòng được chọn, nền <code>brand-soft</code>.</li><li><b>Tiêu đề cột</b>: 12/16 · 600 · <code>ink-muted</code> trên <code>surface-2</code>; cột đang sắp xếp chữ <code>ink</code> + mũi tên.</li><li><b>Dòng</b>: cao 52px, viền dưới <code>border</code>.</li><li><b>Ô số</b> <code>rd-num</code>: căn phải, <code>tabular-nums</code>.</li><li><b>Hành động dòng</b>: nút \"…\" Ghost sm mở Dropdown.</li><li><b>Chân bảng</b>: số kết quả, Pagination, huy hiệu dữ liệu mô phỏng.</li></ol>',
        variants=table(["Biến thể", "Khác biệt"], [["Danh sách ổ gà (B3)", "Cột mặc định: chọn, Mã, Loại, Mức độ, Trạng thái, Độ tin cậy, Số lần thấy, Lần cuối, Ưu tiên, hành động. Sắp theo Ưu tiên giảm dần."],
                                                   ["Hàng chờ duyệt (C1)", "Thêm cột ảnh thu nhỏ 64×36; sắp theo thời gian cũ nhất trước; phím tắt N (Nhận), L (Loại), J/K (dòng sau/trước)."],
                                                   ["Nhật ký (C5)", "Chỉ đọc, không chọn dòng; cột Ai, Làm gì, Giá trị cũ → mới, Khi nào."],
                                                   ["Tiêu đề dính " + tags(["new"]), "Thêm <code>rd-table-wrap--sticky</code>: khung tự cuộn dọc trong chiều cao tối đa <code>--table-max-h</code> (mặc định <code>calc(100vh − 280px)</code>), tiêu đề cột và chân bảng luôn hiện. Dùng cho mọi bảng dài hơn một màn hình (B3, C1, C5)."]])
        + prev('<div class="rd-table-wrap rd-table-wrap--sticky" style="--table-max-h:240px"><table class="rd-table"><thead><tr><th>Mã</th><th>Loại</th><th>Trạng thái</th><th class="rd-num">Lần cuối</th></tr></thead><tbody>'
               + "".join(f'<tr><td><span class="rd-id">P-00{i:02d}</span></td><td>{cls_tag("pothole" if i % 3 else "crack")}</td><td>{status("cho_xac_minh" if i % 2 else "da_xac_minh")}</td><td class="rd-num">{12 - i % 10:02d}/11 08:{i:02d}</td></tr>' for i in range(1, 13))
               + '</tbody></table><div class="rd-table__foot"><span>12 trong 31</span>' + SIM + "</div></div>", "Cuộn trong khung: tiêu đề và chân bảng đứng yên"),
        sizes=table(["Phần", "Giá trị"], [["Cao dòng", "52px (đủ chứa thanh độ tin cậy và huy hiệu)"], ["Đệm ô", "8px dọc · 12px ngang"], ["Cao tiêu đề", "36px"]]),
        states=table(["Trạng thái dòng", "Hiển thị"], [["Hover", "Nền <code>surface-2</code>"], ["Được chọn", "<code>aria-selected=\"true\"</code>, nền <code>brand-soft</code>"],
                                                      ["Nắp cống", "<code>rd-row--muted</code>, chữ <code>ink-muted</code>"], ["Đang tải", "5 dòng skeleton giữ đúng cột"],
                                                      ["Rỗng / Lỗi", "StateBlock thay thân bảng, tiêu đề cột vẫn giữ"]]),
        usage=ul(["Bấm dòng mở DetailDrawer; ô chọn chỉ để chọn nhiều, không mở chi tiết.", "Không cắt chữ trong ô mã và số; cột chữ dài dùng dấu \"…\" kèm tooltip.",
                  "Bảng rộng hơn màn hình cuộn ngang trong khung <code>rd-table-wrap</code>; cột Mã nên cố định bên trái.",
                  "Bảng dài hơn một màn hình dùng <code>rd-table-wrap--sticky</code> để tiêu đề cột không trôi mất khi cuộn.",
                  "Nắp cống không có mức độ và điểm ưu tiên: hiện \"—\"."]),
        a11y=ul(["Dùng <code>&lt;table&gt;</code> thật với <code>&lt;th&gt;</code>.", "Cột đang sắp xếp có <code>aria-sort</code>; nút trong tiêu đề đổi chiều sắp xếp.",
                 "Ô chọn có <code>aria-label</code> nêu mã dòng.", "Thay đổi số dòng đã chọn được đọc qua vùng <code>aria-live=\"polite\"</code>."]),
        snippet=code('''
<div class="rd-table-wrap">
  <table class="rd-table">
    <thead><tr><th>Mã</th><th aria-sort="descending"><button>Ưu tiên</button></th></tr></thead>
    <tbody><tr aria-selected="true"><td><span class="rd-id">P-0007</span></td><td class="rd-num">86</td></tr></tbody>
  </table>
  <div class="rd-table__foot">…</div>
</div>''')))

    # ======================= FILTER =======================
    chips = ('<div class="rd-filterbar">'
             f'<button type="button" class="rd-chip" aria-pressed="true">Mức độ: Nặng<span class="rd-chip__x" aria-label="Bỏ lọc mức độ">{ic("xmark")}</span></button>'
             f'<button type="button" class="rd-chip" aria-pressed="true">Trạng thái: Chờ xác minh<span class="rd-chip__x" aria-label="Bỏ lọc trạng thái">{ic("xmark")}</span></button>'
             f'<button type="button" class="rd-chip">{ic("calendar")}7 ngày qua</button><button type="button" class="rd-chip is-hover">{ic("plus")}Loại</button>'
             f'<button type="button" class="rd-chip">{ic("plus")}Độ tin cậy</button><button type="button" class="rd-link">Xoá bộ lọc</button><span class="rd-filterbar__count">8 / 31 ổ gà</span></div>')
    add(G, "c-filter", "Filter", comp("c-filter", "Filter", ["dash"],
        "Chip lọc cho B2, B3, C1 và nút phân đoạn chuyển chế độ xem. Bộ lọc đang bật luôn thấy rõ và xoá được bằng một lần bấm.",
        prev('<div class="doc-col">' + chips + '<div class="rd-seg" role="group" aria-label="Lớp bản đồ"><button type="button" aria-pressed="true">' + ic("fire") + 'Heatmap</button><button type="button" aria-pressed="false">' + ic("location-dot") + 'Điểm</button><button type="button" aria-pressed="false">' + ic("circle-nodes") + "Cụm</button></div></div>", "Chip lọc và nút phân đoạn", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Chip đang lọc</b>: \"Tên: giá trị\", nền <code>brand-soft</code>, viền <code>brand</code>, nút × bỏ riêng.</li><li><b>Chip chưa bật</b>: <code>fa-plus</code> + tên bộ lọc; bấm mở Dropdown/Popover chọn giá trị.</li><li><b>Xoá bộ lọc</b>: liên kết, chỉ hiện khi có ít nhất một bộ lọc.</li><li><b>Số kết quả</b>: \"8 / 31 ổ gà\".</li></ol>',
        variants=table(["Biến thể", "Lớp", "Dùng khi"], [["Chip lọc", "<code>rd-chip</code> trong <code>rd-filterbar</code>", "Lọc danh sách theo nhiều tiêu chí."],
                                                         ["Nút phân đoạn", "<code>rd-seg</code>", "2–3 chế độ loại trừ nhau: Heatmap/Điểm/Cụm, Ngày/Tuần/Tháng."]]),
        sizes=table(["Phần", "Giá trị"], [["Chip", "Cao 36px, vùng chạm 44px, bo <code>radius-pill</code>"], ["Nút phân đoạn", "Cao 38px trong khung đệm 3px"]]),
        states=table(["Trạng thái", "Hiển thị"], [["Chưa bật", "Viền <code>border-strong</code>"], ["Hover", "Nền <code>surface-2</code>"], ["Đang lọc", "<code>aria-pressed=\"true\"</code>, <code>brand-soft</code>"]]),
        usage=ul(["Bộ lọc theo brief: thời gian, loại, mức độ, trạng thái, khu vực/phạm vi bản đồ, độ tin cậy.", "Bộ lọc áp dụng ngay, không có nút \"Áp dụng\".",
                  "Bộ lọc lưu vào URL để chia sẻ được đường dẫn đã lọc.", "Đang lọc thì LiveIndicator chuyển \"Tạm dừng cập nhật\" nếu dữ liệu mới không khớp bộ lọc."]),
        a11y=ul(["Chip là <code>&lt;button&gt;</code> có <code>aria-pressed</code>.", "Nút × có <code>aria-label</code> nêu bộ lọc bị bỏ.", "Số kết quả nằm trong vùng <code>aria-live=\"polite\"</code>."]),
        snippet=code('''
<div class="rd-filterbar">
  <button class="rd-chip" aria-pressed="true">Mức độ: Nặng<span class="rd-chip__x" aria-label="Bỏ lọc mức độ"><i class="fa-solid fa-xmark"></i></span></button>
  <button class="rd-chip"><i class="fa-solid fa-plus"></i>Loại</button>
  <button class="rd-link">Xoá bộ lọc</button>
</div>''')))

    # ======================= SEARCH =======================
    add(G, "c-search", "Search", comp("c-search", "Search", ["dash"],
        "Tìm nhanh theo mã ổ gà, mã xe hoặc khu vực. Nằm ở thanh trên (toàn cục) và trên đầu bảng (lọc trong bảng).",
        prev('<div class="doc-col" style="max-width:420px">'
             '<div class="rd-control"><i class="fa-solid fa-magnifying-glass rd-control__icon" aria-hidden="true"></i><input type="search" class="rd-input" placeholder="Tìm mã ổ gà, mã xe" aria-label="Tìm kiếm"><span class="rd-control__action" style="right:12px"><span class="rd-kbd">/</span></span></div>'
             '<div class="rd-control"><i class="fa-solid fa-magnifying-glass rd-control__icon" aria-hidden="true"></i><input type="search" class="rd-input is-focus" value="P-00" aria-label="Tìm kiếm đang nhập"><button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-btn--sm rd-control__action" aria-label="Xoá tìm kiếm">' + ic("xmark") + '</button></div>'
             '<div class="rd-menu" role="listbox" aria-label="Gợi ý"><div class="rd-menu__label">Ổ gà</div><button type="button" class="rd-menu__item is-hover" role="option">' + ic("road-circle-exclamation") + '<span><span class="rd-id">P-0007</span> · Nguyễn Văn Linh, Q.7</span></button><button type="button" class="rd-menu__item" role="option">' + ic("road-circle-exclamation") + '<span><span class="rd-id">P-0009</span> · Huỳnh Tấn Phát, Q.7</span></button><div class="rd-menu__label">Xe</div><button type="button" class="rd-menu__item" role="option">' + ic("car-side") + '<span class="rd-id">XE-009</span></button></div></div>', "Rỗng, đang nhập, gợi ý"),
        anatomy='<ol class="doc-pin-list"><li><b>Biểu tượng</b> <code>fa-magnifying-glass</code>.</li><li><b>Ô nhập</b> <code>type=\"search\"</code>.</li><li><b>Phím tắt</b> <code>rd-kbd</code> \"/\" khi rỗng; đổi thành nút xoá × khi có chữ.</li><li><b>Gợi ý</b>: <code>rd-menu</code> nhóm theo Ổ gà, Xe, Khu vực.</li></ol>',
        variants=table(["Biến thể", "Vị trí", "Hành vi"], [["Toàn cục", "Thanh trên, rộng 280px", "Gợi ý thả xuống; Enter mở kết quả đầu tiên."],
                                                          ["Trong bảng", "Trên thanh lọc", "Lọc ngay các dòng khớp, sau 250ms kể từ lần gõ cuối."]]),
        states=table(["Trạng thái", "Hiển thị"], [["Rỗng", "Placeholder + phím tắt"], ["Đang nhập", "Nút xoá"], ["Không có kết quả", "Dòng \"Không tìm thấy \"P-99\". Thử mã khác hoặc tên đường.\""]]),
        usage=ul(["Placeholder nói tìm được gì: \"Tìm mã ổ gà, mã xe\".", "Không phân biệt hoa/thường và dấu: \"nguyen van linh\" khớp \"Nguyễn Văn Linh\"."]),
        a11y=ul(["Gợi ý dùng mẫu combobox: <code>role=\"combobox\"</code>, <code>aria-expanded</code>, <code>aria-activedescendant</code>.", "Phím \"/\" đưa focus vào ô tìm kiếm; Esc xoá rồi bỏ focus."]),
        snippet=code('''
<div class="rd-control">
  <i class="fa-solid fa-magnifying-glass rd-control__icon" aria-hidden="true"></i>
  <input type="search" class="rd-input" placeholder="Tìm mã ổ gà, mã xe" aria-label="Tìm kiếm">
</div>''')))

    # ======================= DIALOG =======================
    dialog = ('<div style="display:grid;place-items:center;padding:24px;background:var(--scrim);border-radius:6px">'
              '<div class="rd-dialog" role="dialog" aria-modal="true" aria-label="Lưu thay đổi ngưỡng">'
              '<span class="rd-dialog__icon">' + ic("triangle-exclamation") + '</span><h4 class="rd-dialog__title" style="margin:0">Lưu thay đổi ngưỡng?</h4>'
              '<p style="margin:0;color:var(--ink-muted)">Thay đổi này áp dụng cho toàn hệ thống. Lưu thay đổi?</p>'
              '<div class="rd-diff"><span>Ngưỡng nhận tự động</span><span class="rd-diff__old">0,50</span>' + ic("arrow-right", "rd-muted") + '<span class="rd-diff__new">0,60</span>'
              '<span>Ngưỡng chờ duyệt</span><span class="rd-diff__old">0,25</span>' + ic("arrow-right", "rd-muted") + '<span class="rd-diff__new">0,30</span></div>'
              '<div class="rd-banner rd-banner--warning">' + ic("circle-info") + 'Với ngưỡng này, khoảng 12 báo cáo sẽ vào hàng chờ.</div>'
              '<div class="rd-dialog__actions"><button type="button" class="rd-link">Khôi phục mặc định</button><button type="button" class="rd-btn rd-btn--ghost">Huỷ</button><button type="button" class="rd-btn rd-btn--primary">Lưu thay đổi</button></div></div></div>')
    add(G, "c-dialog", "Dialog", comp("c-dialog", "Dialog", ["dash"],
        "Hộp thoại chặn, dùng khi cần xác nhận một thay đổi rộng hoặc khó hoàn tác. Trường hợp chính: lưu cấu hình ngưỡng ở C2.",
        prev(dialog, "Xác nhận đổi cấu hình (C2)"),
        anatomy='<ol class="doc-pin-list"><li><b>Scrim</b> <code>scrim</code> phủ toàn trang.</li><li><b>Khung</b> <code>rd-dialog</code>: rộng tối đa 480px, đệm 24px, bo <code>radius-xl</code>, bóng <code>shadow-3</code>.</li><li><b>Biểu tượng</b> 44px theo mức: cảnh báo <code>warning</code>, nguy hiểm <code>danger</code>.</li><li><b>Tiêu đề</b> dạng câu hỏi 20/28 · 600.</li><li><b>Nội dung</b>: mô tả, bảng cũ → mới <code>rd-diff</code>, tác động ước tính.</li><li><b>Hành động</b>: liên kết phụ bên trái, Huỷ (Ghost), hành động chính bên phải.</li></ol>',
        variants=table(["Biến thể", "Nút chính", "Dùng khi"], [["Xác nhận thay đổi", "Primary \"Lưu thay đổi\"", "C2 ngưỡng, trọng số, công thức ưu tiên."],
                                                               ["Xác nhận nguy hiểm", "Destructive \"Khoá tài khoản\"", "C3 khoá người dùng; hành động không hoàn tác được."],
                                                               ["Thông báo chặn", "Primary \"Đã hiểu\"", "Phiên đăng nhập hết hạn."]]),
        sizes=table(["Cỡ", "Rộng"], [["md (mặc định)", "480px"], ["lg", "640px, cho bảng cũ → mới nhiều dòng"]]),
        usage=ul(["Không dùng Dialog cho thao tác hoàn tác được (Nhận/Loại trong C1): dùng Toast có Hoàn tác.",
                  "Luôn có bảng cũ → mới khi đổi cấu hình, kèm tác động ước tính nếu tính được.",
                  "Nhãn nút chính lặp lại động từ của tiêu đề (\"Lưu thay đổi?\" → \"Lưu thay đổi\").",
                  "Sau khi lưu: ghi vào Nhật ký (C5) và hiện Toast \"Đã lưu cấu hình\"."]),
        dos=dd([(('<button type="button" class="rd-btn rd-btn--ghost rd-btn--sm">Huỷ</button><button type="button" class="rd-btn rd-btn--danger rd-btn--sm">Khoá tài khoản</button>', "Nút nêu đúng hành động."),
                ('<button type="button" class="rd-btn rd-btn--ghost rd-btn--sm">Không</button><button type="button" class="rd-btn rd-btn--primary rd-btn--sm">Có</button>', "\"Có/Không\" buộc người dùng đọc lại tiêu đề."))]),
        a11y=ul(["<code>role=\"dialog\"</code>, <code>aria-modal=\"true\"</code>, <code>aria-labelledby</code> trỏ tới tiêu đề.", "Mở: focus vào nút an toàn (Huỷ). Tab xoay vòng trong hộp thoại.",
                 "Esc và nút Huỷ đóng; đóng xong focus trả về nút đã mở.", "Nội dung phía sau đặt <code>inert</code>."]),
        snippet=code('''
<div class="rd-scrim">
  <div class="rd-dialog" role="dialog" aria-modal="true" aria-labelledby="dlg-title">
    <h2 class="rd-dialog__title" id="dlg-title">Lưu thay đổi ngưỡng?</h2>
    <div class="rd-dialog__actions">
      <button class="rd-link">Khôi phục mặc định</button>
      <button class="rd-btn rd-btn--ghost">Huỷ</button>
      <button class="rd-btn rd-btn--primary">Lưu thay đổi</button>
    </div>
  </div>
</div>''')))

    # ======================= DRAWER =======================
    drawer = ('<div style="display:flex;justify-content:flex-end;background:var(--scrim);border-radius:6px;overflow:hidden">'
              '<aside class="rd-drawer" aria-label="Chi tiết P-0007"><div class="rd-drawer__head"><div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px">'
              '<h4 class="rd-drawer__title" style="margin:0"><span class="rd-id" style="font-size:16px">P-0007</span> · Ổ gà trên Nguyễn Văn Linh</h4>'
              '<div class="doc-row" style="gap:8px">' + cls_tag("pothole") + sev(3) + status("cho_xac_minh") + '</div></div>'
              '<button type="button" class="rd-btn rd-btn--ghost rd-btn--icon" aria-label="Đóng">' + ic("xmark") + '</button></div>'
              '<div class="rd-drawer__body">' + detect_img("Ảnh lần thấy gần nhất của P-0007", corner=False) +
              '<div class="rd-why"><strong>Ưu tiên 86 · Cao</strong>Ổ gà (trọng số 1,0) · Nặng · thấy 6 lần trong 4 ngày</div>'
              '<dl class="rd-dl"><dt>Ở đâu</dt><dd><span class="rd-id">10,7289, 106,7181</span> · Quận 7</dd><dt>Số lần thấy</dt><dd class="rd-tnum">6 lần, từ 4 xe</dd>'
              '<dt>Lần cuối</dt><dd class="rd-tnum">12/11/2026 08:14 · <span class="rd-id">XE-009</span></dd><dt>Độ tin cậy</dt><dd>' + conf(.91) + '</dd></dl></div>'
              '<div class="rd-drawer__foot"><button type="button" class="rd-btn rd-btn--secondary">' + ic("helmet-safety") + 'Giao việc</button><button type="button" class="rd-btn rd-btn--primary">' + ic("circle-check") + 'Xác minh</button></div></aside></div>')
    add(G, "c-drawer", "Drawer", comp("c-drawer", "Drawer", ["dash"],
        "Ngăn kéo bên phải hiện chi tiết một ổ gà chuẩn (B4) mà không rời danh sách hay bản đồ. Phải trả lời đủ năm câu hỏi của brief.",
        prev(drawer, "Chi tiết ổ gà (B4)"),
        anatomy='<ol class="doc-pin-list"><li><b>Đầu</b>: mã (<code>rd-id</code>) + tên đường, huy hiệu loại/mức độ/trạng thái, nút Đóng.</li><li><b>Ảnh</b> có hộp phát hiện (DetectionImage).</li><li><b>Vì sao ưu tiên</b> <code>rd-why</code>: \"Ổ gà · Nặng · thấy 6 lần\".</li><li><b>Thông tin</b> <code>rd-dl</code>: Ở đâu, Số lần thấy, Lần cuối, Độ tin cậy.</li><li><b>Chân</b>: hành động theo bước tiếp theo của vòng đời.</li></ol>',
        variants=table(["Biến thể", "Hành vi"], [["Đè (mặc định)", "Có scrim; dùng khi màn hình &lt; 1440px."], ["Đẩy", "Không scrim, nội dung co lại; dùng ở B2 bản đồ ≥ 1440px để vẫn thấy bản đồ."]]),
        sizes=table(["Phần", "Giá trị"], [["Rộng", "<code>drawer-w</code> 480px, tối đa 100% màn hình"], ["Đệm", "20px"], ["Cột nhãn của rd-dl", "128px"]]),
        states=table(["Trạng thái", "Hiển thị"], [["Đang tải", "Skeleton cho ảnh và 4 dòng thông tin; đầu ngăn kéo hiện mã ngay."], ["Lỗi", "StateBlock lỗi trong thân, nút Thử lại."]]),
        usage=ul(["Thứ tự nội dung trả lời: Ở đâu? Nặng cỡ nào? Thấy mấy lần, lần cuối khi nào? Đang ở trạng thái nào? Vì sao điểm ưu tiên là số này?",
                  "Hành động chân theo vòng đời: Chờ xác minh → Xác minh; Đã xác minh → Giao việc; Đã giao → Đánh dấu đã sửa; Đã sửa → Mở lại.",
                  "Chi tiết dùng chung giữa Danh sách (B3), Bản đồ (B2) và Hàng chờ duyệt (C1)."]),
        a11y=ul(["<code>aside</code> có <code>aria-label</code>; khi là lớp đè thì <code>role=\"dialog\"</code> + <code>aria-modal</code>.", "Esc đóng; focus trả về dòng đã mở.",
                 "Ảnh có <code>alt</code> nêu số và loại phát hiện."]),
        snippet=code('''
<aside class="rd-drawer" role="dialog" aria-modal="true" aria-labelledby="dr-title">
  <div class="rd-drawer__head"><h2 class="rd-drawer__title" id="dr-title">P-0007 · Ổ gà trên Nguyễn Văn Linh</h2></div>
  <div class="rd-drawer__body">…</div>
  <div class="rd-drawer__foot"><button class="rd-btn rd-btn--primary">Xác minh</button></div>
</aside>''')))

    # ======================= TOAST =======================
    add(G, "c-toast", "Toast", comp("c-toast", "Toast", ["shared"],
        "Thông báo ngắn, không chặn, đảo màu so với trang, ở góc dưới. Báo kết quả một thao tác và cho hoàn tác.",
        prev('<div class="doc-col" style="align-items:flex-start">'
             '<div class="rd-toast" role="status">' + ic("xmark") + '<span class="rd-toast__msg">Đã loại 3 báo cáo. Còn 21 báo cáo cần duyệt.</span><button type="button" class="rd-toast__action">Hoàn tác</button></div>'
             '<div class="rd-toast" role="status">' + ic("location-dot") + '<span class="rd-toast__msg">Có 1 báo cáo mới ở Quận 7.</span><button type="button" class="rd-toast__action">Xem</button></div>'
             '<div class="rd-toast" role="status">' + ic("circle-check") + '<span class="rd-toast__msg">Đã gửi báo cáo. Cảm ơn bạn.</span></div></div>', "Ba trường hợp dùng", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Khung</b>: nền <code>toast-bg</code>, chữ <code>toast-ink</code>, bo <code>radius-md</code>, bóng <code>shadow-2</code>, rộng tối đa 420px.</li><li><b>Biểu tượng</b> mô tả kết quả.</li><li><b>Thông điệp</b>: điều đã xảy ra + con số còn lại.</li><li><b>Hành động</b> (tuỳ chọn, tối đa 1): Hoàn tác, Xem.</li></ol>',
        variants=table(["Biến thể", "Thời gian hiện", "Ví dụ"], [["Kết quả", "5 giây", "\"Đã lưu cấu hình\""], ["Có hoàn tác", "8 giây", "\"Đã loại 3 báo cáo\" + Hoàn tác"], ["Dữ liệu mới", "5 giây", "\"Có 1 báo cáo mới\" + Xem"]]),
        usage=ul(["Vị trí: góc dưới phải trên web (cách lề 24px), giữa phía trên thanh dưới trên app.", "Tối đa 3 toast chồng nhau, mới nhất ở dưới.",
                  "Không dùng Toast cho lỗi cần xử lý: dùng banner <code>rd-banner--danger</code> hoặc StateBlock.", "Rê chuột lên toast thì dừng đếm giờ."]),
        a11y=ul(["<code>role=\"status\"</code> (lịch sự); toast lỗi hiếm hoi dùng <code>role=\"alert\"</code>.", "Nút Hoàn tác truy cập được bằng bàn phím trước khi toast ẩn; có phím tắt Ctrl+Z ở C1."]),
        snippet=code('''
<div class="rd-toast" role="status">
  <i class="fa-solid fa-xmark" aria-hidden="true"></i>
  <span class="rd-toast__msg">Đã loại 3 báo cáo. Còn 21 báo cáo cần duyệt.</span>
  <button class="rd-toast__action">Hoàn tác</button>
</div>''')))

    # ======================= NAVIGATION =======================
    shell = ('<div class="rd-shell" style="height:520px;border:1px solid var(--border);border-radius:6px;overflow:hidden">'
             '<nav class="rd-sidebar" aria-label="Điều hướng chính"><div class="rd-brand"><span class="rd-brand__mark">' + ic("road") + '</span><span class="rd-brand__name">Smart Road Eyes</span></div>'
             '<div class="rd-nav__group">Giám sát</div>'
             '<a class="rd-nav__item" href="#c-nav" aria-current="page">' + ic("gauge-high") + '<span class="rd-nav__label">Tổng quan</span></a><a class="rd-nav__item" href="#c-nav">' + ic("map-location-dot") + '<span class="rd-nav__label">Bản đồ</span></a>'
             '<a class="rd-nav__item" href="#c-nav">' + ic("list") + '<span class="rd-nav__label">Danh sách ổ gà</span></a><a class="rd-nav__item" href="#c-nav">' + ic("chart-column") + '<span class="rd-nav__label">Thống kê</span></a>'
             '<div class="rd-nav__group">Quản lý</div><a class="rd-nav__item" href="#c-nav">' + ic("inbox") + '<span class="rd-nav__label">Hàng chờ duyệt</span><span class="rd-nav__count">24</span></a>'
             '<a class="rd-nav__item" href="#c-nav">' + ic("sliders") + '<span class="rd-nav__label">Cấu hình</span></a><a class="rd-nav__item" href="#c-nav">' + ic("bullhorn") + '<span class="rd-nav__label">Thông báo</span></a>'
             '<div class="rd-sidebar__foot"><span class="rd-avatar">NH</span><div class="rd-sidebar__who"><strong>Nguyễn Hà</strong><div class="rd-muted">Điều phối</div></div></div></nav>'
             '<div class="rd-main"><header class="rd-topbar"><h4 class="rd-topbar__title">Tổng quan</h4>' + SIM + '<span class="rd-topbar__spacer"></span>'
             '<span class="rd-live"><span class="rd-live__dot"></span>Cập nhật lúc 14:32:08</span>'
             '<button type="button" class="rd-btn rd-btn--ghost rd-btn--icon" aria-label="Thông báo">' + ic("bell") + '</button></header>'
             '<div class="rd-content"><div class="rd-skel" style="height:120px"></div><div class="rd-skel" style="height:180px"></div></div></div></div>')
    bottom = ('<div style="max-width:390px;margin:0 auto;border:1px solid var(--border);border-radius:6px;overflow:hidden"><nav class="rd-bottomnav" aria-label="Điều hướng app">'
              '<a class="rd-bottomnav__item" href="#c-nav" aria-current="page">' + ic("car-side") + '<span class="rd-nav__label">Lái xe</span></a><a class="rd-bottomnav__item" href="#c-nav">' + ic("camera") + '<span class="rd-nav__label">Báo cáo</span></a>'
              '<a class="rd-bottomnav__item" href="#c-nav">' + ic("clock-rotate-left") + '<span class="rd-nav__label">Lịch sử</span></a><a class="rd-bottomnav__item" href="#c-nav">' + ic("gear") + "Cài đặt</a></nav></div>")
    add(G, "c-nav", "Navigation", comp("c-nav", "Navigation", ["shared"],
        "Ba thành phần điều hướng: Sidebar và Topbar cho Dashboard/CMS, Bottom Nav cho Citizen App. CMS là nhóm Quản lý trong cùng thanh bên, không phải ứng dụng riêng.",
        prev(shell.replace('class="rd-shell"', 'class="rd-shell rd-shell--full"', 1), "Sidebar + Topbar (Dashboard/CMS) · ≥ 1280px")
        + prev(shell.replace('class="rd-shell"', 'class="rd-shell rd-shell--compact"', 1), "Sidebar thu gọn 72px · 1024–1279px " + tags(["new"]))
        + prev(bottom, "Bottom Nav (Citizen App)", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Logo</b>: ô <code>brand</code> + <code>fa-road</code> + tên.</li><li><b>Nhóm</b> <code>rd-nav__group</code>: Giám sát, Quản lý (chữ hoa 11px).</li><li><b>Mục</b> <code>rd-nav__item</code>: cao 44px, biểu tượng 18px; đang mở <code>aria-current=\"page\"</code>.</li><li><b>Số đếm</b> <code>rd-nav__count</code>: số báo cáo chờ duyệt.</li><li><b>Người dùng</b>: avatar chữ cái, tên, vai trò.</li><li><b>Topbar</b>: tiêu đề trang, huy hiệu mô phỏng, LiveIndicator, tìm kiếm, chuông.</li></ol>',
        variants=table(["Thành phần", "Sản phẩm", "Mục"], [
            ["Sidebar", "Dashboard/CMS", "Giám sát: Tổng quan · Bản đồ · Danh sách ổ gà · Thống kê. Quản lý: Hàng chờ duyệt · Cấu hình · Người dùng · Thông báo · Nhật ký."],
            ["Topbar", "Dashboard/CMS", "Tiêu đề, <code>rd-sim</code>, LiveIndicator, Search, Thông báo."],
            ["Bottom Nav", "Citizen App", "Lái xe · Báo cáo · Lịch sử · Cài đặt (4 mục cố định)."],
        ]) + table(["Vai trò", "Thấy nhóm Giám sát", "Hàng chờ duyệt, Thông báo", "Cấu hình, Người dùng, Nhật ký"],
                   [["Quản trị", "Có", "Có", "Có"], ["Điều phối", "Có", "Có", "Không"], ["Người xem", "Có", "Không", "Không"]]),
        sizes=table(["Phần", "Giá trị"], [["Sidebar", "<code>sidebar-w</code> 248px ở ≥ 1280px"],
                                          ["Sidebar thu gọn " + tags(["new"]), "72px, tự bật ở 1024–1279px. Ép luôn thu gọn: <code>rd-shell--compact</code>; ép luôn đầy đủ: <code>rd-shell--full</code>. Nhãn mục ẩn bằng kỹ thuật visually-hidden nên trình đọc màn hình vẫn đọc; tên hiện qua <code>title</code> khi rê chuột; nhóm thành đường kẻ; số đếm thu nhỏ ở góc biểu tượng."],
                                          ["Topbar", "<code>topbar-h</code> 64px"],
                                          ["Bottom Nav", "<code>bottomnav-h</code> 72px + safe-area dưới; mỗi mục ≥ 56px"]]),
        states=table(["Trạng thái mục", "Hiển thị"], [["Mặc định", "<code>ink-muted</code>"], ["Hover", "Nền <code>surface-2</code>, chữ <code>ink</code>"], ["Đang mở", "Nền <code>brand-soft</code>, chữ <code>brand-ink</code> 600"]]),
        usage=ul(["Mục không có quyền thì ẩn hẳn, không hiện rồi khoá.", "Thứ tự mục cố định, không đổi theo người dùng.",
                  "Bottom Nav ẩn khi đã bấm Bắt đầu ở chế độ lái; chỉ còn nút Dừng lớn."]),
        a11y=ul(["<code>&lt;nav aria-label&gt;</code> riêng cho từng vùng điều hướng.", "Mục đang mở có <code>aria-current=\"page\"</code>.",
                 "Số đếm đọc kèm nghĩa: <code>aria-label=\"24 báo cáo chờ duyệt\"</code>."]),
        snippet=code('''
<nav class="rd-sidebar" aria-label="Điều hướng chính">
  <div class="rd-nav__group">Quản lý</div>
  <a class="rd-nav__item" href="/review" title="Hàng chờ duyệt" aria-current="page">
    <i class="fa-solid fa-inbox" aria-hidden="true"></i><span class="rd-nav__label">Hàng chờ duyệt</span>
    <span class="rd-nav__count" aria-label="24 báo cáo chờ duyệt">24</span>
  </a>
</nav>
<!-- Logo: <span class="rd-brand__name">Smart Road Eyes</span> · Người dùng: <div class="rd-sidebar__who">…</div> -->''')))

    # ======================= TOOLTIP =======================
    add(G, "c-tooltip", "Tooltip", comp("c-tooltip", "Tooltip", ["dash", "new"],
        "Nhãn ngắn hiện khi rê chuột hoặc focus vào một phần tử, giải thích biểu tượng hoặc chữ bị cắt. Không chứa thông tin quan trọng duy nhất.",
        prev('<div class="doc-row" style="gap:48px;padding-top:12px">'
             '<div class="doc-col" style="align-items:center;gap:8px"><span class="rd-tooltip" role="tooltip">Lọc danh sách</span><button type="button" class="rd-btn rd-btn--secondary rd-btn--icon" aria-label="Lọc">' + ic("filter") + '</button></div>'
             '<div class="doc-col" style="align-items:center;gap:8px"><span class="rd-tooltip" role="tooltip">Nhận ≥ 0,50 · Chờ duyệt 0,25–0,50 · Loại &lt; 0,25</span><span style="width:200px">' + conf(.41) + "</span></div></div>", "Tooltip", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Khung</b>: nền <code>toast-bg</code>, chữ <code>toast-ink</code> 12/16, bo 6px, rộng tối đa 260px.</li><li><b>Mũi tên</b> 5px trỏ vào phần tử.</li></ol>',
        variants=table(["Vị trí", "Dùng khi"], [["Trên (mặc định)", "Mọi nơi."], ["Dưới / trái / phải", "Khi phía trên không đủ chỗ (tự lật)."]]),
        usage=ul(["Hiện sau 400ms rê chuột, ẩn ngay khi rời.", "Tối đa một câu. Không chứa liên kết hay nút.", "Không dùng trên app di động (không có rê chuột): đưa thông tin ra chữ phụ."]),
        a11y=ul(["Phần tử gốc có <code>aria-describedby</code> trỏ tới tooltip <code>role=\"tooltip\"</code>.", "Hiện cả khi focus bằng bàn phím; Esc ẩn."]),
        snippet=code('''
<button class="rd-btn rd-btn--secondary rd-btn--icon" aria-label="Lọc" aria-describedby="tt-filter"><i class="fa-solid fa-filter"></i></button>
<span class="rd-tooltip" role="tooltip" id="tt-filter">Lọc danh sách</span>''')))

    # ======================= PAGINATION =======================
    pager = ('<nav class="rd-pager" aria-label="Phân trang"><button type="button" class="rd-pager__btn" aria-label="Trang trước" disabled>' + ic("chevron-left") + '</button>'
             '<button type="button" class="rd-pager__btn" aria-current="page">1</button><button type="button" class="rd-pager__btn is-hover">2</button><button type="button" class="rd-pager__btn">3</button>'
             '<span class="rd-pager__gap">…</span><button type="button" class="rd-pager__btn">8</button><button type="button" class="rd-pager__btn" aria-label="Trang sau">' + ic("chevron-right") + '</button></nav>')
    add(G, "c-pagination", "Pagination", comp("c-pagination", "Pagination", ["dash", "new"],
        "Chuyển trang trong bảng dài. Đặt ở chân bảng, bên phải số kết quả.",
        prev('<div class="rd-table__foot" style="border:1px solid var(--border);border-radius:6px;background:var(--surface)"><span>1–25 trong 196</span><div class="doc-row" style="gap:12px"><select class="rd-input" aria-label="Số dòng mỗi trang" style="width:auto;min-height:36px;font-size:13px"><option>25 / trang</option><option>50 / trang</option><option>100 / trang</option></select>' + pager + "</div></div>", "Chân bảng có phân trang", split=True),
        anatomy='<ol class="doc-pin-list"><li><b>Số kết quả</b>: \"1–25 trong 196\".</li><li><b>Số dòng mỗi trang</b>: 25 (mặc định), 50, 100.</li><li><b>Nút trang</b> 36×36, vùng chạm 44px; trang hiện tại nền <code>brand-soft</code>.</li><li><b>Trước/Sau</b>: nút biểu tượng có <code>aria-label</code>.</li></ol>',
        states=table(["Trạng thái", "Hiển thị"], [["Trang hiện tại", "<code>aria-current=\"page\"</code>"], ["Hover", "<code>surface-2</code>"], ["Đầu/cuối", "Nút Trước/Sau <code>disabled</code>"]]),
        usage=ul(["Hiện tối đa 7 ô: trang đầu, cuối, hiện tại ±1 và dấu \"…\".", "Đổi bộ lọc thì quay về trang 1.",
                  "Hàng chờ duyệt (C1) không phân trang: tải dần khi cuộn và luôn hiện \"Còn 21 báo cáo\"."]),
        a11y=ul(["Bọc trong <code>&lt;nav aria-label=\"Phân trang\"&gt;</code>.", "Đổi trang chuyển focus về tiêu đề bảng."]),
        snippet=code('''
<nav class="rd-pager" aria-label="Phân trang">
  <button class="rd-pager__btn" aria-label="Trang trước" disabled><i class="fa-solid fa-chevron-left"></i></button>
  <button class="rd-pager__btn" aria-current="page">1</button>
  <button class="rd-pager__btn">2</button>
</nav>''')))

    # ======================= STATES =======================
    add(G, "c-states", "Loading, Empty & Error", comp("c-states", "Loading, Empty &amp; Error State", ["shared"],
        "Khối thay nội dung khi đang tải, rỗng, lỗi hoặc mất mạng. Mọi màn hình chính phải có đủ bốn trạng thái, không để màn hình trống khó hiểu.",
        prev('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px">'
             '<div class="rd-state" aria-busy="true"><div class="rd-skel" style="width:56px;height:56px;border-radius:50%"></div><div class="rd-skel" style="width:70%;height:16px"></div><div class="rd-skel" style="width:50%;height:12px"></div></div>'
             '<div class="rd-state"><span class="rd-state__icon">' + ic("inbox") + '</span><p class="rd-state__title">Không còn báo cáo nào cần duyệt.</p><span>Báo cáo mới sẽ hiện ở đây.</span></div>'
             '<div class="rd-state rd-state--error"><span class="rd-state__icon">' + ic("triangle-exclamation") + '</span><p class="rd-state__title">Không tải được danh sách ổ gà.</p><span>Kiểm tra kết nối rồi thử lại.</span><button type="button" class="rd-btn rd-btn--secondary rd-btn--sm">' + ic("rotate-right") + 'Thử lại</button></div>'
             '<div class="rd-state rd-state--offline"><span class="rd-state__icon">' + ic("cloud-arrow-up") + '</span><p class="rd-state__title">Đang ngoại tuyến.</p><span>Báo cáo sẽ tự gửi khi có mạng.</span></div></div>'
             '<div class="doc-col" style="margin-top:16px"><div class="rd-banner rd-banner--warning">' + ic("location-crosshairs") + 'Tín hiệu GPS yếu. Cảnh báo có thể chậm.</div>'
             '<div class="rd-banner rd-banner--danger">' + ic("triangle-exclamation") + 'Tên đăng nhập hoặc mật khẩu không đúng.</div>'
             '<div class="doc-row"><button type="button" class="rd-btn rd-btn--primary" aria-busy="true"><span class="rd-spinner"></span>Đang gửi</button><div style="flex:1;min-width:160px"><div class="rd-progress" style="--v:.62"><i></i></div><span class="doc-cap">Đang xử lý video dashcam · 62%</span></div></div></div>', "Bốn trạng thái, banner, tải trong nút và thanh tiến độ", split=True),
        variants=table(["Biến thể", "Lớp", "Dùng khi"], [
            ["Đang tải (khối)", "<code>rd-state</code> + <code>aria-busy</code> + <code>rd-skel</code>", "Lần tải đầu; skeleton giữ đúng hình dạng nội dung."],
            ["Đang tải (nút)", "<code>rd-spinner</code> trong nút", "Sau khi bấm gửi/lưu."],
            ["Tiến độ " + tags(["new"]), "<code>rd-progress</code> với <code>--v</code>", "Việc dài có phần trăm: xử lý video dashcam (A4), tải ảnh lên."],
            ["Rỗng", "<code>rd-state</code>", "Không có dữ liệu hoặc bộ lọc không khớp."],
            ["Lỗi", "<code>rd-state--error</code>", "Tải thất bại; luôn có nút Thử lại."],
            ["Ngoại tuyến", "<code>rd-state--offline</code>", "App mất mạng; báo cáo vào hàng đợi."],
            ["Banner", "<code>rd-banner--warning</code> / <code>--danger</code>", "Cảnh báo một dòng trong trang, không thay nội dung."],
        ]),
        usage=ul(["Tiêu đề là một câu hoàn chỉnh nói điều đang xảy ra; dòng dưới nói bước tiếp theo.",
                  "Rỗng do bộ lọc: \"Không có ổ gà khớp bộ lọc.\" + nút \"Xoá bộ lọc\".",
                  "Không hiện skeleton dưới 300ms để tránh nhấp nháy.", "Câu chuẩn lấy từ mục 10 của brief."]),
        a11y=ul(["Vùng đang tải có <code>aria-busy=\"true\"</code>.", "Lỗi xuất hiện sau thao tác của người dùng dùng <code>role=\"alert\"</code>.", "Skeleton có <code>aria-label</code> nêu nội dung đang tải."]),
        snippet=code('''
<div class="rd-state rd-state--error">
  <span class="rd-state__icon"><i class="fa-solid fa-triangle-exclamation"></i></span>
  <p class="rd-state__title">Không tải được danh sách ổ gà.</p>
  <span>Kiểm tra kết nối rồi thử lại.</span>
  <button class="rd-btn rd-btn--secondary">Thử lại</button>
</div>''')))

    # ======================= DOMAIN COMPONENTS =======================
    add(G2, "c-confidence", "Confidence Bar", comp("c-confidence", "Confidence Bar", ["dash"],
        "Thanh độ tin cậy của một phát hiện, có hai vạch mốc 0,25 và 0,50 theo chính sách duyệt. Luôn kèm số và chữ quyết định.",
        prev('<div class="doc-col" style="max-width:380px">' + conf(.91) + conf(.41) + conf(.18) + "</div>", "Ba vùng quyết định", split=True),
        variants=table(["Lớp", "Khoảng", "Quyết định", "Màu"], [["<code>rd-conf--accept</code>", "≥ 0,50", "Nhận", "<code>conf-accept</code>"],
                                                               ["<code>rd-conf--review</code>", "0,25 – &lt; 0,50", "Chờ duyệt", "<code>conf-review</code>"],
                                                               ["<code>rd-conf--reject</code>", "&lt; 0,25", "Loại", "<code>conf-reject</code>"]]),
        usage=ul(["Giá trị qua biến CSS <code>--v</code> (0–1). Viết \"Độ tin cậy 66%\", không bao giờ \"chắc chắn\".", "Khi ngưỡng đổi ở C2, vị trí vạch mốc đổi theo.",
                  "Không dùng trên app người dân."]),
        a11y=ul(["Số phần trăm và chữ quyết định là thông tin chính; thanh chỉ minh hoạ.", "Có thể thêm <code>role=\"meter\"</code> với <code>aria-valuenow</code>."]),
        snippet=code('''
<div class="rd-conf rd-conf--review" style="--v:.41">
  <div class="rd-conf__track"><span class="rd-conf__fill"></span><i class="rd-conf__tick" style="left:25%"></i><i class="rd-conf__tick" style="left:50%"></i></div>
  <span class="rd-conf__val">41%</span><span class="rd-conf__label">Chờ duyệt</span>
</div>''')))

    add(G2, "c-detect", "Detection Image", comp("c-detect", "Detection Image", ["dash"],
        "Ảnh từ camera kèm hộp phát hiện vẽ đè, nhãn loại và độ tin cậy. Chỉ hiện cho nhân viên đã đăng nhập.",
        prev('<div style="max-width:640px">' + detect_img() + "</div>", "Ảnh mẫu thật, hộp lấy từ mock_reports.json"),
        usage=ul(["Đổi toạ độ YOLO chuẩn hoá sang CSS: <code>left = (x_center − width/2) × 100%</code>, <code>top = (y_center − height/2) × 100%</code>.",
                  "Màu hộp <code>box-pothole</code>, <code>box-crack</code>, <code>box-manhole</code> cố định ở mọi chế độ; nắp cống viền nét đứt.",
                  "Khung giữ tỉ lệ 16:9 (ảnh mẫu 640×360). Hộp gần nhau có thể chồng nhãn: cho phép bấm vào hộp để đưa nhãn lên trên.",
                  "Không dùng ảnh gốc trên bản đồ công khai. Ảnh có thể chứa khuôn mặt/biển số: hỗ trợ làm mờ (đề xuất)."]),
        a11y=ul(["<code>alt</code> nêu số và loại phát hiện: \"Ảnh dashcam có ba ổ gà được khoanh\"."]),
        snippet=code('''
<figure class="rd-detect">
  <img src="…" alt="Ảnh dashcam có ba ổ gà được khoanh">
  <div class="rd-box rd-box--pothole" style="left:51.57%;top:58.89%;width:11.41%;height:8.61%"><span class="rd-box__tag">Ổ gà 91%</span></div>
</figure>''')))

    add(G2, "c-live", "Live Indicator", comp("c-live", "Live Indicator", ["dash"],
        "Cho thấy dashboard đang tự cập nhật: chấm nhịp và giờ cập nhật gần nhất.",
        prev('<div class="doc-row" style="gap:28px"><span class="rd-live"><span class="rd-live__dot"></span>Cập nhật lúc 14:32:08</span><span class="rd-live rd-live--paused"><span class="rd-live__dot"></span>Tạm dừng cập nhật</span><span class="rd-live rd-live--offline"><span class="rd-live__dot"></span>Mất kết nối · thử lại sau 10 giây</span></div>', "Ba trạng thái", split=True),
        variants=table(["Lớp", "Khi nào"], [["mặc định", "Đang nhận dữ liệu"], ["<code>rd-live--paused</code>", "Người dùng đang lọc hoặc mở chi tiết"], ["<code>rd-live--offline</code>", "Mất kết nối máy chủ"]]),
        usage=ul(["Luôn trên Topbar và góc trên phải bản đồ.", "Có báo cáo mới: giờ đổi, Toast \"Có 1 báo cáo mới\", điểm mới trên bản đồ dùng <code>rd-marker--new</code>."]),
        a11y=ul(["Giờ cập nhật nằm trong vùng <code>aria-live=\"off\"</code> để không đọc liên tục; chỉ Toast được đọc.", "Tắt vòng nhịp khi giảm chuyển động."]),
        snippet=code('<span class="rd-live"><span class="rd-live__dot"></span>Cập nhật lúc 14:32:08</span>')))

    add(G2, "c-alert", "Drive Alert", comp("c-alert", "Drive Alert", ["citizen"],
        "Lớp phủ cảnh báo khi xe tới gần ổ gà đã xác nhận (A2). Đọc được trong dưới 2 giây, không cần chạm, tự ẩn sau 5 giây.",
        prev('<div class="rd-drive" data-theme="dark" style="max-width:390px;margin:0 auto;border-radius:6px"><div class="rd-alert" role="alert"><span class="rd-alert__icon">' + ic("triangle-exclamation") + '</span>'
             '<p class="rd-alert__title">Chú ý: phía trước có ổ gà</p><div class="rd-alert__distance">Còn 80 m</div><span class="rd-alert__voice">' + ic("volume-high") + 'Đang đọc cảnh báo</span>'
             '<div class="rd-alert__timer" aria-hidden="true"><i></i></div></div></div>', "A2 trên nền tối"),
        usage=ul(["Chỉ hiện khi thoả cả ba điều kiện: là hư hỏng (không phải nắp cống), chưa \"Đã sửa\", thấy từ 2 lần trở lên hoặc đã xác minh. Mỗi ổ gà một lần mỗi lượt đi qua.",
                  "Câu tối đa 7 từ; giọng đọc cùng câu; máy không có giọng Việt đọc \"Caution, pothole ahead\"; tuỳ chọn chỉ phát bíp.",
                  "Khoảng cách đếm lùi theo GPS, bắt đầu khoảng 8–10 giây trước khi tới (90–110 m ở 40 km/h).",
                  "Màu <code>alert-bg</code>/<code>alert-rim</code>/<code>alert-ink</code> mô phỏng biển báo nguy hiểm; tương phản ≈ 12:1 (AAA)."]),
        a11y=ul(["<code>role=\"alert\"</code>; không có nút nào cần bấm.", "Thanh đếm giờ tắt hoạt ảnh khi giảm chuyển động, cảnh báo vẫn tự ẩn."]),
        snippet=code('''
<div class="rd-alert" role="alert">
  <span class="rd-alert__icon"><i class="fa-solid fa-triangle-exclamation"></i></span>
  <p class="rd-alert__title">Chú ý: phía trước có ổ gà</p>
  <div class="rd-alert__distance">Còn 80 m</div>
</div>''')))

    add(G2, "c-login", "Login", comp("c-login", "Login", ["dash"],
        "Thẻ đăng nhập nhân viên (C0). Không có nút Đăng ký: người dân không có tài khoản, tài khoản nhân viên do quản trị cấp.",
        prev('<div style="display:grid;place-items:center;padding:24px;background:var(--brand-soft);border-radius:6px"><form class="rd-login" onsubmit="event.preventDefault()"><h4 class="rd-login__title" style="margin:0">Đăng nhập</h4>'
             '<div class="rd-field"><label class="rd-label" for="lg-u">Tên đăng nhập</label><div class="rd-control">' + ic("user", "rd-control__icon") + '<input id="lg-u" class="rd-input" autocomplete="username" placeholder="ten.dangnhap"></div></div>'
             '<div class="rd-field"><label class="rd-label" for="lg-p">Mật khẩu</label><div class="rd-control">' + ic("lock", "rd-control__icon") + '<input id="lg-p" type="password" class="rd-input" autocomplete="current-password" placeholder="••••••••"><button type="button" class="rd-btn rd-btn--ghost rd-btn--icon rd-control__action" aria-label="Hiện mật khẩu">' + ic("eye-slash") + '</button></div></div>'
             '<div class="rd-login__row"><label class="rd-check"><input type="checkbox">Ghi nhớ đăng nhập</label><button type="button" class="rd-link">Quên mật khẩu?</button></div>'
             '<button class="rd-btn rd-btn--primary rd-btn--block">Đăng nhập</button><p class="rd-login__note">Chỉ dành cho nhân viên quản lý. Tài khoản do quản trị viên cấp.</p></form></div>', "C0 Đăng nhập"),
        usage=ul(["Lỗi đăng nhập hiện <code>rd-banner--danger</code> ngay trên nút: \"Tên đăng nhập hoặc mật khẩu không đúng.\"",
                  "Nền thẻ dùng <code>glass</code> + làm mờ nền (<code>backdrop-filter</code>). Đây là ngoại lệ có chủ ý, nhóm đã quyết định giữ (A7); không dùng hiệu ứng này ở màn hình khác."]),
        a11y=ul(["<code>autocomplete</code> đúng chuẩn; nút hiện mật khẩu đổi <code>aria-label</code> theo trạng thái."])))
