# OXXRING Hydraulic O-Ring Extrusion Clearance & Backup Ring Calculator

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25460743.svg)](https://doi.org/10.5281/zenodo.25460743)

Zero-dependency Python 3 tool for screening **ISO 3601-2 hydraulic O-ring extrusion clearance limits**, Shore A hardness thresholds (`70A` / `80A` / `90A`), eccentric diametral-to-radial gap worst-case stacking, and **PTFE anti-extrusion backup ring** triggers.

## Quick Usage

```bash
python scripts/extrusion_clearance.py --pressure-mpa 14.0 --hardness 70 --bore-max 50.10 --piston-min 49.95 --pulsing
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Live Engineering Portals on OXXRING

- [O-Ring Groove Design Calculator](https://oxxring.com/pages/o-ring-groove-design-calculator)
- [O-Ring Size Charts (AS568 & Metric)](https://oxxring.com/pages/o-ring-size-charts)
- [O-Ring Size Cross-Reference](https://oxxring.com/pages/o-ring-size-cross-reference)
- [PTFE Anti-Extrusion Backup Rings Guide](https://oxxring.com/pages/backup-rings-anti-extrusion)
- [Shop Exact-Size NBR O-Rings (70A / 90A)](https://oxxring.com/collections/nbr-o-rings) · [Shop FKM O-Rings](https://oxxring.com/collections/fkm)
- [AS568 O-Rings](https://oxxring.com/collections/as568-o-rings) · [Standard Exact O-Rings](https://oxxring.com/collections/standard-exact-o-rings)
- [Static Zero-Rate-Limit Datasets](https://oxxring.github.io/)

## Engineering Scope Boundary

First-pass industrial screening aid under MIT License. Always validate critical fluid-power housings with official ISO 3601-2 tolerances, OEM compound extrusion test curves, and pulse-pressure qualification testing.
