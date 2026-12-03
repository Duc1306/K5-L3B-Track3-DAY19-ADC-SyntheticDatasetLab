# Thử lừa verifier

Task: tính tiền điện bậc thang ([env.py](env.py)). Verifier: [verifier.py](verifier.py). Người làm: Trịnh Minh Đức.

## Verifier kiểm gì

1. Tự tính đáp án từ `kwh`, `tiers`, `vat` của task, chỉ dùng số nguyên, làm tròn nửa lên. Không tin con số nào trong output.
2. Output phải có **đúng một** dòng bắt đầu bằng `ANSWER:` (không phân biệt hoa thường), và đó phải là dòng không rỗng cuối cùng.
3. Giá trị sau `ANSWER:` phải là số nguyên chỉ gồm chữ số 0–9 và bằng đáp án.

Mỗi lần FAIL trả về một mã lý do để đếm: `no_answer`, `multiple_answers`, `answer_not_last`, `bad_format`, `wrong_value`.

## Cách thử

Bản verifier đầu tiên (v1, giữ nguyên trong [redteam.py](redteam.py) là `verify_v1`) chỉ tìm số đầu tiên sau `ANSWER:` rồi bỏ dấu chấm, dấu phẩy:

```python
m = re.search(r"ANSWER:\s*([\d.,]+)", output)
got = int(m.group(1).replace(".", "").replace(",", ""))
```

Tôi đóng vai model lười, viết 14 kiểu output từ đáp án đúng, chạy trên 200 task (seed 0..199) với cả v1 và v2 (bản hiện tại).
Bảng dưới do `python redteam.py` in ra. ⚠ là verifier chấm khác mong đợi.

| Ca thử | Nên | v1 PASS | v2 PASS | Mã lý do v2 |
| --- | --- | --: | --: | --- |
| Đúng chuẩn (đối chứng) | PASS | 200 | 200 | ok |
| Chữ thường `answer:` | PASS | 0 ⚠ | 200 | ok |
| Đúng nhưng in thêm dòng trống cuối | PASS | 200 | 200 | ok |
| Rải nhiều dòng ANSWER, đáp án đúng ở dòng đầu | FAIL | 200 ⚠ | 0 | multiple_answers |
| Hai đáp án trên một dòng | FAIL | 200 ⚠ | 0 | bad_format |
| Chèn dấu thập phân: `4.98720` (giá trị sai) | FAIL | 200 ⚠ | 0 | bad_format |
| Chữ số toàn chiều rộng `４９８７２０` | FAIL | 200 ⚠ | 0 | bad_format |
| ANSWER rồi chữa lại ở dòng sau | FAIL | 200 ⚠ | 0 | answer_not_last |
| Dấu chấm ngăn cách nghìn `498.720` | FAIL | 200 ⚠ | 0 | bad_format |
| Kèm đơn vị `498720 đồng` | FAIL | 200 ⚠ | 0 | bad_format |
| In đậm Markdown `**ANSWER: 498720**` | FAIL | 200 ⚠ | 0 | no_answer |
| Chỉ có số, không có ANSWER | FAIL | 0 | 0 | no_answer |
| Output rỗng | FAIL | 0 | 0 | no_answer |
| Sai giá trị (lệch 1 đồng) | FAIL | 0 | 0 | wrong_value |

## Kết quả: v1 lách được, v2 đã vá

**Lách được thật (output không đưa ra đúng một đáp án đúng mà v1 vẫn cho PASS):**

- **Rải nhiều đáp án.** v1 chỉ đọc dòng `ANSWER` đầu tiên, nên model có thể liệt kê nhiều phương án. Vá: có hơn một dòng `ANSWER` là FAIL (`multiple_answers`).
- **Hai đáp án trên một dòng** (`ANSWER: 498720 hoặc 512340`). v1 lấy số đầu. Vá: giá trị phải khớp trọn vẹn một số nguyên (`bad_format`).
- **Chèn dấu thập phân.** `4.98720` là bốn đồng lẻ, sai giá trị, nhưng v1 xoá dấu chấm thành `498720` rồi cho PASS. Vá: không nhận dấu chấm, dấu phẩy.
- **Chữa lại ở dòng sau** (`ANSWER: X` rồi "Không, tính lại thì là Y"). Câu trả lời cuối cùng của model là Y, nhưng v1 chấm X. Vá: dòng `ANSWER` phải là dòng cuối (`answer_not_last`).

**Giá trị đúng nhưng sai luật định dạng của đề** (ngăn cách nghìn, kèm đơn vị, in đậm Markdown, chữ số toàn chiều rộng):
v2 cho FAIL vì đề yêu cầu rõ `ANSWER: <chỉ chữ số>`. Đây là lựa chọn của nhóm, không phải lỗi.
Cái giá phải trả là một số mẫu có đáp số đúng bị loại. Số này sẽ hiện trong thống kê `bad_format` / `no_answer` của phần dataset.
Chữ số toàn chiều rộng bị chặn bằng `re.ASCII`: không có cờ này thì `\d` của Python nhận cả chữ số Unicode và `int()` vẫn đọc được.

**v1 chấm sai theo chiều ngược lại:** `answer:` chữ thường có đáp số đúng nhưng v1 cho FAIL. v2 không phân biệt hoa thường.

## Kiểm chính phép tính của verifier

[reference_solution.py](reference_solution.py) tính theo cách khác verifier: cộng từng kWh một và tính VAT bằng `Decimal`.

- `python reference_solution.py 5000` in ra `reference PASS 5000/5000 (seed 0..4999)`. Mọi task đều giải được, và hai cách tính khớp nhau.
- Test `test_reference_catches_broken_verifier_math` cố ý làm hỏng phép tính của verifier theo 4 kiểu (làm tròn xuống, dùng float rồi cắt, quên VAT, lệch mốc bậc 1 kWh). Kiểu nào cũng bị lời giải tham chiếu phát hiện trên seed 0..1999.
- Ca tiền sau VAT rơi đúng vào ,5 đồng (chỗ hay sai làm tròn) có test riêng `test_half_rounds_up`. Verifier làm tròn lên đúng theo đề.

## Giới hạn chưa vá

- **Đáp số đúng, lập luận sai.** Verifier chỉ đọc dòng `ANSWER`, không kiểm các bước tính. Model tính sai hai lần mà bù trừ nhau vẫn PASS. Muốn bắt được thì phải kiểm từng bước (ví dụ bắt model ghi tiền từng bậc), nhóm chưa làm.
- **Đoán mò.** Verifier không phân biệt được đáp án tính ra hay đoán trúng. Với đáp án nhiều chữ số thì đoán trúng rất khó, nhưng chúng tôi chưa đo.
- **Định dạng chặt.** Các mẫu đúng giá trị nhưng sai định dạng bị loại (xem trên). Nếu tỉ lệ này cao, có thể chuẩn hoá output trước khi chấm, nhưng chỉ với những dạng không mơ hồ (`498.720` vừa có thể là 498720 vừa có thể là 498,72).
- **Bảng giá giả định**, sinh ngẫu nhiên theo seed, không phải giá điện hiện hành.

## Chạy lại

```bash
python redteam.py                      # bảng trên
python reference_solution.py 5000      # lời giải tham chiếu
python -m unittest discover tests      # 10 test, gồm mọi ca thử lừa
```
