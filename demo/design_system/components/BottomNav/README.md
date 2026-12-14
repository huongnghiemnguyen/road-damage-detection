# BottomNav

Thanh điều hướng dưới của app người dân, 4 mục, mỗi mục cao tối thiểu `touch-drive`.

**Mục:** Lái xe (`fa-car-side`, A1) · Báo cáo (`fa-camera`, A3/A4) · Lịch sử (`fa-clock-rotate-left`, A5, kèm số báo cáo đang chờ gửi) · Cài đặt (`fa-gear`, A6).

- Mục đang mở: `aria-current="page"`, màu `brand`.
- Khi đang ở chế độ lái và đã bấm Bắt đầu, thanh dưới ẩn đi để giảm phân tâm; chỉ còn nút Dừng lớn.
- Tôn trọng `safe-area-inset-bottom` trên điện thoại có thanh cử chỉ.
