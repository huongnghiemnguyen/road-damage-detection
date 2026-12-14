# KpiCard

Thẻ một con số tổng quan ở đầu B1, tối đa 4 thẻ một hàng.

**Cấu trúc:** `rd-kpi` > `rd-kpi__head` (biểu tượng + tên) + `rd-kpi__value` + `rd-kpi__foot` (so sánh hoặc ngữ cảnh). `rd-kpi--attention` cho số cần hành động (hàng chờ duyệt); bấm vào thẻ dẫn tới màn hình tương ứng.

- Tăng/giảm hiển thị bằng mũi tên và chữ trung tính, không tô xanh/đỏ: số ổ gà tăng không phải tin tốt.
- Số dùng dấu chấm ngăn nghìn (`1.284`), chữ số cố định độ rộng.
- Không tạo thẻ chỉ để lấp hàng.
