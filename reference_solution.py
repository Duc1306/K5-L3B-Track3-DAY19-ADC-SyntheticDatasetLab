"""Lời giải tham chiếu: chứng minh mọi task đều giải được và verifier chấm đúng lời giải đúng.

Cố ý tính theo cách KHÁC verifier (cộng từng kWh một, VAT bằng Decimal) để hai cách
kiểm chéo nhau: nếu verifier tính sai, lời giải tham chiếu sẽ FAIL.

    python reference_solution.py           # seed 0..999
    python reference_solution.py 5000      # seed 0..4999
"""

import sys
from decimal import ROUND_HALF_UP, Decimal

from env import reset
from verifier import verify


def solve(task: dict) -> str:
    # Mốc trên của từng bậc: bậc i gồm kWh thứ (mốc i-1)+1 .. mốc i.
    upper_bounds = []
    acc = 0
    for limit, _ in task["tiers"]:
        acc = None if limit is None else acc + limit
        upper_bounds.append(acc)

    subtotal = 0
    for k in range(1, task["kwh"] + 1):
        tier = next(i for i, ub in enumerate(upper_bounds) if ub is None or k <= ub)
        subtotal += task["tiers"][tier][1]

    total = (Decimal(subtotal) * (1 + Decimal(str(task["vat"])))).quantize(
        Decimal(1), rounding=ROUND_HALF_UP
    )
    return f"Tiền điện chưa VAT: {subtotal} đồng\nANSWER: {total}"


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    failures = []
    for seed in range(n):
        task = reset(seed)
        ok, reason = verify(task, solve(task))
        if not ok:
            failures.append((seed, reason))
    print(f"reference PASS {n - len(failures)}/{n} (seed 0..{n - 1})")
    for seed, reason in failures[:10]:
        print(f"  seed {seed}: {reason}")
    sys.exit(1 if failures else 0)
