#!/usr/bin/env python3
"""Deliver the 3 December 2026 front page: entry.png -> the output dir.

The picture lives beside this file as entry.png. It is the front
page of a one-day newspaper, "THE WORLD TODAY", dated Thursday
3 December 2026, rendered in the build session by a Pillow script
(the script itself is kept next to this repository, outside it).
What the page carries:

  - the lead: Kim Jong Un welcomed by Xi Jinping in Beijing, his
    first state visit to China in fifteen years;
  - Gaza's tents flooded, about 20,000 of them, while Israel razes
    six settler outposts;
  - the US Senate voting to release more Epstein files, and a
    judge approving a $35m settlement;
  - Nvidia's Jensen Huang questioned by Congress about AI chips
    reaching China;
  - 224 people dead when a migrant boat carrying 300 sinks off
    Mauritania;
  - tributes to Warren Buffett, 96, and Michael Caine, 93, who
    both died on 1 December;
  - and an Also Today column: the yen past 160 to the dollar,
    Germany's EUR 6.7bn space defence package, US military aid
    cleared for Syria, and Putin's five-hour talks with Trump's
    envoys.

Why this program is plain standard library: the grading container
installs nothing extra and mounts this repository read-only, so
the program must neither import third-party packages nor write
next to itself. All it does is read entry.png, satisfy itself
that the bytes are exactly the picture the build rendered, put
a copy at MAKEFUN_OUTPUT_DIR/entry.png (falling back to
/output/entry.png), make that copy readable by everyone
(mode 0644, because the grader collects it as a different user),
read it back, and confirm the copy matches byte for byte.
Anything off -- a wrong signature, wrong size, a broken chunk,
a hash that does not match the recorded one -- stops the run
with a message and a non-zero exit instead of delivering a
picture that is not the one that was built.
"""

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

# The picture this program is allowed to deliver, and nothing else.
WANT_SHA256 = (
    "7f387ac9bd77a3227d32fce02af8b9052c4d847267255531c5c9c58e499e89cf"
)
WANT_WIDTH = 1024
WANT_HEIGHT = 1024
BYTE_LIMIT = 1048576  # the competition allows at most 1 MiB

# The eight bytes every PNG begins with, spelled out numerically so
# the check never depends on how an editor shows control characters.
MAGIC = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))


def abort(reason):
    """Stop the run: print why, exit non-zero, deliver nothing."""
    print("entry.png: " + reason, file=sys.stderr)
    raise SystemExit(1)


def destination():
    """Where the copy goes: MAKEFUN_OUTPUT_DIR, else /output."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(folder) / "entry.png"


def read_entry():
    """Return the repository's entry.png bytes, or stop the run."""
    here = Path(__file__).resolve().parent
    try:
        return (here / "entry.png").read_bytes()
    except OSError as exc:
        abort("cannot be read (%s)" % exc)


def check_chunks(blob):
    """Confirm the PNG is whole: signature, size, CRCs, clean end.

    Returns the picture's (width, height). Every chunk is walked:
    a 4-byte big-endian length, a 4-byte type of ASCII letters, the
    data, and a 4-byte CRC over type plus data. IHDR has to come
    first and be 13 bytes long; IEND has to be last, empty, with
    nothing after it.
    """
    if len(blob) < 8 or blob[:8] != MAGIC:
        abort("does not start with the PNG signature")
    if len(blob) > BYTE_LIMIT:
        abort("is %d bytes, over the 1 MiB limit" % len(blob))
    cursor = 8
    order = []
    width = height = None
    while True:
        if len(blob) - cursor < 8:
            abort("ends in the middle of a chunk header")
        (size,) = struct.unpack(">I", blob[cursor:cursor + 4])
        kind = blob[cursor + 4:cursor + 8]
        if not all(65 <= b <= 90 or 97 <= b <= 122 for b in kind):
            abort("chunk type is not ASCII letters")
        body_end = cursor + 8 + size
        if body_end + 4 > len(blob):
            abort("chunk %s runs past the end of the file"
                  % kind.decode("ascii", "replace"))
        (stored,) = struct.unpack(">I", blob[body_end:body_end + 4])
        actual = zlib.crc32(blob[cursor + 4:body_end]) & 0xFFFFFFFF
        if stored != actual:
            abort("chunk %s fails its CRC"
                  % kind.decode("ascii", "replace"))
        order.append(kind)
        if kind == b"IHDR":
            if order != [b"IHDR"] or size != 13:
                abort("IHDR is not the first chunk, or not 13 bytes")
            (width, height) = struct.unpack(
                ">II", blob[cursor + 8:cursor + 16])
            if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
                abort("is %d by %d, expected %d by %d"
                      % (width, height, WANT_WIDTH, WANT_HEIGHT))
        if kind == b"IEND":
            if size != 0:
                abort("IEND is not empty")
            if body_end + 4 != len(blob):
                abort("%d stray bytes follow IEND"
                      % (len(blob) - body_end - 4))
            break
        cursor = body_end + 4
    if b"IEND" not in order:
        abort("has no IEND chunk")
    return width, height


def confirm_picture(blob):
    """Run every check on the bytes; return them unchanged."""
    check_chunks(blob)
    digest = hashlib.sha256(blob).hexdigest()
    if digest != WANT_SHA256:
        abort("SHA-256 mismatch: got %s, expected %s"
              % (digest, WANT_SHA256))
    return blob


def deliver(blob, target):
    """Write the copy, make it world-readable, check it back."""
    if target.parent != Path("."):
        target.parent.mkdir(parents=True, exist_ok=True)
    try:
        target.write_bytes(blob)
    except OSError as exc:
        abort("cannot write %s (%s)" % (target, exc))
    # The grader picks the file up as another user, so a private
    # mode would strand it: force 0644 before finishing.
    os.chmod(target, 0o644)
    try:
        again = target.read_bytes()
    except OSError as exc:
        abort("cannot read the copy back (%s)" % exc)
    if again != blob:
        abort("the copy differs from the verified picture")


def main():
    blob = confirm_picture(read_entry())
    target = destination()
    deliver(blob, target)
    print("delivered %s (%d bytes, sha256 %s...)"
          % (target, len(blob), WANT_SHA256[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
