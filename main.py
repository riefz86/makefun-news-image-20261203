#!/usr/bin/env python3
"""news-image-20261203: copy the 3 December 2026 front page to /output.

The image itself, entry.png beside this file, is the entry: a
one-page newspaper, "THE WORLD TODAY — THURSDAY · 3 DECEMBER 2026",
drawn by a Pillow generator script run in the build session (kept
beside this repository, not inside it). Its six stories:

  * LEAD — Kim Jong Un in Beijing, welcomed by Xi Jinping on his
    first state visit to China in fifteen years.
  * Gaza tents flooded — heavy rain swamps about 20,000 tents;
    Israel razes six settler outposts.
  * Epstein files to be released — the Senate votes to publish more
    files; a judge approves a $35m settlement.
  * Nvidia on the Hill — CEO Jensen Huang grilled by Congress over
    AI chips reaching China.
  * 224 dead at sea — a migrant boat carrying 300 sinks off
    Mauritania.
  * Two legends, one day — tributes for Warren Buffett, 96, and
    Michael Caine, 93, both died 1 December.
  * ALSO TODAY — yen past 160 to the dollar; Germany's EUR 6.7bn
    space defence package; Trump clears Syria for US military aid;
    Putin in five-hour talks with Trump envoys.

This program uses only the Python standard library: the grading
container installs nothing, and its /bot copy of the repository is
read-only, so the program never writes beside itself. It reads
entry.png, checks that it is exactly the image the build produced
(PNG signature, 1024x1024, under the 1 MiB cap, every chunk CRC
valid, SHA-256 as recorded below), writes those bytes to
MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), leaves
the file world-readable (mode 0644) so the grader can collect it
as another user, then re-reads the copy and confirms the hash
matches before exiting 0.
"""

import binascii
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

# SHA-256 of entry.png as rendered by the build session's generator.
EXPECTED_SHA256 = (
    "7f387ac9bd77a3227d32fce02af8b9052c4d847267255531c5c9c58e499e89cf"
)
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1048576  # the competition's 1 MiB cap

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    raise SystemExit("entry.png: " + message)


def output_path():
    """MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(out_dir, "entry.png")


def check_png(data):
    """Verify signature, IHDR dimensions and every chunk's CRC.

    Walks the file chunk by chunk: each chunk has a 4-byte length,
    a 4-byte ASCII type, its data, and a 4-byte CRC over type+data.
    IHDR must be first with length 13; IEND must be last, empty,
    and followed by nothing. Returns the (width, height) from IHDR.
    """
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail("bad PNG signature")
    if len(data) > MAX_BYTES:
        fail("is %d bytes, over the 1 MiB cap" % len(data))
    pos = 8
    seen = []
    width = height = None
    while True:
        if len(data) - pos < 8:
            fail("truncated chunk header")
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        if not all(65 <= b <= 90 or 97 <= b <= 122 for b in ctype):
            fail("chunk type is not ASCII letters")
        end = pos + 8 + length
        if end + 4 > len(data):
            fail("chunk %s claims %d bytes, file ends early"
                 % (ctype.decode("ascii", "replace"), length))
        (stored_crc,) = struct.unpack(">I", data[end:end + 4])
        actual_crc = binascii.crc32(data[pos + 4:end]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail("chunk %s CRC mismatch"
                 % ctype.decode("ascii", "replace"))
        seen.append(ctype)
        if ctype == b"IHDR":
            if seen != [b"IHDR"] or length != 13:
                fail("IHDR is not the first 13-byte chunk")
            (width, height) = struct.unpack(">II", data[pos + 8:pos + 16])
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                fail("is %dx%d, expected %dx%d"
                     % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
        if ctype == b"IEND":
            if length != 0:
                fail("IEND must be empty")
            if end + 4 != len(data):
                fail("%d trailing bytes after IEND"
                     % (len(data) - (end + 4)))
            break
        pos = end + 4
    if b"IEND" not in seen:
        fail("missing IEND chunk")
    return width, height


def load_source():
    """Read entry.png and confirm it is the recorded image."""
    try:
        with open(SOURCE, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot be read: %s" % exc)
    check_png(data)
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail("hash mismatch: got %s, expected %s" % (digest, EXPECTED_SHA256))
    return data


def write_output(data, dest):
    """Write the bytes to dest and leave them world-readable."""
    parent = os.path.dirname(dest)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(dest, "wb") as handle:
        handle.write(data)
    # The grader reads the output as another user; a file left at
    # 0600 would fail collection, so force 0644.
    os.chmod(dest, 0o644)


def verify_output(dest, data):
    """Re-read the copy and confirm it is byte-identical."""
    try:
        with open(dest, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail("output unreadable after write: %s" % exc)
    if written != data:
        fail("output bytes differ from the verified source")


def main():
    data = load_source()
    dest = output_path()
    write_output(data, dest)
    verify_output(dest, data)
    print("wrote %s (%d bytes, sha256 %s...)"
          % (dest, len(data), EXPECTED_SHA256[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
