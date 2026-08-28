# Benchmark results

_Token backend: `estimate:regex-v1`_

Regenerate with `python3 benchmarks/run_benchmark.py`. The same counter measures
every side of each comparison, so the reduction percentages are stable across
backends even when absolute counts shift.

## Caveman — input token compression (what the agent *reads*)

The whole shop codebase, dumped vs. compressed to imports + signatures.

| Metric | Value |
|---|---|
| Java files | 18 |
| Full-dump tokens | 6,914 |
| Caveman-compressed tokens | 3,673 |
| **Input token reduction** | **46.9%** |

![caveman](../caveman-compression.svg)

## Ponytail vs Karpathy — output for one feature (what the agent *writes*)

shipping cost calculator (weight + zone + loyalty), implemented three ways. Over-engineered is the baseline an
eager agent tends to produce.

| Variant | Lines of code | LOC vs baseline | Output tokens | Tokens vs baseline |
|---|--:|--:|--:|--:|
| Over-engineered | 151 | — | 2,046 | — |
| Ponytail-minimal | 24 | **-84.1%** | 417 | **-79.6%** |
| Karpathy | 24 | **-84.1%** | 678 | **-66.9%** |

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
| Karpathy Guidelines (measured here) | **850 tokens** |
| Caveman skill (documented) | ~1000-1500 (maintainer-reported) |
| Ponytail ruleset (documented) | injected each turn (see project) |

Only the Karpathy skill text is vendored in this repo, so only it is *measured*;
the others are the maintainers' reported figures.
