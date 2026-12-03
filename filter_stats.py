"""Chấm lại các lượt đã sinh bằng verifier hiện hành, tách kept/rejected, ghi thống kê. Không gọi model.

    python filter_stats.py                                  # data/runs.jsonl -> kept/rejected/stats.json
    python filter_stats.py --compare data/pilot/*.jsonl     # bảng so sánh model -> data/pilot/compare.json

Mọi con số trong README đều lấy từ hai lệnh trên.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from env import reset
from verifier import expected_total, verify

sys.stdout.reconfigure(encoding="utf-8")

# Đọc "nới tay" chỉ để ĐO số mẫu đúng giá trị nhưng sai định dạng; KHÔNG dùng để giữ mẫu.
# Nhận "ANSWER:" ở bất kỳ đâu trong dòng (kể cả **ANSWER: 123**, \[ ANSWER: 123 \]), lấy lần xuất hiện cuối.
LENIENT = re.compile(r"ANSWER\s*:\s*\**\s*([0-9]+)", re.IGNORECASE | re.ASCII)
NEAR_MISS = 5  # đồng


def reason_key(r):  # "<mã>: <chi tiết>" -> mã
    return r.split(":", 1)[0].strip()


def is_call_error(r):  # trường mới "call_error"; file cũ ghi lỗi vào output dạng "[CALL_ERROR] ..."
    return bool(r.get("call_error")) or (r.get("output") or "").startswith("[CALL_ERROR]")


def lenient_correct(task, output):
    m = LENIENT.findall(output or "")
    return bool(m) and int(m[-1]) == expected_total(task)


def kwh_tier(task):  # số kWh rơi vào bậc thứ mấy (1-based) = số bậc model phải tính
    left = task["kwh"]
    for i, (limit, _) in enumerate(task["tiers"], 1):
        if limit is None or left <= limit:
            return i
        left -= limit


def rate(p, n):
    return {"pass": p, "n": n, "pass_rate": round(p / n, 4) if n else None}


def grade(rows):
    """Chấm lại từng lượt. Trả về (graded_rows, call_error_rows)."""
    graded, errors = [], []
    for r in rows:
        if is_call_error(r):
            errors.append(r)
            continue
        task = reset(r["seed"])
        r["passed"], r["reason"] = verify(task, r["output"])  # chấm lại, không tin cờ cũ
        graded.append((r, task))
    return graded, errors


def build_stats(rows):
    graded, errors = grade(rows)
    kept = [r for r, _ in graded if r["passed"]]
    rejected = [(r, t) for r, t in graded if not r["passed"]]
    reasons = Counter(reason_key(r["reason"]) for r, _ in rejected)

    by_task = defaultdict(list)
    for r, _ in graded:
        by_task[r["task_id"]].append(r["passed"])
    nt = len(by_task)
    mixed = sum(1 for v in by_task.values() if any(v) and not all(v))

    # Mẫu bị loại vì định dạng nhưng giá trị đúng (đọc nới tay), và mẫu sai giá trị chỉ lệch ít.
    fmt_rejected = [(r, t) for r, t in rejected if reason_key(r["reason"]) != "wrong_value"]
    fmt_but_correct = Counter(reason_key(r["reason"]) for r, t in fmt_rejected if lenient_correct(t, r["output"]))
    bold = sum(1 for r, _ in rejected if reason_key(r["reason"]) == "no_answer" and "**ANSWER" in r["output"].upper())
    near = 0
    for r, _ in rejected:
        m = re.match(r"wrong_value: (\d+) != (\d+)", r["reason"])
        if m and abs(int(m[1]) - int(m[2])) <= NEAR_MISS:
            near += 1
    lenient_pass = len(kept) + sum(fmt_but_correct.values())

    # Pass rate theo độ khó.
    def breakdown(key):
        acc = defaultdict(lambda: [0, 0])
        for r, t in graded:
            acc[key(t)][0] += r["passed"]
            acc[key(t)][1] += 1
        return {str(k): rate(*acc[k]) for k in sorted(acc)}

    kept_per_task = Counter(r["task_id"] for r in kept)
    n = len(graded)
    return {
        "models": sorted({r["model"] for r in rows}),
        "n_tasks": nt,
        "runs_per_task": sorted({len(v) for v in by_task.values()}),
        "n_generated": len(rows),
        "n_call_error": len(errors),
        "call_errors": dict(Counter(r.get("call_error") or "legacy" for r in errors)),
        "n_graded": n,
        "n_kept": len(kept),
        "n_rejected": len(rejected),
        "pass_rate": round(len(kept) / n, 4) if n else None,
        "rejected_by_reason": dict(reasons.most_common()),
        "tasks_mixed_pass_fail": mixed,
        "tasks_all_pass": sum(1 for v in by_task.values() if all(v)),
        "tasks_all_fail": sum(1 for v in by_task.values() if not any(v)),
        "mixed_task_ratio": round(mixed / nt, 4) if nt else None,
        "format_analysis": {
            "rejected_format_but_value_correct": dict(fmt_but_correct),
            "no_answer_with_bold_markdown": bold,
            f"wrong_value_off_by_le_{NEAR_MISS}_dong": near,
            "lenient_pass": lenient_pass,
            "lenient_pass_rate": round(lenient_pass / n, 4) if n else None,
        },
        "truncated_max_tokens": (sum(1 for r, _ in graded if r.get("stop_reason") == "max_tokens")
                                 if any("stop_reason" in r for r, _ in graded) else "không ghi (file cũ)"),
        "pass_rate_by_kwh_tier": breakdown(kwh_tier),
        "pass_rate_by_n_tiers": breakdown(lambda t: len(t["tiers"])),
        "pass_rate_by_vat": breakdown(lambda t: t["vat"]),
        "kept_per_task_hist": dict(sorted(Counter(kept_per_task.get(t, 0) for t in by_task).items())),
    }, kept, [r for r, _ in rejected]  # lượt lỗi gọi API chỉ nằm trong runs.jsonl, không vào rejected


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="data/runs.jsonl")
    ap.add_argument("--outdir", default="data")
    ap.add_argument("--compare", nargs="+", metavar="FILE", help="so sánh nhiều file pilot, không ghi kept/rejected")
    a = ap.parse_args()

    if a.compare:
        out = {}
        print("| File | Model | Lượt | Lỗi gọi API | PASS | Pass rate | Pass rate nới định dạng |")
        print("|---|---|--:|--:|--:|--:|--:|")
        for f in sorted(a.compare):
            rows = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
            s, _, _ = build_stats(rows)
            out[Path(f).name] = s
            pr = "n/a" if s["pass_rate"] is None else f"{s['pass_rate']:.1%}"
            lr = "n/a" if s["n_graded"] == 0 else f"{s['format_analysis']['lenient_pass_rate']:.1%}"
            print(f"| {Path(f).name} | {', '.join(s['models'])} | {s['n_generated']} | {s['n_call_error']} "
                  f"{s['call_errors'] or ''} | {s['n_kept']}/{s['n_graded']} | {pr} | {lr} |")
        dest = Path(a.compare[0]).parent / "compare.json"
        json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"-> {dest}")
        return

    rows = [json.loads(l) for l in open(a.runs, encoding="utf-8") if l.strip()]
    stats, kept, rejected = build_stats(rows)
    for name, data in (("kept", kept), ("rejected", rejected)):
        with open(f"{a.outdir}/{name}.jsonl", "w", encoding="utf-8") as f:
            for r in data:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    json.dump(stats, open(f"{a.outdir}/stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
