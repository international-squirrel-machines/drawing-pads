# Reproducing the ISM drawing-pads

The source baseline is [monorepo revision 1e7f6c93](https://github.com/squirelworks/international-squirrel-machines/tree/1e7f6c93bb9fa88a6060b67d5cb8532861da5914/drawing-pads). The standalone generator lives in `scripts/build_drawing_pads.py`. It consumes the shared KiCad library and Python build helpers at the exact revisions in the workflow.

The [parity workflow](.github/workflows/parity.yml) prepares both checkouts and runs `bash .github/check-parity.sh` with `firmware`, `board`, `mechanical`, and `host` in independent jobs. The three hardware sizes share one firmware target. The host job compares the exact decoder and example capture, then runs the decoder in both checkouts. The jobs upload the Git revisions and the outputs used for comparison. The mechanical export preserves the source STL geometry and the source's STEP placeholders.
