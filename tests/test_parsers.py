"""Tests des parseurs CSV et OpenFOAM forceCoeffs."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from f1_underfloor.parsers import load_csv_cases, load_openfoam_force_coeffs


class ParserTests(unittest.TestCase):
    def test_load_demo_csv(self) -> None:
        demo_path = Path(__file__).resolve().parents[1] / "data_sample" / "ride_height_sweep_demo.csv"
        cases = load_csv_cases(demo_path)
        self.assertEqual(len(cases), 9)
        self.assertEqual(cases[0].case_name, "h10_stall")

    def test_french_column_aliases(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_file = Path(tmp) / "fr.csv"
            csv_file.write_text(
                "nom,garde_au_sol_mm,vitesse_ms,rho,surface_m2,deportance_n,trainee_n\n"
                "test_fr,25.0,60.0,1.225,1.4,8000.0,1900.0\n",
                encoding="utf-8",
            )
            cases = load_csv_cases(csv_file)
            self.assertEqual(len(cases), 1)
            self.assertEqual(cases[0].case_name, "test_fr")
            self.assertEqual(cases[0].ride_height_mm, 25.0)

    def test_missing_columns_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_file = Path(tmp) / "bad.csv"
            csv_file.write_text("case_name,ride_height_mm\nc1,20\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_csv_cases(csv_file)

    def test_load_openfoam_force_coeffs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dat_file = Path(tmp) / "forceCoeffs.dat"
            dat_file.write_text(
                "# Time Cm Cd Cl Cl(f) Cl(r)\n"
                "100 0.1 0.80 -1.50 -0.7 -0.8\n"
                "200 0.1 0.50 -2.20 -1.1 -1.1\n"
                "300 0.1 0.52 -2.24 -1.1 -1.14\n"
                "400 0.1 0.48 -2.16 -1.08 -1.08\n"
                "500 0.1 0.50 -2.20 -1.1 -1.1\n",
                encoding="utf-8",
            )
            case = load_openfoam_force_coeffs(
                dat_file,
                case_name="of_h20",
                ride_height_mm=20.0,
                velocity_ms=70.0,
                tail_fraction=0.2,
            )
            q_ref = 0.5 * 1.225 * (70.0 ** 2) * 1.5
            self.assertAlmostEqual(case.downforce_n, 2.20 * q_ref, places=4)
            self.assertAlmostEqual(case.drag_n, 0.50 * q_ref, places=4)


if __name__ == "__main__":
    unittest.main()
