# Reproducing the ISM drawing-pads

The standalone generator lives in `scripts/build_drawing_pads.py`. It emits the three size trees under `small/`, `medium/`, and `large/` (schematic, PCB, fab package, and size-specific `fab/BOM.csv`).

## Boards

1. Check out `international-squirrel-machines/ism-kicad-library` and `international-squirrel-machines/ism-hardware-build-tools` at the revisions this repo pins when present, or current `main`.
2. Symlink or place the shared KiCad library so `common/kicad` resolves, and put the build-tools `scripts/` (including `ism_hw/`) on `PYTHONPATH`.
3. Run `python3 scripts/build_drawing_pads.py` with KiCad 8 / `kicad-cli` available.
4. Confirm each size reports ERC 0 / DRC 0 and that `small/fab/BOM.csv`, `medium/fab/BOM.csv`, and `large/fab/BOM.csv` differ (active-area overlay and PCB outline notes).

## Firmware

```bash
cd firmware
mkdir -p build && cd build
cmake .. -DPICO_BOARD=pico && cmake --build . --target ism_drawing_pad
```

The three hardware sizes share one firmware target (`ism_drawing_pad.uf2`).

## Mechanical

```bash
cd <size>/shell && ./export.sh
```

## Host decoder

```bash
python3 decode_capture.py example-capture.txt
```
