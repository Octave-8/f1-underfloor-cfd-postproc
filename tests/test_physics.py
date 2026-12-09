"""Tests unitaires des calculs physiques et de la détection de décrochage."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from f1_underfloor.models import SimulationCase
from f1_underfloor.physics import (
    analyze_ride_height_sweep,
    compute_aero_metrics,
    dynamic_pressure,
)


class PhysicsTests(unittest.TestCase):
    def test_dynamic_pressure_and_coefficients(self) -> None:
        q = dynamic_pressure(1.225, 70.0)
        self.assertAlmostEqual(q, 3001.25, places=6)

        case = SimulationCase(
            case_name="nominal",
            ride_height_mm=20.0,
            velocity_ms=70.0,
            density_kg_m3=1.225,
            ref_area_m2=1.5,
            downforce_n=9003.75,
            drag_n=3001.25,
        )
        metrics = compute_aero_metrics(case)
        self.assertAlmostEqual(metrics.cz, 2.0, places=6)
        self.assertAlmostEqual(metrics.cx, 2.0 / 3.0, places=6)
        self.assertAlmostEqual(metrics.efficiency, 3.0, places=6)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            dynamic_pressure(0.0, 50.0)
        with self.assertRaises(ValueError):
            dynamic_pressure(1.225, -10.0)

        bad_case = SimulationCase("bad", 20.0, 50.0, 1.225, 0.0, 1000.0, 200.0)
        with self.assertRaises(ValueError):
            compute_aero_metrics(bad_case)

    def test_sweep_identifies_peak_and_stall_zone(self) -> None:
        cases = [
            SimulationCase("h30", 30.0, 70.0, 1.225, 1.5, 9000.0, 2200.0),
            SimulationCase("h10", 10.0, 70.0, 1.225, 1.5, 7500.0, 2600.0),
            SimulationCase("h20", 20.0, 70.0, 1.225, 1.5, 12000.0, 2400.0),
        ]
        analysis = analyze_ride_height_sweep(cases)
        self.assertEqual(analysis.peak_downforce_height_mm, 20.0)
        self.assertEqual(analysis.stall_heights_mm, (10.0,))
        self.assertTrue(analysis.points[0].stall_suspected)
        self.assertFalse(analysis.points[1].stall_suspected)

    def test_duplicate_ride_height_rejected(self) -> None:
        cases = [
            SimulationCase("a", 20.0, 70.0, 1.225, 1.5, 10000.0, 2200.0),
            SimulationCase("b", 20.0, 70.0, 1.225, 1.5, 10100.0, 2200.0),
        ]
        with self.assertRaises(ValueError):
            analyze_ride_height_sweep(cases)


if __name__ == "__main__":
    unittest.main()
