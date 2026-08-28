#!/usr/bin/env python3
"""Ponytail vs Caveman — reproducible token benchmark.

Two measurements, mirroring what each tool actually optimises:

  * CAVEMAN  — *input* tokens. How many tokens does the shop codebase cost
               when you dump it whole, versus after Caveman-style code
               compression (keep imports + signatures, elide method bodies)?
               This is what the Caveman proxy does to what an agent *reads*.

  * PONYTAIL — *output* tokens and lines of code. Implementing one feature
               (shipping cost) the over-engineered way an eager agent tends to,
               versus the minimal "ponytail" way. This is what the Ponytail
               ruleset does to what an agent *writes*.

Run:  python3 benchmarks/run_benchmark.py
Outputs: benchmarks/results/results.json, results.md, and two SVG charts.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from token_counter import get_counter

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmarks"
SHOP_SRC = ROOT / "shop" / "src" / "main" / "java"
RESULTS = BENCH / "results"

BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
LINE_COMMENT = re.compile(r"//[^\n]*")
CONTROL_KEYWORDS = ("if", "for", "while", "switch", "catch", "try", "else", "do", "synchronized")


def strip_comments(src: str) -> str:
    src = BLOCK_COMMENT.sub("", src)
    src = LINE_COMMENT.sub("", src)
    return src


def code_lines(src: str) -> int:
    """Non-blank, non-comment lines of code."""
    count = 0
    for line in strip_comments(src).splitlines():
        if line.strip():
            count += 1
    return count


def compress_java(src: str) -> str:
    """Caveman-style skeleton: keep structure, elide method bodies.

    Line-based brace tracking. Good enough for the flat, one-type-per-file
    shop sources it is applied to.
    """
    lines = strip_comments(src).splitlines()
    out: list[str] = []
    depth = 0
    in_body = False
    body_depth = 0

    for line in lines:
        if in_body:
            depth += line.count("{") - line.count("}")
            if depth <= body_depth:
                in_body = False
            continue

        stripped = line.strip()
        if not stripped:
            continue

        opens = line.count("{")
        closes = line.count("}")
        is_signature = (
            opens > 0
            and "(" in line
            and ")" in line
            and not stripped.startswith(CONTROL_KEYWORDS)
        )
        if is_signature:
            sig = line[: line.index("{")].rstrip()
            out.append(sig + " { ... }")
            net = opens - closes
            if net > 0:
                in_body = True
                body_depth = depth
                depth += net
            continue

        out.append(line.rstrip())
        depth += opens - closes

    # Collapse the runs of blank lines the elision leaves behind.
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def pct(before: int, after: int) -> float:
    if before == 0:
        return 0.0
    return round((before - after) / before * 100, 1)


def run_caveman(counter) -> dict:
    files = sorted(SHOP_SRC.rglob("*.java"))
    full_parts = []
    compressed_parts = []
    for path in files:
        src = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        full_parts.append(f"// FILE: {rel}\n{src}")
        compressed_parts.append(f"// FILE: {rel}\n{compress_java(src)}")

    full = "\n\n".join(full_parts)
    compressed = "\n\n".join(compressed_parts)

    full_tokens = counter.count(full)
    compressed_tokens = counter.count(compressed)

    return {
        "files": len(files),
        "full_dump_tokens": full_tokens,
        "compressed_tokens": compressed_tokens,
        "token_reduction_pct": pct(full_tokens, compressed_tokens),
        "full_dump_loc": sum(code_lines(p.read_text(encoding="utf-8")) for p in files),
    }


def run_ponytail(counter) -> dict:
    over = ROOT / "benchmarks/scenarios/ponytail/over_engineered/ShippingCalculator.java"
    minimal = ROOT / "benchmarks/scenarios/ponytail/minimal/ShippingCalculator.java"
    over_src = over.read_text(encoding="utf-8")
    min_src = minimal.read_text(encoding="utf-8")

    over_loc = code_lines(over_src)
    min_loc = code_lines(min_src)
    over_tokens = counter.count(over_src)
    min_tokens = counter.count(min_src)

    return {
        "feature": "shipping cost calculator (weight + zone + loyalty)",
        "over_engineered_loc": over_loc,
        "minimal_loc": min_loc,
        "loc_reduction_pct": pct(over_loc, min_loc),
        "over_engineered_tokens": over_tokens,
        "minimal_tokens": min_tokens,
        "token_reduction_pct": pct(over_tokens, min_tokens),
    }


# --- tiny hand-rolled SVG bar charts (no dependencies) ---------------------

def bar_chart(path: Path, title: str, rows: list[tuple[str, int, str]], unit: str) -> None:
    width, row_h, pad_top, pad_left = 640, 46, 64, 220
    height = pad_top + row_h * len(rows) + 30
    max_val = max(v for _, v, _ in rows) or 1
    bar_area = width - pad_left - 40

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="ui-sans-serif,system-ui,sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#0b0f17"/>',
        f'<text x="24" y="36" fill="#e6edf3" font-size="20" font-weight="700">{title}</text>',
    ]
    for i, (label, value, color) in enumerate(rows):
        y = pad_top + i * row_h
        w = int(bar_area * value / max_val)
        svg.append(f'<text x="24" y="{y + 22}" fill="#9aa4b2" font-size="14">{label}</text>')
        svg.append(f'<rect x="{pad_left}" y="{y + 6}" width="{w}" height="26" rx="5" fill="{color}"/>')
        svg.append(
            f'<text x="{pad_left + w + 8}" y="{y + 25}" fill="#e6edf3" '
            f'font-size="14" font-weight="600">{value:,} {unit}</text>'
        )
    svg.append("</svg>")
    path.write_text("\n".join(svg), encoding="utf-8")


def main() -> None:
    counter = get_counter()
    RESULTS.mkdir(parents=True, exist_ok=True)

    caveman = run_caveman(counter)
    ponytail = run_ponytail(counter)
    data = {
        "token_backend": counter.backend,
        "caveman": caveman,
        "ponytail": ponytail,
    }

    (RESULTS / "results.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    # Charts
    bar_chart(
        BENCH / "caveman-compression.svg",
        "Caveman — input tokens for the shop codebase",
        [
            ("Full dump", caveman["full_dump_tokens"], "#f97316"),
            ("Caveman-compressed", caveman["compressed_tokens"], "#22c55e"),
        ],
        "tok",
    )
    bar_chart(
        BENCH / "ponytail-loc.svg",
        "Ponytail — lines of code for one feature",
        [
            ("Over-engineered", ponytail["over_engineered_loc"], "#f97316"),
            ("Ponytail-minimal", ponytail["minimal_loc"], "#22c55e"),
        ],
        "LOC",
    )

    md = f"""# Benchmark results

