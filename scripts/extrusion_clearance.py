#!/usr/bin/env python3
"""Backwards-compatible CLI wrapper for oxxring_extrusion_calc.calculator."""
from __future__ import annotations

import pathlib
import sys

_SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from oxxring_extrusion_calc.calculator import (  # noqa: E402, F401
    CLEARANCE_CURVES_MM,
    ExtrusionInput,
    ExtrusionResult,
    evaluate_extrusion,
    interpolate_max_gap,
    main,
)

if __name__ == "__main__":
    main()
