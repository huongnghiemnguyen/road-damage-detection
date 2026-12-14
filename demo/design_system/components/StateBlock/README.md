# StateBlock

Khối thay cho nội dung khi rỗng, đang tải, lỗi hoặc mất mạng. Mọi màn hình chính đều phải có đủ bốn trạng thái.

**Biến thể:** `rd-state` (rỗng), `rd-state` + `aria-busy` với `rd-skel` (đang tải), `rd-state--error`, `rd-state--offline`. Banner một dòng trong trang dùng `rd-banner--warning` / `rd-banner--danger`.

- Tiêu đề là một câu hoàn chỉnh nói điều đang xảy ra; dòng dưới nói bước tiếp theo.
- Lỗi luôn có nút "Thử lại".
- Skeleton giữ đúng hình dạng nội dung sắp hiện.
- Câu chuẩn lấy từ mục 10 của brief.
