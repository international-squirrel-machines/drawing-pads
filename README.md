# ISM Drawing Pads

Range of USB digitizer / graphics tablets — small, medium, large.
Original International Squirrel Machines design.

Generate all sizes: `python3 scripts/build_drawing_pads.py` — **ERC 0 / DRC 0** each.

| Size | Active area | PCB |
|------|-------------|-----|
| `small/` | 80 × 50 mm | 100 × 75 mm |
| `medium/` | 120 × 75 mm | 150 × 105 mm |
| `large/` | 180 × 110 mm | 220 × 150 mm |

## Default vs optional population

- **Default SMT:** XPT2046 (LCSC **C19076**) on TSSOP-16 + `J3` 4-wire panel FPC.
- **Optional:** `ISM:ISM_Touch4_FPC` direct GPIO/ADC mode (not the fab default).

## Fab ordering (per size)

1. `python3 scripts/build_drawing_pads.py`
2. Upload `drawing-pads/<size>/fab/ism-drawing-pad-<size>-gerbers.zip`
3. SMT: CPL + `BOM.csv`
4. `cd drawing-pads/<size>/shell && ./export.sh`

### Off-board BOM

- Resistive overlay film matched to active area
- Stylus (passive)
- M2 screws (4×)
- USB-C cable

## Assembly

1. SMT controller section (incl. XPT2046); fit RP2040 module + USB-C.
2. Attach 4-wire touch overlay to `J3`.
3. Seat PCB in shell; fit top with active window; clip stylus holder.

## Flash

```bash
cd drawing-pads/firmware
mkdir -p build && cd build && cmake .. && make -j
# copy ism_drawing_pad.uf2 to RPI-RP2
```

VID/PID **0x1209 / 0x000D**. HID mouse report as digitizer bring-up stand-in.

## Steve interface

| Signal | Module pad | GPIO |
|--------|------------|------|
| TOUCH SPI CS/SCLK/MOSI/MISO | 2–5 | GP0–3 |
| TOUCH_IRQ | 6 | GP4 |
| BTN_L / BTN_R | 7–8 | GP5–6 |
| USB | 16–17 | DM/DP |

### Offline mouse-mode capture

Capture raw interrupt-IN payloads for VID/PID `1209:000D` and put one hexadecimal payload per line in a UTF-8 text file. The firmware calls TinyUSB with report ID zero, so each raw payload starts with the button mask followed by signed X, Y, wheel, and pan bytes. The current firmware sets only the two button bits and always sends zero in the four movement fields. Supply raw payloads without any report ID byte or capture framing added by a host tool.

```sh
python drawing-pads/decode_capture.py drawing-pads/example-capture.txt
```

The bundled capture is synthetic. It models idle, left press, both buttons, right-only, and release. The decoder surfaces all five wire fields and rejects unexpected button bits, wrong lengths, and malformed hex. The current firmware has no absolute-position or pressure report.

## Related

- [#2](https://github.com/squirelworks/international-squirrel-machines/issues/2)