_Token backend: `{counter.backend}`_

Regenerate with `python3 benchmarks/run_benchmark.py`. The same counter measures
both sides of each comparison, so the reduction percentages are stable across
backends even when absolute counts shift.

## Caveman — input token compression (what the agent *reads*)

The whole shop codebase, dumped vs. compressed to imports + signatures.

| Metric | Value |
|---|---|
| Java files | {caveman['files']} |
| Full-dump tokens | {caveman['full_dump_tokens']:,} |
| Caveman-compressed tokens | {caveman['compressed_tokens']:,} |
| **Input token reduction** | **{caveman['token_reduction_pct']}%** |

![caveman](caveman-compression.svg)

## Ponytail — output / lines-of-code (what the agent *writes*)

One feature — {ponytail['feature']} — implemented over-engineered vs minimal.

| Metric | Over-engineered | Ponytail-minimal | Reduction |
|---|---|---|---|
| Lines of code | {ponytail['over_engineered_loc']} | {ponytail['minimal_loc']} | **{ponytail['loc_reduction_pct']}%** |
| Tokens | {ponytail['over_engineered_tokens']:,} | {ponytail['minimal_tokens']:,} | **{ponytail['token_reduction_pct']}%** |

![ponytail](ponytail-loc.svg)
"""
    (RESULTS / "results.md").write_text(md, encoding="utf-8")

    print(f"backend           : {counter.backend}")
    print(f"caveman  full/comp: {caveman['full_dump_tokens']:,} -> "
          f"{caveman['compressed_tokens']:,} ({caveman['token_reduction_pct']}% off)")
    print(f"ponytail LOC      : {ponytail['over_engineered_loc']} -> "
          f"{ponytail['minimal_loc']} ({ponytail['loc_reduction_pct']}% off)")
    print(f"ponytail tokens   : {ponytail['over_engineered_tokens']:,} -> "
          f"{ponytail['minimal_tokens']:,} ({ponytail['token_reduction_pct']}% off)")
    print("wrote benchmarks/results/results.json, results.md, and 2 SVG charts")


if __name__ == "__main__":
    main()
