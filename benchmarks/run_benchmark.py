#!/usr/bin/env python3
"""Ponytail vs Caveman vs Karpathy — reproducible token benchmark.

Three optimizers, measured on the axis each actually acts on:

  * CAVEMAN   — *input* tokens. How many tokens does the shop codebase cost when
                dumped whole vs after Caveman-style code compression (keep
                imports + signatures, elide bodies)? This is what the Caveman
                proxy does to what an agent *reads*.

  * PONYTAIL  — *output* tokens + lines of code. One feature (shipping cost)
                written the over-engineered way an eager agent tends to, vs the
                minimal "ponytail" way. This is what the Ponytail ruleset does to
                what an agent *writes*.

  * KARPATHY  — same feature again, written to the Karpathy Guidelines: minimal
                code (like Ponytail) but with assumptions + verification made
                explicit. Shows the small token premium discipline costs.

Plus a *footprint* measurement: how many input tokens each guideline skill costs
just by being loaded into context every turn.

Run:  python3 benchmarks/run_benchmark.py
Outputs: benchmarks/results/results.json, results.md, and SVG charts.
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
SCEN = BENCH / "scenarios" / "ponytail"

BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
LINE_COMMENT = re.compile(r"//[^\n]*")
CONTROL_KEYWORDS = ("if", "for", "while", "switch", "catch", "try", "else", "do", "synchronized")

# Colors reused by the charts and the web UI.
C_BASE = "#f97316"      # over-engineered / full dump (orange)
C_PONY = "#ec4899"      # ponytail (pink)
C_KARP = "#a855f7"      # karpathy (purple)
C_GOOD = "#22c55e"      # compressed / good (green)


def strip_comments(src: str) -> str:
    return LINE_COMMENT.sub("", BLOCK_COMMENT.sub("", src))


def code_lines(src: str) -> int:
    """Non-blank, non-comment lines of code."""
    return sum(1 for line in strip_comments(src).splitlines() if line.strip())


def compress_java(src: str) -> str:
    """Caveman-style skeleton: keep structure, elide method bodies."""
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
            out.append(line[: line.index("{")].rstrip() + " { ... }")
            net = opens - closes
            if net > 0:
                in_body = True
                body_depth = depth
                depth += net
            continue

        out.append(line.rstrip())
        depth += opens - closes

    text = re.sub(r"\n{3,}", "\n\n", "\n".join(out))
    return text.strip() + "\n"


def pct(before: int, after: int) -> float:
    return 0.0 if before == 0 else round((before - after) / before * 100, 1)


def run_caveman(counter) -> dict:
    files = sorted(SHOP_SRC.rglob("*.java"))
    full = "\n\n".join(f"// FILE: {p.relative_to(ROOT).as_posix()}\n{p.read_text('utf-8')}" for p in files)
    comp = "\n\n".join(f"// FILE: {p.relative_to(ROOT).as_posix()}\n{compress_java(p.read_text('utf-8'))}" for p in files)
    full_t, comp_t = counter.count(full), counter.count(comp)
    return {
        "files": len(files),
        "full_dump_tokens": full_t,
        "compressed_tokens": comp_t,
        "token_reduction_pct": pct(full_t, comp_t),
    }


def run_feature(counter) -> dict:
    variants = {
        "over_engineered": SCEN / "over_engineered" / "ShippingCalculator.java",
        "ponytail": SCEN / "minimal" / "ShippingCalculator.java",
        "karpathy": SCEN / "karpathy" / "ShippingCalculator.java",
    }
    out = {"feature": "shipping cost calculator (weight + zone + loyalty)", "variants": {}}
    for name, path in variants.items():
        src = path.read_text("utf-8")
        out["variants"][name] = {"loc": code_lines(src), "tokens": counter.count(src)}

    base_loc = out["variants"]["over_engineered"]["loc"]
    base_tok = out["variants"]["over_engineered"]["tokens"]
    for name in ("ponytail", "karpathy"):
        v = out["variants"][name]
        v["loc_reduction_pct"] = pct(base_loc, v["loc"])
        v["token_reduction_pct"] = pct(base_tok, v["tokens"])
    return out


def run_footprint(counter) -> dict:
    """Per-turn context cost of each guideline skill, where measurable.

    Only the Karpathy skill text is vendored here, so it is *measured*. The
    Ponytail and Caveman-skill numbers are the maintainers' documented figures,
    labelled as such — do not treat them as measured by this harness.
    """
    karpathy_md = BENCH / "reference" / "karpathy-guidelines.SKILL.md"
    measured = counter.count(karpathy_md.read_text("utf-8"))
    return {
        "karpathy_skill_tokens_measured": measured,
        "documented": {
            "caveman_skill_per_turn": "~1000-1500 (maintainer-reported)",
            "ponytail_ruleset_per_turn": "injected each turn (see project)",
        },
    }


# --- tiny hand-rolled SVG bar chart (no dependencies) ----------------------

def bar_chart(path: Path, title: str, rows: list[tuple[str, int, str]], unit: str) -> None:
    width, row_h, pad_top, pad_left = 660, 48, 66, 200
    height = pad_top + row_h * len(rows) + 26
    max_val = max((v for _, v, _ in rows), default=1) or 1
    bar_area = width - pad_left - 90

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="ui-sans-serif,system-ui,sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#0b0f17"/>',
        f'<text x="24" y="38" fill="#e6edf3" font-size="19" font-weight="700">{title}</text>',
    ]
    for i, (label, value, color) in enumerate(rows):
        y = pad_top + i * row_h
        w = int(bar_area * value / max_val)
        svg.append(f'<text x="24" y="{y + 23}" fill="#9aa4b2" font-size="13">{label}</text>')
        svg.append(f'<rect x="{pad_left}" y="{y + 6}" width="{max(w,2)}" height="28" rx="5" fill="{color}"/>')
        svg.append(
            f'<text x="{pad_left + max(w,2) + 8}" y="{y + 26}" fill="#e6edf3" '
            f'font-size="13" font-weight="600">{value:,} {unit}</text>'
        )
    svg.append("</svg>")
    path.write_text("\n".join(svg), encoding="utf-8")


def main() -> None:
    counter = get_counter()
    RESULTS.mkdir(parents=True, exist_ok=True)

    caveman = run_caveman(counter)
    feature = run_feature(counter)
    footprint = run_footprint(counter)
    v = feature["variants"]

    data = {
        "token_backend": counter.backend,
        "caveman": caveman,
        "feature": feature,
        "footprint": footprint,
    }
    (RESULTS / "results.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    # Charts
    bar_chart(
        BENCH / "caveman-compression.svg",
        "Caveman — input tokens for the shop codebase",
        [("Full dump", caveman["full_dump_tokens"], C_BASE),
         ("Caveman-compressed", caveman["compressed_tokens"], C_GOOD)],
        "tok",
    )
    bar_chart(
        BENCH / "feature-loc.svg",
        "One feature — lines of code",
        [("Over-engineered", v["over_engineered"]["loc"], C_BASE),
         ("Ponytail-minimal", v["ponytail"]["loc"], C_PONY),
         ("Karpathy", v["karpathy"]["loc"], C_KARP)],
        "LOC",
    )
    bar_chart(
        BENCH / "feature-tokens.svg",
        "One feature — output tokens",
        [("Over-engineered", v["over_engineered"]["tokens"], C_BASE),
         ("Ponytail-minimal", v["ponytail"]["tokens"], C_PONY),
         ("Karpathy", v["karpathy"]["tokens"], C_KARP)],
        "tok",
    )

    md = f"""# Benchmark results

