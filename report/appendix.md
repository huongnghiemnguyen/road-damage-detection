# Phụ lục

> Sinh bởi `scripts/build_appendix.py` từ `results/chapter3/`. Bản Word: `appendix.docx`.

## Phụ lục A: Link notebook Colab và hướng dẫn chạy

### A.1. Danh sách notebook

Toàn bộ thực nghiệm được viết thành bốn notebook chạy trên Google Colab. Bảng A.1 cho biết vai trò của từng notebook; tên tệp tương ứng với thư mục `notebooks/` của mã nguồn đi kèm.

**Bảng A.1. Các notebook của đồ án**

| Notebook | Mục báo cáo | Chức năng | GPU | Liên kết Colab |
|---|---|---|---|---|
| `chuong2_EDA.ipynb` | Chương 2 (2.1-2.3) | Tải dữ liệu, thống kê mô tả, làm sạch, chuyển đổi nhãn, chia tập | Không cần | **[CẦN BỔ SUNG: liên kết]** |
| `chuong3_huan_luyen.ipynb` | 3.1-3.4.1 | Huấn luyện ba mô hình, tinh chỉnh imgsz 960, đánh giá trên tập val và test | T4 | **[CẦN BỔ SUNG: liên kết]** |
| `chuong3_do_lai_FPS.ipynb` | 3.3.1 (Bảng 3.6) | Đo lại tốc độ xử lý của bốn mô hình (3 lượt, lấy trung vị) | T4 | **[CẦN BỔ SUNG: liên kết]** |
| `chuong3_video.ipynb` | 3.4.2 | Chạy thử mô hình cuối cùng trên video đường thực tế | T4 | **[CẦN BỔ SUNG: liên kết]** |

Để có liên kết Colab, tải tệp `.ipynb` lên Google Drive, mở bằng Google Colab, chọn Chia sẻ, đặt quyền "Bất kỳ ai có đường liên kết" ở vai trò Người xem, rồi dán đường liên kết vào cột cuối của Bảng A.1.

### A.2. Yêu cầu và chuẩn bị

(1) Tài khoản Google có Google Drive. Thư mục kết quả huấn luyện `runs/` chiếm khoảng 142 MB.

(2) GPU: ba notebook huấn luyện, đo FPS và chạy video cần GPU Tesla T4 (Runtime, Change runtime type, T4 GPU). Notebook Chương 2 không cần GPU.

(3) Thư viện: các notebook cài bằng `pip install ultralytics` nên sẽ lấy bản mới nhất. Báo cáo dùng Ultralytics 8.4.211 và PyTorch 2.14.1+cu130; để tái lập đúng, cài cố định phiên bản bằng lệnh sau ở ô cài đặt đầu tiên.

```
!pip install -q ultralytics==8.4.211 kagglehub
```

(4) Dữ liệu: ảnh được tải tự động từ Kaggle bằng thư viện `kagglehub` (bộ `lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes`, khoảng 190 MB), không cần tải thủ công. Nếu Colab yêu cầu xác thực Kaggle, tạo API token trong Kaggle (Settings, Create New Token) và đặt hai biến môi trường `KAGGLE_USERNAME` và `KAGGLE_KEY`.

### A.3. Trình tự chạy

(1) Chạy `chuong2_EDA.ipynb` (Runtime, Run all). Kết quả là tệp `ket_qua_chuong2.zip` gồm hình, `eda_results.json`, nhãn đã làm sạch `labels_sach/` và danh sách chia tập `splits/`.

(2) Chép `ket_qua_chuong2.zip` vào `MyDrive/KHDLUD_chuong3/`. Notebook huấn luyện tìm tệp này theo thứ tự: `/content/`, thư mục Drive trên, rồi mới hỏi tải lên.

(3) Chạy `chuong3_huan_luyen.ipynb` với GPU T4. Bốn lần huấn luyện mất tổng cộng khoảng 104 phút (Bảng B.2). Nếu Colab bị ngắt giữa chừng, chạy lại từ đầu: mô hình đã xong được bỏ qua, mô hình đang dở tiếp tục từ `last.pt`.

(4) Chạy `chuong3_do_lai_FPS.ipynb` (khoảng 5-10 phút, không chạy việc khác trên Colab trong lúc đo vì GPU dùng chung làm tốc độ dao động).

