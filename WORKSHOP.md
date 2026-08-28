# Workshop run-of-show — Ponytail vs Caveman (~45 min)

A talk track you can read almost verbatim. Timings are a guide.

## 0. Setup (before the room arrives)
- `python3 benchmarks/run_benchmark.py` so `benchmarks/results/` is fresh.
- Open `web/index.html` in a browser (or `python3 -m http.server -d web 8000`).
- Have a Claude Code session ready with both tools installed.

---

## 1. The hook (2 min)
> "Two tools. Both promise to save you tokens. Both have a `lite/full/ultra/off`
> knob. They sound like competitors. They're not — they optimize **opposite ends
> of the same pipe.** By the end you'll know exactly which one to reach for, how
> to switch them on before a session even starts, and how to switch them off so
> they cost you *nothing*."

Draw the pipe on the whiteboard:

```
  codebase / logs / diffs  ──►  [ CONTEXT ]  ──►  model  ──►  code it writes
        Caveman proxy shrinks THIS            Caveman skill  Ponytail shrinks THIS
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

One-line takeaway to write on the board:
> **Ponytail = write less. Caveman = spend less per word (and per read).**

---

## 3. When to use which (5 min)
Put up the decision table from the README. Force the room to answer three
scenarios:
1. *Greenfield feature sprint* → **Ponytail** (biggest waste is unneeded code).
2. *Refactor across a huge legacy repo* → **Caveman proxy** to read cheaply, **+
   Ponytail** so the edits stay lean.
3. *A five-line bug fix on a terse file* → **Neither** — overhead outweighs it.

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
  (~80%) — **and the equivalence check proves identical behaviour** across 36
  input combinations. "Less code, same result. That's the whole pitch."

Then the honesty slide (say it out loud):
- Ponytail's 80%+ is one isolated feature; a whole agentic session is ~54% LOC /
  ~22% tokens.
- The Caveman *skill* adds ~1–1.5k input tokens/turn and can go net-negative on
  tiny tasks; its durable win is the **proxy**.

> "Optimizers that lie about their overhead lose your trust. These numbers
> include the overhead."

---

## 7. Compose them (3 min)
The strongest setup for real maintenance work: **Caveman proxy** so reads are
cheap + **Ponytail** so writes stay lean. Caveman shrinks what goes *in*, Ponytail
shrinks what comes *out*.

---

## 8. Q&A (remaining)
Common questions:
- *"Do they conflict?"* No — different layers. One steers generation, the other
  compresses payloads.
- *"Lossless?"* Caveman proxy offers byte-exact recovery. Ponytail isn't a
  transform, it's guidance — there's nothing to recover.
- *"Which first?"* If you only adopt one: Ponytail on greenfield, Caveman proxy on
  legacy.

---

## One-slide summary
| | 🎀 Ponytail | 🪨 Caveman |
|---|---|---|
| Optimizes | code you **write** | tokens you **read/say** |
| Motto | never write it | few token do trick |
| Turn on | plugin + SessionStart mode | `caveman claude` / `/caveman` |
| Zero-token off | uninstall / open in `off` | don't load skill; proxy is already 0 |
| Reach for it when | over-engineering risk | big context / expensive reads |
