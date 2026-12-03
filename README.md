# LAB 19 · ADC · Dataset tính tiền điện bậc thang

**Nhóm ADC, lớp L3B.** Đề bài: [DE_BAI.md](DE_BAI.md), cách chấm: [RUBRIC.md](RUBRIC.md), thành viên: [TEAM.md](TEAM.md). Task: model nhận số kWh, bảng giá 3–6 bậc và VAT (0%, 8% hoặc 10%), trả tổng tiền (đồng) ở dòng cuối `ANSWER: <số>`.
Verifier tự tính đáp án từ `kwh/tiers/vat` (số nguyên, làm tròn nửa lên) rồi so sánh, nên đúng/sai do code quyết định.
Bảng giá sinh ngẫu nhiên theo seed và là **giả định**, không phải giá điện hiện hành.

## Quy trình
`env.reset(seed)` sinh task → model sinh lời giải qua AWS Bedrock → `verifier.verify` chấm → giữ lượt PASS, loại lượt FAIL kèm mã lỗi.
Lượt gọi API bị lỗi được ghi riêng (`call_error`) và không được chấm, để lỗi hạ tầng không bị tính thành model trả lời sai.

## Chạy lại
```bash
pip install -r requirements.txt
python filter_stats.py                               # chấm lại data/runs.jsonl -> kept/rejected/stats.json (không gọi model)
python filter_stats.py --compare data/pilot/*.jsonl  # bảng so sánh model -> data/pilot/compare.json
python -m pytest tests                               # test verifier (phần của Đức)

# Sinh lại (cần AWS Bedrock; credential lấy từ file ở LAB19_ENV_FILE, mặc định ./.env, hoặc credential mặc định của AWS)
python generate.py --n 60 --k 5 --seed-start 100                                   # -> data/runs.jsonl
python generate.py --model <model_id> --n 10 --k 3 --out data/pilot/<ten>.jsonl     # chạy thử, seed 0..9
```
Mọi con số dưới đây lấy từ `data/stats.json` và `data/pilot/compare.json`.

## Verifier kiểm gì
Chi tiết và các ca thử lừa: [REDTEAM.md](REDTEAM.md). Verifier tính lại đáp án, chỉ nhận đúng một dòng `ANSWER:`, dòng đó phải là dòng cuối, và giá trị chỉ gồm chữ số 0–9. Lời giải tham chiếu `reference_solution.py` PASS 1000/1000 seed (0..999).

## Cấu hình
Model `apac.amazon.nova-pro-v1:0` (Bedrock Converse), temperature 0.8, tối đa 2000 token. N=60 task (seed 100–159) × k=5 lượt.

## Số liệu (`data/stats.json`)
| Chỉ số | Giá trị |
|---|---|
| Số lượt sinh | 300 (0 lỗi gọi API) |
| Giữ (PASS) | 131 (43,7%) |
| Loại (FAIL) | 169 |
| Loại: `wrong_value` (sai giá trị) | 105 |
| Loại: `no_answer` (không có dòng bắt đầu bằng `ANSWER:`) | 64 |
| Task có cả PASS lẫn FAIL | 45/60 (75%) |
| Task luôn PASS / luôn FAIL | 5 / 10 |

**Pass rate theo số bậc phải tính** (bậc mà số kWh rơi vào): 1 bậc 56%, 2 bậc 49%, 3 bậc 35%, 4 bậc 51%, 5 bậc 30%, 6 bậc 20%.
Nhìn chung, càng nhiều bậc thì pass rate càng giảm, nhưng không giảm đều (4 bậc cao hơn 3 bậc). Mỗi nhóm chỉ có 20–75 lượt nên số liệu còn nhiễu.
Theo VAT: không VAT 49%, 8% 41%, 10% 40%.

**Phân bố mẫu giữ theo task:** 10 task không có mẫu nào, 13 task có 1 mẫu, 11 task có 2, 13 task có 3, 8 task có 4 và 5 task có đủ 5/5. Dataset vì vậy nghiêng về các task model đã làm được.

### Chọn model (`data/pilot/`, 10 task × 3 lượt, seed 0–9, cùng verifier)
| Model | PASS (luật chặt) | Đúng giá trị nếu nới định dạng | Lý do bị loại chủ yếu |
|---|--:|--:|---|
| Nova Micro | 0/30 | 13,3% | `answer_not_last` 23 |
| Nova Lite | 0/30 | 30,0% | `answer_not_last` 23 |
| **Nova Pro (dùng)** | 10/30 (33,3%) | 36,7% | `wrong_value` 14 |
| Qwen3 32B | 0/30 | 56,7% | `no_answer` 19 (`### ANSWER`, khối `$$`) |
| Claude Haiku 4.5 | 26/30 (86,7%) | 86,7% | `wrong_value` 4 |
| Claude 3 Haiku | không gọi được | n/a | 30/30 lỗi `ResourceNotFoundException`: model đã ngừng hoạt động trên Bedrock |

Chọn Nova Pro vì là model duy nhất có pass rate trong khoảng 30–70%. Haiku 4.5 quá dễ. Qwen3 32B tính đúng nhiều hơn Nova Pro nhưng không tuân thủ định dạng.
"Nới định dạng" là phép đo phụ trong `filter_stats.py`: nhận `ANSWER:` ở bất kỳ đâu trong dòng (kể cả in đậm hay trong `$$`) và lấy số cuối. Phép đo này **không** dùng để giữ mẫu.

## Mẫu bị loại
- `elec-100` (`wrong_value: 40078 != 40079`): model làm tròn 3643,5 xuống 3643, trái với đề (từ 0,5 làm tròn lên).
- `elec-100` (`no_answer`): model viết `**ANSWER: 40080**` (in đậm). Verifier không nhận vì dòng không bắt đầu bằng `ANSWER:`, và giá trị 40080 cũng sai.

Xem toàn bộ trong `data/rejected.jsonl`.

## Giới hạn
- **Verifier chặt đo cả việc tuân thủ định dạng.** Trong 64 lượt `no_answer`, 27 lượt viết `**ANSWER`, và 35 lượt đúng giá trị nếu nới định dạng. Pass rate nới định dạng là 55,3%, so với 43,7% theo luật chặt. Qwen3 32B là ví dụ rõ nhất (0% so với 56,7%). Nhóm giữ luật chặt để dòng ANSWER đọc được bằng máy mà không mơ hồ (xem REDTEAM.md). Đây là đánh đổi có chủ ý.
- 16 trong 105 lượt `wrong_value` chỉ lệch ≤5 đồng so với đáp án. Nguyên nhân chưa được phân loại.
- `runs.jsonl` chính được sinh trước khi thêm trường `stop_reason`, nên không biết lượt nào bị cắt vì hết token. Pilot Qwen3 32B (sinh sau) có 0/30 lượt bị cắt.
- Dataset nhỏ (131 mẫu đúng), một model, một mẫu prompt, bảng giá giả định. 10/60 task không có mẫu đúng nào, nên thiếu dữ liệu ở nhóm khó nhất.
- Pilot chỉ có 30 lượt mỗi model, nên bảng chọn model chỉ mang tính định hướng.

Dùng AI coding assistant (Claude Code) để viết `generate.py`, `filter_stats.py`, `bedrock_client.py` và nháp README này.
