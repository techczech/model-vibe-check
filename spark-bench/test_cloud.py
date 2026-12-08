"""Regression coverage for the cloud wire protocol and benchmark provenance."""
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from cloud import Budget, BudgetExceeded, unpack_response, request_body


class CloudTest(unittest.TestCase):
    def test_responses_uses_exact_history_and_default_reasoning(self):
        messages = [{"role": "user", "content": "První věta.\n "},
                    {"role": "assistant", "content": "Odpověď."},
                    {"role": "user", "content": "Druhá věta."}]
        body = request_body({"tag": "o3-pro", "api": "responses", "provider": "openai"}, messages)
        self.assertEqual(body["input"], messages)
        self.assertNotIn("reasoning", body)
        self.assertFalse(body["store"])
        result = unpack_response("responses", {
            "status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"},
            "output": [{"type": "reasoning"}, {"type": "message", "content": [
                {"type": "output_text", "text": "Chained answer"}]}],
            "usage": {"input_tokens": 20, "output_tokens": 110,
                      "output_tokens_details": {"reasoning_tokens": 100}},
        })
        self.assertEqual(result["answer"], "Chained answer")
        self.assertEqual(result["reasoning_tokens"], 100)
        self.assertEqual(result["done_reason"], "length")

    def test_openrouter_preserves_reported_cost_and_omits_reasoning(self):
        body = request_body({"tag": "meta/ember", "provider": "openrouter"}, [])
        self.assertNotIn("reasoning", body)
        result = unpack_response("chat", {
            "choices": [{"finish_reason": "stop", "message": {
                "content": "Answer", "reasoning": "Trace"}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 22,
                      "completion_tokens_details": {"reasoning_tokens": 17}, "cost": 0.0001},
        })
        self.assertEqual(result["thinking"], "Trace")
        self.assertEqual(result["usage"]["cost"], 0.0001)


    def test_budget_keeps_uncertain_attempts_reserved_across_a_resume(self):
        with TemporaryDirectory(dir=Path(__file__).parent) as folder:
            budget = Budget(folder, Decimal("2"))
            record = {}
            attempt = budget.start("fixture", record, Decimal("1.25"))
            with self.assertRaises(BudgetExceeded):
                Budget(folder, Decimal("2")).start("second", {}, Decimal("0.80"))
            budget.finish(attempt, record, Decimal("1.25"), Decimal("0.10"))
            resumed = Budget(folder, Decimal("2"))
            self.assertEqual(resumed.total, Decimal("0.10"))
            resumed.start("second", {}, Decimal("1.90"))
            self.assertEqual(resumed.total, Decimal("2.00"))


if __name__ == "__main__":
    unittest.main()
