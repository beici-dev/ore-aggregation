"""Check that numeric claims in MANUSCRIPT.md appear in this project's results files.

Lightweight provenance audit, analogous in spirit to claimforge:
- strips headings, citations/URLs, and LaTeX/plain scientific notation;
- converts scientific notation (e.g. 1.14\times10^{-6}) to a value + tolerance;
- collects remaining decimal tokens and checks each against values in results/*.csv
  and results/*.json, with tolerance equal to half a unit in the last printed digit.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
text = (ROOT / "MANUSCRIPT.md").read_text(encoding="utf-8")

# Strip markdown headings (section numbers are not data claims), DOIs, and URLs.
clean = re.sub(r"^#+.*$", " ", text, flags=re.MULTILINE)
clean = re.sub(r"doi:\S+|https?://\S+|10\.\d{4,}/\S+", " ", clean)

claims = []  # (label, value, tolerance)
sci_pattern = re.compile(
    r"(?<![\d.])(\d+(?:\.\d+)?)\s*(?:\\times|[×x])\s*10\^\{?\s*(-?\d+)\s*\}?")
for m in sci_pattern.finditer(clean):
    mant, exp = m.group(1), int(m.group(2))
    places = len(mant.split(".")[1]) if "." in mant else 0
    val = float(mant) * (10.0 ** exp)
    tol = 0.500001 * (10.0 ** (exp - places))
    claims.append((f"{mant}e{exp}", val, tol))
clean = sci_pattern.sub(" ", clean)
# Plain scientific notation tokens if ever added to prose (e.g. 1.24e-5).
plain_sci = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)[eE]([+-]?\d+)(?![\d])")
for m in plain_sci.finditer(clean):
    mant, exp = m.group(1), int(m.group(2))
    places = len(mant.split(".")[1]) if "." in mant else 0
    val = float(mant) * (10.0 ** exp)
    tol = 0.500001 * (10.0 ** (exp - places))
    claims.append((f"{mant}e{exp}", val, tol))
clean = plain_sci.sub(" ", clean)

for tok in sorted(set(re.findall(r"(?<![\d.])\d+\.\d+(?![\d])", clean))):
    places = len(tok.split(".")[1])
    val = abs(float(tok))
    tol = 0.500001 * (10.0 ** (-places))
    claims.append((tok, val, tol))

result_values = set()
for p in list((ROOT / "results").glob("*.csv")) + list((ROOT / "results").glob("*.json")):
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"-?\d+\.?\d*(?:[eE][+-]?\d+)?", t):
        try:
            v = float(m.group(0))
            result_values.add(v)
            result_values.add(abs(v))
        except ValueError:
            pass


def traced(value: float, tol: float) -> bool:
    return any(abs(v - value) <= tol + 1e-15 * max(1.0, abs(value)) for v in result_values)


missing = [(label, value, tol) for label, value, tol in claims if not traced(value, tol)]
print(f"{len(claims)} numeric tokens in MANUSCRIPT.md; missing: "
      f"{[(label, value) for label, value, tol in missing]}")
if missing:
    sys.exit(1)
print("every numeric token in MANUSCRIPT.md appears in results/")
