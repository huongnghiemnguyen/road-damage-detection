# Hạn chế: rò rỉ dữ liệu giữa các tập train, validation và test

> Mục này được sinh tự động bởi `scripts/leakage_audit.py` từ dữ liệu thật; mọi con số đều lấy từ
> `results/split_audit/leakage_audit.json`. Hình minh hoạ: `results/split_audit/leakage_old_vs_new.png`.

## 1. Vấn đề

Phần lớn ảnh trong bộ dữ liệu (tên dạng `vlcsnap-...`) là ảnh chụp màn hình từ video quay đường, nên những ảnh chụp liền kề trong cùng một đoạn gần như giống hệt nhau.
Ở Chương 2, bộ dữ liệu (2004 ảnh sau làm sạch) được chia **ngẫu nhiên theo từng ảnh** thành
1402 ảnh train, 401 ảnh val và 201 ảnh test. Cách chia này cho phép các ảnh cùng một chuỗi rơi vào cả tập huấn luyện
lẫn tập đánh giá. Khi đó mô hình được chấm trên những cảnh nó gần như đã nhìn thấy khi học, nên điểm đánh giá cao hơn khả năng tổng quát hoá thực tế.

## 2. Cách đo

Tên file ảnh chứa thời điểm chụp (ảnh từ VLC và ảnh điện thoại) hoặc số thứ tự chụp. Hai ảnh được coi là **cùng một chuỗi** nếu cách nhau không quá một ngưỡng
thời gian; chuỗi được nối liên tiếp qua các ảnh trung gian. Thời điểm trong tên ảnh VLC là lúc bấm chụp, không phải mốc thời gian trong video,
nên việc "cùng chuỗi" là **suy ra từ tên file**, chưa xác nhận bằng nguồn video. Vì vậy mức rò rỉ được đo ở nhiều ngưỡng (10, 30, 60, 120 giây).

## 3. Kết quả đo

**Bảng 1. Số ảnh val/test cùng chuỗi với ít nhất một ảnh train.**

| Ngưỡng cùng chuỗi | Bộ cũ – val | Bộ cũ – test | Bộ mới – val | Bộ mới – test |
|---|---|---|---|---|
| 10 giây | 381/401 (95%) | 194/201 (97%) | 0/402 (0%) | 0/211 (0%) |
| 30 giây | 401/401 (100%) | 201/201 (100%) | 0/402 (0%) | 0/211 (0%) |
| 60 giây | 401/401 (100%) | 201/201 (100%) | 0/402 (0%) | 0/211 (0%) |
| 120 giây | 401/401 (100%) | 201/201 (100%) | 0/402 (0%) | 0/211 (0%) |

![Hình. Mức rò rỉ giữa các tập theo ngưỡng cùng chuỗi (trái) và khoảng cách từ ảnh val/test tới ảnh train gần nhất trong bộ chia cũ (phải).](../results/split_audit/leakage_old_vs_new.png)

**Bảng 2. Khoảng cách từ ảnh val/test tới ảnh train gần nhất (ảnh có thời điểm chụp trong tên).**

| Tập | Số ảnh | Trung vị | ≤ 10 giây | ≤ 30 giây | ≤ 120 giây |
|---|---|---|---|---|---|
| Bộ cũ – val | 362 | 2 giây | 93% | 100% | 100% |
| Bộ cũ – test | 177 | 2 giây | 95% | 100% | 100% |
| Bộ mới – val | 402 | 3,2 ngày | 0% | 0% | 0% |
| Bộ mới – test | 0 | – | – | – | – |

Ghi chú: tập test của bộ mới chỉ gồm ảnh đánh số `vlcsnap-NNNNN`, không có thời điểm chụp trong tên nên không tính được khoảng cách theo giây (dấu "–").


Ví dụ trong bộ chia cũ (5 ảnh test chọn ngẫu nhiên với seed cố định trong số các ảnh có ảnh train cách không quá 10 giây):

- `vlcsnap-2025-02-19-14h11m14s717` (tập test) và một ảnh train chụp lúc 2025-02-19 14:11:17, cách nhau 3 giây
- `vlcsnap-2025-02-18-18h46m26s105` (tập test) và một ảnh train chụp lúc 2025-02-18 18:46:27, cách nhau 1 giây
- `vlcsnap-2025-02-19-14h27m03s552` (tập test) và một ảnh train chụp lúc 2025-02-19 14:27:02, cách nhau 1 giây
- `vlcsnap_2025-03-16-15h25m06s492` (tập test) và một ảnh train chụp lúc 2025-03-16 15:25:12, cách nhau 6 giây
- `vlcsnap-2025-02-18-17h05m45s656` (tập test) và một ảnh train chụp lúc 2025-02-18 17:05:43, cách nhau 2 giây

