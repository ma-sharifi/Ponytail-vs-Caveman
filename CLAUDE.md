# Notes for agents working in this repo

This is a **workshop** repo comparing three ways to make an AI agent leaner —
[Ponytail](https://github.com/dietrichgebert/ponytail) (write less code),
[Caveman](https://github.com/juliusbrussee/caveman) (spend fewer tokens), and
[Karpathy Guidelines](https://github.com/multica-ai/andrej-karpathy-skills/blob/main/skills/karpathy-guidelines/SKILL.md)
(write the right, minimal, verified code). It is a teaching artifact, not a product.

## Layout
- `shop/` — plain-Java fixture (the benchmark corpus). Must keep compiling with
  `javac`. No framework, no build tool.
- `benchmarks/` — Python harness (`run_benchmark.py`, `token_counter.py`) + the
  Ponytail/Karpathy scenario Java files + `verify_equivalence.sh` +
  `reference/` (vendored Karpathy SKILL.md, measured for footprint).
- `web/` — static comparison UI that reads `benchmarks/results/results.json`.
- `README.md`, `WORKSHOP.md`, `HOOKS.md`, `BENCHMARKS.md` — the workshop content.

## When you change things
- Edited the shop fixture or a scenario? Re-run:
  ```bash
  python3 benchmarks/run_benchmark.py
  bash   benchmarks/verify_equivalence.sh
  ```
  and update the number tables in `README.md` / `BENCHMARKS.md` if they moved a lot.
- `benchmarks/results/` is generated but committed so the web UI and README work
  without a Python run.
- Keep the three `ShippingCalculator.java` implementations (over_engineered,
  minimal, karpathy) **behaviourally identical** — `verify_equivalence.sh` must
  stay green.
- `benchmarks/reference/karpathy-guidelines.SKILL.md` is vendored verbatim (MIT);
  don't edit it — the footprint number is measured from it.

## Style
Practice what the repo preaches: keep changes minimal and don't add abstractions
the workshop doesn't need. (Ponytail would tell you the same.)
