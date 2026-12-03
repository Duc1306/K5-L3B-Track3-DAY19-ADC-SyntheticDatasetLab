"""Sinh dataset: chạy N task (seed) x k lượt, ghi MỌI lượt (PASS, FAIL, lỗi gọi API) vào file jsonl.
Ví dụ: python generate.py --n 10 --k 3 --out data/pilot/nova-pro.jsonl      (chạy thử nhỏ, seed 0..9)
       python generate.py --n 60 --k 5 --seed-start 100                     (chạy lớn -> data/runs.jsonl)

Lượt gọi API lỗi được ghi với "call_error" và output=null; verifier KHÔNG chấm lượt đó
(filter_stats.py đếm riêng), để lỗi hạ tầng không bị tính thành model trả lời sai."""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bedrock_client import make_caller
from env import reset
from verifier import verify

sys.stdout.reconfigure(encoding="utf-8")
DEFAULT_MODEL = "apac.amazon.nova-pro-v1:0"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--n", type=int, default=60, help="số task (seed)")
    ap.add_argument("--k", type=int, default=5, help="số lượt mỗi task")
    ap.add_argument("--seed-start", type=int, default=0)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--max-tokens", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default="data/runs.jsonl")
    a = ap.parse_args()

    call = make_caller(a.model, a.temperature, a.max_tokens)
    jobs = [(reset(s), j) for s in range(a.seed_start, a.seed_start + a.n) for j in range(a.k)]

    def run(job):
        task, j = job
        res = call(task["prompt"])
        row = {"task_id": task["task_id"], "seed": task["seed"], "run": j, "model": a.model,
               "temperature": a.temperature, "max_tokens": a.max_tokens, "prompt": task["prompt"],
               "output": res["text"], "stop_reason": res["stop_reason"], "call_error": res["error"]}
        if res["error"]:
            row["passed"], row["reason"] = None, f"call_error: {res['error']}"
        else:
            row["passed"], row["reason"] = verify(task, res["text"])
        return row

    with ThreadPoolExecutor(a.workers) as ex:
        rows = list(ex.map(run, jobs))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    err = sum(r["call_error"] is not None for r in rows)
    p = sum(r["passed"] is True for r in rows)
    graded = len(rows) - err
    rate = f"{p / graded:.1%}" if graded else "n/a"
    print(f"model={a.model} N={a.n} k={a.k} -> {len(rows)} lượt, lỗi gọi API {err}, "
          f"PASS {p}/{graded} ({rate}) -> {a.out}")


if __name__ == "__main__":
    main()
