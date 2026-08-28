# Benchmark methodology

The goal is **credible, reproducible numbers** you can show on stage — measuring
each tool on the axis it actually optimizes, with the overhead included.

## What is measured

| Tool | Axis | Method |
|---|---|---|
| 🪨 Caveman | **Input** tokens | Concatenate every `shop/**/*.java` file ("full dump"), then compress each file to imports + signatures with method bodies elided, and count tokens on both. |
| 🎀 Ponytail | **Output** tokens + **LOC** | Implement one feature (shipping cost) two ways — over-engineered vs minimal — and count non-blank/non-comment lines and tokens on each. |

Why split this way: Caveman's headline value is compressing the payload the agent
**reads**; Ponytail's is reducing the code the agent **writes**. Measuring both on
"tokens" alone would hide what each is for.

## The corpus

[`shop/`](shop/) — a small, realistic plain-Java shop domain (model, inventory,
pricing, payment, order, notification). It compiles and runs with `javac`/`java`,
no framework. Same fixture idea as `graphify-token-demo`, so results line up
across workshops.

## Token counting

`benchmarks/token_counter.py`:

1. **Preferred:** OpenAI `o200k_base` BPE via `tiktoken` — the same tokenizer
   family the numbers would bill against.
2. **Fallback:** a deterministic regex estimator, used automatically when the BPE
   vocab can't be loaded (offline / restricted network).

**Why the fallback is still honest:** every comparison runs *both sides through
the same counter*, so the **reduction percentage is stable** regardless of
backend. Only the absolute token counts shift a little. The `results.json`
records which backend produced the run (`token_backend`).

For exact billing-grade counts, run locally with `tiktoken` installed:
```bash
pip install tiktoken
python3 benchmarks/run_benchmark.py     # will print backend: tiktoken:o200k_base
```

## The Caveman compressor

`compress_java()` in `run_benchmark.py` models Caveman's documented code strategy
("keep imports/signatures, elide bodies, 40–70%"):

- strip block and line comments,
- keep `package`, `import`, type declarations, fields, and method **signatures**,
- replace each method body with `{ ... }`.

It's a line-based brace tracker — deliberately simple, and sufficient for the flat
one-type-per-file shop sources. Inspect any file's skeleton:
```bash
python3 - <<'PY'
import sys; sys.path.insert(0, "benchmarks")
from run_benchmark import compress_java, ROOT
p = ROOT/"shop/src/main/java/com/example/shop/pricing/PricingService.java"
print(compress_java(p.read_text()))
PY
```

## The Ponytail scenario

`benchmarks/scenarios/ponytail/`:
- `over_engineered/ShippingCalculator.java` — strategy pattern + factory + builder
  + result wrapper + rules metadata, for a 3-line calculation.
- `minimal/ShippingCalculator.java` — same behaviour, rates on the enum, one
  method.

`verify_equivalence.sh` compiles both plus `Equivalence.java` and asserts
**identical output across 36 input combinations** (6 weights × 3 zones × 2
loyalty flags). This is the "100% safety maintained" claim, checked — Ponytail
cuts the code, not the behaviour.

## Reproduce

```bash
python3 benchmarks/run_benchmark.py       # → benchmarks/results/results.{json,md} + SVGs
bash   benchmarks/verify_equivalence.sh   # → "OK: 36 input combinations, identical results."
```

## Latest sandbox run (estimator backend)

| Tool | Metric | Before | After | Reduction |
|---|---|--:|--:|--:|
| 🪨 Caveman | input tokens, whole codebase | 6,914 | 3,673 | ~47% |
| 🎀 Ponytail | lines of code, one feature | 151 | 24 | ~84% |
| 🎀 Ponytail | output tokens, one feature | 2,046 | 417 | ~80% |

## Reading the numbers honestly

- **Ponytail single-feature ≠ whole session.** ~80–84% here is one isolated,
  over-engineering-prone feature. The maintainers' *agentic* benchmark over 12
  real tickets lands at **~54% LOC / ~22% tokens** — near-zero on already-minimal
  code.
- **Caveman skill has overhead.** The output skill adds ~1–1.5k input tokens per
  turn; on short, terse tasks whole-session savings can go **net-negative**. The
  durable win is the **proxy's ~33% input reduction** (byte-exact recoverable) —
  which is exactly the axis this benchmark's Caveman column measures.