_Token backend: `{counter.backend}`_

Regenerate with `python3 benchmarks/run_benchmark.py`. The same counter measures
every side of each comparison, so the reduction percentages are stable across
backends even when absolute counts shift.

## Caveman — input token compression (what the agent *reads*)

The whole shop codebase, dumped vs. compressed to imports + signatures.

| Metric | Value |
|---|---|
| Java files | {caveman['files']} |
| Full-dump tokens | {caveman['full_dump_tokens']:,} |
| Caveman-compressed tokens | {caveman['compressed_tokens']:,} |
| **Input token reduction** | **{caveman['token_reduction_pct']}%** |

![caveman](../caveman-compression.svg)

## Ponytail vs Karpathy — output for one feature (what the agent *writes*)

{feature['feature']}, implemented three ways. Over-engineered is the baseline an
eager agent tends to produce.

| Variant | Lines of code | LOC vs baseline | Output tokens | Tokens vs baseline |
|---|--:|--:|--:|--:|
| Over-engineered | {v['over_engineered']['loc']} | — | {v['over_engineered']['tokens']:,} | — |
| Ponytail-minimal | {v['ponytail']['loc']} | **-{v['ponytail']['loc_reduction_pct']}%** | {v['ponytail']['tokens']:,} | **-{v['ponytail']['token_reduction_pct']}%** |
| Karpathy | {v['karpathy']['loc']} | **-{v['karpathy']['loc_reduction_pct']}%** | {v['karpathy']['tokens']:,} | **-{v['karpathy']['token_reduction_pct']}%** |

![loc](../feature-loc.svg)

![tokens](../feature-tokens.svg)

**Reading it:** Ponytail and Karpathy converge on essentially the same minimal
*code* — the decision ladder and "simplicity first" bottom out in the same place.
The difference is that Karpathy spends a few extra output tokens making its
**assumptions and verification criteria explicit** (its rules 1 and 4), a
deliberate "caution over speed" trade. All three are verified behaviourally
identical by `verify_equivalence.sh`.

## Footprint — what each guideline costs you per turn

A guideline that lives in context is paid for on every turn.

| Skill | Per-turn input cost |
|---|---|
| Karpathy Guidelines (measured here) | **{footprint['karpathy_skill_tokens_measured']:,} tokens** |
| Caveman skill (documented) | {footprint['documented']['caveman_skill_per_turn']} |
| Ponytail ruleset (documented) | {footprint['documented']['ponytail_ruleset_per_turn']} |

Only the Karpathy skill text is vendored in this repo, so only it is *measured*;
the others are the maintainers' reported figures.
"""
    (RESULTS / "results.md").write_text(md, encoding="utf-8")

    print(f"backend           : {counter.backend}")
    print(f"caveman  full/comp: {caveman['full_dump_tokens']:,} -> "
          f"{caveman['compressed_tokens']:,} ({caveman['token_reduction_pct']}% off)")
    for name in ("over_engineered", "ponytail", "karpathy"):
        vv = v[name]
        extra = "" if name == "over_engineered" else f" ({vv['loc_reduction_pct']}% LOC / {vv['token_reduction_pct']}% tok off)"
        print(f"feature {name:16s}: {vv['loc']} LOC, {vv['tokens']:,} tok{extra}")
    print(f"footprint karpathy: {footprint['karpathy_skill_tokens_measured']:,} tokens/turn (measured)")
    print("wrote benchmarks/results/results.json, results.md, and 3 SVG charts")


if __name__ == "__main__":
    main()
