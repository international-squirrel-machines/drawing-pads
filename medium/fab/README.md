# Fab package — ISM Drawing Pad (medium)

| File | Use |
|------|-----|
| `ism-drawing-pad-medium-gerbers.zip` | JLCPCB/PCBWay upload |
| `BOM.csv` | SMT + size-specific overlay BOM with LCSC where available |
| `ism-drawing-pad-medium-cpl.csv` | Centroid / pick-and-place |

PCB outline **150×105 mm**; touch active area **120×75 mm**.

## LCSC / fab readiness

- Catalog SMT lines have LCSC numbers.
- **Default touch IC:** `U3` = **XPT2046** (JLCPCB/LCSC **C19076**), TSSOP-16.
- **Optional:** swap to `ISM:ISM_Touch4_FPC` for direct GPIO/ADC mode (not default fab pop).
- **No LCSC** (intentional): `U1` ISM module, `J3` overlay FPC interface, `H1–H4` NPTH, `FILM` overlay.

Regenerate with `python3 scripts/build_drawing_pads.py`.
