# Badge

Huy hiệu cho bốn loại thông tin, mỗi loại một hình dạng riêng để không lẫn nhau.

| Loại | Lớp | Hình dạng | Ví dụ |
|---|---|---|---|
| Mức độ | `rd-sev rd-sev--1/2/3` | Ô bo `radius-sm`, nền đặc, kèm 1–3 vạch | Nhẹ, Trung bình, Nặng |
| Trạng thái | `rd-badge rd-status--<mã>` | Viên thuốc nền nhạt, có biểu tượng | `rd-status--cho_xac_minh` |
| Loại đối tượng | `rd-cls rd-cls--pothole/crack/manhole` | Chỉ biểu tượng màu + chữ | Ổ gà, Vết nứt, Nắp cống |
| Dữ liệu mô phỏng | `rd-sim` | Viên thuốc viền nét đứt | luôn hiện trên màn hình dùng dữ liệu mẫu |
| Điểm ưu tiên | `rd-prio rd-prio--high/med/low` | Ô số 0–100 + nhóm chữ | 86 Cao |

- Mức độ phân biệt bằng **số vạch** và **độ sáng**, đọc được khi in thang xám và với người mù màu đỏ–xanh. Ánh xạ mã dữ liệu: `Nhe`→1, `Trung binh`→2, `Nang`→3.
- Lớp trạng thái dùng thẳng mã trong dữ liệu (`cho_xac_minh`, `da_xac_minh`, `da_giao`, `da_sua`, `mo_lai`). Hai trạng thái đề xuất `da_giao`, `mo_lai` thêm `rd-badge--proposed` (viền nét đứt) cho tới khi nhóm chốt.
- Nắp cống luôn hiển thị mờ (`ink-muted`), không bao giờ có huy hiệu mức độ hay điểm ưu tiên.
- Điểm ưu tiên: Cao ≥ 70, Trung bình 40–69, Thấp < 40 (đề xuất, chỉnh ở CMS).
