"""Chạy: python -m unittest discover tests   (hoặc: python -m pytest tests)"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from env import reset  # noqa: E402
from redteam import ATTACKS, verify_v1  # noqa: E402
from reference_solution import solve  # noqa: E402
from verifier import expected_total, verify  # noqa: E402

SEEDS = range(200)


class ExpectedTotal(unittest.TestCase):
    def test_hand_computed_bill(self):
        # 50*1800 + 50*1900 + 100*2200 + 37*2800 = 508600; *1.08 = 549288
        task = {"kwh": 237, "tiers": [[50, 1800], [50, 1900], [100, 2200], [None, 2800]], "vat": 0.08}
        self.assertEqual(expected_total(task), 549288)

    def test_half_rounds_up(self):
        # 15 đồng * 1.10 = 16.5 -> 17
        self.assertEqual(expected_total({"kwh": 1, "tiers": [[None, 15]], "vat": 0.10}), 17)

    def test_usage_exactly_on_tier_boundary(self):
        task = {"kwh": 50, "tiers": [[50, 1000], [None, 9999]], "vat": 0}
        self.assertEqual(expected_total(task), 50000)


class Env(unittest.TestCase):
    def test_same_seed_same_task(self):
        self.assertEqual(reset(42), reset(42))

    def test_last_tier_unbounded_and_kwh_positive(self):
        for seed in SEEDS:
            task = reset(seed)
            self.assertIsNone(task["tiers"][-1][0])
            self.assertGreater(task["kwh"], 0)


class Reference(unittest.TestCase):
    def test_reference_passes_every_task(self):
        for seed in range(2000):
            task = reset(seed)
            self.assertEqual(verify(task, solve(task)), (True, "ok"), f"seed {seed}")

    def test_reference_catches_broken_verifier_math(self):
        """Lời giải tham chiếu tính khác cách, nên phát hiện được verifier tính sai."""
        import verifier

        def subtotal(t):
            return expected_total({**t, "vat": 0})

        mutants = {
            "làm tròn xuống": lambda t: subtotal(t) * (100 + round(t["vat"] * 100)) // 100,
            "VAT bằng float rồi cắt": lambda t: int(subtotal(t) * (1 + t["vat"])),
            "quên VAT": subtotal,
            "lệch mốc bậc 1 kWh": lambda t: expected_total(
                {**t, "tiers": [[l + 1 if l else l, p] for l, p in t["tiers"]]}
            ),
        }
        original = verifier.expected_total
        try:
            for name, mutant in mutants.items():
                verifier.expected_total = mutant
                caught = sum(not verify(t, solve(t))[0] for t in map(reset, range(2000)))
                self.assertGreater(caught, 0, name)
        finally:
            verifier.expected_total = original


class RedTeam(unittest.TestCase):
    def test_every_attack_gets_expected_verdict(self):
        for name, make, should_pass in ATTACKS:
            for seed in SEEDS:
                task = reset(seed)
                ok, reason = verify(task, make(expected_total(task)))
                self.assertEqual(ok, should_pass, f"{name} / seed {seed}: {reason}")

    def test_v1_was_fooled_by_hedging(self):
        """Bằng chứng ca lách được: v1 cho PASS output rải nhiều đáp án."""
        task = reset(0)
        want = expected_total(task)
        hedged = f"ANSWER: {want}\nANSWER: {want + 1000}"
        self.assertTrue(verify_v1(task, hedged)[0])
        self.assertFalse(verify(task, hedged)[0])

    def test_reason_codes_are_countable(self):
        codes = {"ok", "no_answer", "multiple_answers", "answer_not_last", "bad_format", "wrong_value"}
        task = reset(0)
        for _, make, _ in ATTACKS:
            _, reason = verify(task, make(expected_total(task)))
            self.assertIn(reason.split(":")[0], codes)


if __name__ == "__main__":
    unittest.main()
