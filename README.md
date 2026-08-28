# Ponytail vs Caveman vs Karpathy

A hands-on workshop comparing three ways to make an AI coding agent leaner:

- **[Ponytail](https://github.com/dietrichgebert/ponytail)** — teaches the agent to *write less code*.
- **[Caveman](https://github.com/juliusbrussee/caveman)** — teaches the agent to *spend fewer tokens saying and reading things*.
- **[Karpathy Guidelines](https://github.com/multica-ai/andrej-karpathy-skills/blob/main/skills/karpathy-guidelines/SKILL.md)** — teaches the agent to *write the right, minimal, verified code* with discipline.

They all sound similar ("be leaner") but act at **different stages of the same
pipe**. This repo explains the philosophy of each, when to reach for which, how
to turn them on with a session-start hook, how to turn them **fully off so they
cost zero tokens**, and it ships a runnable benchmark over a small **shop**
codebase so you can show real numbers on stage.

> Built as a companion to [`graphify-token-demo`](https://github.com/ma-sharifi/graphify-token-demo)
> and reuses the same "shop" fixture idea so the three tools can be compared like-for-like.

---

## TL;DR — which one when?

| If you want to… | Use | Because |
|---|---|---|
| Stop the agent gold-plating simple features | **Ponytail** | It refuses to write code that doesn't need to exist |
| Cut the cost of the agent *reading* big files, logs, diffs, search output | **Caveman** (proxy) | It compresses the input payload before the API call |
| Shorter, terser agent replies | **Caveman** (skill) | "why use many token when few token do trick" |
| A non-trivial change where a wrong assumption is expensive | **Karpathy** | It makes the agent state assumptions & verify before coding |
| Surgical edits that must not touch unrelated code | **Karpathy** | "Touch only what you must. Clean up only your own mess." |
| Keep a large legacy codebase, just make edits cheap & lean | **All three** | Caveman shrinks reads, Ponytail/Karpathy shrink writes |
| A greenfield feature sprint | **Ponytail first** | The biggest waste is code written that was never needed |
| Nothing — you're on a tiny, already-terse task | **None** | They all add a little overhead; see "honest numbers" below |

---

## The two philosophies

### 🎀 Ponytail — "The best code is the code you never wrote."

Ponytail is a **plugin / ruleset**. Before the agent writes anything, it walks a
**decision ladder**:

1. Does this need to exist at all? *(skip the feature)*
2. Is it already in this codebase? *(reuse)*
3. Is it in the standard library? *(don't reinvent)*
4. Is it a native platform feature?
5. Is it an already-installed dependency?
6. Can it be one line?
7. *Only then* — write minimal working code.

It optimizes the **output** side: fewer lines, fewer abstractions, fewer files.
Crucially it is "lazy about solutions, never negligent about reading" — the
agent still analyses the code thoroughly; it just declines to *add* what isn't
needed. Safety/validation code is left untouched.

### 🪨 Caveman — "why use many token when few token do trick."

Caveman is a **compression system** with two independent products:

- **Caveman Proxy** — sits between the agent and the provider and compresses the
  **input** the agent reads: JSON (70–90% off), logs (85–95%), code
  (40–70%, keep imports + signatures, elide bodies), diffs, search results.
  Benchmarked at **33.2% fewer provider-reported input tokens**, byte-exact
  recoverable.
- **Caveman Skill** — makes the agent's **output** terse (`lite`/`full`/`ultra`,
  plus classical-Chinese "wenyan" variants). ~65% average output reduction on
  representative tasks.

It optimizes **both ends of the wire**, but its headline trick is squeezing the
**input** — the part Ponytail doesn't touch.

### 🧠 Karpathy Guidelines — "Minimum code that solves the problem. Nothing speculative."

Karpathy Guidelines is a **skill of four behavioral rules**, derived from Andrej
Karpathy's notes on LLM coding pitfalls. It biases toward **caution over speed**
on non-trivial work:

1. **Think before coding** — state assumptions explicitly; if multiple
   interpretations exist, surface them instead of silently picking one; ask when
   unclear.
2. **Simplicity first** — minimum code, nothing speculative; no abstractions for
   single-use code; "if you write 200 lines and it could be 50, rewrite it."
3. **Surgical changes** — touch only what you must; don't refactor working code
   or delete pre-existing dead code; match existing style.
4. **Goal-driven execution** — turn the task into verifiable success criteria and
   loop until they pass ("Add validation" → "write tests for invalid inputs, then
   make them pass").

Rule 2 overlaps Ponytail — both refuse over-engineering. But Karpathy is about
**disciplined change**, not pure brevity: it will happily spend a few extra lines
or tokens stating assumptions (rule 1) and defining verification (rule 4), and it
adds a dimension neither other tool has — **scope discipline** (rule 3).

---

## Side-by-side

| | 🎀 Ponytail | 🪨 Caveman | 🧠 Karpathy Guidelines |
|---|---|---|---|
| **One-liner** | Write less code | Use fewer tokens | Write the *right*, minimal, verified code |
| **Acts at** | model → code written | reads in (proxy) + says out (skill) | model → code written (how) |
| **Optimizes** | Output (LOC, abstractions) | Input (proxy) **and** output (skill) | Correctness + restraint + scope |
| **Mechanism** | Decision-ladder ruleset each turn | Compression proxy + terse-output skill | 4-rule guideline skill in context |
| **Touches provider traffic?** | No — steers generation | Proxy routes it through a local engine | No — steers generation |
| **Reversible / lossless?** | N/A (guidance) | Proxy: byte-exact recovery | N/A (guidance) |
| **Form factor** | Plugin + `/ponytail` | CLI + MCP + `/caveman` | A loaded skill (e.g. `skills add`) |
| **Headline** | −54% LOC, −22% tok (agentic) | −33.2% input (proxy); −65% output (skill) | same minimal code as Ponytail + explicit assumptions/verification |
| **Extra dimension** | — | input compression | **scope discipline + verification** |
| **Best at** | Stopping over-engineering | Cheap reads of big context | High-stakes/ambiguous changes |
| **License** | MIT (plugin) | MIT (skill/CLI) + BSL-1.1 (engine) | MIT |

**They compose.** Caveman shrinks what the agent *reads in*; Ponytail and
Karpathy shrink what it *writes out* — Ponytail for pure brevity, Karpathy for
brevity **plus** a stated-assumptions/verification paper trail. On a maintenance
task over a large repo, Caveman (read cheaply) + Karpathy (change surgically and
verifiably) is a strong pairing; Ponytail + Karpathy converge on the same minimal
code from two angles.

---

## Install & use (Claude Code)

### Ponytail
```bash
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```
Commands:
```
/ponytail [lite|full|ultra|off]   # intensity
/ponytail-review                  # flag over-engineering in the current diff
/ponytail-audit                   # scan the whole repo for complexity
/ponytail-debt                    # ledger of deferred shortcuts
/ponytail-gain                    # show the LOC/token savings
```
Default mode via `PONYTAIL_DEFAULT_MODE=lite|full|ultra|off` or
`~/.config/ponytail/config.json`.

### Caveman
```bash
npm install -g @caveman-ai/cli && caveman setup --install
caveman claude            # wrap Claude Code through the proxy
# skill only:
npx skills add JuliusBrussee/caveman
```
Commands:
```
/caveman [lite|full|ultra|off]    # output terseness
caveman shrink -- pnpm test       # compress a noisy command's output
caveman stats                     # session token report
```

### Karpathy Guidelines
It's a skill — load it into your agent (e.g. via a skills manager) and it applies
its four rules while writing/reviewing/refactoring:
```bash
npx skills add multica-ai/andrej-karpathy-skills   # or copy the SKILL.md into your skills dir
```
There's no proxy and no intensity knob — it's guidance text. "Off" means simply
not loading it (see HOOKS.md).

See **[HOOKS.md](HOOKS.md)** for turning them on automatically at session start
and off to zero cost.

---

## The benchmark (real numbers for your slides)

A runnable harness over the **[`shop/`](shop/)** fixture — a small, realistic
plain-Java shop domain (model, inventory, pricing, payment, order, notification).

```bash
python3 benchmarks/run_benchmark.py     # writes benchmarks/results/*
bash   benchmarks/verify_equivalence.sh # proves the ponytail rewrite is behaviour-identical
```

It measures each optimizer on the thing it actually acts on:

- **Caveman** → dump the whole shop codebase vs. Caveman-style compression
  (keep imports + signatures, elide bodies): **input-token** reduction.
- **Ponytail vs Karpathy** → one feature (shipping cost) written over-engineered
  vs. Ponytail-minimal vs. Karpathy: **LOC** and **output-token** comparison.
- **Footprint** → how many input tokens each guideline skill costs just by being
  loaded every turn (Karpathy's skill text is vendored and measured here).

Latest run (see [`benchmarks/results/results.md`](benchmarks/results/results.md)
for the live tables and charts):

| Optimizer | Metric | Before | After | Reduction |
|---|---|--:|--:|--:|
| 🪨 Caveman | input tokens (whole codebase) | 6,914 | 3,673 | **~47%** |
| 🎀 Ponytail | lines of code (one feature) | 151 | 24 | **~84%** |
| 🎀 Ponytail | output tokens (one feature) | 2,046 | 417 | **~80%** |
| 🧠 Karpathy | lines of code (same feature) | 151 | 24 | **~84%** |
| 🧠 Karpathy | output tokens (same feature) | 2,046 | 678 | **~67%** |

**The punchline:** Ponytail and Karpathy produce the *same 24-line code* — the
difference is Karpathy spends ~260 more output tokens documenting its assumptions
and verification (its rules 1 & 4). Same result, deliberate paper trail. All three
implementations are verified behaviourally identical across 36 input combinations
by `verify_equivalence.sh`.

> **Token backend.** The harness uses OpenAI's real `o200k_base` BPE via
> `tiktoken` when its vocab is available locally, and a deterministic estimator
> otherwise. Because the *same* counter measures both sides, the **reduction %
> is honest either way**; only absolute counts shift a little. The numbers above
> were produced with the estimator in a sandbox — run it locally with `tiktoken`
> installed for exact counts.

### Honest numbers (say this out loud in the workshop)

- **Ponytail ≈ Karpathy on code.** On a well-specified simple feature both bottom
  out at the same minimal implementation. Karpathy's "savings" are smaller *only*
  because it deliberately spends tokens on assumptions + verification — that's the
  feature, not a loss.
- Ponytail's ~80–84% here is a **single, isolated feature**. Across a *whole
  agentic session* (12 real tickets) the maintainers measure **~54% LOC / ~22%
  tokens** — the cut is near zero on code that was already minimal.
- Caveman's skill **adds ~1–1.5k input tokens per turn**. On short, already-terse
  tasks whole-session savings can go **net-negative**. Its real wins are the
  **proxy's input compression**, plus readability and speed.
- Every guideline that lives in context is **paid for every turn** — the vendored
  Karpathy skill measures ~850 tokens/turn here. Cheap, but not free.

---

## Repo layout

```
Ponytail-vs-Caveman/
├── README.md              ← you are here
├── WORKSHOP.md            ← 45-min run-of-show / talk track
├── HOOKS.md               ← activate at session start · deactivate to zero tokens
├── BENCHMARKS.md          ← methodology & how to reproduce
├── CLAUDE.md              ← notes for agents working in this repo
├── shop/                  ← the shop fixture (plain Java, compiles & runs)
├── benchmarks/
│   ├── run_benchmark.py   ← the token benchmark (3-way + footprint)
│   ├── token_counter.py   ← tiktoken w/ deterministic fallback
│   ├── verify_equivalence.sh
│   ├── scenarios/ponytail/{over_engineered,minimal,karpathy}/ShippingCalculator.java
│   ├── reference/         ← vendored Karpathy SKILL.md (measured for footprint)
│   └── results/           ← generated results.json / results.md
├── web/                   ← static side-by-side comparison UI (open index.html)
├── .claude/settings.json  ← example SessionStart hook
└── scripts/{enable,disable}-hooks.sh
```

## License

MIT — see [LICENSE](LICENSE). Ponytail, Caveman, and Karpathy Guidelines are
third-party projects with their own licenses (linked above); this repo only
teaches and benchmarks them. The Karpathy `SKILL.md` is vendored verbatim under
`benchmarks/reference/` (MIT) solely to measure its footprint — see the notice there.
