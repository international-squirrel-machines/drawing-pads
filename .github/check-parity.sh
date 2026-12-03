#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
source="$root/.deps/source"
artifacts="$root/artifacts"
sizes=(small medium large)
mkdir -p "$artifacts"
git -C "$root" rev-parse HEAD > "$artifacts/destination-revision.txt"
git -C "$source" rev-parse HEAD > "$artifacts/source-revision.txt"

build_firmware() (
  local project="$1" label="$2" work="$3"
  trap 'rm -rf -- "$work/source" "$work/build"' EXIT
  cp -a "$project/firmware" "$work/source"
  cmake -S "$work/source" -B "$work/build" -G Ninja -DPICO_BOARD=pico
  cmake --build "$work/build" --target ism_drawing_pad
  test -s "$work/build/ism_drawing_pad.uf2"
  cp "$work/build/ism_drawing_pad.uf2" "$artifacts/$label.uf2"
)

build_boards() {
  local project="$1" generator="$2" helpers="$3" label="$4" size board output
  for size in "${sizes[@]}"; do
    board="ism-drawing-pad-$size"
    rm -f "$project/$size"/kicad/{erc,drc}.rpt "$project/$size/kicad/$board".kicad_{pcb,sch,pro} \
      "$project/$size/fab/BOM.csv" "$project/$size/fab/$board"-{cpl.csv,gerbers.zip}
  done
  PYTHONPATH="$helpers" /usr/bin/python3 "$generator" 2>&1 | tee "$artifacts/$label-generator.log"
  for size in "${sizes[@]}"; do
    board="ism-drawing-pad-$size"
    output="$artifacts/$label/$size"
    mkdir -p "$output"
    cp "$project/$size"/kicad/{erc,drc}.rpt "$project/$size/kicad/$board".kicad_{pcb,sch,pro} \
      "$project/$size/fab/BOM.csv" "$project/$size/fab/$board"-{cpl.csv,gerbers.zip} "$output/"
  done
}

build_shells() {
  local project="$1" label="$2" size name extension output
  for size in "${sizes[@]}"; do
    output="$artifacts/$label/$size"
    mkdir -p "$output"
    rm -f "$project/$size"/shell/{case_bottom,case_top,stylus_holder}.{stl,step}
    bash "$project/$size/shell/export.sh"
    for name in case_bottom case_top stylus_holder; do
      for extension in stl step; do
        test -s "$project/$size/shell/$name.$extension"
        cp "$project/$size/shell/$name.$extension" "$output/"
      done
    done
  done
}

mode="$1"
case "$mode" in
  firmware)
    work="$(mktemp -d "$root/.deps/firmware-parity.XXXXXX")"
    build_firmware "$source/drawing-pads" source "$work"
    build_firmware "$root" destination "$work"
    sha256sum "$artifacts"/{source,destination}.uf2
    cmp "$artifacts"/{source,destination}.uf2
    ;;
  board)
    ln -s "$root/.deps/library/common" "$root/common"
    ln -s "$root/common" "$root/.deps/build-tools/common"
    build_boards "$source/drawing-pads" "$source/scripts/build_drawing_pads.py" "$source/scripts" source
    build_boards "$root" "$root/scripts/build_drawing_pads.py" "$root/.deps/build-tools/scripts" destination
    ;;
  mechanical)
    build_shells "$source/drawing-pads" source
    build_shells "$root" destination
    ;;
  host)
    cmp "$source/drawing-pads/decode_capture.py" "$root/decode_capture.py"
    cmp "$source/drawing-pads/example-capture.txt" "$root/example-capture.txt"
    python3 -B "$source/drawing-pads/decode_capture.py" "$source/drawing-pads/example-capture.txt" > "$artifacts/source-capture.txt"
    python3 -B "$root/decode_capture.py" "$root/example-capture.txt" > "$artifacts/destination-capture.txt"
    diff -u "$artifacts"/{source,destination}-capture.txt
    ;;
  *)
    echo "Expected firmware, board, mechanical, or host" >&2
    exit 2
    ;;
esac

if [[ "$mode" == board || "$mode" == mechanical ]]; then
  for size in "${sizes[@]}"; do
    PYTHONPATH="$root/.deps/build-tools/scripts" /usr/bin/python3 "$root/.github/compare-parity.py" "$mode" "$size" "$artifacts/source/$size" "$artifacts/destination/$size"
  done
fi
