# Activating & deactivating — hooks and zero-token off

Two questions the workshop always gets:

1. **How do I turn these on automatically, before the session starts?**
2. **How do I turn them off so they cost me *nothing* — zero tokens?**

Here's the mental model, then the exact config.

---

## Mental model: where each tool lives

| | 🎀 Ponytail | 🪨 Caveman skill | 🧠 Karpathy skill | 🪨 Caveman proxy |
|---|---|---|---|---|
| Lives in | Plugin + lifecycle hooks | A skill loaded into context | A skill loaded into context | A local process between agent ↔ provider |
| Costs tokens when active because | Injects its ruleset **every turn** | Body sits in context **every turn** (~1–1.5k in) | Body sits in context **every turn** (~850 in, measured) | **0 agent tokens** — compresses outside the context window |
| "Off" means | Ruleset not injected | Skill body not loaded | Skill body not loaded | Agent not wrapped by the proxy |

Key insight for the "zero tokens" question:

- **Ponytail, the Caveman *skill*, and the Karpathy skill cost input tokens
  whenever they are active**, because their instructions ride along in the context
  on every turn. To pay **zero** tokens you must make sure their text is **not
  loaded**, not merely set to `off` mid-session.
- **The Caveman *proxy* costs no agent-context tokens at all** — it compresses
  payloads outside the model's context — so "turning it off" is about the wrapper,
  not about token budget.
- **Karpathy has no proxy and no intensity knob** — it's pure guidance text. Its
  only "off" is not loading the skill.

---

## Activating before a session starts (SessionStart hook)

Claude Code fires a **`SessionStart`** hook when a session begins. Use it to set
each tool's default mode *before the first prompt*, so the session opens in the
state you want.

`.claude/settings.json` in this repo ships a ready example:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "command",
            "command": "bash scripts/enable-hooks.sh"
          }
        ]
      }
    ]
  }
}
```

`scripts/enable-hooks.sh` sets the tools to the modes you chose:

```bash
# Ponytail default mode for this session (lite|full|ultra|off)
export PONYTAIL_DEFAULT_MODE=lite

# Caveman skill default (lite|full|ultra|off) — only matters if the skill is installed
export CAVEMAN_DEFAULT_MODE=off
```

> Ponytail is **always-on by design**: once the plugin is installed its lifecycle
> hooks activate the default mode on the first prompt and inject the ruleset every
> turn. Setting `PONYTAIL_DEFAULT_MODE` in the SessionStart hook is how you choose
> *which* mode it opens in (including `off`). If Node isn't on PATH, Ponytail
> "stays quiet instead of erroring."

Verify a hook is wired without spending a session:

```bash
claude --debug        # prints which hooks fire at SessionStart
```

### Choosing where the default lives

| Scope | Ponytail | Caveman skill |
|---|---|---|
| This repo, this session | `SessionStart` hook → env var (as above) | same |
| This machine, always | `PONYTAIL_DEFAULT_MODE` in your shell profile | `caveman` config |
| Config file | `~/.config/ponytail/config.json` `{ "defaultMode": "lite" }` | caveman config |

---

## Deactivating **mid-session** (fast, but not free)

Inside a running session:

```
/ponytail off      # stop injecting the ponytail ruleset
/caveman off       # return the agent to normal, non-terse output
```

This stops *further* per-turn injection. It's the right move when you want to
switch behaviour now. But note: turning `off` mid-session does **not** reclaim
tokens already spent, and if the skill/plugin instructions are still loaded, a
small footprint can remain. For **true zero cost**, don't load them at all —
next section.

---

## Deactivating to **zero tokens** (the real "off")

To make a tool cost **nothing**, keep its text out of the context entirely.

### 🎀 Ponytail — zero tokens
Pick one:

- **Open the session in `off`** via the SessionStart hook
  (`export PONYTAIL_DEFAULT_MODE=off`). The ruleset is not injected, so no
  per-turn token cost.
- **Uninstall the plugin** when you're not using it at all:
  ```
  /plugin uninstall ponytail@ponytail
  ```
  No plugin → no lifecycle hooks → no injection → 0 tokens.

### 🪨 Caveman skill — zero tokens
The skill body is what costs ~1–1.5k input tokens/turn. To pay zero:

- **Don't load the skill.** If it's an installed skill, remove/disable it for the
  session; if it's loaded on demand, simply don't invoke `/caveman`. `off` mid-turn
  helps, but *not loading it* is what gets you to zero.
- Set `CAVEMAN_DEFAULT_MODE=off` in the SessionStart hook so it never auto-activates.

### 🧠 Karpathy skill — zero tokens
Same shape as the Caveman skill: its ~850 tokens/turn come from the guideline text
sitting in context.

- **Don't load the skill** when you don't want it. There's no `off` command and no
  proxy — presence in context is the only cost, so absence is the only zero.
- Load it deliberately for the sessions where assumptions/verification matter, and
  leave it out of trivial ones. `scripts/enable-hooks.sh` exposes a
  `KARPATHY_ENABLED` flag purely as a visible reminder of that choice.

### 🪨 Caveman proxy — already zero agent-tokens
The proxy compresses outside the context window, so it doesn't spend
agent-context tokens to begin with. "Deactivating" it just means **not wrapping**
the agent:

```bash
claude                 # normal — no proxy
# vs
caveman claude         # wrapped — proxy compresses inputs
```
So run `claude` directly when you don't want it. (You can also disable its
anonymous telemetry independently of anything else: `caveman telemetry off` or
`DO_NOT_TRACK=1`.)

---

## Cheat sheet

| Goal | Do this |
|---|---|
| Turn on at session start | `SessionStart` hook → `scripts/enable-hooks.sh` sets modes |
| Ponytail on, gentle | `PONYTAIL_DEFAULT_MODE=lite` |
| Caveman skill on, terse | `/caveman full` (or default via hook) |
| Caveman input compression | wrap with `caveman claude` (proxy) |
| Karpathy on | load the skill for the session |
| Turn off *now* (mid-session) | `/ponytail off` · `/caveman off` (Karpathy: unload) |
| **Ponytail → 0 tokens** | open in `off`, or `/plugin uninstall ponytail@ponytail` |
| **Caveman skill → 0 tokens** | don't load the skill; `CAVEMAN_DEFAULT_MODE=off` |
| **Karpathy → 0 tokens** | don't load the skill (no `off` command exists) |
| **Caveman proxy → 0 tokens** | it's already 0 agent-tokens; just run `claude` unwrapped |

`scripts/disable-hooks.sh` in this repo flips every default to `off` in one shot —
handy to bind to `SessionStart` when you want a guaranteed clean, zero-overhead
session.
