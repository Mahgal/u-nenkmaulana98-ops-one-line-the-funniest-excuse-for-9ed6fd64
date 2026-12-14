"""Entry program for u-nenkmaulana98-ops-one-line-the-funniest-excuse-for-9ed6fd64.

Writes the one funny excuse for being late to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic, standard
library only, no network.
"""
import hashlib
import os
import sys

# The excuse: a goose running a toll booth. Specifics carry it --
# the driveway, the toll of three grapes, exact change refused.
# Deadpan delivery, no winking: one beat of absurd bureaucracy,
# told like a traffic report.
# Revised once: "demanded a toll" beats "asked for a toll" because
# the goose is clearly running a business, not begging.
LINE = (
    "I left on time, but a goose blocked the driveway, demanded a "
    "toll of three grapes, and would not accept exact change."
)
LIMIT = 200


def entry_line() -> str:
    line = LINE.strip()
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    return line


def digest(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def audit(line: str) -> dict:
    """Small deterministic audit of the entry's shape."""
    words = line.split()
    return {
        "chars": len(line),
        "words": len(words),
        "longest_word": max(len(w.strip(".,;")) for w in words),
        "has_digit": any(ch.isdigit() for ch in line),
        "digest": digest(line),
    }


def main(argv: list[str]) -> int:
    line = entry_line()
    if "--selftest" in argv:
        again = entry_line()
        assert again == line and digest(again) == digest(line)
        report = audit(line)
        assert report["chars"] == len(line)
        print(f"selftest ok: {len(line)}/{LIMIT} chars, digest {digest(line)}")
        return 0
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
