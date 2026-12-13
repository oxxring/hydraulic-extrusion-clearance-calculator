import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from extrusion_clearance import ExtrusionInput, evaluate_extrusion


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
        self.assertTrue(res.ptfe_backup_ring_recommended)  # >= 15 MPa always advises backup check

    def test_high_temp_derates_allowable_gap(self):
        cold = evaluate_extrusion(ExtrusionInput(pressure_mpa=10.0, hardness_shore_a=70, radial_gap_mm=0.05, elevated_temp_c=25.0))
        hot = evaluate_extrusion(ExtrusionInput(pressure_mpa=10.0, hardness_shore_a=70, radial_gap_mm=0.05, elevated_temp_c=140.0))
        self.assertLess(hot.allowable_radial_gap_mm, cold.allowable_radial_gap_mm)
        self.assertTrue(any("TEMP_DERATE_APPLIED" in w for w in hot.warnings))


if __name__ == "__main__":
    unittest.main()
