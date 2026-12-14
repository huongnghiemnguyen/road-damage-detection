# FilterBar

Hàng chip lọc cho B2, B3 và C1, cùng nút phân đoạn chuyển lớp bản đồ.

**Cấu trúc:** `rd-filterbar` chứa các `rd-chip`. Chip đang lọc có `aria-pressed="true"`, ghi rõ "Tên: giá trị" và có `rd-chip__x` để bỏ riêng. Chip chưa bật bắt đầu bằng biểu tượng `fa-plus`. Cuối hàng: `rd-link` "Xoá bộ lọc" và số kết quả `rd-filterbar__count`.

- Bộ lọc theo brief: thời gian, loại, mức độ, trạng thái, khu vực, độ tin cậy.
- Chip cao 36px nhưng vùng chạm mở rộng tới 44px.
- `rd-seg` dùng cho lựa chọn loại trừ nhau (Heatmap / Điểm / Cụm).
