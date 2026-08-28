#!/usr/bin/env bash
# SessionStart hook: open the session with the modes you want.
# Wire this into .claude/settings.json (see HOOKS.md).
set -euo pipefail

# --- Ponytail: lite | full | ultra | off -------------------------------------
# Chooses which mode Ponytail's always-on ruleset opens in. `off` = injected
# nothing = zero per-turn tokens.
export PONYTAIL_DEFAULT_MODE="${PONYTAIL_DEFAULT_MODE:-lite}"

# Only inject the ruleset into subagents we care about (regex over agent_type).
export PONYTAIL_SUBAGENT_MATCHER="${PONYTAIL_SUBAGENT_MATCHER:-explore|general}"

# --- Caveman skill: lite | full | ultra | off --------------------------------
# The skill body costs ~1-1.5k input tokens/turn while active. Default it off so
# the session stays cheap unless you opt in with /caveman.
export CAVEMAN_DEFAULT_MODE="${CAVEMAN_DEFAULT_MODE:-off}"

# The Caveman proxy is separate: it compresses input OUTSIDE the context window
# (0 agent-context tokens). Turn it on by launching the agent wrapped:
#   caveman claude
# There is nothing to export here for the proxy.

echo "[enable-hooks] ponytail=$PONYTAIL_DEFAULT_MODE caveman-skill=$CAVEMAN_DEFAULT_MODE (proxy: wrap with 'caveman claude')"
