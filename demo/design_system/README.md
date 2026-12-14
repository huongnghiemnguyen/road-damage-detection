Smart Road Eyes là hệ thống thiết kế chung cho hai sản phẩm của đồ án giám sát hư hỏng mặt đường: **app người dân** (PWA trên điện thoại, ưu tiên nền tối, chạm to) và **dashboard quản lý** có CMS nằm bên trong (web, dày thông tin). Cả hai dùng chung một bộ token; chỉ mật độ khác nhau.

## Nguyên tắc

1. **Chỗ nào cần sửa trước.** Mọi màn hình quản lý sắp theo mức độ và điểm ưu tiên, không theo thời gian.
2. **Trung thực về mô hình.** Luôn hiện độ tin cậy bằng số (`ConfidenceBar`), dùng "phát hiện", "nghi ngờ", không bao giờ dùng "chắc chắn". Mọi màn hình dùng dữ liệu mẫu có huy hiệu `rd-sim` "Dữ liệu mô phỏng".
3. **Lái xe là an toàn trước.** Ở chế độ lái: chạm tối đa một lần, nút ≥ `touch-drive`, không ô nhập chữ, cảnh báo đọc được trong dưới 2 giây.
4. **Không chỉ dựa vào màu.** Mức độ có vạch, trạng thái có biểu tượng và chữ, loại có biểu tượng riêng.

## Nội dung và giọng văn

- Tiếng Việt có dấu, câu ngắn, xưng "bạn", không hù doạ. Ví dụ: "Đã gửi báo cáo. Cảm ơn bạn.", "Tín hiệu GPS yếu. Cảnh báo có thể chậm."
- Viết hoa chữ đầu câu, không viết hoa mọi từ trong nhãn ("Danh sách ổ gà", không phải "Danh Sách Ổ Gà").
- Nhãn nút là động từ chỉ đúng việc: "Xác minh", "Giao việc", "Lưu thay đổi", "Thử lại". Không dùng "OK".
- App người dân không có thuật ngữ ML (mAP, NMS, confidence). Dashboard và CMS dùng "độ tin cậy" và ghi phần trăm: "Độ tin cậy 66%".
- Mã trong dữ liệu (`Nhe`, `Trung binh`, `Nang`, `cho_xac_minh`) chỉ dùng trong mã nguồn; giao diện hiện nhãn có dấu.
- Số theo kiểu Việt Nam: dấu phẩy thập phân (`0,50`), dấu chấm ngăn nghìn (`1.284`), ngày `dd/mm/yyyy`, giờ `hh:mm:ss`.
- Không emoji.

## Màu

**Nền và chữ.** Trang dùng `bg`; thẻ, bảng, thanh bên dùng `surface`; tiêu đề bảng và dòng rê chuột dùng `surface-2`. Chữ chính `ink`, chữ phụ `ink-muted`, placeholder và tiêu đề nhóm menu `ink-subtle`. Viền chia vùng `border`; viền ô nhập, chip, nút phụ `border-strong`.

**Thương hiệu.** `brand` (xanh coban) chỉ dành cho hành động và điều hướng: nút chính, liên kết, mục menu đang chọn (`brand-soft` + `brand-ink`), vòng `focus`. Không dùng `brand` để nói về mức độ hay trạng thái.

**Màu ngữ nghĩa.** Mỗi nhóm có hình dạng riêng nên không lẫn nhau dù có hai màu gần nhau:

| Nhóm | Token | Đi kèm |
|---|---|---|
| Mức độ | `sev-1` Nhẹ · `sev-2` Trung bình · `sev-3` Nặng, chữ `on-sev-*` | 1–3 vạch; độ sáng giảm dần nên in thang xám vẫn phân biệt |
| Trạng thái | `st-pending` · `st-verified` · `st-assigned` · `st-fixed` · `st-reopened`, nền `*-bg` | biểu tượng + chữ |
| Loại (giao diện) | `cls-pothole` · `cls-crack` · `cls-manhole` | biểu tượng riêng; nắp cống màu xám |
| Loại (trên ảnh) | `box-pothole` · `box-crack` · `box-manhole`, chữ `box-ink` | cố định mọi chế độ |
| Phản hồi | `success` · `warning` · `danger` | biểu tượng |
| Độ tin cậy | `conf-accept` · `conf-review` · `conf-reject` trên `conf-track` | số % + chữ Nhận / Chờ duyệt / Loại |
| Cảnh báo lái xe | `alert-bg` · `alert-ink` · `alert-rim` | chỉ dùng ở A2 |
| Heatmap | `heat-1` … `heat-5` | chú giải "Ít → Nhiều" |