(5) Đặt video thử nghiệm (.mp4 hoặc .mov) vào `MyDrive/KHDLUD_chuong3/` rồi chạy `chuong3_video.ipynb`.

**Bảng A.2. Vị trí lưu kết quả trên Google Drive**

| Kết quả | Vị trí trong MyDrive/KHDLUD_chuong3/ |
|---|---|
| Trọng số của từng lần huấn luyện | `runs/<tên mô hình>/weights/best.pt` |
| Mô hình cuối cùng (YOLO11n, imgsz 960) | `best_final.pt` |
| Số liệu tổng hợp | `train_results.json`, `bang_so_sanh_val.csv`, `bang_toc_do_do_lai.csv` |
| Hình dùng trong báo cáo | `figures/` |
| Kết quả chạy video | `video/` |

### A.4. Lưu ý khi chạy lại

(1) Hạt giống cố định (seed = 42) và chế độ tất định được bật, nhưng kết quả vẫn có thể lệch nhẹ giữa các lần chạy hoặc giữa các phiên bản thư viện.

(2) Tốc độ FPS phụ thuộc GPU của phiên Colab, nên các con số ở Bảng 3.6 lấy từ notebook đo lại, không lấy từ lần huấn luyện.

(3) Notebook huấn luyện đọc danh sách chia tập trong `ket_qua_chuong2.zip`, tức bộ chia ngẫu nhiên đã phân tích ở mục 3.5. Bộ chia theo chuỗi ảnh (không rò rỉ) nằm ở `data/splits_seq120/` của mã nguồn và chưa được dùng để huấn luyện lại.

### A.5. Mã nguồn kèm theo và cách kiểm thử

Ngoài các notebook, mã nguồn gồm các mô-đun xử lý kết quả nhận diện trong `src/roaddamage/` (gộp theo vị trí, mức độ nghiêm trọng, chính sách duyệt, chia tập theo chuỗi ảnh), máy chủ Smart Road Eyes trong `server/`, các tệp cấu hình trong `configs/` và các kịch bản trong `scripts/`.

Kiểm thử các mô-đun xử lý (90 kiểm thử đạt, 1 kiểm thử đánh dấu xfail để ghi nhận lỗi rò rỉ đã biết của bộ chia cũ), chạy từ thư mục `road_damage_project`:

```
pip install pytest pyyaml
python -m pytest
```

Kiểm thử máy chủ (27 kiểm thử về đăng nhập, phiên, phân quyền; đều đạt):

```
python -m unittest discover -s tests/server -t .
```

Chạy máy chủ Smart Road Eyes (Python 3.10 trở lên, chỉ dùng thư viện chuẩn và `pyyaml`); trình duyệt mở tại `http://smartroadeyes.localhost/`. Lần chạy đầu tiên tạo cơ sở dữ liệu, nạp 42 báo cáo mô phỏng và tạo ba tài khoản ban đầu với mật khẩu ngẫu nhiên ghi trong tệp `server/instance/initial_passwords.txt`:

```
python -m server run
```

## Phụ lục B: Bảng siêu tham số đầy đủ của các lần huấn luyện

Phụ lục này liệt kê toàn bộ tham số huấn luyện Ultralytics của bốn lần chạy, lấy trực tiếp từ tệp `args.yaml` mà thư viện ghi trong từng thư mục kết quả. Cả bốn lần chỉ khác nhau ở trọng số khởi tạo và kích thước ảnh (Bảng B.2); 111 tham số còn lại giống hệt nhau (Bảng B.3 đến B.9).

**Bảng B.1. Môi trường thực nghiệm**

| Thành phần | Giá trị |
|---|---|
| Nền tảng | Google Colab |
| GPU | Tesla T4 |
| Thư viện huấn luyện | Ultralytics 8.4.211 |
| PyTorch | 2.14.1+cu130 |
| Lưu trữ kết quả | Google Drive (`MyDrive/KHDLUD_chuong3/runs/`) |
| Dữ liệu | 1.402 ảnh train, 401 ảnh val, 201 ảnh test (bộ chia mục 3.1.1) |
| Số vòng lặp mỗi epoch | 88 (1.402 ảnh chia cho batch 16); 4.400 vòng lặp sau 50 epoch |

