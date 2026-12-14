# LiveIndicator

Chỉ báo dashboard đang tự cập nhật: chấm nhịp + giờ cập nhật gần nhất.

**Biến thể:** mặc định (chấm `live` có vòng nhịp), `rd-live--paused` (người dùng đang lọc hoặc mở chi tiết), `rd-live--offline` (chấm `danger`).

- Luôn nằm trên thanh trên của web. Giờ dạng `hh:mm:ss`, cập nhật mỗi lần nhận dữ liệu.
- Khi có báo cáo mới: giờ đổi, hiện `Toast` "Có 1 báo cáo mới", điểm mới trên bản đồ dùng `rd-marker--new`.
- Tắt hoạt ảnh khi `prefers-reduced-motion`.
