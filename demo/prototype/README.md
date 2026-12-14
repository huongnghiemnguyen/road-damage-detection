# Prototype giao diện Smart Road Eyes

Prototype bấm thử được cho app người dân và dashboard quản lý (có CMS bên trong). Toàn bộ giao diện dùng
Smart Road Eyes Design System (`../design_system/`). Dữ liệu là `demo/mock_reports.json` (mô phỏng).

## Mở

Mở `index.html` bằng trình duyệt (Chrome, Edge). Không cần máy chủ hay cài đặt. Cần mạng để tải phông chữ và
icon Font Awesome; nếu mất mạng, giao diện vẫn chạy nhưng phông và icon về mặc định.

Bản một tệp (nhúng sẵn CSS, JS, ảnh) để gửi hoặc đăng:

```bash
python scripts/build_prototype_data.py
python scripts/build_prototype_artifact.py <tệp_ra.html>
```

## Chạy với máy chủ (tài khoản thật)

Bấm đúp `start_server.bat` (hoặc `python -m server run`), trình duyệt mở **http://smartroadeyes.localhost/**. Có máy chủ thì đăng nhập bằng tài khoản thật (mật khẩu ban đầu ở
`server/instance/initial_passwords.txt`), quyền kiểm tra ở máy chủ, dữ liệu duyệt, trạng thái, cấu hình, nhật ký lưu
trong SQLite và màn C3 Người dùng hoạt động. Nút vai trò demo và tham số `?autologin` bị tắt. Xem `server/README.md`.

## Ba luồng trình diễn

| Luồng | Bắt đầu | Các bước |
|---|---|---|
| 1. Lái xe nhận cảnh báo | `#app-drive` | Bắt đầu lái → "Đưa xe tới gần ổ gà tiếp theo" (bảng demo) → cảnh báo A2 hiện, đọc to, đếm khoảng cách, tự ẩn sau 5 giây |
| 2. Quản lý theo dõi | `#login` → Điều phối | Tổng quan → Danh sách, lọc Mức độ: Nặng + Trạng thái: Chờ xác minh → bấm dòng → Xác minh → Giao việc |
| 3. Duyệt báo cáo | `#dash-review` | Xem ảnh và hộp phát hiện → Nhận (N) / Loại (L) / Đổi loại → Hoàn tác (Ctrl+Z) → Tổng quan thấy số đổi |

Báo cáo gửi từ app (tab Báo cáo) hiện ngay trên dashboard. Dashboard tự nhận một báo cáo mô phỏng khoảng 14 giây một lần;
bấm chỉ báo "Cập nhật lúc …" để tạm dừng.

## Màn hình

App (390×844): A1 Lái xe, A2 Cảnh báo, A3 Chụp báo cáo, A4 Nhập video dashcam + GPX, A5 Lịch sử và hàng đợi, A6 Cài đặt, A7 Thông báo (chuông ở góc trên, có số chưa đọc).
Web (1440×900, dùng được từ 1024px): C0 Đăng nhập, B1 Tổng quan, B2 Bản đồ, B3 Danh sách, B4 Chi tiết (ngăn kéo), B5 Thống kê,
C1 Hàng chờ duyệt, C2 Cấu hình, C3 Người dùng (cần máy chủ), C4 Thông báo cho app, C5 Nhật ký. Chưa dựng: A0.

A4 dùng video và GPX thật bạn chọn (đọc thời lượng video, toạ độ và thời gian trong GPX), nhưng chưa chạy YOLO trên video:
ảnh và loại hư hỏng của kết quả lấy từ ảnh mẫu, có ghi rõ trên màn hình. Mẫu: `../demovideo.mp4` (9 giây) và
`assets/sample_track.gpx` (sinh bằng `scripts/build_sample_gpx.py`). Bản một tệp không kèm video mẫu vì quá giới hạn dung lượng.

## Tham số URL cho trình diễn

| Tham số | Tác dụng |
|---|---|
| `?autologin=dieu_phoi` (hoặc `quan_tri`, `nguoi_xem`) | Vào thẳng dashboard với vai trò đó |
| `?theme=dark` | Mở ở chế độ tối |
| `?autodrive#app-drive` | Tự bắt đầu lái và đưa xe tới gần ổ gà |
| `?open=P-0006#dash-list` | Mở sẵn ngăn kéo chi tiết của một vị trí |

## Nghiệp vụ

Lấy từ `src/roaddamage/` và `configs/`: gộp lần thấy cùng loại trong 15 m thành vị trí `P-xxxx`; độ tin cậy
≥ 0,50 nhận, 0,25 đến dưới 0,50 chờ duyệt, thấp hơn loại; cảnh báo người lái chỉ cho hư hỏng chưa sửa, thấy từ 2 lần
hoặc đã xác minh; nắp cống không vào cảnh báo hay điểm ưu tiên. Mỗi báo cáo tính một lần thấy cho mỗi loại.
Điểm ưu tiên là công thức đề xuất (sửa được ở C2): 100 × trọng số loại × hệ số mức độ × hệ số lần thấy.
Khu vực là quận/huyện chứa điểm, theo ranh giới 22 quận/huyện TP.HCM trước 01/07/2025 (`districts.js`, sinh bằng
`scripts/build_districts.py` từ geoBoundaries, CC BY 3.0 IGO). Bản đồ dùng ảnh vệ tinh Esri World Imagery qua Leaflet khi
mở từ thư mục dự án và có mạng; nếu không tải được ảnh (mất mạng, trang artifact) thì tự chuyển sang bản đồ giản lược vẽ
ranh giới quận. Thêm `?nosat` vào URL để ép dùng bản đồ giản lược.

## Tệp

| Tệp | Nội dung |
|---|---|
| `index.html` | Trang vào |
| `prototype.css` | Bố cục màn hình (tiền tố `pt-`); thành phần lấy từ design system |
| `data.js` | Sinh từ `mock_reports.json` bằng `scripts/build_prototype_data.py`, không sửa tay |
| `districts.js` | Ranh giới 22 quận/huyện, sinh bằng `scripts/build_districts.py`, không sửa tay |
| `js/core.js` | Dữ liệu, quy tắc nghiệp vụ, toast, hộp thoại |
| `js/server.js` | Kết nối máy chủ khi có (`window.SRE_SERVER`): đăng nhập, đồng bộ, gửi thao tác; không có máy chủ thì không làm gì |
| `js/map.js` | Bản đồ: vệ tinh Esri (Leaflet) hoặc canvas dự phòng; ranh giới quận, heatmap, điểm, cụm, popup |
| `js/dashboard.js` | Dashboard và CMS |
| `js/citizen.js` | App người dân, mô phỏng lái xe, giọng đọc |
| `js/main.js` | Điều hướng, trang chính, đăng nhập, chế độ màu |