**Bảng B.2. Phần khác nhau giữa bốn lần huấn luyện**

| Chỉ tiêu | YOLOv8n | YOLOv8s | YOLO11n | YOLO11n (imgsz 960) |
|---|---|---|---|---|
| Trọng số khởi tạo | `yolov8n.pt` | `yolov8s.pt` | `yolo11n.pt` | `yolo11n.pt` |
| Kích thước ảnh (imgsz) | 640 | 640 | 640 | 960 |
| Số tham số (triệu) | 3,14 | 11,14 | 2,61 | 2,61 |
| Số epoch đã chạy | 50 | 50 | 50 | 50 |
| Epoch có mAP50-95 (val) cao nhất | 50 | 44 | 50 | 50 |
| Thời gian huấn luyện (phút) | 20,3 | 23,7 | 21,8 | 37,8 |
| Thư mục kết quả (name) | `YOLOv8n` | `YOLOv8s` | `YOLO11n` | `YOLO11n_imgsz960` |

**Bảng B.3. Cấu hình huấn luyện chính**

| Tham số | Giá trị | Nguồn | Ý nghĩa |
|---|---|---|---|
| `task` | `detect` | Mặc định | Loại tác vụ: phát hiện đối tượng |
| `mode` | `train` | Mặc định | Chế độ: huấn luyện |
| `data` | `/content/yolo_ds/data.yaml` | Đặt trong notebook | Tệp data.yaml khai báo ba tập dữ liệu và tên lớp |
| `epochs` | `50` | Đặt trong notebook | Số epoch tối đa |
| `time` | `None` | Mặc định | Giới hạn thời gian huấn luyện (không đặt) |
| `patience` | `15` | Đặt trong notebook | Dừng sớm nếu mAP trên tập val không tăng sau 15 epoch |
| `batch` | `16` | Đặt trong notebook | Số ảnh mỗi bước cập nhật |
| `workers` | `2` | Đặt trong notebook | Số luồng nạp dữ liệu |
| `seed` | `42` | Đặt trong notebook | Hạt giống ngẫu nhiên để tái lập kết quả |
| `deterministic` | `True` | Đặt trong notebook | Bật chế độ tất định |
| `pretrained` | `True` | Mặc định | Khởi tạo từ trọng số đã huấn luyện sẵn (học chuyển giao) |
| `amp` | `True` | Mặc định | Huấn luyện độ chính xác hỗn hợp |
| `close_mosaic` | `10` | Mặc định | Tắt tăng cường mosaic ở 10 epoch cuối |
| `cache` | `False` | Mặc định | Không nạp trước ảnh vào bộ nhớ |
| `device` | `""` | Mặc định | Để trống: tự chọn GPU |
| `save` | `True` | Mặc định | Lưu điểm kiểm tra |
| `save_period` | `-1` | Mặc định | -1: không lưu định kỳ, chỉ lưu best.pt và last.pt |
| `resume` | `False` | Mặc định | Không tiếp tục từ lần chạy trước |
| `fraction` | `1.0` | Mặc định | Dùng toàn bộ dữ liệu huấn luyện |
| `freeze` | `None` | Mặc định | Không đóng băng lớp nào |
| `val` | `True` | Mặc định | Đánh giá trên tập val sau mỗi epoch |
| `split` | `val` | Mặc định | Tập dùng để đánh giá: val |
| `single_cls` | `False` | Mặc định | Giữ nguyên ba lớp |
| `rect` | `False` | Mặc định | Không dùng lô ảnh chữ nhật |
| `multi_scale` | `0.0` | Mặc định | Không đổi kích thước ảnh ngẫu nhiên |
| `compile` | `False` | Mặc định | Không biên dịch mô hình |
| `channels_last` | `None` | Mặc định | Không đổi bố cục bộ nhớ |
| `dropout` | `0.0` | Mặc định | Tỉ lệ dropout (chỉ dùng khi phân loại) |
| `plots` | `True` | Đặt trong notebook | Vẽ biểu đồ kết quả |
| `profile` | `False` | Mặc định | Không đo hiệu năng ONNX/TensorRT |
| `project` | `/content/drive/MyDrive/KHDLUD_chuong3/runs` | Đặt trong notebook | Thư mục lưu kết quả trên Google Drive |
| `exist_ok` | `True` | Đặt trong notebook | Cho phép ghi đè thư mục kết quả cùng tên |
| `verbose` | `True` | Mặc định | In chi tiết quá trình huấn luyện |
| `cls_remap` | `True` | Mặc định | Tham số của thư viện, giữ giá trị ghi trong cấu hình |

