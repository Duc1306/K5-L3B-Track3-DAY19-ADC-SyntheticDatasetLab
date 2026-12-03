# Phân công · LAB 19

Nhóm 2 người, lớp L3B, 105 phút, nộp 12:45–13:00. Chia theo hai phần của lab: **Đức làm Phần 1 (environment + verifier)**, **Công làm Phần 2 (dataset + README)**.
Mỗi file chỉ có một người sửa, nên không bị chồng việc hay conflict khi commit.

| Thành viên | MSSV | Phần | File sở hữu (chỉ người này sửa) |
| --- | --- | --- | --- |
| Trịnh Minh Đức | 2A202604078 | Phần 1 · Environment + Verifier | `env.py`, `verifier.py`, `reference_solution.py`, `redteam.py`, `tests/test_verifier.py`, `REDTEAM.md` |
| Võ Trần Công | 2A202604026 | Phần 2 · Dataset + README | `generate.py`, `filter_stats.py`, `data/` (`runs.jsonl`, `kept.jsonl`, `rejected.jsonl`, `stats.json`), `README.md` nộp bài |

Mỗi người tự điền mục cá nhân của mình trong `TEAM.md`. Phần chung của `TEAM.md` (thông tin nhóm, bảng thành viên) do Công sửa.

## Task: tính tiền điện bậc thang

Model nhận số kWh tiêu thụ trong tháng và bảng giá các bậc (mỗi bậc có số kWh tối đa và đơn giá), rồi tính tổng tiền.
Mỗi bậc chỉ tính phần kWh nằm trong bậc đó, bậc cuối không giới hạn. Có thể cộng thêm VAT.

- **Đáp án:** một số nguyên (đồng), làm tròn đến đồng, ở dòng cuối theo dạng `ANSWER: <số>`.
- **Độ khó điều chỉnh bằng seed:** số kWh (rơi vào bậc thấp hay bậc cao), số bậc, có VAT hay không. Mục tiêu là model nhỏ đúng khoảng 30–70%.
- **Bảng giá** cố định hoặc đổi theo seed, khai báo trong `env.py`. Nếu bảng giá không khớp giá điện hiện hành thì ghi rõ trong README là bảng giá giả định.

## Giao diện chung (chốt trong 10 phút đầu, sau đó không đổi)

Hai người làm song song được là nhờ hai hàm này. Đức viết, Công chỉ gọi:

```python
# env.py
def reset(seed: int) -> dict:
    """Cùng seed -> cùng task. Trả về:
    {
      "task_id": "elec-<seed>",
      "seed": seed,
      "kwh": 237,                                   # số kWh tiêu thụ
      "tiers": [[50, 1800], [50, 1900], [100, 2200], [None, 2800]],  # [kWh tối đa của bậc, đơn giá đ/kWh]; None = không giới hạn
      "vat": 0.08,                                  # 0 nếu không tính VAT
      "prompt": "...",                              # đề bài gửi cho model, có yêu cầu dòng 'ANSWER: <số>'
    }
    """

# verifier.py
def verify(task: dict, output: str) -> tuple[bool, str]:
    """Tự tính đáp án từ kwh/tiers/vat, tách số sau 'ANSWER:' trong output, so sánh.
    (True, "ok") nếu PASS, (False, "<mã lỗi>: <chi tiết>") nếu FAIL, ví dụ "wrong_value: 512340 != 498720".
    Mã lỗi (phần trước dấu ':') dùng để đếm số mẫu bị loại theo lý do:
    no_answer, multiple_answers, answer_not_last, bad_format, wrong_value."""
```

**Trạng thái:** Phần 1 đã xong và chạy được. Công gọi thẳng `env.reset` và `verifier.verify`, không cần stub nữa.

Số trong ví dụ trên chỉ minh hoạ định dạng, không phải giá điện thật.

Trong lúc Đức chưa xong, Công dùng bản giả (stub) với đúng chữ ký trên để viết `generate.py`. Nếu cần đổi giao diện, hai người cùng chốt rồi Đức sửa.

## Trịnh Minh Đức · Phần 1

1. Cùng Công chốt giao diện (10 phút đầu).
2. `env.py`: `reset(seed)` sinh số kWh, bảng giá, VAT và đề bài theo seed. Task một bước: model trả lời một lần, không cần `step`.
3. `verifier.py`: `verify()` tự tính tiền theo bậc, tách số sau `ANSWER:`, trả PASS/FAIL kèm lý do cụ thể.
4. `reference_solution.py`: lời giải tham chiếu in đúng định dạng `ANSWER: <số>`, chạy qua `verify` trên mọi seed phải PASS 100% (task toàn FAIL thì lỗi ở task, không ở model).
5. Thử lừa verifier: đóng vai model lười, ví dụ in nhiều dòng `ANSWER:`, `ANSWER: 498720 hoặc 512340`, số có dấu chấm ngăn cách (`498.720`), số thập phân, kèm đơn vị (`498720đ`), output rỗng, chỉ in số không có `ANSWER:`. Ghi vào `tests/test_verifier.py` thành test chạy được.
6. `REDTEAM.md`: ca đã thử, verifier chấm gì, lách được không, vá thế nào. Công sẽ link file này vào README.
7. Báo pass rate của lời giải tham chiếu (phải là 100%) cho Công đưa vào README.

**Bàn giao cho Công:** `env.py` + `verifier.py` chạy được, chậm nhất phút 45.

## Võ Trần Công · Phần 2

1. Cùng Đức chốt task và giao diện (10 phút đầu).
2. Chọn model miễn phí (model nhỏ local qua Ollama, Colab/Kaggle, hoặc free tier API) và dựng sẵn lệnh gọi model.
3. `generate.py`: chạy N task × k lượt, ghi mọi lượt (cả PASS lẫn FAIL, kèm lý do từ `verify`) vào `data/runs.jsonl`. Trước khi Đức bàn giao thì chạy với stub.
4. Chạy thử nhỏ (khoảng 10 task × vài lượt) để đo pass rate thật, rồi mới chạy lớn.
5. `filter_stats.py`: tách `kept.jsonl` / `rejected.jsonl`, đếm số sinh, số giữ, số loại theo lý do, tỉ lệ task có cả PASS lẫn FAIL; ghi `data/stats.json`. Người khác chạy lại lệnh này phải ra đúng số.
6. `README.md` nộp bài (một trang): làm gì, verifier kiểm gì (tóm tắt từ Đức), số liệu kèm cấu hình (model, N, k, seed), vài mẫu bị loại kèm lý do, link `REDTEAM.md`, giới hạn còn thiếu, dòng ghi chú dùng AI coding assistant nếu có.

## Mốc thời gian

| Phút | Đức | Công |
| --- | --- | --- |
| 0–10 | Chốt task và giao diện (cùng làm) | Chốt task và giao diện (cùng làm) |
| 10–45 | `env.py`, `verifier.py`, `reference_solution.py` | Dựng model, `generate.py` chạy với stub |
| 45–70 | Thử lừa verifier, viết test, vá lỗi | Chạy thử nhỏ đo pass rate, rồi chạy lớn với env thật |
| 70–90 | `REDTEAM.md`, mục cá nhân trong `TEAM.md` | `filter_stats.py`, `stats.json`, mẫu bị loại |
| 90–105 | Đọc lại README, kiểm số khớp với code | Viết xong `README.md`, mục cá nhân trong `TEAM.md`, nộp |

Nếu Đức vá verifier sau khi Công đã chạy lớn: Công chạy lại `filter_stats.py` (chấm lại từ `runs.jsonl`, không cần sinh lại) để số liệu khớp với verifier cuối cùng.
