# MapPanel

Khung bản đồ cho B1 và B2: lớp heatmap hoặc điểm, chú giải, nút phóng, chỉ báo cập nhật.

**Cấu trúc:** `rd-map` chứa bản đồ (Leaflet hoặc MapLibre, nền `map-land` / `map-road` / `map-water`), `rd-seg` chuyển lớp ở góc trên trái cùng `rd-sim`, `LiveIndicator` góc trên phải, `rd-map__ctl` (phóng to, thu nhỏ, về mặc định), `rd-legend` góc dưới trái.

- Heatmap dùng năm bậc `heat-1` … `heat-5`, độ trong suốt tăng dần ra rìa để không che nền.
- Điểm dùng `rd-marker--pothole` / `--crack` với biểu tượng loại; điểm mới thêm `rd-marker--new` (vòng nhịp, tắt khi giảm chuyển động).
- Nắp cống không vào heatmap và mặc định ẩn ở lớp điểm.
- Vùng mặc định: TP.HCM, vĩ độ 10,718–10,870, kinh độ 106,605–106,803.
- Bản đồ công khai (nếu có) làm tròn toạ độ và không hiện ảnh.
