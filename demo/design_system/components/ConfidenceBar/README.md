# ConfidenceBar

Thanh độ tin cậy của một phát hiện, có hai vạch mốc ở 0,25 và 0,50 theo chính sách duyệt.

**Người dùng cung cấp:** giá trị qua biến CSS `--v` (0 đến 1) và một lớp vùng: `rd-conf--accept` (≥ 0,50), `--review` (0,25 đến dưới 0,50), `--reject` (< 0,25). Số phần trăm trong `rd-conf__val`, chữ quyết định trong `rd-conf__label`.

- Luôn hiện số, không chỉ thanh màu. Viết "Độ tin cậy 66%", không bao giờ viết "chắc chắn".
- Khi ngưỡng thay đổi ở C2, vị trí hai vạch mốc đổi theo.
- Trên app người dân không dùng thành phần này và không dùng từ "confidence".
