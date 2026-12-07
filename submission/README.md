# Nhóm 73 · Day 21 DMS

Gói đề `g01`, guideline `dms-lab-v1.1`, `dms_lab` 1.1.0 và Python 3.14.7. Bộ nhãn được xuất bằng CVAT Community 2.74.1. Xem [báo cáo nhóm](report.md), [nhật ký review](qc/review_log.csv) và [quyết định QC](qc/qc_summary.json).

## Đóng góp

| Thành viên | Vai trò được phân công | Đóng góp đã xác nhận |
|---|---|---|
| A-Nguyễn Quang Tùng | Nhóm trưởng, gán `c1`, chạy pipeline nhóm, phụ trách bonus và nộp bài | Gán `c1` (before + sửa 3 lỗi CVAT cho bản `after`), chạy pipeline chuẩn hóa/QC nhóm, xây dựng 2 bonus checker (Option A + B) và audit bài nộp. |
| B-Trần Như Thái | Gán `c2` và gán độc lập `c1-r2` | Gán `c2`, gán độc lập `c1-r2` và bàn giao các bản xuất (`7ec9556`). |
| C-Đỗ Quốc Học | Gán `c3`, review, phân xử và viết báo cáo | Gán `c3`, rà soát và phân xử, tổng hợp và kiểm tra bộ `after`, lập phiếu QC và viết báo cáo nhóm. |

## Dữ liệu và nguồn bản xuất

- `manifest/` chứa bảng clip và ánh xạ frame của gói `g01`. `exports/before/` và `exports/after/` có sáu ZIP mỗi lượt. Mỗi ZIP chỉ có `annotations.xml` đã làm sạch metadata.
- `exports/overlap/` có hai ZIP `c1-r2` của B. Bộ landmark giữ ba ảnh tổng hợp và các tọa độ gốc sau khi chuẩn hóa liên kết group và ID mặt. Bản độc lập giữ các khác biệt để đo đồng thuận.
- Các bản nhãn đã sửa của `c1` và `c2` đã được lưu trên CVAT rồi xuất lại thành bốn ZIP annotations-only. Kết quả chuẩn hóa và QC được chạy lại từ đủ sáu ZIP `after` của cả nhóm sau khi làm sạch metadata.

## Chạy lại kết quả

Chạy từ thư mục gốc repo với môi trường Python đã cài `requirements.txt`. Các lệnh dưới đây ghi kết quả vào `work/verify-nhom73/`.

```powershell
python -m dms_lab normalize --input submission/exports/before --manifest submission/manifest --out work/verify-nhom73/before
python -m dms_lab check --input work/verify-nhom73/before --out work/verify-nhom73/qc-before
python -m dms_lab normalize --input submission/exports/after --manifest submission/manifest --out work/verify-nhom73/after
python -m dms_lab check --input work/verify-nhom73/after --out work/verify-nhom73/qc-after
python -m dms_lab normalize --input submission/exports/overlap --manifest submission/manifest --out work/verify-nhom73/overlap
python -m dms_lab compare --ref work/verify-nhom73/after --pred work/verify-nhom73/overlap --intersect --out work/verify-nhom73/agreement.json
python -m dms_lab qc --input submission/qc/qc_input_after.yaml --before submission/qc/qc_input_before.yaml --out work/verify-nhom73/qc_summary.json
python -m dms_lab.student_extensions.run --module submission.bonus.geom_checker --input submission/normalized --out work/verify-nhom73/x_geom
python -m dms_lab.student_extensions.run --module submission.bonus.temporal_checker --input submission/normalized --out work/verify-nhom73/x_temp
pytest -v submission/bonus/test_bonus_checkers.py
```

Phiếu QC và nhật ký review ghi bằng chứng theo clip, frame hoặc cụm điểm. Hai tệp YAML quy định mẫu số và số lỗi đã xác nhận được dùng để tạo quyết định trước/sau.
