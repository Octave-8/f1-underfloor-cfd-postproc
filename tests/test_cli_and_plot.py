"""Tests d'intégration de la CLI et du tracé optionnel Matplotlib."""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from f1_underfloor.cli import main


class CliAndPlotTests(unittest.TestCase):
    def test_cli_analyze_json_output(self) -> None:
        demo_path = Path(__file__).resolve().parents[1] / "data_sample" / "ride_height_sweep_demo.csv"
        with tempfile.TemporaryDirectory() as tmp:
            json_out = Path(tmp) / "summary.json"
            exit_code = main(["analyze", str(demo_path), "--json", str(json_out)])
            self.assertEqual(exit_code, 0)
            payload = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertEqual(payload["peak_downforce_height_mm"], 20.0)
            self.assertIn(10.0, payload["stall_heights_mm"])

    @unittest.skipUnless(importlib.util.find_spec("matplotlib") is not None, "matplotlib non installé")
    def test_cli_analyze_with_plot(self) -> None:
        demo_path = Path(__file__).resolve().parents[1] / "data_sample" / "ride_height_sweep_demo.csv"
        with tempfile.TemporaryDirectory() as tmp:
            png_out = Path(tmp) / "sweep.png"
            exit_code = main(["analyze", str(demo_path), "--out", str(png_out)])
            self.assertEqual(exit_code, 0)
            self.assertTrue(png_out.is_file())
            self.assertGreater(png_out.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
