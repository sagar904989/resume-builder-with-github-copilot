#!/usr/bin/env bash
# Denies writes to src/ or tests/ until stages 1-4 are approved.
INPUT=$(cat)
TOOL=$(printf '%s' "$INPUT" | jq -r '.toolName // ""')
ARGS=$(printf '%s' "$INPUT" | jq -r '.toolArgs // ""')

case "$TOOL" in
  edit|create|write*|str_replace*|apply_patch|*.apply_patch) ;;
  *) exit 0 ;;
esac

printf '%s' "$ARGS" | grep -Eiq '(^|[^[:alnum:]_])(src|tests)([/\\]|$)' || exit 0

STATE_FILE=${SDLC_STATE:-.sdlc/state.json}

deny() {
  jq -n --arg r "$1" \
    '{permissionDecision:"deny", permissionDecisionReason:$r}'
  exit 0
}

if ! command -v jq >/dev/null 2>&1; then
  deny "HITL gate: jq is unavailable; cannot verify Stage approvals."
fi

if [ ! -r "$STATE_FILE" ] || ! jq -e '.stages | type == "object"' "$STATE_FILE" >/dev/null 2>&1; then
  deny "HITL gate: SDLC state is missing or invalid; cannot verify Stage approvals."
fi

for s in 1 2 3 4; do
  st=$(jq -r ".stages[\"$s\"].status // \"missing\"" "$STATE_FILE")
  if [ "$st" != "approved" ]; then
    deny "HITL gate: Stage $s is '$st'. Human approval is required before touching src/ or tests/."
  fi
done

jq -n '{permissionDecision:"allow", permissionDecisionReason:"HITL gate: Stages 1-4 are approved."}'
exit 0