# AppShell

Khung chung của web: thanh điều hướng trái + thanh trên + vùng nội dung. CMS nằm trong cùng ứng dụng này, không tách riêng.

**Cấu trúc:** `rd-shell` > `nav.rd-sidebar` + `rd-main` (`header.rd-topbar` + `rd-content`).

**Menu (thứ tự cố định):**

| Nhóm | Mục | Biểu tượng | Vai trò thấy được |
|---|---|---|---|
| Giám sát | Tổng quan · Bản đồ · Danh sách ổ gà · Thống kê | `fa-gauge-high` `fa-map-location-dot` `fa-list` `fa-chart-column` | Mọi vai trò |
| Quản lý | Hàng chờ duyệt (số đếm) · Thông báo | `fa-inbox` `fa-bullhorn` | Điều phối, Quản trị |
| Quản lý | Cấu hình · Người dùng · Nhật ký | `fa-sliders` `fa-users` `fa-clock-rotate-left` | Quản trị |

- Mục đang mở dùng `aria-current="page"`. Mục không có quyền thì ẩn hẳn, không hiện rồi khoá.
- Thanh trên luôn có: tiêu đề trang, `rd-sim`, `LiveIndicator`, ô tìm kiếm, chuông thông báo.
- Ở 1024–1279 px thanh bên tự thu về 72px chỉ còn biểu tượng; nhãn ẩn bằng visually-hidden và hiện qua `title` khi rê chuột. Ép thu gọn bằng `rd-shell--compact`, ép đầy đủ bằng `rd-shell--full`.
- Markup bắt buộc: nhãn mục trong `<span class="rd-nav__label">`, tên trong `<span class="rd-brand__name">`, khối tên người dùng trong `<div class="rd-sidebar__who">`, mỗi mục có `title`.
