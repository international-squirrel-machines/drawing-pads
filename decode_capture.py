"""Decode raw drawing-pad mouse reports from a hexadecimal capture."""

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import struct


_REPORT = struct.Struct("<Bbbbb")


@dataclass(frozen=True)
class DrawingPadReport:
    left_pressed: bool
    right_pressed: bool
    dx: int
    dy: int
    wheel: int
    pan: int


def decode_report(payload: bytes) -> DrawingPadReport:
    if not isinstance(payload, bytes) or len(payload) != _REPORT.size:
        raise ValueError("expected exactly five raw HID report bytes")
    buttons, dx, dy, wheel, pan = _REPORT.unpack(payload)
    if buttons & ~0x03:
        raise ValueError("current drawing-pad firmware only sets the left and right button bits")
    return DrawingPadReport(bool(buttons & 1), bool(buttons & 2), dx, dy, wheel, pan)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="one five-byte hex report per nonempty line")
    args = parser.parse_args()
    try:
        reports = []
        for number, line in enumerate(args.capture.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                reports.append(asdict(decode_report(bytes.fromhex(line))))
            except ValueError as error:
                parser.error(f"line {number}: {error}")
        if not reports:
            parser.error("capture contains no reports")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    print(json.dumps(reports, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
