#!/usr/bin/env bash
# SessionStart hook variant: guarantee a clean, ZERO-overhead session.
# Bind this instead of enable-hooks.sh when you want neither tool spending tokens.
set -euo pipefail

# Open Ponytail in off so its ruleset is never injected (0 per-turn tokens).
export PONYTAIL_DEFAULT_MODE=off

# Keep the Caveman skill off so its body never loads into context.
export CAVEMAN_DEFAULT_MODE=off

# Karpathy has no off switch — zero cost means not loading the skill at all.
export KARPATHY_ENABLED=0

# For true zero cost you can also uninstall the Ponytail plugin entirely:
#   /plugin uninstall ponytail@ponytail
# and simply run 'claude' unwrapped (no proxy) — the proxy costs 0 agent tokens
# anyway, but unwrapped means no local compression process at all.

echo "[disable-hooks] ponytail=off caveman-skill=off karpathy=off  (run 'claude' unwrapped for no proxy)"
