import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from mcp_server import handle
from quote_checker import check_quote


class CheckerTests(unittest.TestCase):
    def test_flags_and_fx_cost(self):
        report = check_quote({"annual_salary_usd": 70000, "fx_markup_percent": 2, "deposit_months": 2, "setup_fee_usd": 0})
        status = {line["term"]: line["status"] for line in report["terms"]}
        self.assertEqual(status["Deposit"], "question")
        self.assertEqual(status["Setup fee"], "ok")
        self.assertEqual(status["Exit fee"], "missing")
        self.assertEqual(report["annual_fx_cost_usd"], 1400)

    def test_rejects_bad_input(self):
        for bad in ({"deposit_months": -1}, {"deposit_months": "2"}, {"deposit": 1}, []):
            with self.assertRaises(ValueError):
                check_quote(bad)

    def test_mcp_call(self):
        reply = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "check_eor_quote", "arguments": {"notice_days": 90}}})
        self.assertFalse(reply["result"]["isError"])
        self.assertIn("Notice period", reply["result"]["content"][0]["text"])
        self.assertIsNone(handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))


if __name__ == "__main__":
    unittest.main()
