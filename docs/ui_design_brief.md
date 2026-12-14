# Brief thiết kế UI/UX — Hệ thống giám sát ổ gà và vết nứt mặt đường

> Tài liệu giao việc cho agent thiết kế. Đọc hết mục 1–5 trước khi vẽ bất kỳ màn hình nào.
> Ngôn ngữ giao diện chính: **tiếng Việt**. Tên sản phẩm chưa chốt, dùng placeholder `[Tên ứng dụng]`.
> Mọi chỗ ghi **(đề xuất)** là gợi ý để bạn quyết định, chưa phải sự thật của dự án. Mọi chỗ ghi **(đã có)** là thứ đã tồn tại trong dữ liệu hoặc mã nguồn.

---

## 1. Tóm tắt một đoạn

Dự án dùng mô hình YOLO phát hiện **ổ gà, vết nứt và nắp cống** trên ảnh/video từ camera gắn trên xe. Kết quả được dùng cho hai nhóm người:
**người dân/tài xế** (app trên điện thoại: nhận cảnh báo "Chú ý phía trước có ổ gà", gửi ảnh/video dashcam) và **đơn vị quản lý đường**
(web dashboard + CMS: bản đồ nhiệt tự cập nhật, danh sách ổ gà, duyệt báo cáo, ra quyết định sửa chữa). Dữ liệu từ app chảy về web.

Đây là **đồ án môn Khoa học dữ liệu ứng dụng (HCMUTE)**. Phần chấm giao diện là Câu 4 của đề: *Thiết kế giao diện ứng dụng (1,0 điểm)* và *Trình bày báo cáo, trả lời câu hỏi (1,0 điểm)*.
Hạn nộp **20/11/2026**. Vì vậy ưu tiên số một là **một bộ giao diện đầy đủ, nhất quán, xem và bấm thử được**, không phải backend thật.

## 2. Phạm vi và mức độ "thật"

| Thành phần | Trạng thái | Ghi chú cho thiết kế |
|---|---|---|
| Mô hình phát hiện YOLO (3 lớp) | **Đã có**, đã huấn luyện | Độ chính xác khiêm tốn, xem mục 5.5 |
| Dữ liệu báo cáo mô phỏng | **Đã có** (`demo/mock_reports.json`) | Đây là dữ liệu mẫu cho mọi mockup |
| Logic khử trùng, mức độ, duyệt, cảnh báo | **Đã có** dạng mã + test (`src/roaddamage/`) | Giao diện phải phản ánh đúng các quy tắc ở mục 5 |
| Backend/API/CSDL thật | **Chưa có** | Prototype đọc file JSON và *giả lập* báo cáo mới |
| App người dân, dashboard, CMS | **Chưa có**, cần thiết kế | Đây là việc của bạn |
| Camera hành trình (dashcam) | Chưa có | Thiết kế luồng **nhập video + file GPX** trước. Kết nối trực tiếp (RTSP) chỉ cần ghi chú là hướng phát triển |

**Quy tắc trung thực bắt buộc cho giao diện:**
- Mọi màn hình dùng dữ liệu mô phỏng phải có nhãn rõ **"Dữ liệu mô phỏng"** (huy hiệu nhỏ, luôn thấy). Dữ liệu mẫu có cờ `is_simulated: true`.
- Không thiết kế bất kỳ chỗ nào khẳng định mô hình "chắc chắn". Luôn cho thấy **độ tin cậy** và có đường **người xác minh**.
- Không có tài khoản cho người dân (ẩn danh bằng mã thiết bị). Chỉ nhân viên quản lý mới đăng nhập.

## 3. Người dùng

Persona dưới đây là **(đề xuất)** để thiết kế bám theo, có thể điều chỉnh.

