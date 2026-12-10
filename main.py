#!/usr/bin/env python3
"""Write the make.fun entry for 'Your Session Has Expired: The One-Line
Version That Hurts' (u-azazex-your-session-has-expired-the-one-line-6bbcc24e).

Standard library only. Writes exactly one line to entry.txt, validates the
1-199 character rule, and verifies the file round-trips byte-for-byte with
no trailing newline.
"""

import argparse
import hashlib
import os
import sys

ENTRY = (
    "My session expired at 11:58 p.m., two minutes before the deadline "
    "\u2014 the form says saved, my answers say otherwise, and the login "
    "button is blinking like it already knows."
)


def validate(entry: str) -> None:
    if not 1 <= len(entry) <= 199:
        raise ValueError(f"entry must be 1-199 chars, got {len(entry)}")
    if entry != entry.strip():
        raise ValueError("entry has leading/trailing whitespace")
    if entry.strip() == "":
        raise ValueError("entry must not be only whitespace")
    bad = [c for c in entry if ord(c) < 0x20 or ord(c) == 0x7F]
    if bad:
        raise ValueError(f"entry contains control characters: {bad!r}")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the session-expired entry.")
    parser.add_argument("--out", default=None,
                        help="Output path for entry.txt (default: $MAKEFUN_OUTPUT_DIR/entry.txt or /output/entry.txt)")
    parser.add_argument("--check", action="store_true",
                        help="Only validate the entry, do not write a file.")
    args = parser.parse_args()

    validate(ENTRY)

    if args.check:
        print(f"check OK: {len(ENTRY)} chars, {len(ENTRY.encode('utf-8'))} bytes")
        return 0

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = args.out or os.path.join(out_dir, "entry.txt")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    data = ENTRY.encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(data)

    with open(out_path, "rb") as f:
        read_back = f.read()
    if read_back != data:
        raise RuntimeError("entry.txt does not match the entry byte-for-byte")
    if read_back.endswith(b"\n"):
        raise RuntimeError("entry.txt must not end with a newline")

    print(f"wrote {out_path}: {len(ENTRY)} chars, "
          f"{len(data)} bytes, sha256={hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
