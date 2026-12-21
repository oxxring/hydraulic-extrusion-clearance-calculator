"""OXXRING ISO 3601-2 Hydraulic O-Ring Extrusion Clearance & PTFE Backup-Ring Calculator."""

from .calculator import (
    CLEARANCE_CURVES_MM,
    ExtrusionInput,
    ExtrusionResult,
    evaluate_extrusion,
    interpolate_max_gap,
)

__version__ = "1.1.0"
__all__ = [
    "__version__",
    "CLEARANCE_CURVES_MM",
    "ExtrusionInput",
    "ExtrusionResult",
    "evaluate_extrusion",
    "interpolate_max_gap",
]