| Vai trò | Ai | Thiết bị | Việc chính | Điều họ cần nhất |
|---|---|---|---|---|
| **Người dân / tài xế** | Người đi xe máy hoặc ô tô, đặt điện thoại gắn trên xe | Điện thoại, màn hình dọc, thường **đang lái** | Nhận cảnh báo, ghi lại ổ gà, gửi báo cáo, nhập video dashcam | Không bị phân tâm, nhìn lướt là hiểu, không phải chạm khi đang lái |
| **Quản lý / điều phối** | Cán bộ quản lý đường, quyết định sửa đoạn nào trước | Máy tính, màn hình 1280 px trở lên | Xem bản đồ, lọc, xác minh, giao việc, theo dõi tiến độ | Biết **chỗ nào cần sửa trước** và vì sao |
| **Quản trị CMS** | Người cấu hình hệ thống | Máy tính | Chỉnh ngưỡng, quản lý người dùng, gửi thông báo | An toàn, không sửa nhầm cấu hình |
| **Người xem** *(đề xuất)* | Lãnh đạo, giảng viên chấm | Máy tính | Chỉ xem tổng quan | Hiểu nhanh bức tranh toàn cục |

## 4. Kiến trúc tổng thể và luồng dữ liệu

```
 Người dân (app, điện thoại)            Máy chủ                         Quản lý (web)
┌───────────────────────────┐   ┌────────────────────────┐   ┌──────────────────────────┐
│ Chụp / quay, GPS           │──►│ Nhận báo cáo           │──►│ Dashboard: bản đồ nhiệt  │
│ Hàng đợi gửi khi mất mạng  │   │ Khử trùng theo vị trí  │   │ tự cập nhật, danh sách   │
│ Nhập video dashcam + GPX   │   │ Chấm mức độ nghiêm trọng│   │ CMS: duyệt, cấu hình,    │
│ ◄ Cảnh báo gần ổ gà (giọng) │◄──│ Trả danh sách ổ gà     │◄──│ thông báo cho app        │
└───────────────────────────┘   └────────────────────────┘   └──────────────────────────┘
```

Sơ đồ kiến trúc chi tiết (whiteboard): <https://claude.ai/artifact/84woDTVPBQheSQSE5Mwfkg>

Hành vi quan trọng thiết kế phải thể hiện được:
1. Nhiều lần thấy cùng một chỗ (trong khoảng **15 m**, cùng loại) được **gộp thành một "ổ gà chuẩn"** có mã dạng `P-0001` (đã có trong mã).
2. Báo cáo có độ tin cậy trung bình vào **hàng chờ duyệt** của quản lý, độ tin cậy cao được nhận tự động, quá thấp bị loại.
3. App chỉ **cảnh báo người lái** cho ổ gà đã xác nhận (mục 5.4).
4. Dashboard **tự cập nhật** khi có báo cáo mới, người dùng thấy được điều đó.

## 5. Nghiệp vụ và quy tắc (nguồn sự thật cho giao diện)

### 5.1 Ba loại đối tượng

| `class_name` | Tên hiển thị | Là hư hỏng? | Trọng số ưu tiên | Ghi chú |
|---|---|---|---|---|
| `pothole` | Ổ gà | Có | 1,0 | Quan trọng nhất |
| `crack` | Vết nứt | Có | 0,5 | Hay gặp nhất (61/98 phát hiện mẫu) |
| `manhole` | Nắp cống | **Không** | 0,0 | Không phải hư hỏng. Hiển thị mờ hơn, **không được** đưa vào cảnh báo hay điểm ưu tiên |

Mỗi loại cần **biểu tượng và màu phân biệt**, không chỉ dựa vào màu.

### 5.2 Mức độ nghiêm trọng (đã có)

Tính từ tỉ lệ diện tích khung phát hiện / ảnh, ngưỡng riêng cho từng loại, cấu hình được ở CMS.

| Mức | Mã trong dữ liệu | Nhãn hiển thị |
|---|---|---|
| 1 | `Nhe` | Nhẹ |
| 2 | `Trung binh` | Trung bình |
| 3 | `Nang` | Nặng |

Yêu cầu: ba mức phải phân biệt được **không chỉ bằng màu** (thêm biểu tượng hoặc nhãn chữ), chịu được người mù màu đỏ–xanh.
Màu mức độ là màu **ngữ nghĩa**, phải khác với màu thương hiệu.

### 5.3 Chính sách duyệt báo cáo (đã có, giá trị khởi đầu, chỉnh được ở CMS)

| Độ tin cậy (confidence) | Quyết định | Ý nghĩa giao diện |
|---|---|---|
| ≥ 0,50 | **Nhận** (accept) | Vào danh sách chính |
| 0,25 đến dưới 0,50 | **Chờ duyệt** (review) | Vào hàng chờ duyệt của quản lý |
| < 0,25 | **Loại** (reject) | Không hiển thị, có thể xem trong nhật ký |

