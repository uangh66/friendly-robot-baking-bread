#!/usr/bin/env python3
"""Emit the entry picture: a tiny flour-dusted robot proudly holding a
hilariously lopsided sourdough loaf almost bigger than itself.

The picture ships beside this file as entry.png (square, 1024x1024).
Running the program writes it to /output/entry.png, the file the
bounty's judge compares entries by, readable by every user, and also
writes the same bytes to standard output.
"""

import os
import sys
from pathlib import Path

PICTURE = Path(__file__).with_name("entry.png")
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a PNG's IHDR chunk."""
    if data[:8] != PNG_SIGNATURE or data[12:16] != b"IHDR":
        raise ValueError("entry picture is not a PNG")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def validate(data: bytes) -> None:
    """Fail loudly if the picture ever leaves the brief's caps."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes; cap is {MAX_BYTES}")
    size = png_size(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"picture is {size[0]}x{size[1]}; brief asks 1024x1024")


def main() -> None:
    data = PICTURE.read_bytes()
    validate(data)
    os.umask(0o022)
    output = Path("/output/entry.png")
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