**Bảng B.4. Tối ưu hóa và tốc độ học**

| Tham số | Giá trị | Nguồn | Ý nghĩa |
|---|---|---|---|
| `optimizer` | `auto` | Mặc định | Thư viện tự chọn thuật toán tối ưu. Với 4.400 vòng lặp (1.402 ảnh, batch 16, 50 epoch; dưới 10.000), tốc độ học thực tế cao nhất trong results.csv là 0,001367 (epoch 3), phù hợp với AdamW (lr0 ≈ 0,00143), không phải SGD 0,01. Đây là suy ra từ nhật ký, args.yaml chỉ ghi 'auto' |
| `lr0` | `0.01` | Mặc định | Tốc độ học ban đầu ghi trong cấu hình. Khi optimizer = auto, thư viện tính lại (xem dòng optimizer) |
| `lrf` | `0.01` | Mặc định | Hệ số tốc độ học cuối (lr cuối = lr0 × lrf) |
| `momentum` | `0.937` | Mặc định | Động lượng (hoặc beta1 của AdamW) |
| `weight_decay` | `0.0005` | Mặc định | Hệ số phạt trọng số |
| `warmup_epochs` | `3.0` | Mặc định | Số epoch khởi động tốc độ học |
| `warmup_momentum` | `0.8` | Mặc định | Động lượng ban đầu khi khởi động |
| `warmup_bias_lr` | `0.1` | Mặc định | Tốc độ học của hệ số chệch khi khởi động |
| `cos_lr` | `False` | Mặc định | Giảm tốc độ học tuyến tính (không dùng dạng cosine) |
| `nbs` | `64` | Mặc định | Cỡ lô danh nghĩa để chuẩn hóa weight_decay |

**Bảng B.5. Hàm mất mát**

| Tham số | Giá trị | Nguồn | Ý nghĩa |
|---|---|---|---|
| `box` | `7.5` | Mặc định | Trọng số hàm mất mát khung bao |
| `cls` | `0.5` | Mặc định | Trọng số hàm mất mát phân loại |
| `cls_pw` | `0.0` | Mặc định | Lũy thừa trọng số lớp (không dùng) |
| `dfl` | `1.5` | Mặc định | Trọng số hàm mất mát DFL |

**Bảng B.6. Tăng cường dữ liệu (chỉ trên tập train)**

| Tham số | Giá trị | Nguồn | Ý nghĩa |
|---|---|---|---|
| `hsv_h` | `0.015` | Đặt trong notebook | Biến thiên sắc độ (Hue) |
| `hsv_s` | `0.7` | Đặt trong notebook | Biến thiên độ bão hòa (Saturation) |
| `hsv_v` | `0.4` | Đặt trong notebook | Biến thiên độ sáng (Value) |
| `degrees` | `0.0` | Đặt trong notebook | Xoay ảnh: không dùng |
| `translate` | `0.1` | Đặt trong notebook | Dịch chuyển ảnh tối đa 10% |
| `scale` | `0.5` | Đặt trong notebook | Thu phóng ảnh ±50% |
| `shear` | `0.0` | Mặc định | Biến dạng nghiêng: không dùng |
| `perspective` | `0.0` | Mặc định | Biến đổi phối cảnh: không dùng |
| `flipud` | `0.0` | Đặt trong notebook | Lật dọc: không dùng |
| `fliplr` | `0.5` | Đặt trong notebook | Lật ngang với xác suất 50% |
| `bgr` | `0.0` | Mặc định | Đảo kênh màu: không dùng |
| `mosaic` | `1.0` | Đặt trong notebook | Ghép 4 ảnh (xác suất 100%, tắt ở 10 epoch cuối) |
| `mixup` | `0.0` | Đặt trong notebook | Trộn hai ảnh: không dùng |
| `cutmix` | `0.0` | Mặc định | Cắt dán vùng ảnh: không dùng |
| `copy_paste` | `0.0` | Mặc định | Sao chép dán đối tượng: không dùng |
| `copy_paste_mode` | `flip` | Mặc định | Chế độ sao chép dán (không dùng) |
| `auto_augment` | `randaugment` | Mặc định | Chính sách tự động, chỉ áp dụng cho bài toán phân loại |
| `erasing` | `0.4` | Mặc định | Xóa ngẫu nhiên vùng ảnh, chỉ áp dụng cho bài toán phân loại |