Ảnh kém chất lượng không bao giờ được nhận tự động, tối đa chỉ vào hàng chờ duyệt. Ngưỡng có thể riêng cho từng loại.

### 5.4 Điều kiện được phép cảnh báo người lái (đã có)

Một ổ gà chỉ kích hoạt cảnh báo khi **thoả cả ba**: (a) là hư hỏng thật (không phải nắp cống); (b) trạng thái chưa là "Đã sửa"; (c) đã được **thấy từ 2 lần trở lên** hoặc **quản lý đã xác minh**.
Mỗi ổ gà chỉ cảnh báo **một lần mỗi lượt đi qua**.

### 5.5 Giới hạn của mô hình (giao diện phải trung thực)

- Độ chính xác khiêm tốn: mAP50 khoảng 0,5 trên bộ chia dữ liệu có rò rỉ, nên **thực tế có thể thấp hơn**. Vết nứt là loại khó nhất.
- Vì vậy: luôn hiển thị độ tin cậy dạng số hoặc thanh, có luồng **người xác minh**, và dùng ngôn ngữ "phát hiện", "nghi ngờ", không dùng "chắc chắn".
- Ảnh chứa hộp phát hiện (bounding box) cần được vẽ đè lên ảnh, kèm nhãn loại và độ tin cậy.

### 5.6 Vòng đời trạng thái ổ gà

| Mã (`status`) | Nhãn hiển thị | Có trong dữ liệu mẫu? |
|---|---|---|
| `cho_xac_minh` | Chờ xác minh | Có (24 báo cáo) |
| `da_xac_minh` | Đã xác minh | Có (6 báo cáo) |
| `da_giao` | Đã giao việc | **(đề xuất, chưa có)** |
| `da_sua` | Đã sửa | Có (12 báo cáo) |
| `mo_lai` | Mở lại (hư hỏng quay trở lại) | **(đề xuất, chưa có)** |

Thiết kế cả 5 trạng thái, đánh dấu rõ hai trạng thái đề xuất để nhóm quyết định giữ hay bỏ.

### 5.7 Điểm ưu tiên sửa chữa

**(Đề xuất, công thức chưa được triển khai.)** Hiển thị một **điểm ưu tiên 0–100** và ba nhóm **Cao / Trung bình / Thấp**, dựa trên: trọng số loại × mức độ nghiêm trọng × số lần thấy.
Công thức và trọng số phải **sửa được ở CMS**. Giao diện cần cho quản lý thấy **vì sao** một ổ gà có điểm cao (phân tích ngắn gọn: "Ổ gà · Nặng · thấy 6 lần").

### 5.8 Quyền riêng tư

- Bản đồ công khai (nếu có) **không** hiển thị ảnh gốc, làm tròn toạ độ, không có mã người dùng.
- Ảnh chi tiết chỉ cho nhân viên đăng nhập.
- Ảnh có thể chứa khuôn mặt/biển số: thiết kế chỗ ghi chú chính sách và (đề xuất) tuỳ chọn làm mờ.

## 6. Dữ liệu mẫu để dựng mockup (đã có)

Tệp: `demo/mock_reports.json`. Cấu trúc một báo cáo:

```json
{
  "report_id": "7e10dba1-1e87-4625-9af5-e3343d5d798f",
  "vehicle_id": "XE-009",
  "timestamp": "2026-11-04T00:52:00",
  "lat": 10.728889, "lng": 106.718095,
  "image_url": "images/vlcsnap-00128.jpg",
  "status": "da_sua",
  "is_simulated": true,
  "detections": [{
    "class_id": 1, "class_name": "crack",
    "confidence": 0.41,
    "bbox": { "x_center": 0.2977, "y_center": 0.7097, "width": 0.2172, "height": 0.1028 },
    "area_ratio": 0.02232, "severity": "Trung binh", "score": 0.41
  }]
}
```

Số liệu thực của bộ mẫu để thiết kế dùng nội dung thật, không dùng placeholder vô nghĩa:

