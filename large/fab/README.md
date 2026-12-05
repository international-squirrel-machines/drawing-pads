# Fab package — ISM Drawing Pad (large)

| File | Use |
|------|-----|
| `ism-drawing-pad-large-gerbers.zip` | JLCPCB/PCBWay upload |
| `BOM.csv` | SMT + size-specific overlay BOM with LCSC where available |
| `ism-drawing-pad-large-cpl.csv` | Centroid / pick-and-place |

PCB outline **220×150 mm**; touch active area **180×110 mm**.

## LCSC / fab readiness

- Catalog SMT lines have LCSC numbers.
- **Default touch IC:** `U3` = **XPT2046** (JLCPCB/LCSC **C19076**), TSSOP-16.
- **Optional:** swap to `ISM:ISM_Touch4_FPC` for direct GPIO/ADC mode (not default fab pop).
- **No LCSC** (intentional): `U1` ISM module, `J3` overlay FPC interface, `H1–H4` NPTH, `FILM` overlay.

Regenerate with `python3 scripts/build_drawing_pads.py`.
