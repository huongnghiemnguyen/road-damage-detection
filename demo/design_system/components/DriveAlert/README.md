# DriveAlert

Lớp phủ cảnh báo khi xe tới gần ổ gà đã xác nhận (A2). Đọc được trong dưới 2 giây, không cần chạm.

**Cấu trúc:** `rd-alert` (`role="alert"`) > biểu tượng biển báo `fa-triangle-exclamation` 64px + `rd-alert__title` + `rd-alert__distance` + `rd-alert__voice` + `rd-alert__timer` (thanh đếm 5 giây).

- Nền `alert-bg` vàng, viền `alert-rim` đỏ, chữ `alert-ink`, giống biển báo nguy hiểm; tương phản khoảng 12:1 (AAA).
- Câu cảnh báo tối đa 7 từ: "Chú ý: phía trước có ổ gà". Giọng đọc cùng câu; máy không có giọng Việt thì đọc "Caution, pothole ahead"; tuỳ chọn chỉ phát bíp.
- Khoảng cách đếm lùi theo GPS ("Còn 80 m"), bắt đầu khoảng 8–10 giây trước khi tới.
- Chỉ hiện cho ổ gà thoả đủ ba điều kiện của mục 5.4 brief; không bao giờ cho nắp cống. Mỗi ổ gà một lần mỗi lượt đi qua.
- Tự ẩn sau 5 giây; không có nút nào cần bấm.
