# DetectionImage

Ảnh từ camera kèm hộp phát hiện vẽ đè, nhãn loại và độ tin cậy.

**Người dùng cung cấp:** `img` và một `rd-box rd-box--<class_name>` cho mỗi phát hiện. Đổi toạ độ YOLO chuẩn hoá sang CSS: `left = (x_center − width/2) × 100%`, `top = (y_center − height/2) × 100%`, `width`, `height` nhân 100%. Nhãn `rd-box__tag` ghi "Ổ gà 91%".

- Màu hộp dùng `box-pothole`, `box-crack`, `box-manhole` (cố định ở mọi chế độ vì nằm trên ảnh). Nắp cống viền nét đứt.
- Khung giữ tỉ lệ 16:9 (ảnh mẫu 640×360).
- Ảnh gốc chỉ hiện cho nhân viên đã đăng nhập; không dùng trên bản đồ công khai.
- `alt` mô tả số và loại phát hiện.