| Mục | Giá trị |
|---|---|
| Số báo cáo / phát hiện | 42 / 98 |
| Theo loại | vết nứt 61, nắp cống 19, ổ gà 18 |
| Theo mức độ | Nhẹ 30, Trung bình 36, Nặng 32 |
| Trạng thái | chờ xác minh 24, đã xác minh 6, đã sửa 12 |
| Số phát hiện mỗi báo cáo | 1 đến 8 |
| Độ tin cậy | 0,41 đến 0,95 (trung vị 0,66) |
| Số xe | 17 (`XE-001` ...) |
| Thời gian | 01/11/2026 đến 12/11/2026 |
| Vùng bản đồ | vĩ độ 10,718 đến 10,870 · kinh độ 106,605 đến 106,803 (**toạ độ giả lập quanh TP.HCM**, 12 điểm nóng) |

**Ảnh:** 41 ảnh được tham chiếu đều có trong `data/raw/images/` (JPG, 640×360). Đường dẫn trong JSON (`images/...`) **không** trỏ tới thư mục nào sẵn có. Nhớ ánh xạ lại khi dựng prototype.
**Video minh hoạ:** `demo/demovideo.mp4`.
**Nhãn tiếng Việt không dấu** trong dữ liệu (`Nhe`, `Trung binh`, `Nang`, `cho_xac_minh`) chỉ là mã, giao diện hiển thị nhãn có dấu ở mục 5.

## 7. Danh mục màn hình

Mức ưu tiên: **P0** bắt buộc cho bản nộp · **P1** nên có · **P2** nếu còn thời gian. Mỗi màn hình cần các trạng thái: bình thường, đang tải, rỗng, lỗi, và (nếu liên quan) mất mạng.

### A. App người dân (PWA, điện thoại dọc, thiết kế ở 390×844)

| # | Màn hình | Mục đích | Ưu tiên |
|---|---|---|---|
| A0 | Giới thiệu và xin quyền (vị trí, camera, âm thanh) | Giải thích vì sao cần quyền, nhắc "không thao tác khi đang lái" | P1 |
| A1 | **Chế độ lái** (màn hình chính) | Bản đồ nhỏ + trạng thái "đang theo dõi", nút bắt đầu/dừng lớn | P0 |
| A2 | **Cảnh báo phía trước** (lớp phủ toàn màn hình) | Cảnh báo ổ gà bằng chữ lớn + giọng nói + khoảng cách | P0 |
| A3 | Chụp / ghi báo cáo | Chụp ảnh nhanh, xem lại, gửi | P0 |
| A4 | Nhập video dashcam + GPX | Chọn file video, file GPX, tiến độ xử lý, kết quả phát hiện | P1 |
| A5 | Lịch sử và hàng đợi gửi | Báo cáo đã gửi, đang chờ (mất mạng), lỗi, thử lại | P1 |
| A6 | Cài đặt | Giọng đọc vi/en, âm lượng, khoảng cách cảnh báo, chế độ tối, chính sách riêng tư | P1 |
| A7 | Thông báo từ quản lý | Danh sách thông báo (gửi từ CMS) | P2 |

**Yêu cầu riêng cho A1/A2 (an toàn khi lái):**
- Chạm tối đa **một lần**, nút lớn (≥ 56 px), không có thao tác phải gõ chữ.
- Cảnh báo: tối đa **7 từ**, chữ rất lớn, độ tương phản cao, kèm biểu tượng và **đếm khoảng cách** ("Còn 80 m"). Tự ẩn sau khoảng 5 giây.
- Giọng đọc: tiếng Việt *"Chú ý, phía trước có ổ gà"*; phương án tiếng Anh *"Caution, pothole ahead"* khi máy không có giọng Việt; có phương án chỉ phát âm bíp.
- Chế độ tối mặc định để dùng ban đêm. Màn hình luôn bật khi đang lái.
- Khoảng cách cảnh báo gợi ý theo tốc độ, cỡ 8 đến 10 giây trước khi tới (khoảng 90–110 m ở 40 km/h). **(đề xuất)**
- Trạng thái GPS yếu, mất mạng, hoặc chưa có ổ gà đã xác nhận phía trước đều phải có thiết kế (không để màn hình trống khó hiểu).

