"""Environment: tính tiền điện sinh hoạt theo giá bậc thang.

Task một bước: model đọc `prompt`, trả lời một lần, verifier chấm câu trả lời.
Bảng giá là GIẢ ĐỊNH, sinh ngẫu nhiên theo seed, không phải giá điện hiện hành.

    python env.py 7      # in task của seed 7
"""

import random
import sys

TIER_SIZES = [50, 100, 150, 200]
VAT_CHOICES = [0, 0.08, 0.10]
LAST_TIER_SPAN = 300  # khoảng kWh khi số điện rơi vào bậc cuối (không giới hạn)


def reset(seed: int) -> dict:
    """Cùng seed -> cùng task."""
    rng = random.Random(seed)
    n_tiers = rng.randint(3, 6)

    tiers = []
    price = rng.randint(1500, 2000)
    for i in range(n_tiers):
        limit = None if i == n_tiers - 1 else rng.choice(TIER_SIZES)
        tiers.append([limit, price])
        price += rng.randint(50, 600)

    # Chọn bậc mà số điện rơi vào, để task có cả dễ (1 bậc) lẫn khó (nhiều bậc).
    target = rng.randrange(n_tiers)
    start = sum(limit for limit, _ in tiers[:target])
    size = tiers[target][0] or LAST_TIER_SPAN
    kwh = rng.randint(start + 1, start + size)

    vat = rng.choice(VAT_CHOICES)
    task = {"task_id": f"elec-{seed}", "seed": seed, "kwh": kwh, "tiers": tiers, "vat": vat}
    task["prompt"] = render_prompt(task)
    return task


def render_prompt(task: dict) -> str:
    lines = [
        "Tính tiền điện sinh hoạt tháng này theo giá bậc thang (bảng giá giả định).",
        f"Số điện tiêu thụ: {task['kwh']} kWh.",
        "Bảng giá:",
    ]
    start = 0
    for i, (limit, price) in enumerate(task["tiers"], 1):
        if limit is None:
            lines.append(f"- Bậc {i}: từ kWh thứ {start + 1} trở lên: {price} đồng/kWh")
        else:
            lines.append(f"- Bậc {i}: từ kWh thứ {start + 1} đến {start + limit}: {price} đồng/kWh")
            start += limit
    lines.append("Mỗi bậc chỉ tính phần kWh nằm trong bậc đó.")
    if task["vat"]:
        lines.append(
            f"Cộng thêm thuế VAT {round(task['vat'] * 100)}% trên tổng tiền điện, "
            "rồi làm tròn kết quả cuối cùng đến đồng (phần lẻ từ 0,5 trở lên làm tròn lên)."
        )
    else:
        lines.append("Không tính thuế VAT.")
    lines.append(
        "Có thể trình bày cách tính. Dòng cuối cùng phải có đúng dạng "
        "`ANSWER: <số tiền>`, trong đó số tiền là số nguyên đồng, chỉ gồm chữ số, "
        "không dấu chấm, không dấu phẩy, không đơn vị."
    )
    return "\n".join(lines)


if __name__ == "__main__":
    print(reset(int(sys.argv[1]) if len(sys.argv) > 1 else 0)["prompt"])
