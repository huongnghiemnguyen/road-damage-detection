# Toast

Thông báo nhỏ đảo màu ở góc dưới, tự ẩn sau 5 giây (8 giây nếu có nút hoàn tác).

**Cấu trúc:** `rd-toast` (`role="status"`) > biểu tượng + `rd-toast__msg` + tuỳ chọn `rd-toast__action`.

- Dùng cho: kết quả duyệt ở C1 (kèm Hoàn tác), báo cáo mới trên dashboard (kèm Xem), gửi thành công trên app.
- Câu ngắn, nói điều đã xảy ra và con số còn lại.
- Không dùng toast cho lỗi cần người dùng xử lý; dùng `rd-banner--danger` hoặc `StateBlock`.
- Tối đa 3 toast chồng nhau, mới nhất ở dưới.