### B. Dashboard quản lý (web, ưu tiên 1440×900, vẫn dùng được từ 1024 px)

| # | Màn hình | Mục đích | Ưu tiên |
|---|---|---|---|
| B1 | **Tổng quan** | KPI + bản đồ nhiệt + hoạt động gần đây trên một màn hình | P0 |
| B2 | **Bản đồ chi tiết** | Bản đồ nhiệt (heatmap), chuyển sang cụm/điểm, bộ lọc, chú giải, chỉ báo "đang cập nhật" | P0 |
| B3 | **Danh sách ổ gà chuẩn** | Bảng có sắp xếp, lọc, tìm kiếm, chọn nhiều dòng | P0 |
| B4 | **Chi tiết một ổ gà** (ngăn kéo bên phải hoặc trang) | Ảnh + hộp phát hiện, các lần thấy, bản đồ nhỏ, đổi trạng thái, điểm ưu tiên và lý do, lịch sử | P0 |
| B5 | Thống kê và xu hướng | Số lượng theo ngày, khu vực, loại, mức độ, thời gian xử lý | P1 |
| B6 | Xuất dữ liệu | Xuất CSV/PDF danh sách đang lọc | P2 |

**Yêu cầu riêng:**
- **Cập nhật tự động nhìn thấy được:** dòng "Cập nhật lúc hh:mm:ss", thông báo nhỏ khi có báo cáo mới, điểm mới nhấp nháy trên bản đồ. Prototype giả lập một báo cáo mới mỗi vài giây.
- Bộ lọc: thời gian, loại, mức độ, trạng thái, khu vực/phạm vi bản đồ, độ tin cậy. Bộ lọc đang bật phải thấy rõ và xoá được nhanh.
- Bản đồ: có chú giải, nút phóng to/thu nhỏ, chuyển lớp heatmap ↔ điểm, không che hết nền bản đồ, đọc được trên nền sáng và tối.
- Chi tiết ổ gà phải trả lời được: **Ở đâu? Nặng cỡ nào? Thấy mấy lần, lần cuối khi nào? Đang ở trạng thái nào? Vì sao điểm ưu tiên là số này?**

### C. CMS (cùng ứng dụng web, có đăng nhập)

| # | Màn hình | Mục đích | Ưu tiên |
|---|---|---|---|
| C0 | Đăng nhập | Chỉ nhân viên | P1 |
| C1 | **Hàng chờ duyệt** | Danh sách báo cáo độ tin cậy trung bình; xem ảnh và hộp phát hiện; Nhận / Loại / Đổi loại; duyệt hàng loạt | P0 |
| C2 | **Cấu hình ngưỡng và trọng số** | Ngưỡng độ tin cậy (nhận/duyệt), ngưỡng mức độ theo loại, trọng số loại, khoảng cách và số lần thấy tối thiểu để cảnh báo | P0 |
| C3 | Người dùng và vai trò | Thêm/sửa/khoá tài khoản, gán vai trò | P1 |
| C4 | Thông báo cho app | Soạn, chọn phạm vi, xem trước, gửi, lịch sử | P1 |
| C5 | Nhật ký hoạt động | Ai đổi gì, khi nào (ngưỡng, trạng thái, duyệt) | P2 |

**Yêu cầu riêng:**
- **C2 là chỗ nguy hiểm:** thay đổi ảnh hưởng toàn hệ thống. Thiết kế xác nhận trước khi lưu, hiển thị giá trị cũ → mới, và cho **khôi phục về mặc định**. Cho thấy tác động ước tính nếu có thể ("Với ngưỡng này, khoảng 12 báo cáo sẽ vào hàng chờ").
- **C1:** thao tác bàn phím nhanh, hành động có thể hoàn tác trong vài giây, thấy được số báo cáo còn lại.
- Vai trò *(đề xuất)*: Quản trị (mọi quyền), Điều phối (duyệt, đổi trạng thái, gửi thông báo), Người xem (chỉ xem).

## 8. Luồng người dùng chính

