# Benchmark results

_Token backend: `estimate:regex-v1`_

Regenerate with `python3 benchmarks/run_benchmark.py`. The same counter measures
both sides of each comparison, so the reduction percentages are stable across
backends even when absolute counts shift.

## Caveman — input token compression (what the agent *reads*)

The whole shop codebase, dumped vs. compressed to imports + signatures.

| Metric | Value |
|---|---|
| Java files | 18 |
| Full-dump tokens | 6,914 |
| Caveman-compressed tokens | 3,673 |
| **Input token reduction** | **46.9%** |

![caveman](caveman-compression.svg)

## Ponytail — output / lines-of-code (what the agent *writes*)

One feature — shipping cost calculator (weight + zone + loyalty) — implemented over-engineered vs minimal.

| Metric | Over-engineered | Ponytail-minimal | Reduction |
|---|---|---|---|
| Lines of code | 151 | 24 | **84.1%** |
| Tokens | 2,046 | 417 | **79.6%** |

![ponytail](ponytail-loc.svg)
