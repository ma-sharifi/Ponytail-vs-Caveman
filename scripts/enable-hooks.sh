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

# --- Karpathy Guidelines: a loaded skill, no mode knob -----------------------
# It costs ~850 input tokens/turn (measured) just by being in context. There is
# no CLI flag; this is a visible reminder to load it only when you want it.
# Set to 1 for sessions where stated assumptions + verification are worth it.
export KARPATHY_ENABLED="${KARPATHY_ENABLED:-0}"

echo "[enable-hooks] ponytail=$PONYTAIL_DEFAULT_MODE caveman-skill=$CAVEMAN_DEFAULT_MODE karpathy=$KARPATHY_ENABLED (proxy: wrap with 'caveman claude')"
