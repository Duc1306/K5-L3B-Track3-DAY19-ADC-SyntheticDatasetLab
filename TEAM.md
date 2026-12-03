# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng):ADC
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): https://github.com/Duc1306/K5-L3B-Track3-DAY19-ADC-SyntheticDatasetLab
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

Phần 1 (environment, verifier): `env.py`, `verifier.py`, `reference_solution.py`, `redteam.py`, `tests/test_verifier.py`, `REDTEAM.md`.

### Đóng góp cụ thể

- **Task:** `reset(seed)` sinh số kWh, bảng giá 3–6 bậc (giả định, đổi theo seed) và VAT 0 / 8 / 10%. Model phải trả tổng tiền ở dòng cuối dạng `ANSWER: <số>`.
- **Verifier:** tự tính đáp án bằng số nguyên (làm tròn nửa lên), đòi đúng một dòng `ANSWER`, nằm ở dòng cuối, giá trị chỉ gồm chữ số 0–9 và bằng đáp án. FAIL kèm mã lý do: `no_answer`, `multiple_answers`, `answer_not_last`, `bad_format`, `wrong_value`.
- **Thử lừa:** 14 ca trên 200 task. Bản v1 bị lách bởi 4 ca: rải nhiều dòng ANSWER, hai đáp án trên một dòng, chèn dấu thập phân (`4.98720` bị đọc thành 498720), ANSWER rồi chữa lại ở dòng sau. Bản v2 chặn cả 4. Chi tiết và giới hạn chưa vá (đáp số đúng nhưng lập luận sai) ở [REDTEAM.md](REDTEAM.md).
- **Lời giải tham chiếu** tính theo cách khác verifier (cộng từng kWh, VAT bằng `Decimal`) để kiểm chéo phép tính của verifier.
- Có dùng AI coding assistant (Claude Code) để viết code và tài liệu phần 1. Tôi đã chạy lại và kiểm các kết quả.

### Bằng chứng

- File: [env.py](env.py), [verifier.py](verifier.py), [reference_solution.py](reference_solution.py), [redteam.py](redteam.py), [tests/test_verifier.py](tests/test_verifier.py), [REDTEAM.md](REDTEAM.md).
- `python reference_solution.py 5000` → `reference PASS 5000/5000 (seed 0..4999)`.
- `python redteam.py` → bảng 14 ca thử lừa, v1 và v2, trên seed 0..199.
- `python -m unittest discover tests` → 10 test OK.

## VoTranCong-2A202604026

### Phần việc phụ trách

Phần 2 (sinh, chấm, lọc): `generate.py`, `filter_stats.py`, `data/` (`runs.jsonl`, `kept.jsonl`, `rejected.jsonl`, `stats.json`), `README.md`.

### Đóng góp cụ thể

Dùng Nova Pro qua AWS Bedrock. Chọn sau khi chạy thử 6 model (10 task × 3 lượt): Nova Micro, Nova Lite và Qwen3 32B được 0% theo luật chặt; Haiku 4.5 được 86,7%, quá dễ; Claude 3 Haiku đã ngừng hoạt động trên Bedrock nên không gọi được. Lỗi gọi API được ghi riêng, không tính là FAIL. Sinh 300 lượt (60 task × 5), giữ 131, loại 169 (105 wrong_value, 64 no_answer). 75% task có cả PASS lẫn FAIL. Có dùng AI coding assistant (Claude Code).

### Bằng chứng

Files: `generate.py`, `filter_stats.py`, `bedrock_client.py`, `data/`, `README.md`. Tính lại số: `python filter_stats.py` (đọc `data/runs.jsonl`, ghi `data/stats.json`). Bảng so sánh model: `python filter_stats.py --compare data/pilot/*.jsonl`.