**Bảng B.7. Suy luận, kiểm định và hiển thị (không ảnh hưởng quá trình học)**

| Tham số | Giá trị | Nguồn | Ý nghĩa |
|---|---|---|---|
| `conf` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |
| `iou` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |
| `max_det` | `300` | Mặc định | Tham số suy luận hoặc hiển thị |
| `nms` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |
| `augment` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `agnostic_nms` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `classes` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |
| `vid_stride` | `1` | Mặc định | Tham số suy luận hoặc hiển thị |
| `stream_buffer` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `visualize` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `show` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `save_frames` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `save_txt` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `save_conf` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `save_crop` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `show_labels` | `True` | Mặc định | Tham số suy luận hoặc hiển thị |
| `show_conf` | `True` | Mặc định | Tham số suy luận hoặc hiển thị |
| `show_boxes` | `True` | Mặc định | Tham số suy luận hoặc hiển thị |
| `line_width` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |
| `retina_masks` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `embed` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |
| `source` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |
| `tile` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `save_json` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `dnn` | `False` | Mặc định | Tham số suy luận hoặc hiển thị |
| `quantize` | `None` | Mặc định | Tham số suy luận hoặc hiển thị |

**Bảng B.8. Xuất mô hình (không dùng khi huấn luyện)**

| Tham số | Giá trị | Nguồn | Ý nghĩa |
|---|---|---|---|
| `format` | `torchscript` | Mặc định | Tham số xuất mô hình |
| `optimize` | `False` | Mặc định | Tham số xuất mô hình |
| `dynamic` | `False` | Mặc định | Tham số xuất mô hình |
| `simplify` | `True` | Mặc định | Tham số xuất mô hình |
| `opset` | `None` | Mặc định | Tham số xuất mô hình |
| `workspace` | `None` | Mặc định | Tham số xuất mô hình |

**Bảng B.9. Tham số của tác vụ khác (phân đoạn, tư thế, chưng cất...), không dùng cho bài toán phát hiện**

| Tham số | Giá trị | Nguồn | Ý nghĩa |
|---|---|---|---|
| `overlap_mask` | `True` | Mặc định | Tham số của tác vụ khác, không dùng |
| `mask_ratio` | `4` | Mặc định | Tham số của tác vụ khác, không dùng |
| `pose` | `12.0` | Mặc định | Tham số của tác vụ khác, không dùng |
| `kobj` | `1.0` | Mặc định | Tham số của tác vụ khác, không dùng |
| `rle` | `1.0` | Mặc định | Tham số của tác vụ khác, không dùng |
| `angle` | `1.0` | Mặc định | Tham số của tác vụ khác, không dùng |
| `distill_model` | `None` | Mặc định | Tham số của tác vụ khác, không dùng |
| `dis` | `6.0` | Mặc định | Tham số của tác vụ khác, không dùng |
| `dlog` | `1.0` | Mặc định | Tham số của tác vụ khác, không dùng |
| `dgrad` | `0.5` | Mặc định | Tham số của tác vụ khác, không dùng |
| `dlam` | `1.0` | Mặc định | Tham số của tác vụ khác, không dùng |
| `cfg` | `None` | Mặc định | Tham số của tác vụ khác, không dùng |
| `tracker` | `tracktrack.yaml` | Mặc định | Tham số của tác vụ khác, không dùng |

Ghi chú: cột Nguồn là "Đặt trong notebook" cho những tham số được truyền tường minh trong lời gọi huấn luyện của `chuong3_huan_luyen.ipynb`; "Mặc định" là giá trị mặc định của phiên bản Ultralytics đã dùng. Tham số tăng cường dữ liệu trùng với Bảng 2.8.
