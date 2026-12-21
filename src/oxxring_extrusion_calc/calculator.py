#!/usr/bin/env python3
"""First-pass ISO 3601-2 hydraulic O-ring extrusion clearance & backup-ring screener.

Zero-dependency Python 3 library and CLI helping fluid-power engineers screen:
- Diametral vs. radial extrusion clearance gap from bore/rod tolerances & eccentricity
- System pressure (MPa or psi) + elastomer Shore A hardness (70A / 80A / 90A) safe envelope
- Whether a PTFE anti-extrusion backup ring (single or dual) is recommended
- Conservative safety flags (not a substitute for ISO 3601-2 / ASTM qualification tests)

Reference: https://oxxring.com/pages/o-ring-groove-design-calculator
License: MIT
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Optional

__version__ = "1.1.0"

# Conservative zero-backup-ring single-side radial extrusion limits (mm) across static/slow pulse
# Interpolated from conservative industrial elastomer curves (pressure MPa -> max radial gap mm)
CLEARANCE_CURVES_MM: dict[int, tuple[tuple[float, float], ...]] = {
    70: (
        (0.0, 0.25),
        (3.5, 0.20),
        (7.0, 0.14),
        (10.0, 0.10),
        (14.0, 0.05),
        (17.5, 0.025),
    ),
    80: (
        (0.0, 0.28),
        (5.0, 0.23),
        (10.0, 0.16),
        (15.0, 0.10),
        (20.0, 0.06),
        (24.0, 0.03),
    ),
    90: (
        (0.0, 0.30),
        (7.0, 0.25),
        (14.0, 0.18),
        (21.0, 0.13),
        (28.0, 0.08),
        (35.0, 0.04),
    ),
}


@dataclass(frozen=True)
class ExtrusionInput:
    pressure_mpa: float
    hardness_shore_a: int = 70
    bore_max_mm: float = 0.0
    piston_or_rod_min_mm: float = 0.0
    radial_gap_mm: Optional[float] = None
    eccentric_worst_case: bool = True
    pressure_pulsing: bool = False
    elevated_temp_c: float = 25.0


@dataclass(frozen=True)
class ExtrusionResult:
    pressure_mpa: float
    pressure_psi: float
    hardness_shore_a: int
    nominal_diametral_gap_mm: Optional[float]
    effective_radial_gap_mm: float
    allowable_radial_gap_mm: float
    utilization_ratio: float
    ptfe_backup_ring_recommended: bool
    dual_backup_for_bi_directional: bool
    recommended_next_hardness: Optional[int]
    warnings: list[str]
    status: str


def interpolate_max_gap(hardness: int, pressure_mpa: float) -> float:
    if hardness not in CLEARANCE_CURVES_MM:
        raise ValueError(f"Unsupported Shore A hardness {hardness}; choose 70, 80, or 90.")
    pts = CLEARANCE_CURVES_MM[hardness]
    if pressure_mpa <= pts[0][0]:
        return pts[0][1]
    if pressure_mpa >= pts[-1][0]:
        return 0.0
    for (p0, g0), (p1, g1) in zip(pts, pts[1:]):
        if p0 <= pressure_mpa <= p1:
            t = (pressure_mpa - p0) / (p1 - p0)
            return g0 + t * (g1 - g0)
    return 0.0


def evaluate_extrusion(inp: ExtrusionInput) -> ExtrusionResult:
    if inp.pressure_mpa < 0:
        raise ValueError("pressure_mpa must be non-negative.")

    nom_diametral: Optional[float] = None
    if inp.radial_gap_mm is not None:
        if inp.radial_gap_mm < 0:
            raise ValueError("radial_gap_mm must be non-negative.")
        base_radial = inp.radial_gap_mm
    else:
        if inp.bore_max_mm <= 0 or inp.piston_or_rod_min_mm <= 0:
            raise ValueError("Provide radial_gap_mm or positive bore_max_mm and piston_or_rod_min_mm.")
        nom_diametral = inp.bore_max_mm - inp.piston_or_rod_min_mm
        if nom_diametral < 0:
            raise ValueError("bore_max_mm must exceed piston_or_rod_min_mm.")
        # Worst-case side loading places the full diametral gap on one side of the groove.
        base_radial = nom_diametral if inp.eccentric_worst_case else nom_diametral / 2.0

    # Conservative derating for cyclic pressure spikes or elevated temperature (>100 C)
    derate = 1.0
    if inp.pressure_pulsing:
        derate *= 0.80
    if inp.elevated_temp_c > 100.0:
        derate *= 0.85

    allowable = round(interpolate_max_gap(inp.hardness_shore_a, inp.pressure_mpa) * derate, 4)
    ratio = round(base_radial / allowable, 2) if allowable > 0 else 999.0

    warnings: list[str] = []
    if allowable == 0.0 or base_radial > allowable:
        warnings.append(
            f"EXTRUSION_RISK: effective radial gap {base_radial:.3f} mm exceeds conservative "
            f"{inp.hardness_shore_a}A limit ({allowable:.3f} mm) at {inp.pressure_mpa:.1f} MPa."
        )
    elif ratio >= 0.80:
        warnings.append(
            f"TIGHT_GAP_MARGIN: gap ratio {ratio:.2f}x leaves <20% tolerance margin before extrusion."
        )

    if inp.elevated_temp_c > 100.0:
        warnings.append(
            f"TEMP_DERATE_APPLIED: {inp.elevated_temp_c:.0f} C lowers elastomer modulus; verify compound C-set."
        )

    need_backup = (allowable == 0.0) or (base_radial > allowable) or (inp.pressure_mpa >= 15.0)
    next_hard = 90 if (need_backup and inp.hardness_shore_a < 90) else None
    status = (
        "EXTRUSION_RISK"
        if (allowable == 0.0 or base_radial > allowable)
        else ("CAUTION_TIGHT_GAP" if warnings else "SCREENING_OK")
    )

    return ExtrusionResult(
        pressure_mpa=round(inp.pressure_mpa, 2),
        pressure_psi=round(inp.pressure_mpa * 145.0377, 1),
        hardness_shore_a=inp.hardness_shore_a,
        nominal_diametral_gap_mm=round(nom_diametral, 4) if nom_diametral is not None else None,
        effective_radial_gap_mm=round(base_radial, 4),
        allowable_radial_gap_mm=allowable,
        utilization_ratio=ratio,
        ptfe_backup_ring_recommended=need_backup,
        dual_backup_for_bi_directional=need_backup and inp.pressure_pulsing,
        recommended_next_hardness=next_hard,
        warnings=warnings,
        status=status,
    )


def main(argv: Optional[list[str]] = None) -> None:
    p = argparse.ArgumentParser(
        prog="oxxring-extrusion-calc",
        description="ISO 3601-2 O-Ring Hydraulic Extrusion Clearance & PTFE Backup-Ring Calculator",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    grp = p.add_mutually_exclusive_group(required=True)
    grp.add_argument("--pressure-mpa", type=float, help="System operating pressure in MPa")
    grp.add_argument("--pressure-psi", type=float, help="System operating pressure in psi (converted to MPa)")
    p.add_argument("--hardness", type=int, default=70, choices=[70, 80, 90], help="Elastomer Shore A hardness")
    p.add_argument("--bore-max", type=float, default=0.0, help="Maximum housing bore or cylinder ID (mm)")
    p.add_argument("--piston-min", type=float, default=0.0, help="Minimum piston OD or rod OD (mm)")
    p.add_argument("--radial-gap", type=float, default=None, help="Direct radial extrusion gap override (mm)")
    p.add_argument("--concentric", action="store_true", help="Use concentric half-gap instead of worst-case eccentric gap")
    p.add_argument("--pulsing", action="store_true", help="Apply high-cycle pulsing derating and check dual backup need")
    p.add_argument("--temp-c", type=float, default=25.0, help="Service fluid temperature (C)")
    p.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output (default output format)")
    args = p.parse_args(argv)

    p_mpa = args.pressure_mpa if args.pressure_mpa is not None else (args.pressure_psi / 145.0377)
    res = evaluate_extrusion(
        ExtrusionInput(
            pressure_mpa=p_mpa,
            hardness_shore_a=args.hardness,
            bore_max_mm=args.bore_max,
            piston_or_rod_min_mm=args.piston_min,
            radial_gap_mm=args.radial_gap,
            eccentric_worst_case=not args.concentric,
            pressure_pulsing=args.pulsing,
            elevated_temp_c=args.temp_c,
        )
    )
    print(json.dumps(asdict(res), indent=2))


if __name__ == "__main__":
    main()