Với 63 ảnh đặt tên theo số thứ tự
(`vlcsnap-NNNNN`), các ảnh val/test cũng xen kẽ với ảnh train ở số thứ tự liền kề.

## 4. Ảnh hưởng đến kết quả Chương 3

Các mô hình ở Chương 3 được huấn luyện và đánh giá trên **bộ chia cũ**. Vì vậy các số bên dưới nên được hiểu là **cận trên lạc quan**
của khả năng tổng quát hoá, dùng để so sánh tương đối giữa các mô hình, không phải độ chính xác kỳ vọng trên đường phố mới.

**Bảng 3. Kết quả trên tập val (bộ chia cũ).**

| Mô hình | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| YOLOv8n | 0,565 | 0,485 | 0,488 | 0,206 |
| YOLOv8s | 0,587 | 0,509 | 0,512 | 0,216 |
| YOLO11n | 0,556 | 0,519 | 0,512 | 0,219 |

**Bảng 4. Kết quả trên tập test (bộ chia cũ), mô hình cuối: YOLO11n_imgsz960.**

| Mô hình | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| YOLOv8n | 0,560 | 0,539 | 0,545 | 0,236 |
| YOLOv8s | 0,630 | 0,564 | 0,589 | 0,253 |
| YOLO11n | 0,580 | 0,498 | 0,524 | 0,232 |
| YOLO11n_imgsz960 | 0,554 | 0,576 | 0,547 | 0,244 |

Mức giảm điểm khi bỏ rò rỉ **chưa được đo**, vì các mô hình chưa được huấn luyện lại trên bộ chia mới.
Nên không thể nói số điểm cũ sai bao nhiêu, chỉ có thể nói chúng không đáng tin như một ước lượng độc lập.

## 5. Biện pháp đã thực hiện

- Viết hàm `split_by_group` (trong `src/roaddamage/splits.py`): chia lại theo chuỗi, mỗi chuỗi nằm trọn trong một tập.
- Sinh hai bộ chia mới: `data/splits_seq30/` và `data/splits_seq120/` (khoảng cách chuỗi 30 và 120 giây).
  Bộ 120 giây: 1391 train, 402 val, 211 test; không còn ảnh val/test nào cùng chuỗi với ảnh train ở cả bốn ngưỡng đã đo (Bảng 1).
- Viết bộ test tự động (thư mục `tests/unit/`) kiểm tra hàm chia, việc không rò rỉ và việc giữ nguyên toàn bộ ảnh.
- Lưu ý: 148/211 ảnh test mới và 281/402 ảnh val mới
  nằm trong tập train cũ, nên **không thể dùng mô hình cũ để đánh giá trên bộ chia mới**.
- Bộ mới có số đối tượng: train 1004/1861/600,
  val 162/395/282,
  test 91/252/72 (ổ gà/vết nứt/nắp cống). Tập test nhỏ và gồm ít chuỗi lớn nên điểm đánh giá sẽ dao động nhiều.
- **Thành phần các tập của bộ mới (theo kiểu tên file):** train: 102 ảnh điện thoại, 1 khác, 1288 ảnh VLC có thời điểm chụp; val: 402 ảnh VLC có thời điểm chụp; test: 211 ảnh VLC đánh số.
  Tập test mới gồm toàn bộ nhóm ảnh đặt tên `vlcsnap-NNNNN`, tức một loạt ảnh liên tiếp (rất có thể từ một video). Tập này không rò rỉ nhưng **ít đa dạng cảnh**,
  nên điểm trên đó chỉ đại diện cho loạt ảnh đó chứ chưa chắc đại diện cho mọi đường phố. Đây là sự đánh đổi của việc chia theo chuỗi với ít chuỗi lớn.

## 6. Hướng khắc phục tiếp

Huấn luyện lại các mô hình trên `data/splits_seq120/` (mỗi mô hình khoảng 20–25 phút trên Colab T4), chạy nhiều seed và báo cáo mean ± std,
sau đó so sánh với Bảng 3 và 4 để xác định mức rò rỉ đã làm tăng điểm bao nhiêu. Do thời gian nộp bài, việc này **chưa được thực hiện** trong báo cáo này.

## Gợi ý trả lời khi bảo vệ

"Em phát hiện ảnh được cắt từ video nên chia ngẫu nhiên làm ảnh cùng chuỗi nằm ở cả train và test. Em đã đo mức rò rỉ, viết lại cách chia theo chuỗi,
nhưng do thời gian chưa huấn luyện lại, nên kết quả em báo cáo là cận trên lạc quan, dùng để so sánh tương đối giữa các mô hình."
