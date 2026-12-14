# DetailDrawer

Ngăn kéo bên phải hiện chi tiết một ổ gà chuẩn (B4) mà không rời danh sách hay bản đồ.

**Cấu trúc:** `aside.rd-drawer` > `rd-drawer__head` (mã, tên, huy hiệu, nút Đóng) + `rd-drawer__body` + `rd-drawer__foot` (hành động). Rộng `drawer-w`, nền sau là `scrim`.

Phần thân phải trả lời đủ năm câu hỏi của brief theo thứ tự:
1. **Ở đâu?** toạ độ (`rd-id`) + khu vực, bản đồ nhỏ nếu có.
2. **Nặng cỡ nào?** huy hiệu mức độ + ảnh có hộp phát hiện.
3. **Thấy mấy lần, lần cuối khi nào?**
4. **Đang ở trạng thái nào?** huy hiệu trạng thái ở đầu ngăn kéo.
5. **Vì sao điểm ưu tiên là số này?** khối `rd-why`: "Ổ gà · Nặng · thấy 6 lần".

- Hành động ở chân theo bước kế tiếp của vòng đời: Chờ xác minh → Xác minh; Đã xác minh → Giao việc; Đã giao → Đánh dấu đã sửa.
- Đóng bằng Esc, nút Đóng, hoặc bấm ra ngoài. Focus quay về dòng đã mở.
