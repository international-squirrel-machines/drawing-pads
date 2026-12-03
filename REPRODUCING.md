# Reproducing the ISM drawing-pads

The source baseline is [monorepo revision 98f5c51](https://github.com/squirelworks/international-squirrel-machines/tree/98f5c515602d6a5f3428cb543b7c2596f46ca887/drawing-pads). The standalone generator lives in `scripts/build_drawing_pads.py`. It consumes the shared KiCad library and Python build helpers at the exact revisions in the workflow.

The [parity workflow](.github/workflows/parity.yml) prepares both checkouts and runs `bash .github/check-parity.sh` with `firmware`, `board`, `mechanical`, and `host` in independent jobs. The three hardware sizes share one firmware target. The host job compares the exact decoder and example capture, then runs the decoder in both checkouts. The jobs upload the Git revisions and the outputs used for comparison. The mechanical export preserves the source STL geometry and the source's STEP placeholders.
