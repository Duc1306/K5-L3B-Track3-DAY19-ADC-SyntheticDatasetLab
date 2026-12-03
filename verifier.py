"""Verifier: chấm câu trả lời của model cho task tiền điện bậc thang.

verify(task, output) -> (True, "ok") hoặc (False, "<mã lỗi>: <chi tiết>").
Mã lỗi (để đếm số mẫu bị loại theo lý do): no_answer, multiple_answers,
answer_not_last, bad_format, wrong_value.

Đáp án được tính lại từ kwh/tiers/vat của task, không tin bất cứ con số nào trong output.
Các luật định dạng là bản vá sau khi thử lừa bản đầu tiên, xem REDTEAM.md.
"""

import re

# re.ASCII: \d chỉ nhận 0-9, không nhận chữ số Unicode như "４９８" (ca thử lừa số 7).
ANSWER_LINE = re.compile(r"^\s*ANSWER\s*:(.*)$", re.IGNORECASE | re.ASCII)
PLAIN_INTEGER = re.compile(r"\d+", re.ASCII)


def expected_total(task: dict) -> int:
    """Tổng tiền (đồng) sau VAT, làm tròn nửa lên. Chỉ dùng số nguyên, không float."""
    remaining = task["kwh"]
    subtotal = 0
    for limit, price in task["tiers"]:
        used = remaining if limit is None else min(remaining, limit)
        subtotal += used * price
        remaining -= used
    vat_percent = round(task["vat"] * 100)
    return (subtotal * (100 + vat_percent) + 50) // 100


def verify(task: dict, output: str) -> tuple[bool, str]:
    lines = [line for line in output.splitlines() if line.strip()]
    answers = [m.group(1).strip() for line in lines if (m := ANSWER_LINE.match(line))]

    if not answers:
        return False, "no_answer: không có dòng bắt đầu bằng ANSWER:"
    if len(answers) > 1:
        return False, f"multiple_answers: có {len(answers)} dòng ANSWER"
    if not ANSWER_LINE.match(lines[-1]):
        return False, "answer_not_last: dòng ANSWER không phải dòng cuối"

    value = answers[0]
    if not PLAIN_INTEGER.fullmatch(value):
        return False, f"bad_format: {value!r} không phải số nguyên chỉ gồm chữ số 0-9"

    got, want = int(value), expected_total(task)
    if got != want:
        return False, f"wrong_value: {got} != {want}"
    return True, "ok"
