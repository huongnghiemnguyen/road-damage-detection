# FormField

Ô nhập có nhãn, dùng cho tìm kiếm, bộ lọc, đăng nhập và cấu hình ngưỡng ở C2.

**Cấu trúc:** `rd-field` > `rd-label` + (`rd-control` chứa `rd-control__icon` và `rd-input`) + `rd-help`. Thêm `rd-field--error` và `aria-invalid="true"` khi sai; `rd-help` khi đó nói cách sửa.

- Nhãn luôn hiện, không thay nhãn bằng placeholder.
- Số thập phân viết dấu phẩy kiểu Việt Nam (`0,50`), dùng lớp `rd-tnum`.
- `select.rd-input` dùng chung kiểu với ô nhập. Hộp kiểm dùng `rd-check`.
- App ở chế độ lái không có ô nhập chữ nào.
