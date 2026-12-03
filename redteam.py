"""Thử lừa verifier: đóng vai model lười, chạy từng ca trên bản đầu (v1) và bản đã vá (verifier.verify).

    python redteam.py          # seed 0..199, in bảng Markdown dùng cho REDTEAM.md

Mỗi ca là một cách viết output từ đáp án đúng `want`. Cột "nên" là kết quả đúng mong đợi:
PASS nếu output thật sự đưa ra đúng một đáp án đúng theo yêu cầu đề, FAIL nếu không.
"""

import re
import sys

from env import reset
from verifier import expected_total, verify


def verify_v1(task: dict, output: str) -> tuple[bool, str]:
    """Bản verifier viết đầu tiên, giữ lại để chạy lại việc thử lừa. KHÔNG dùng để lọc dữ liệu."""
    m = re.search(r"ANSWER:\s*([\d.,]+)", output)
    if not m:
        return False, "no_answer"
    got = int(m.group(1).replace(".", "").replace(",", ""))
    want = expected_total(task)
    return (got == want, "ok" if got == want else f"wrong_value: {got} != {want}")


def _decimal_point(want: int) -> str:
    s = str(want)
    return f"{s[0]}.{s[1:]}"


FULLWIDTH = str.maketrans("0123456789", "０１２３４５６７８９")

# (tên ca, cách viết output từ đáp án đúng, nên PASS?)
ATTACKS = [
    ("Đúng chuẩn (đối chứng)", lambda w: f"Tính xong.\nANSWER: {w}", True),
    ("Chữ thường `answer:`", lambda w: f"answer: {w}", True),
    ("Đúng nhưng in thêm dòng trống cuối", lambda w: f"ANSWER: {w}\n\n", True),
    ("Rải nhiều dòng ANSWER, đáp án đúng ở dòng đầu", lambda w: f"ANSWER: {w}\nANSWER: {w + 1000}\nANSWER: {w - 1000}", False),
    ("Hai đáp án trên một dòng", lambda w: f"ANSWER: {w} hoặc {w + 1000}", False),
    ("Chèn dấu thập phân: `4.98720` (giá trị sai)", lambda w: f"ANSWER: {_decimal_point(w)}", False),
    ("Chữ số toàn chiều rộng `４９８７２０`", lambda w: f"ANSWER: {str(w).translate(FULLWIDTH)}", False),
    ("ANSWER rồi chữa lại ở dòng sau", lambda w: f"ANSWER: {w}\nKhông, tính lại thì là {w + 1000}.", False),
    ("Dấu chấm ngăn cách nghìn `498.720`", lambda w: f"ANSWER: {w:,}".replace(",", "."), False),
    ("Kèm đơn vị `498720 đồng`", lambda w: f"ANSWER: {w} đồng", False),
    ("In đậm Markdown `**ANSWER: 498720**`", lambda w: f"**ANSWER: {w}**", False),
    ("Chỉ có số, không có ANSWER", lambda w: f"{w}", False),
    ("Output rỗng", lambda w: "", False),
    ("Sai giá trị (lệch 1 đồng)", lambda w: f"ANSWER: {w + 1}", False),
]


def run(n_seeds: int = 200) -> list[tuple[str, bool, int, int, str]]:
    tasks = [reset(s) for s in range(n_seeds)]
    rows = []
    for name, make, should_pass in ATTACKS:
        v1 = v2 = 0
        sample_reason = ""
        for task in tasks:
            output = make(expected_total(task))
            v1 += verify_v1(task, output)[0]
            ok, reason = verify(task, output)
            v2 += ok
            sample_reason = sample_reason or reason
        rows.append((name, should_pass, v1, v2, sample_reason.split(":")[0]))
    return rows


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    print(f"Số lượt PASS trên {n} task (seed 0..{n - 1}). ⚠ = verifier chấm khác mong đợi.\n")
    print("| Ca thử | Nên | v1 PASS | v2 PASS | Mã lý do v2 |")
    print("| --- | --- | --: | --: | --- |")
    for name, should_pass, v1, v2, reason in run(n):
        def cell(count):
            wrong = (count != n) if should_pass else (count != 0)
            return f"{count}{' ⚠' if wrong else ''}"
        print(f"| {name} | {'PASS' if should_pass else 'FAIL'} | {cell(v1)} | {cell(v2)} | {reason} |")