Ưu tiên Cao / Trung bình / Thấp dùng lại `sev-3` / `sev-2` / `surface-3` vì cùng nghĩa "gấp tới đâu", nhưng hiện dạng ô số (`rd-prio`), không dạng vạch.

**Chế độ tối.** App mặc định tối, dashboard mặc định sáng; cả hai đổi được. Các token `sev-*`, `box-*`, `alert-*`, `heat-*` giữ nguyên ở hai chế độ để người dùng nhớ màu.

## Chữ

- **Be Vietnam Pro** (Google Fonts) cho mọi chữ: vẽ riêng cho tiếng Việt nên dấu chồng (ặ, ườ, ổ) không bị đè dòng. Nạp trọng số 400, 500, 600, 700, 800.
- **JetBrains Mono** chỉ cho mã và toạ độ (`t-id`): `P-0007`, `XE-009`, `10,7289, 106,7181`.
- Thang chữ: `t-display` 40 · `t-h1` 28 · `t-h2` 22 · `t-h3` 18 · `t-body` 15 · `t-body-sm` 13 · `t-caption` 12 · `t-overline` 11 (viết hoa, giãn 0,08em). Số liệu: `t-kpi` 32, `t-num` 14. Chế độ lái: `t-alert-title` 40, `t-alert-distance` 64, `t-drive-label` 20.
- Mọi số trong bảng, KPI, thời gian dùng `font-variant-numeric: tabular-nums` (lớp `rd-tnum`).
- Không dùng chữ dưới 12px.

## Khoảng cách, bo góc, bóng

- Lưới 4px: `space-1` 4 … `space-12` 48. Đệm thẻ `space-4`/`space-5`, khoảng giữa khối `space-6`, lề trang web `space-8`, lề điện thoại `space-4`.
- Bo góc: `radius-sm` huy hiệu mức độ, `radius-md` nút và ô nhập, `radius-lg` thẻ và bảng, `radius-xl` hộp thoại và nút lái xe, `radius-pill` huy hiệu trạng thái và chip.
- Phân lớp bằng viền `border` là chính. Bóng chỉ cho thứ nổi lên trên: `shadow-2` cho chú giải bản đồ và toast, `shadow-3` cho hộp thoại và ngăn kéo. Thẻ KPI không có bóng.
- Vùng chạm: `touch-web` 44px trên web, `touch-drive` 56px trên app.

## Biểu tượng

Dùng **Font Awesome 6 Free, kiểu Solid** (phiên bản 6.5.2), chỉ biểu tượng, không emoji. Nạp từ cdnjs:

- Trang tĩnh, prototype: `<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">`
- Trong artifact claude.ai (chỉ cho phép script): `<script src="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/js/all.min.js"></script>`

Biểu tượng kế thừa màu chữ (`currentColor`). Cỡ 14–16px trong bảng và nút, 18px trong menu, 20px ở thanh dưới app, 64px ở cảnh báo A2. Nút chỉ có biểu tượng bắt buộc có `aria-label`.

