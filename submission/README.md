# Nhóm 73 · Day 21 DMS

**Bản làm việc.** Mã gói đề `g01`. Máy C dùng CVAT Community 2.74.1, Python 3.14.7, dms_lab 1.1.0 và guideline dms-lab-v1.1.

| Thành viên | Vai trò được phân công | Đóng góp đã xác nhận |
|---|---|---|
| A | Nhóm trưởng, c1, pipeline nhóm, bonus và nộp bài | Chờ A cập nhật |
| B | c2 và bản gán độc lập c1-r2 | Chờ B cập nhật |
| C | c3, review, phân xử và báo cáo | Dùng AI hỗ trợ gán c3 và 4 ảnh, chỉnh 28 điểm trên ảnh LaPa, kiểm hai lượt ZIP, lập nhật ký review và viết phần báo cáo c3. Đang chờ xác minh trực quan và phân xử c1. |

## Các lệnh đã dùng trên máy C

Chạy từ gốc repo, dùng Python trong `.venv` với FFmpeg và FFprobe trên PATH. Tài khoản CVAT local được cung cấp qua biến môi trường.

```powershell
python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
python -m dms_lab preflight --cvat on
python -m dms_lab create-tasks --clips c3
python -m dms_lab create-tasks --clips c3 --apply
python -m dms_lab qc --form-template qc/qc_form.csv
```

A bổ sung phiên bản trên máy gom bài, các lệnh đã chạy với bộ ZIP cuối và kết quả nhóm trước khi nộp.

## Các lượt xuất riêng của C

Mỗi lượt `before` hoặc `after` có hai ZIP. Đã kiểm từng ZIP chỉ chứa `annotations.xml`, bỏ dữ liệu định danh trong metadata rồi mới chuẩn hóa và kiểm. Thay `LƯỢT` bằng `before` hoặc `after`.

```powershell
python -m dms_lab export --out work/member-c/raw-LƯỢT
# Sau khi làm sạch ZIP vào exports/LƯỢT
python -m dms_lab normalize --input exports/LƯỢT --out work/LƯỢT
python -m dms_lab check --input work/LƯỢT --out reports/LƯỢT
```

Trường `source` trên CVAT và trong gói bàn giao mới là `manual`. C đã dùng Codex, OpenCV và MediaPipe cục bộ để hỗ trợ gán nhãn. Cả hai lượt đã được chuẩn hóa và kiểm lại từ các ZIP trong gói mới. Nếu C chỉnh nhãn trong CVAT sau khi xác minh, cần xuất và kiểm lại bộ `after` trước khi A gom bài.
