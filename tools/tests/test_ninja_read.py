"""Prueba del lector con datos de ejemplo generados en una carpeta temporal.
Ejecutar: python -I C:\\Users\\DAVID VIVAS\\Hokma\\tools\\tests\\test_ninja_read.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

READER = Path(__file__).resolve().parent.parent / "ninja_read.py"
HEADER = "time_utc_iso,open,high,low,close,volume\n"
TFS = ["1m", "5m", "15m", "1h", "4h", "1D"]


def iso(dt, ms=True):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond // 1000:03d}Z" if ms else dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def make_dir(tmp, written_age=0.0, event_age=0.0, bars=30, skip=()):
    now = datetime.now(timezone.utc)
    quote = {
        "schema": 1, "symbol": "NQ", "instrument": "NQ 12-26",
        "last": 21050.25, "bid": 21050.0, "ask": 21050.25,
        "last_trade_time_utc": iso(now), "last_event_utc": iso(now - timedelta(seconds=event_age)),
        "session_high": 21100.5, "session_low": 20980.0, "session_volume": 123456,
        "prior_close": 21010.75, "bar_time_convention": "bar_close", "seq": 7,
        "written_at_utc": iso(now - timedelta(seconds=written_age)),
    }
    (tmp / "NQ_quote.json").write_text(json.dumps(quote), encoding="utf-8")
    base = datetime(2026, 12, 1, 14, 0, tzinfo=timezone.utc)
    for tf in TFS:
        if tf in skip:
            continue
        lines = [HEADER]
        for i in range(bars):
            t = base + timedelta(minutes=i)
            p = 21000 + i * 0.25
            lines.append(f"{iso(t, False)},{p:.2f},{p + 1:.2f},{p - 1:.2f},{p + 0.25:.2f},{100 + i}\n")
        (tmp / f"NQ_{tf}.csv").write_text("".join(lines), encoding="utf-8")


def run(tmp, *args):
    proc = subprocess.run([sys.executable, "-I", str(READER), "--dir", str(tmp), *args],
                          capture_output=True, text=True, timeout=30)
    return proc.returncode, proc.stdout, proc.stderr


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def test_quote_fresh(self):
        make_dir(self.tmp)
        code, out, _ = run(self.tmp, "quote")
        self.assertEqual(code, 0)
        q = json.loads(out)
        self.assertEqual(q["instrument"], "NQ 12-26")
        self.assertLess(q["age_seconds"], 10)

    def test_bars_last_n_oldest_first(self):
        make_dir(self.tmp, bars=30)
        code, out, _ = run(self.tmp, "bars", "5m", "3")
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(lines[0], HEADER.strip())
        self.assertEqual(len(lines), 4)
        self.assertLess(lines[1].split(",")[0], lines[3].split(",")[0])
        self.assertEqual(lines[3].split(",")[5], "129")  # ultima barra

    def test_bars_json(self):
        make_dir(self.tmp)
        code, out, _ = run(self.tmp, "bars", "1D", "2", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)), 2)

    def test_bars_invalid_tf_rejected(self):
        make_dir(self.tmp)
        for bad in ("2m", "../x", "1d"):
            code, _, err = run(self.tmp, "bars", bad, "1")
            self.assertEqual(code, 2, bad)
            self.assertIn("invalida", err)

    def test_bars_invalid_n(self):
        make_dir(self.tmp)
        code, _, err = run(self.tmp, "bars", "1m", "0")
        self.assertEqual(code, 2)

    def test_status_ok(self):
        make_dir(self.tmp)
        code, out, _ = run(self.tmp, "status")
        self.assertEqual(code, 0, out)
        self.assertIn("OK quote", out)

    def test_status_stale_quote(self):
        make_dir(self.tmp, written_age=30, event_age=30)
        code, out, _ = run(self.tmp, "status")
        self.assertEqual(code, 1)
        self.assertIn("NinjaTrader cerrado", out)

    def test_status_feed_stopped_but_indicator_alive(self):
        make_dir(self.tmp, written_age=0.5, event_age=45)
        code, out, _ = run(self.tmp, "status")
        self.assertEqual(code, 1)
        self.assertIn("Feed parado", out)

    def test_status_missing_quote(self):
        code, out, _ = run(self.tmp, "status")
        self.assertEqual(code, 2)
        self.assertIn("ERROR quote", out)

    def test_status_missing_csv(self):
        make_dir(self.tmp, skip=("4h",))
        code, out, _ = run(self.tmp, "status")
        self.assertEqual(code, 2)
        self.assertIn("4h", out)

    def test_corrupt_quote(self):
        make_dir(self.tmp)
        (self.tmp / "NQ_quote.json").write_text("{\"last\": 1", encoding="utf-8")
        code, _, err = run(self.tmp, "quote")
        self.assertEqual(code, 2)
        self.assertIn("JSON", err)


if __name__ == "__main__":
    unittest.main(verbosity=2)