1. **Lái xe nhận cảnh báo:** Mở app → Bắt đầu chế độ lái (A1) → tiến gần ổ gà đã xác nhận → cảnh báo (A2) → tự ẩn → tiếp tục.
2. **Gửi báo cáo nhanh:** A1 → Chụp (A3) → xem lại → Gửi → thấy xác nhận (hoặc vào hàng đợi nếu mất mạng, A5).
3. **Nhập video dashcam:** A4 → chọn video + GPX → xem tiến độ → xem kết quả các điểm phát hiện → gửi.
4. **Quản lý theo dõi:** B1 → thấy điểm nóng → lọc theo "Nặng + Chờ xác minh" (B2/B3) → mở chi tiết (B4) → đổi trạng thái "Đã xác minh" → "Đã giao việc".
5. **Duyệt báo cáo:** C1 → xem ảnh + hộp phát hiện → Nhận/Loại hàng loạt → quay lại dashboard thấy số liệu đổi.
6. **Quản trị chỉnh ngưỡng:** C2 → đổi ngưỡng → xem tác động → xác nhận → ghi vào nhật ký (C5).
7. **Gửi thông báo:** C4 → soạn → xem trước → gửi → người dân thấy ở A7.

## 9. Hệ thống thiết kế

Bạn tự chọn bảng màu và phông chữ, miễn đáp ứng các ràng buộc sau.

- **Hai sản phẩm, một hệ thống:** app và dashboard dùng chung token (màu, chữ, bo góc, khoảng cách) nhưng mật độ khác nhau: app thoáng, chạm to; dashboard dày thông tin hơn.
- **Chế độ sáng/tối** cho cả hai, định nghĩa bằng token. App ưu tiên tối.
- **Màu ngữ nghĩa** cho: 3 mức độ nghiêm trọng, 5 trạng thái, 3 loại hư hỏng, thành công/cảnh báo/lỗi. Mỗi thứ cần cặp (màu + biểu tượng/nhãn). Màu thương hiệu phải **khác** màu ngữ nghĩa để không gây hiểu nhầm.
- **Phông:** hỗ trợ đầy đủ dấu tiếng Việt, đủ dày nét ở cỡ nhỏ trong bảng số liệu. Số dùng chữ số cố định độ rộng trong bảng.
- **Chạm:** vùng chạm tối thiểu 44 px trên dashboard, **56 px** trên app ở chế độ lái.
- **Tương phản:** đạt WCAG AA tối thiểu, cảnh báo ở A2 nên đạt AAA.
- **Bản đồ:** nền trung tính, nhạt hoặc tối tuỳ chế độ, để lớp dữ liệu nổi bật. Dải màu heatmap đọc được và có chú giải.
- **Trạng thái hệ thống:** huy hiệu "Dữ liệu mô phỏng", chỉ báo trực tuyến/ngoại tuyến, chỉ báo "đang cập nhật".
- **Thành phần cần có:** thanh điều hướng (app: dưới; web: bên trái), thẻ KPI, bảng dữ liệu, bộ lọc dạng chip, ngăn kéo chi tiết, hộp thoại xác nhận, thông báo nhỏ (toast), thanh độ tin cậy, huy hiệu mức độ/trạng thái/loại, ảnh có hộp phát hiện, trạng thái rỗng và lỗi.

## 10. Nội dung mẫu (copy) tiếng Việt

| Ngữ cảnh | Nội dung |
|---|---|
| Cảnh báo (chữ + giọng) | "Chú ý: phía trước có ổ gà" · "Còn 80 m" |
| Cảnh báo, tiếng Anh dự phòng | "Caution: pothole ahead" |
| Không có ổ gà phía trước | "Đường phía trước chưa có ổ gà đã xác nhận" |
| GPS yếu | "Tín hiệu GPS yếu. Cảnh báo có thể chậm." |
| Mất mạng | "Đang ngoại tuyến. Báo cáo sẽ tự gửi khi có mạng." |
| Gửi thành công | "Đã gửi báo cáo. Cảm ơn bạn." |
| Nhắc an toàn | "Không thao tác điện thoại khi đang lái xe." |
| Huy hiệu dữ liệu giả | "Dữ liệu mô phỏng" |
| Hàng chờ rỗng | "Không còn báo cáo nào cần duyệt." |
| Xác nhận đổi cấu hình | "Thay đổi này áp dụng cho toàn hệ thống. Lưu thay đổi?" |
| Chỉ độ tin cậy | "Độ tin cậy 66%" (không viết "chắc chắn") |