| Ý nghĩa | Lớp Font Awesome |
|---|---|
| Ổ gà | `fa-road-circle-exclamation` |
| Vết nứt | `fa-bolt` |
| Nắp cống | `fa-circle-dot` |
| Chờ xác minh · Đã xác minh · Đã giao việc · Đã sửa · Mở lại | `fa-hourglass-half` · `fa-circle-check` · `fa-helmet-safety` · `fa-check-double` · `fa-rotate-left` |
| Dữ liệu mô phỏng | `fa-flask` |
| Tổng quan · Bản đồ · Danh sách · Thống kê | `fa-gauge-high` · `fa-map-location-dot` · `fa-list` · `fa-chart-column` |
| Hàng chờ duyệt · Cấu hình · Người dùng · Thông báo · Nhật ký | `fa-inbox` · `fa-sliders` · `fa-users` · `fa-bullhorn` · `fa-clock-rotate-left` |
| Lái xe · Chụp · Video dashcam · Cài đặt | `fa-car-side` · `fa-camera` · `fa-film` · `fa-gear` |
| Bắt đầu · Dừng | `fa-play` · `fa-stop` |
| Giọng đọc · GPS · Ngoại tuyến | `fa-volume-high` · `fa-location-crosshairs` · `fa-cloud-arrow-up` |
| Tìm · Lọc · Xuất · Đóng · Thêm | `fa-magnifying-glass` · `fa-filter` · `fa-file-export` · `fa-xmark` · `fa-plus` |
| Lớp heatmap · Điểm · Cụm | `fa-fire` · `fa-location-dot` · `fa-circle-nodes` |
| Cảnh báo · Lỗi · Thông tin | `fa-triangle-exclamation` · `fa-triangle-exclamation` · `fa-circle-info` |

Font Awesome không có biểu tượng vết nứt hay nắp cống riêng; `fa-bolt` (đường gãy khúc) và `fa-circle-dot` (nắp tròn) là lựa chọn gần nhất. Logo chưa có: dùng ô `brand` bo `radius-md` chứa `fa-road` cạnh tên viết bằng Be Vietnam Pro 700.

## Bố cục

- **Web (1440×900, dùng được từ 1024px):** `AppShell` gồm thanh bên trái `sidebar-w` với hai nhóm **Giám sát** (Tổng quan, Bản đồ, Danh sách ổ gà, Thống kê) và **Quản lý** (Hàng chờ duyệt, Cấu hình, Người dùng, Thông báo, Nhật ký); thanh trên `topbar-h`. CMS là nhóm Quản lý, không phải ứng dụng riêng; mục hiện theo vai trò. Chi tiết mở bằng `DetailDrawer` bên phải.
- **App (390×844):** một cột, lề `space-4`, `BottomNav` 4 mục. Chế độ lái ẩn thanh dưới, giữ màn hình luôn sáng.
- Thứ tự B1: hàng 4 `KpiCard` → `MapPanel` + hoạt động gần đây → bảng ổ gà ưu tiên cao.

## Trạng thái hệ thống

- `rd-sim` "Dữ liệu mô phỏng" luôn thấy trên thanh trên web, trên bản đồ, chân bảng, và góc ảnh mẫu.
- `LiveIndicator` "Cập nhật lúc hh:mm:ss" trên thanh trên; báo cáo mới hiện `Toast` và `rd-marker--new` trên bản đồ.
- Mỗi màn hình chính có đủ bốn trạng thái của `StateBlock`: rỗng, đang tải, lỗi, ngoại tuyến.

## Khả năng tiếp cận

- Chữ đạt 4.5:1 trên nền mà token ghi trong phần usage, ở cả hai chế độ; cảnh báo A2 khoảng 12:1 (AAA).
- Vòng `focus` liền nét 2px, cách 2px, đạt 3:1 trên mọi nền.
- Ba mức độ phải đọc được khi chuyển ảnh sang thang xám; kiểm tra lại mỗi khi đổi màu `sev-*`.
- Tắt mọi hoạt ảnh (nhịp, skeleton, đếm giờ) khi `prefers-reduced-motion`.

## Dùng trong prototype

Nạp theo thứ tự: Google Fonts → `tokens.css` → `components/bundle.css` → Font Awesome. Đặt `data-theme="dark"` trên `<html>` của app, `data-theme="light"` trên dashboard. Lớp thành phần có tiền tố `rd-`; lớp trạng thái dùng thẳng mã dữ liệu (`rd-status--cho_xac_minh`), lớp loại dùng `class_name` (`rd-cls--pothole`, `rd-box--crack`).

## Tài liệu đầy đủ

Mở `docs.html` để xem bộ tài liệu bàn giao (foundation, thành phần, patterns, quy tắc theo sản phẩm, audit). Trang sinh bằng `python scripts/ds_docs/build.py` từ thư mục `road_damage_project`; sửa nội dung trong `scripts/ds_docs/`, không sửa tay `docs.html`.
