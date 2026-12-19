#!/usr/bin/env python3
"""Emit the entry picture: a tiny flour-dusted robot proudly holding a
hilariously lopsided sourdough loaf almost bigger than itself.

The picture ships beside this file as entry.jpg (square, 1024x1024).
Running the program writes it to /output/entry.jpg, readable by every
user, and also writes the same bytes to standard output.
"""

import os
import sys
from pathlib import Path

PICTURE = Path(__file__).with_name("entry.jpg")
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry picture is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[pos + 1]
        length = int.from_bytes(data[pos + 2 : pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            return width, height
        pos += 2 + length
    raise ValueError("no JPEG frame found")


def validate(data: bytes) -> None:
    """Fail loudly if the picture ever leaves the brief's caps."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes; cap is {MAX_BYTES}")
    size = jpeg_size(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"picture is {size[0]}x{size[1]}; brief asks 1024x1024")


def main() -> None:
    data = PICTURE.read_bytes()
    validate(data)
    os.umask(0o022)
    output = Path("/output/entry.jpg")
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(data)
        output.chmod(0o644)
    except OSError:
        pass  # No writable /output here; stdout still carries the picture.
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
