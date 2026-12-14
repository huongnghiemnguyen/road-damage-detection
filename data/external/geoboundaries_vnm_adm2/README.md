# Ranh giới quận/huyện Việt Nam (geoBoundaries)

- Tệp: `geoBoundaries-VNM-ADM2_simplified.geojson` (bản đơn giản hoá, 708 đơn vị cấp huyện)
- Nguồn: geoBoundaries gbOpen, VNM ADM2, bản phát hành commit `9469f09`
  (https://www.geoboundaries.org/, dữ liệu gốc của OCHA ROAP và Chính phủ Việt Nam)
- Năm thể hiện: 2020. Cập nhật nguồn: 19/01/2023
- Giấy phép: Creative Commons Attribution 3.0 IGO (CC BY 3.0 IGO). Khi dùng phải ghi nguồn.
- Tải ngày 18/11/2026 cho prototype giao diện.

Dữ liệu năm 2020 còn Quận 2, Quận 9 và quận Thủ Đức riêng. `scripts/build_districts.py` lọc 22 đơn vị của TP.HCM
và gộp ba quận đó thành TP Thủ Đức (thành lập 01/2021), cho ra ranh giới quận/huyện trước khi TP.HCM bỏ cấp quận
(01/07/2025). Kết quả nằm ở `demo/prototype/districts.js`.
