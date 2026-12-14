# LoginCard

Thẻ đăng nhập nhân viên (C0), nền trong suốt mờ đặt trên hình con đường.

**Cấu trúc:** `form.rd-login` > tiêu đề + hai `FormField` có biểu tượng (`fa-user`, `fa-lock`) + nút hiện mật khẩu (`fa-eye-slash` / `fa-eye`) + hàng `rd-login__row` + nút chính rộng hết khung + `rd-login__note`.

- Không có nút "Đăng ký": người dân không có tài khoản, nhân viên do quản trị cấp.
- Nền thẻ là `glass` + `backdrop-filter`; chữ vẫn đặt trên token nền nên đạt tương phản ở cả hai chế độ.
- Lỗi đăng nhập hiện `rd-banner--danger` trên nút: "Tên đăng nhập hoặc mật khẩu không đúng."
