# OXXRING ISO 3601-2 Hydraulic O-Ring Extrusion Clearance Calculator (`oxxring-extrusion-calc`)

[![PyPI version](https://img.shields.io/pypi/v/oxxring-extrusion-calc.svg)](https://pypi.org/project/oxxring-extrusion-calc/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25460743.svg)](https://doi.org/10.5281/zenodo.25460743)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Zero-dependency Python 3 library and CLI for first-pass **ISO 3601-2 hydraulic O-ring extrusion clearance** and **PTFE anti-extrusion backup-ring** screening across **70A, 80A, and 90A** elastomers.

> **Related Engineering Resources:** [Interactive Groove Design Calculator](https://oxxring.com/pages/o-ring-groove-design-calculator) · [Hydraulic Valve Manifold O-Ring Guide](https://oxxring.com/blogs/knowledge-base/high-pressure-hydraulic-valve-manifold-cartridge-o-ring-guide) · [OXXRING Open Portal](https://oxxring.github.io/) · [Groove DXF Generator](https://pypi.org/project/oxxring-groove-dxf/)

## Key Engineering Features

- **Worst-Case Eccentric Side-Load Geometry**: Defaults to full diametral gap shifted to one side (`bore_max - piston_min`) rather than optimistic concentric half-gap assumptions.
- **70A / 80A / 90A Conservative Extrusion Curves**: Interpolates maximum allowable single-side radial gap across operating pressure (`--pressure-mpa` or `--pressure-psi`).
- **Pulsing & High-Temperature Derating**: Applies conservative `0.80×` derating for high-cycle hydraulic pulsing (`--pulsing`) and `0.85×` modulus derating above `100 °C` (`--temp-c`).
- **Single vs. Dual PTFE Backup-Ring Guidance**: Flags when radial clearance or pressure (`>= 15 MPa`) requires single or bi-directional dual PTFE backup rings.
- **Zero Dependencies**: Pure Python 3 standard library (`>= 3.9`).

## Quick Start (`pip` or `uvx`)

```bash
# Install from PyPI
pip install oxxring-extrusion-calc

# Or run directly via uvx without installing
uvx oxxring-extrusion-calc --pressure-mpa 14 --hardness 70 --bore-max 50.10 --piston-min 49.95 --pulsing

# Screen in psi (e.g., 3,000 psi hydraulic cylinder, 90A elastomer)
oxxring-extrusion-calc --pressure-psi 3000 --hardness 90 --radial-gap 0.08 --temp-c 120
```

## Python Library Usage

```python
from oxxring_extrusion_calc import ExtrusionInput, evaluate_extrusion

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
print(res.status, res.allowable_radial_gap_mm, res.ptfe_backup_ring_recommended)
# EXTRUSION_RISK 0.04 True
```

## Run Verification Tests

```bash
python -B -m unittest discover -s tests -v
```

## Engineering Boundary

First-pass screening tool under MIT License. Always confirm final gland tolerances, extrusion clearances, and backup-ring hardware against official ISO 3601-2 specifications and compound-specific test reports.
