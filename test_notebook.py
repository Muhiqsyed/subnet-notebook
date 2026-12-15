import json
import subprocess
import sys
import unittest
from notebook import calculate


class NotebookTests(unittest.TestCase):
    def test_normalizes_host_and_calculates_range(self):
        result = calculate("192.0.2.130/26")
        self.assertEqual(result["network"], "192.0.2.128/26")
        self.assertEqual(result["broadcast"], "192.0.2.191")
        self.assertEqual(result["first_usable"], "192.0.2.129")
        self.assertEqual(result["usable"], 62)
        self.assertEqual(result["network_bits"], "11000000.00000000.00000010.10000000")

    def test_point_to_point_and_single_address(self):
        a, b = calculate("192.0.2.4/31"), calculate("192.0.2.4/32")
        self.assertEqual((a["usable"], a["last_usable"], a["broadcast"]), (2, "192.0.2.5", None))
        self.assertEqual((b["usable"], b["first_usable"], b["last_usable"]), (1, "192.0.2.4", "192.0.2.4"))

    def test_split(self):
        self.assertEqual(calculate("192.0.2.130/26", 28)["children"],
                         ["192.0.2.128/28", "192.0.2.144/28", "192.0.2.160/28", "192.0.2.176/28"])

    def test_rejects_bad_input(self):
        for address in ["wrong/26", "192.0.2.2", "192.0.2.2/33", "2001:db8::/64"]:
            with self.subTest(address=address), self.assertRaises(ValueError):
                calculate(address)
        with self.assertRaises(ValueError):
            calculate("192.0.2.0/24", 32)

    def test_cli_json_and_bad_input(self):
        cmd = [sys.executable, "notebook.py"]
        run = subprocess.run([*cmd, "192.0.2.130/26", "--json"], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout)["addresses"], 64)
        bad = subprocess.run([*cmd, "192.0.2.1/99"], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertIn("error:", bad.stderr)
        self.assertNotIn("Traceback", bad.stderr)