Giọng văn: ngắn, trực tiếp, xưng "bạn", không hù doạ, không dùng từ chuyên môn ML với người dân (không có "mAP", "NMS", "confidence" trên app; trên CMS được dùng "độ tin cậy").

## 11. Sản phẩm bàn giao yêu cầu

1. **Hệ thống thiết kế** (token + thành phần chính) cho sáng/tối.
2. **Toàn bộ màn hình P0** ở mục 7, đủ các trạng thái, ở kích thước: app 390×844, web 1440×900.
3. **Prototype bấm được** cho 3 luồng: (1) lái xe nhận cảnh báo, (4) quản lý theo dõi, (5) duyệt báo cáo. Định dạng gợi ý: trang HTML/CSS/JS tĩnh đọc `demo/mock_reports.json`, bản đồ bằng thư viện nhẹ (Leaflet hoặc MapLibre); nếu bạn dùng định dạng khác thì xuất kèm ảnh chụp từng màn hình.
4. **Danh sách thành phần** và ghi chú tương tác (khi bấm gì thì điều gì xảy ra).
5. **Ghi chú các giả định** bạn đã đưa ra và các câu hỏi còn mở.
6. Thêm **P1/P2** nếu còn thời gian, theo thứ tự trong bảng.

**Tiêu chí nghiệm thu:**
- [ ] Mọi màn hình dùng đúng nhãn, màu ngữ nghĩa và quy tắc ở mục 5.
- [ ] Cảnh báo A2 đọc được trong chưa đến 2 giây, không cần chạm.
- [ ] Mọi chỗ dùng dữ liệu mô phỏng đều có huy hiệu "Dữ liệu mô phỏng".
- [ ] Nắp cống không xuất hiện trong cảnh báo hay điểm ưu tiên.
- [ ] Có đủ trạng thái rỗng, đang tải, lỗi, ngoại tuyến cho các màn hình chính.
- [ ] Ba mức độ nghiêm trọng phân biệt được khi chuyển ảnh sang thang xám.
- [ ] Dashboard có chỉ báo cập nhật tự động nhìn thấy được.
- [ ] Màn hình C2 có xác nhận trước khi lưu và đường khôi phục mặc định.

## 12. Điều không làm

- Không thiết kế tính năng tự động nộp khiếu nại tới cơ quan nhà nước, chỉ có báo cáo nội bộ trong hệ thống.
- Không hiển thị ảnh gốc trên bất kỳ màn hình công khai nào.
- Không thiết kế luồng đăng ký tài khoản cho người dân.
- Không thể hiện số liệu mô phỏng như thể là dữ liệu thật của một đơn vị có thật.
- Không dùng logo hay thương hiệu của tổ chức có thật.

## 13. Giả định cần xác nhận với nhóm dự án

1. Tên sản phẩm và bộ nhận diện (chưa có).
2. Khu vực hiển thị mặc định: TP.HCM (do toạ độ mô phỏng nằm quanh TP.HCM, dữ liệu ảnh gốc thì không nêu rõ địa điểm).
3. Giữ hay bỏ hai trạng thái đề xuất `da_giao` và `mo_lai`.
4. Công thức điểm ưu tiên (mục 5.7) là đề xuất chưa triển khai.
5. Có cần bản đồ công khai cho người dân hay chỉ dashboard nội bộ.

## 14. Tài liệu tham chiếu trong dự án

| Nội dung | Vị trí |
|---|---|
| Dữ liệu mẫu | `demo/mock_reports.json` |
| Ảnh mẫu (JPG 640×360) | `data/raw/images/` |
| Video minh hoạ | `demo/demovideo.mp4` |
| Ngưỡng mức độ và trọng số | `configs/severity.yaml` |
| Chính sách duyệt, điều kiện cảnh báo | `configs/decision.yaml` |
| Mã khử trùng, mức độ, quyết định | `src/roaddamage/` (`aggregate.py`, `severity.py`, `decision.py`) |
| Sơ đồ kiến trúc | <https://claude.ai/artifact/84woDTVPBQheSQSE5Mwfkg> |
| Hạn chế dữ liệu (rò rỉ) | `report/limitation_data_leakage.md` |
| Đề bài | `../course_materials/de_bai.pdf` |
