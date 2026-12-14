# ConfirmDialog

Hộp thoại xác nhận trước một thay đổi có ảnh hưởng rộng, chủ yếu ở C2.

**Cấu trúc:** `rd-scrim` > `rd-dialog` (`role="dialog"`, `aria-modal`, `aria-labelledby`) gồm biểu tượng, tiêu đề dạng câu hỏi, mô tả, bảng `rd-diff` cũ → mới, banner tác động ước tính, hàng `rd-dialog__actions`.

- Luôn có bảng cũ → mới: giá trị cũ gạch ngang (`rd-diff__old`), giá trị mới đậm.
- Có dòng tác động ước tính nếu tính được ("khoảng 12 báo cáo sẽ vào hàng chờ").
- Nút chính ghi đúng hành động ("Lưu thay đổi"), không ghi "OK". "Khôi phục mặc định" nằm bên trái, tách khỏi nút chính.
- Focus mở ở nút Huỷ; Esc đóng. Sau khi lưu, ghi vào Nhật ký (C5) và hiện toast.
