# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng):ADC
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được):
- Task nhóm chọn: Tính tiền điện sinh hoạt theo giá bậc thang. Model nhận số kWh và bảng giá các bậc, trả tổng tiền (đồng); verifier so với kết quả code tính.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Trịnh Minh Đức | 2A202604078 | Environment + Verifier (phần 1) |
|   2 | Võ Trần Công | 2A202604026 | Dataset và README (phần 2) |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

Phân công chi tiết (file nào của ai, mốc thời gian): [PHAN_CONG.md](PHAN_CONG.md).

## TrinhMinhDuc-2A202604078

### Phần việc phụ trách

Phần 1 (environment, verifier): `env.py`, `verifier.py`, `reference_solution.py`, `tests/test_verifier.py`, `REDTEAM.md`.

### Đóng góp cụ thể

(Điền sau khi làm: task làm gì, verifier kiểm điều kiện nào, ca đã thử lừa verifier, kết quả và cách vá. Ghi một dòng nếu dùng AI coding assistant.)

### Bằng chứng

(Điền sau khi làm: đường dẫn file hoặc mã commit, lệnh chạy test verifier và lời giải tham chiếu.)

## VoTranCong-2A202604026

### Phần việc phụ trách

Phần 2 (sinh, chấm, lọc): `generate.py`, `filter_stats.py`, `data/` (`runs.jsonl`, `kept.jsonl`, `rejected.jsonl`, `stats.json`), `README.md`.

### Đóng góp cụ thể

(Điền sau khi làm: model dùng, sinh bao nhiêu, giữ bao nhiêu, loại bao nhiêu và vì sao. Ghi một dòng nếu dùng AI coding assistant.)

### Bằng chứng

(Điền sau khi làm: đường dẫn file hoặc mã commit, lệnh tính lại số sinh / số giữ / số loại.)
