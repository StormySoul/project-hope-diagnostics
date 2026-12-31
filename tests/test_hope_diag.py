import contextlib
import hashlib
import io
from pathlib import Path
import tempfile
import unittest

import hope_diag as h

EX = Path(__file__).resolve().parents[1] / "examples"

class DiagnosticsTests(unittest.TestCase):
    def temp(self, content):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = Path(tmp.name) / "input"
        p.write_text(content, encoding="utf-8")
        return p

    def test_memory_example(self):
        d = h.memory(EX / "meminfo.txt", EX / "psi-memory.txt")
        self.assertEqual(d["swap_used_kib"], 1500000)
        self.assertAlmostEqual(d["available_percent"], 31.667)
        self.assertEqual(d["psi"]["some"]["total_us"], 120000)

    def test_missing_is_unknown(self):
        d = h.memory(self.temp("MemTotal: 100 kB\n"))
        self.assertIsNone(d["available_percent"])
        self.assertIsNone(d["psi"])
        self.assertIn("SwapTotal", d["missing_fields"])

    def test_invalid_memory(self):
        for sample in ("MemTotal: 0 kB\n", "MemTotal: 20 kB\nMemAvailable: 30 kB\n",
                       "SwapTotal: 10 kB\nSwapFree: 20 kB\n", "MemTotal: 20 MB\n",
                       "MemTotal: 20 kB\nMemTotal: 20 kB\n"):
            with self.subTest(sample=sample), self.assertRaises(ValueError):
                h.memory(self.temp(sample))

    def test_invalid_psi(self):
        with self.assertRaises(ValueError):
            h.memory(EX / "meminfo.txt", self.temp("some avg10=nan avg60=0 avg300=0 total=1\n"))

    def test_frame_summary(self):
        d = h.frames(EX / "frames.csv", 16.67)
        self.assertEqual(d["conditions"]["baseline"]["run_count"], 3)
        self.assertTrue(d["conditions"]["candidate"]["three_run_target_met"])
        self.assertEqual(d["candidate_minus_baseline"]["p95_ms"], -6)
        self.assertEqual(d["conditions"]["baseline"]["runs"]["01"]["over_budget_count"], 2)

    def test_budget_boundary(self):
        self.assertEqual(h.frame_metrics([10, 16, 20], 16)["over_budget_count"], 1)
        self.assertEqual(h.percentile_nearest_rank([1, 2, 3], 95), 3)

    def test_bad_frames(self):
        for duration in ("0", "-1", "nan", "inf", "bad"):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                h.frames(self.temp("condition,run_id,frame_duration_ms\nbaseline,1," + duration), 16)
        with self.assertRaises(ValueError):
            h.frames(EX / "frames.csv", 0)

    def test_single_run(self):
        d = h.frames(self.temp("condition,run_id,frame_duration_ms\nbaseline,1,12\n"), 16)
        self.assertFalse(d["conditions"]["baseline"]["three_run_target_met"])
        self.assertIsNone(d["candidate_minus_baseline"])

    def test_artifact(self):
        p = EX / "demo-artifact.txt"
        expected = hashlib.sha256(p.read_bytes()).hexdigest()
        self.assertEqual(h.artifact(p)["status"], "UNVERIFIED")
        self.assertEqual(h.artifact(p, expected, p.stat().st_size)["status"], "MATCH")
        self.assertEqual(h.artifact(p, "0" * 64)["status"], "MISMATCH")
        self.assertEqual(h.artifact(p, expected, 0)["status"], "MISMATCH")

    def test_invalid_hash(self):
        with self.assertRaises(ValueError):
            h.artifact(EX / "demo-artifact.txt", "not-a-digest")

    def test_cli_exit_codes(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(h.main(["artifact", str(EX / "demo-artifact.txt"), "--sha256", "0" * 64]), 1)
            self.assertEqual(h.main(["frames", str(EX / "frames.csv"), "--budget-ms", "nan"]), 2)
            self.assertEqual(h.main(["memory", str(EX / "meminfo.txt")]), 0)

if __name__ == "__main__":
    unittest.main()
