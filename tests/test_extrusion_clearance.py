import json
import pathlib
import re
import subprocess
import sys
import unittest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
for _p in (_ROOT / "src", _ROOT / "scripts"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from oxxring_extrusion_calc import ExtrusionInput, evaluate_extrusion, interpolate_max_gap  # noqa: E402

FORBIDDEN_TM = re.compile(r"\b(viton|kalrez|buna-?n|teflon|aflas|dupont|chemours)\b", re.I)


class TestExtrusionClearance(unittest.TestCase):
    def test_70a_safe_moderate_pressure(self):
        res = evaluate_extrusion(
            ExtrusionInput(pressure_mpa=7.0, hardness_shore_a=70, radial_gap_mm=0.08)
        )
        self.assertEqual(res.status, "SCREENING_OK")
        self.assertFalse(res.ptfe_backup_ring_recommended)
        self.assertGreater(res.allowable_radial_gap_mm, 0.08)

    def test_eccentric_worst_case_triggers_backup_on_70a(self):
        res = evaluate_extrusion(
            ExtrusionInput(
                pressure_mpa=14.0,
                hardness_shore_a=70,
                bore_max_mm=50.10,
                piston_or_rod_min_mm=49.95,
                eccentric_worst_case=True,
                pressure_pulsing=True,
            )
        )
        self.assertEqual(res.status, "EXTRUSION_RISK")
        self.assertTrue(res.ptfe_backup_ring_recommended)
        self.assertTrue(res.dual_backup_for_bi_directional)
        self.assertEqual(res.recommended_next_hardness, 90)

    def test_90a_passes_same_gap_at_21_mpa(self):
        res = evaluate_extrusion(
            ExtrusionInput(pressure_mpa=21.0, hardness_shore_a=90, radial_gap_mm=0.09)
        )
        self.assertEqual(res.status, "SCREENING_OK")
        self.assertTrue(res.ptfe_backup_ring_recommended)

    def test_high_temp_derates_allowable_gap(self):
        cold = evaluate_extrusion(ExtrusionInput(pressure_mpa=10.0, hardness_shore_a=70, radial_gap_mm=0.05, elevated_temp_c=25.0))
        hot = evaluate_extrusion(ExtrusionInput(pressure_mpa=10.0, hardness_shore_a=70, radial_gap_mm=0.05, elevated_temp_c=140.0))
        self.assertLess(hot.allowable_radial_gap_mm, cold.allowable_radial_gap_mm)
        self.assertTrue(any("TEMP_DERATE_APPLIED" in w for w in hot.warnings))

    def test_concentric_vs_eccentric_gap_halving(self):
        ecc = evaluate_extrusion(ExtrusionInput(pressure_mpa=7.0, hardness_shore_a=70, bore_max_mm=50.16, piston_or_rod_min_mm=50.00, eccentric_worst_case=True))
        con = evaluate_extrusion(ExtrusionInput(pressure_mpa=7.0, hardness_shore_a=70, bore_max_mm=50.16, piston_or_rod_min_mm=50.00, eccentric_worst_case=False))
        self.assertAlmostEqual(ecc.effective_radial_gap_mm, 0.16, places=4)
        self.assertAlmostEqual(con.effective_radial_gap_mm, 0.08, places=4)
        self.assertEqual(ecc.status, "EXTRUSION_RISK")
        self.assertEqual(con.status, "SCREENING_OK")

    def test_over_curve_pressure_requires_backup(self):
        self.assertEqual(interpolate_max_gap(90, 40.0), 0.0)
        res = evaluate_extrusion(ExtrusionInput(pressure_mpa=40.0, hardness_shore_a=90, radial_gap_mm=0.02))
        self.assertEqual(res.status, "EXTRUSION_RISK")
        self.assertTrue(res.ptfe_backup_ring_recommended)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            evaluate_extrusion(ExtrusionInput(pressure_mpa=-1.0, hardness_shore_a=70, radial_gap_mm=0.05))
        with self.assertRaises(ValueError):
            evaluate_extrusion(ExtrusionInput(pressure_mpa=10.0, hardness_shore_a=65, radial_gap_mm=0.05))
        with self.assertRaises(ValueError):
            evaluate_extrusion(ExtrusionInput(pressure_mpa=10.0, hardness_shore_a=70, bore_max_mm=49.9, piston_or_rod_min_mm=50.0))

    def test_cli_psi_and_zero_trademarks(self):
        out = subprocess.check_output(
            [sys.executable, str(_ROOT / "scripts" / "extrusion_clearance.py"), "--pressure-psi", "3000", "--hardness", "90", "--radial-gap", "0.08"],
            text=True,
        )
        parsed = json.loads(out)
        self.assertAlmostEqual(parsed["pressure_mpa"], 20.68, places=1)
        self.assertEqual(parsed["status"], "SCREENING_OK")
        for p in _ROOT.rglob("*"):
            if p.resolve() == pathlib.Path(__file__).resolve() or ".git" in p.parts:
                continue
            if p.is_file() and p.suffix in {".py", ".md", ".cff", ".toml", ".json"}:
                content = p.read_text(encoding="utf-8", errors="ignore")
                self.assertEqual(FORBIDDEN_TM.findall(content), [], f"Trademark leak in {p}")


if __name__ == "__main__":
    unittest.main()
