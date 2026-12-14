# Máy chủ Smart Road Eyes

Máy chủ cho dashboard quản lý và app người dân: tài khoản thật, phân quyền kiểm tra ở máy chủ, dữ liệu lưu trong SQLite.
Chỉ dùng thư viện chuẩn của Python 3.10+ (`http.server`, `sqlite3`, `hashlib`) và `pyyaml` đã có trong dự án, nên không cần cài thêm gói.

## Chạy

Từ thư mục `road_damage_project`:

Trên Windows: bấm đúp `start_server.bat`. Hoặc:

```bash
python -m server run
```

Trình duyệt tự mở **http://smartroadeyes.localhost/** (Chrome, Edge, Firefox tự trỏ `*.localhost` về máy này, không cần sửa
tệp hosts). Cổng 80 bận thì máy chủ dùng cổng 8000: http://smartroadeyes.localhost:8000/ . Mở bằng `127.0.0.1` hay
`localhost` sẽ được chuyển về tên này. Mở `demo/prototype/index.html` trực tiếp từ tệp khi máy chủ đang chạy cũng tự chuyển sang.

Lần chạy đầu tiên tự khởi tạo (giống `python -m server init`): tạo `server/instance/sre.sqlite3`, nạp 42 báo cáo mẫu và 3 tài khoản ban đầu với
mật khẩu ngẫu nhiên ghi trong `server/instance/initial_passwords.txt` (không in ra màn hình). Đăng nhập, đổi mật khẩu
(biểu tượng chìa khoá ở góc dưới thanh bên), rồi xoá tệp đó. Thư mục `server/instance/` có `.gitignore` để không bị đưa lên git.

| Tài khoản | Vai trò |
|---|---|
| `tranminh` | Quản trị |
| `nguyenha` | Điều phối |
| `lean` | Người xem |

Lệnh khác:

```bash
python -m server run --port 8080 --no-sim --no-open
python -m server create-user tran.binh "Trần Bình" dieu_phoi
python -m server reset-password nguyenha
```

`--no-sim` tắt giả lập báo cáo mới (mặc định máy chủ thêm một báo cáo mô phỏng mỗi 14 giây để dashboard tự cập nhật).
Mở `demo/prototype/index.html` trực tiếp từ tệp (không qua máy chủ) thì prototype chạy chế độ demo như trước, với nút vai trò demo.

## Phân quyền

Mỗi API khai báo một quyền; máy chủ kiểm tra trước khi xử lý. Giao diện chỉ ẩn/hiện nút theo cùng bảng này.
Gọi API khi thiếu quyền nhận `403` và được ghi vào nhật ký ("Bị từ chối").

| Quyền | Quản trị | Điều phối | Người xem | API |
|---|---|---|---|---|
| Xem dashboard | ✓ | ✓ | ✓ | `GET /api/state` |
| Duyệt báo cáo | ✓ | ✓ | | `POST /api/review` |
| Đổi trạng thái ổ gà | ✓ | ✓ | | `POST /api/status` |
| Cấu hình ngưỡng, trọng số | ✓ | | | `PUT /api/config` |
| Gửi thông báo cho app (C4) | ✓ | ✓ | | `POST /api/notifications` |
| Quản lý người dùng | ✓ | | | `GET/POST /api/users`, `PATCH /api/users/<id>` |
| Nhật ký hoạt động | ✓ | | | `GET /api/log` |

Không cần đăng nhập: `GET /api/public/state` (cho app người dân, không có mã xe và ảnh, trừ 6 ảnh mẫu dùng làm camera giả lập),
`POST /api/reports` (người dân gửi báo cáo, giới hạn 12 báo cáo mỗi phút mỗi máy), `POST /api/auth/login`, `GET /api/health`.

## Bảo mật đã có

- Mật khẩu băm bằng scrypt (N=2^14, r=8, p=1, muối 16 byte), so sánh thời gian hằng. Tối thiểu 10 ký tự, có cả chữ và số.
- Phiên là token ngẫu nhiên 256 bit trong cookie `HttpOnly; SameSite=Strict`; CSDL chỉ lưu SHA-256 của token.
  Hết hạn sau 2 giờ không thao tác hoặc 8 giờ kể từ khi đăng nhập. Đăng xuất xoá phiên ở máy chủ.
- Sai mật khẩu 5 lần liên tiếp khoá tài khoản 15 phút; một máy sai 20 lần trong 10 phút bị chặn 10 phút.
  Thông báo lỗi giống nhau cho sai mật khẩu và tên không tồn tại.
- Chống CSRF: mọi yêu cầu ghi phải có header `X-SRE-Request: 1` (trang khác không gửi được vì máy chủ không bật CORS)
  và `Origin` (nếu có) phải trùng máy chủ.
- Đổi vai trò, khoá tài khoản, đặt lại mật khẩu đều đăng xuất người đó ngay. Không thể tự hạ quyền, tự khoá, hay khoá
  Quản trị cuối cùng. Đổi mật khẩu của mình đăng xuất các phiên khác.
- Dữ liệu gửi lên được kiểm tra ở máy chủ (cấu hình: khoảng giá trị, ngưỡng chờ duyệt nhỏ hơn ngưỡng nhận, trọng số nắp cống
  bằng 0; báo cáo: vị trí trong TP.HCM, ảnh mẫu hợp lệ). Thân yêu cầu tối đa 64 KB.
- Ảnh báo cáo chỉ xem được khi đã đăng nhập. Tệp tĩnh chỉ phục vụ trong `demo/prototype`, `demo/design_system`,
  `data/raw/images`; chặn đi ngược thư mục. Trang HTML có Content-Security-Policy, `X-Frame-Options: DENY`, `nosniff`.
- Nhật ký ghi đăng nhập, đăng xuất, khoá tạm, mọi thao tác duyệt, đổi trạng thái, cấu hình, tài khoản và lần bị từ chối.

## Giới hạn, cần làm thêm trước khi đưa lên Internet

- `http.server` của Python phù hợp chạy nội bộ và trình diễn. Khi triển khai thật, đặt sau một reverse proxy có HTTPS
  (Caddy, Nginx) và chạy với `--secure-cookie`.
- Một tiến trình, một tệp SQLite: đủ cho vài chục người dùng đồng thời, không dành cho tải lớn.
- Báo cáo của người dân dùng ảnh mẫu và kết quả phát hiện có sẵn; chưa chạy mô hình YOLO trên ảnh tải lên.
- Mã vị trí `P-xxxx` do giao diện tính từ báo cáo (cùng quy tắc gộp 15 m); máy chủ kiểm tra định dạng mã, chưa tự tính cụm.
- Chưa có quên mật khẩu qua email; Quản trị đặt lại mật khẩu ở màn Người dùng hoặc bằng lệnh `reset-password`.

## Kiểm thử

```bash
python -m unittest discover -s tests/server -t .
```

27 test: băm mật khẩu, chính sách mật khẩu, cookie, thông báo lỗi đăng nhập, khoá tạm, tài khoản bị khoá, đăng xuất,
hết hạn phiên, CSRF, đổi mật khẩu, quyền của từng vai trò trên từng API, ghi nhật ký khi bị từ chối, kiểm tra cấu hình,
quản lý người dùng, dữ liệu công khai, quyền xem ảnh, báo cáo của người dân, gửi thông báo (quyền và kiểm tra dữ liệu), tệp tĩnh và chặn đi ngược thư mục.
