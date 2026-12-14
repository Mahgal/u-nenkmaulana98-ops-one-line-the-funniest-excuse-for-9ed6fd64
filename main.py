"""Entry program for u-nenkmaulana98-ops-one-line-the-funniest-excuse-for-9ed6fd64.

Writes the one funny excuse for being late to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic, standard
library only, no network, no randomness, no clock reads.

Design notes, kept with the code so a reader can audit the joke
without hunting through a separate document:

* One sentence, three beats: I left on time / a goose blocked
  the driveway / the toll was three grapes and exact change
  was refused. Each beat raises the bureaucracy.
* The goose is the straight man. It never honks, flaps, or
  explains itself; it runs a toll booth, and that calm is the
  whole comedy. Winking at the reader would deflate it.
* Specifics carry the line: a driveway, not a road; three
  grapes, not "some grapes"; exact change refused, which
  implies a price list the narrator was not shown.
* Revised once before this rewrite: "demanded a toll" beat
  "asked for a toll", because the goose is clearly running a
  business, not begging for a favour.
* The character gate is 200. The line sits well under it, so
  no trimming was needed and none is done at runtime either:
  what is written here is byte for byte what entry.txt gets.
"""
import hashlib
import json
import os
import sys

LINE = (
    "I left on time, but a goose blocked the driveway, demanded a "
    "toll of three grapes, and would not accept exact change."
)
LIMIT = 200
EXPECTED_ANCHORS = ("goose", "driveway", "three grapes", "exact change")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """Punctuation is pacing here: commas are the toll stops."""
    return {
        "commas": line.count(","),
        "periods": line.count("."),
        "semicolons": line.count(";"),
        "exclamations": line.count("!"),
        "questions": line.count("?"),
        "ends_with_period": line.endswith("."),
    }


def clause_profile(line: str) -> dict:
    """Split on commas to expose the three-beat structure."""
    clauses = [part.strip() for part in line.rstrip(".").split(",")]
    return {
        "clauses": len(clauses),
        "clause_chars": [len(c) for c in clauses],
        "first_clause": clauses[0],
        "last_clause": clauses[-1],
    }


def anchor_check(line: str) -> dict:
    """Every load-bearing image must survive any future edit."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(clause_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] == LIMIT - len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    assert report_a["ends_with_period"]
    assert report_a["exclamations"] == 0, "deadpan means no exclamation"
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    # Revision pass: report headroom too, so a future editor sees
    # at a glance how much room the goose has left to negotiate.
    print(
        f"selftest ok: {len(first)}/{LIMIT} chars "
        f"({report_a['headroom']} spare), digest {digest(first)}"
    )
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
