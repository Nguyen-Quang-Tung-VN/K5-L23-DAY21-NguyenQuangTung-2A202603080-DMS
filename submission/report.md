# Báo cáo Day 21 DMS · Nhóm 73

Nhóm dùng gói `g01`, guideline `dms-lab-v1.1`, ba clip mô phỏng 30 fps và 12 ảnh landmark. Mỗi ảnh có một mặt được chỉ định, bảy cụm và 50 ID điểm. Bộ `c1-r2` của B phủ video `c1` và ba ảnh tổng hợp chung.

## Đóng góp

| Thành viên | Vai trò được phân công | Đóng góp đã xác nhận |
|---|---|---|
| A-Nguyễn Quang Tùng | Nhóm trưởng, gán `c1`, chạy pipeline nhóm, phụ trách bonus và nộp bài | Gán trạng thái, sự kiện và landmark cho `c1`. Đưa hai ZIP `before` lên repo và bàn giao báo cáo QC lượt đầu của cả nhóm. |
| B-Trần Như Thái | Gán `c2` và gán độc lập `c1-r2` | Gán `c2` và gán độc lập `c1-r2`. Bàn giao các ZIP `before` và `after` của `c2` cùng hai ZIP `c1-r2`. |
| C-Đỗ Quốc Học | Gán `c3`, review, phân xử và viết báo cáo | Gán `c3`, đối chiếu cờ và phân xử các ca khó của `c1`. Tổng hợp các bản xuất, sửa lỗi đã xác nhận trong bộ `after`, chạy QC và viết báo cáo chung. |

## Kết quả trước và sau

| Tầng kiểm | Lỗi xác nhận trước sửa | Lỗi xác nhận sau sửa |
|---|---:|---:|
| Frame quan sát được | 42/1.432 (2,93%) | 0/1.432 (0%) |
| Điểm landmark | 210/600 (35,00%) | 0/600 (0%) |
| Đoạn sự kiện được rà | 4/8 (50,00%) | 0/8 (0%) |

Mỗi lượt có 1.440 frame, gồm 8 frame `outside` ở `c2`. Tầng landmark đếm các điểm thiếu liên kết với mặt tài xế hoặc thiếu lý do `outside`. Tầng sự kiện kiểm lại cùng tám đoạn của lượt đầu, kể cả các đoạn đã chuyển về `false`. Lượt `after` còn ba sự kiện đạt ngưỡng và một đoạn `pending`.

`check` ghi 14 cờ trước sửa và 2 cờ sau sửa. Nhật ký ghi 12 cờ đã sửa và hai ca được chấp nhận. Đoạn nhắm mắt `c1` frame 468–479 kéo tới biên clip nên giữ `pending`, còn mắt trái `c3` frame 170 giữ `occluded/hand` theo dấu hiệu che trên ảnh và khung hình lân cận. Ở `c1r`, cụm mắt phải đã được gộp với mặt. Ở `c2r`, box chứa tâm mặt chỉ định được chuyển sang `role=driver`.

QC quyết định **Rework (batch) → Release** trên mẫu đã kiểm. Bản sau có đủ độ phủ và không còn cờ mức `blocker` hay `error`.

## Phân xử và độ đồng thuận

- **`c1`, frame 71–109.** A gán `yawn`, B gán `talk`. Khẩu hình mở hẹp luân phiên theo chu kỳ khoảng 8 frame, nên chốt `talk` và `yawn_event=false`. Ở 331–359, khẩu hình mở lớn liên tục nhưng chỉ dài 29 frame, nên giữ trạng thái `yawn` và đặt sự kiện `false`.
- **`c1`, frame 140–147 và 193–195.** Trong đoạn đầu chỉ mắt trái nhắm, nên dùng `eye=unknown`, `eyes_closed_event=unknown` và `asymmetric`. Trong đoạn sau hai mí khép trong ba frame, nên gán `eye=closed` và giữ sự kiện `false`.
- **`c2`, frame 20–30, 267–295 và 334–337.** Hai đoạn `phone` dài 11 và 29 frame, đều dưới ngưỡng 30. Đoạn mắt nhắm dài 4 frame, dưới ngưỡng 16. Đã sửa cờ sự kiện theo các đoạn trạng thái đã quan sát.

`compare --intersect` so bản chính với `c1-r2` trên 480 frame và ba ảnh. Hai bản khớp hoàn toàn trên 440/480 frame (91,67%). Sự kiện có TP=2, FP=3, FN=0 và F1=57,14%. Đoạn `pending` được loại khỏi phép so sự kiện ở cả hai bản. Landmark có 8/150 điểm bất đồng, gồm 4 điểm sống mũi thiếu ở bản độc lập tại frame 292 và 4 điểm vượt dung sai tọa độ ở frame 143. NME là 0,77% đường chéo box. Bản chính giữ các điểm của A tại hai ảnh này, còn số đo đồng thuận sử dụng các tọa độ và sự kiện độc lập của B.

## Phạm vi kết quả

Độ đồng thuận đo chênh lệch giữa hai bản gán. Kiểm tra vị trí xác nhận các điểm có tọa độ nằm trong ảnh và đúng ID cụm, với mẫu so sánh thêm ở ba ảnh tổng hợp `c1`. Độ chính xác vị trí trên ảnh LaPa chưa được đo bằng gold. Video `c2` dùng ảnh xám mô phỏng.

Nhóm lưu nhãn đã sửa của `c1` và `c2` trên CVAT Community 2.74.1 rồi xuất lại. Bản xuất giữ nguyên các trạng thái, sự kiện và vị trí landmark đã đối chiếu. Kết quả trong báo cáo được chạy lại từ đủ sáu ZIP `after` sau khi làm sạch metadata.
