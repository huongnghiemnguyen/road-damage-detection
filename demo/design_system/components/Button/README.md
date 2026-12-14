# Button

Nút bấm cho mọi hành động; một màn hình chỉ có một nút `rd-btn--primary`.

**Lớp:** `rd-btn` + một biến thể `--primary` (hành động chính), `--secondary` (hành động phụ, có viền `border-strong`), `--ghost` (Huỷ, Đóng), `--danger` (Loại báo cáo). Thêm `--icon` cho nút chỉ có biểu tượng (bắt buộc `aria-label`), `--block` để rộng hết khung, `--drive` cho app ở chế độ lái.

**Người dùng cung cấp:** nhãn là động từ nói rõ điều sẽ xảy ra ("Xác minh", "Lưu thay đổi", "Gửi báo cáo"), biểu tượng Font Awesome đặt trước nhãn.

- Cao tối thiểu `touch-web` (44px) trên web, `touch-drive` (56px) ở chế độ lái.
- Nút nguy hiểm không đứng cạnh nút chính cùng màu; hành động Loại trong hàng chờ duyệt phải hoàn tác được bằng toast.
- Không dùng màu `brand` cho nút mang nghĩa trạng thái (Đã sửa, Nặng).
