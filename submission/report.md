# Nhóm 73 · Báo cáo Day 21 DMS

**Bản làm việc ngày 07/12/2026.** Nhóm dùng gói `g01` và guideline `dms-lab-v1.1`. Clip của C là `g01-c3`, gồm 480 frame ở tốc độ cố định 30 fps. Ba ảnh tổng hợp lấy từ frame 95, 170 và 217. Ảnh thứ tư là ảnh LaPa của `g01-c3r`.

## Ca khó của c3 cần đối chiếu trên CVAT

| Vị trí | Bằng chứng trong dữ liệu | Việc cần phân xử |
|---|---|---|
| Frame 70–99, gồm ảnh 95 | Vùng che màu xanh phủ phần miệng suốt 30 frame. | Kiểm biên 69/70 và 99/100. Kiểm trạng thái miệng, sự kiện ngáp và visibility của hai cụm môi. |
| Frame 164–177, gồm ảnh 170 | Chỉ mắt bên phải theo ảnh còn đủ đường viền và mống mắt để đo. | Kiểm mức che ở mắt trái. Đối chiếu từng điểm còn ước lượng được và lý do visibility. |
| Frame 217–246, gồm ảnh 217 | Vùng tối phủ cả hai mắt. | Kiểm trạng thái mắt và sự kiện nhắm mắt ở hai biên. Đối chiếu các điểm mắt và sống mũi. |
| Frame 282–311 | Khẩu hình mở rộng trong 30 frame liên tiếp. | Xem toàn đoạn và hai frame kề để xác định hành vi trước khi chốt nhãn ngáp. |

### Sử dụng AI và phần C đã kiểm

Theo phân công của Nhóm 73, C sử dụng Codex để chuẩn bị nhãn, chỉnh các đường viền và kiểm tra lại dữ liệu xuất. Hình ảnh được xử lý cục bộ bằng OpenCV. Với ảnh thật, MediaPipe Face Mesh 0.10.21 tìm mặt được chỉ định và tạo gợi ý 50 điểm. Trường `source` của nhãn trên CVAT hiện là `manual` theo yêu cầu của C. C sẽ xác minh trực quan sau. Hướng nhìn `road` dựa vào giả định mặt hướng trước và hai đồng tử ở giữa tương ứng với nhìn đường trong cảnh mô phỏng. Trạng thái visible của ảnh LaPa cũng cần C đối chiếu từng điểm.

Bản trước và sau của C đều có một track đủ 480 frame, bốn box mặt, 28 cụm và 200 điểm. Cả hai lượt kiểm có 0 blocker, 0 error và 1 cờ review. Lượt sau đã chỉnh cách chia điểm theo bề ngang giữa hai khóe trên ảnh LaPa. Đọc lại các ZIP xác nhận **28 điểm mắt và môi đổi vị trí**. Chưa có số đo độ chính xác so với nhãn chuẩn.

Sự kiện ngáp được **AI đề xuất** cho frame 282–311, đủ 30 frame. Bản xuất ghi true tại 282 và false tại 312. Đoạn hai mắt nhắm từ 15–29 dài 15 frame, dưới ngưỡng 16. Cờ `VISIBILITY_MIN` tại frame 170 liên quan tám điểm mắt trái. Khi so với các frame 162–163 và 178–179, đường bờ mắt trong vùng tương ứng bị che. Bản hiện tại giữ `occluded/hand`. Nhật ký đánh dấu `unresolved` để C xác minh mức che và vị trí ước lượng.

## Kết quả kiểm và sửa

Số liệu c3 ở trên lấy từ hai lượt kiểm riêng của C. Chờ A cung cấp báo cáo gộp của ba clip. C ghi bằng chứng theo clip, frame hoặc tên ảnh và ID điểm trong `qc/review_log.csv`. Điền số đếm từ mẫu đã kiểm cho từng lượt.

| Tầng | Lỗi xác nhận / số đã kiểm trước sửa | Lỗi xác nhận / số đã kiểm sau sửa |
|---|---|---|
| Frame trạng thái | Chờ kiểm | Chờ kiểm |
| Điểm landmark | Chờ kiểm | Chờ kiểm |
| Sự kiện | Chờ kiểm | Chờ kiểm |

## Đồng thuận và quyết định QC

Chờ B hoàn thành bản gán độc lập và A gửi `qc/agreement.json`. Phạm vi đối chiếu gồm video `g01-c1` và ba ảnh tổng hợp chung. C và B bổ sung trường hoặc điểm bất đồng, bằng chứng đã xem và lý do chọn nhãn.

Quyết định của nhóm đang chờ phân xử, phiếu QC và `qc/qc_summary.json`. Khi hoàn tất, ghi quyết định trước/sau, tầng quyết định kết quả và giới hạn của mẫu kiểm.
