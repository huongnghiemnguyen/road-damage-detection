# DataTable

Bảng dữ liệu dày cho danh sách ổ gà chuẩn (B3), hàng chờ duyệt (C1) và nhật ký (C5).

**Cấu trúc:** `rd-table-wrap` (cuộn ngang khi hẹp) > `table.rd-table`, chân bảng `rd-table__foot`. Cột số thêm `rd-num` (căn phải). Cột đang sắp xếp đặt `aria-sort` trên `th` và một `button` bên trong. Dòng được chọn: `aria-selected="true"`. Dòng nắp cống: `rd-row--muted`.

- Cột mặc định của B3: chọn, Mã (`rd-id`), Loại, Mức độ, Trạng thái, Độ tin cậy, Số lần thấy, Lần cuối, Ưu tiên. Sắp xếp mặc định theo Ưu tiên giảm dần.
- Nắp cống không có mức độ và điểm ưu tiên: hiện "—".
- Bấm một dòng mở `DetailDrawer`; hộp kiểm chỉ để chọn nhiều dòng.
- Chân bảng luôn có huy hiệu `rd-sim` khi dữ liệu là mô phỏng.
