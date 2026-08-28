# Workshop run-of-show — Ponytail vs Caveman vs Karpathy (~50 min)

A talk track you can read almost verbatim. Timings are a guide.

## 0. Setup (before the room arrives)
- `python3 benchmarks/run_benchmark.py` so `benchmarks/results/` is fresh.
- Open `web/index.html` in a browser (or `python3 -m http.server -d web 8000`).
- Have a Claude Code session ready with both tools installed.

---

## 1. The hook (2 min)
> "Three tools. All promise a leaner agent. They sound like competitors. They're
> not — they act at **different stages of the same pipe.** By the end you'll know
> exactly which one to reach for, how to switch them on before a session even
> starts, and how to switch them off so they cost you *nothing*."

Draw the pipe on the whiteboard:

```
  codebase / logs / diffs  ──►  [ CONTEXT ]  ──►  model  ──►  code it writes
        Caveman proxy shrinks THIS            Caveman skill   Ponytail shrinks THIS
                                                              Karpathy shapes HOW it's written
```

---

## 2. Philosophy of each (8 min)

**Ponytail — "the best code is the code you never wrote."** Walk the decision
ladder (README). The point isn't terseness, it's *refusing to build what isn't
needed*. Show the famous traps: a date picker that an eager agent turns into 404
lines, done properly in 23.

**Caveman — "why use many token when few token do trick."** Two products:
- Proxy: compresses what the agent **reads** (input) — JSON, logs, code, diffs.
- Skill: compresses what the agent **says** (output) — terse replies.

**Karpathy Guidelines — "minimum code that solves the problem. Nothing
speculative."** Four rules: (1) think before coding & state assumptions, (2)
simplicity first, (3) surgical changes, (4) verify against success criteria.
Rule 2 overlaps Ponytail; the rest is *discipline* — ask before assuming, don't
touch unrelated code, define how you'll know it's right. It's the "senior
engineer" voice, not just the "write less" voice.

One-line takeaway to write on the board:
> **Ponytail = write less. Caveman = spend less per word (and per read).
> Karpathy = write the right, minimal, verified thing.**

---

## 3. When to use which (5 min)
Put up the decision table from the README. Force the room to answer four
scenarios:
1. *Greenfield feature sprint* → **Ponytail** (biggest waste is unneeded code).
2. *Refactor across a huge legacy repo* → **Caveman proxy** to read cheaply, **+
   Karpathy** so edits stay surgical and verified.
3. *An ambiguous ticket where guessing wrong is expensive* → **Karpathy** (it
   forces assumptions to the surface before code is written).
4. *A five-line bug fix on a terse file* → **None** — overhead outweighs it.

---

## 4. Turn them on — before the session (6 min)
Open `.claude/settings.json` and `scripts/enable-hooks.sh`. Explain the
`SessionStart` hook: it sets each tool's default mode **before the first prompt**.
Run `claude --debug` to show the hook firing. (Full detail: `HOOKS.md`.)

Key line:
> "The SessionStart hook is how you decide the *starting posture* of a session —
> including starting it fully off."

---

## 5. Turn them off — to zero tokens (5 min)
This is the part people get wrong. Draw the distinction:
- `/ponytail off` and `/caveman off` stop *further* injection — fast, but the
  text may still be loaded.
- **Zero tokens** = keep the text out of context: open in `off`, or
  `/plugin uninstall ponytail@ponytail`; don't load the Caveman skill; run
  `claude` unwrapped for the proxy.
- The **Caveman proxy is already zero agent-tokens** — it compresses *outside* the
  context window. That surprises people; let it land.

---

## 6. The benchmark — real numbers (10 min)
Live-run:
```bash
python3 benchmarks/run_benchmark.py
bash   benchmarks/verify_equivalence.sh
```
Then open `web/index.html` and walk the side-by-side:
- **Caveman**: whole shop codebase 6,914 → 3,673 input tokens (~47% off) by
  keeping imports + signatures and eliding bodies. Show a compressed file — it's
  still readable structure.
- **Ponytail**: one feature, 151 → 24 LOC (~84%), 2,046 → 417 output tokens
  (~80%). "Less code, same result."
- **Karpathy**: the *same 24-line code* as Ponytail — but 678 output tokens, not
  417. Show why: the extra ~260 tokens are the stated assumptions + verification
  block. **This is the money moment**: "Ponytail and Karpathy write the same code.
  Karpathy just shows its work." All three pass the equivalence check across 36
  input combinations.
- **Footprint**: the Karpathy skill costs ~850 input tokens/turn just to be
  loaded — a guideline in context is paid for every turn.

Then the honesty slide (say it out loud):
- Ponytail ≈ Karpathy on code; Karpathy's smaller token cut is the deliberate cost
  of assumptions + verification, not a loss.
- Ponytail's 80%+ is one isolated feature; a whole agentic session is ~54% LOC /
  ~22% tokens.
- The Caveman *skill* adds ~1–1.5k input tokens/turn and can go net-negative on
  tiny tasks; its durable win is the **proxy**.

> "Optimizers that lie about their overhead lose your trust. These numbers
> include the overhead."

---

## 7. Compose them (3 min)
The strongest setup for real maintenance work: **Caveman proxy** so reads are
cheap + **Karpathy** so writes are minimal, surgical, and verified (with Ponytail
as the pure-brevity alternative when you don't need the paper trail). Caveman
shrinks what goes *in*; Ponytail/Karpathy shape what comes *out*.

---

## 8. Q&A (remaining)
Common questions:
- *"Do they conflict?"* No — different layers. Caveman compresses payloads;
  Ponytail and Karpathy steer generation.
- *"Ponytail or Karpathy — pick one?"* They overlap on minimalism. Choose Ponytail
  for pure brevity; Karpathy when stated assumptions, surgical scope, and
  verification matter (ambiguous or high-stakes work). Running both is redundant
  on simple features and complementary on messy ones.
- *"Lossless?"* Caveman proxy offers byte-exact recovery. Ponytail/Karpathy aren't
  transforms, they're guidance — nothing to recover.
- *"Which first?"* If you only adopt one: Ponytail on greenfield, Caveman proxy on
  legacy reads, Karpathy when correctness/ambiguity is the risk.

---

## One-slide summary
| | 🎀 Ponytail | 🪨 Caveman | 🧠 Karpathy |
|---|---|---|---|
| Optimizes | code you **write** | tokens you **read/say** | **how** you write it |
| Motto | never write it | few token do trick | minimum, verified, nothing speculative |
| Turn on | plugin + SessionStart mode | `caveman claude` / `/caveman` | load the skill |
| Zero-token off | uninstall / open in `off` | don't load skill; proxy is already 0 | don't load the skill |
| Reach for it when | over-engineering risk | big context / expensive reads | ambiguous / high-stakes change |
