#!/usr/bin/env bash
# Denies writes to src/ or tests/ until stages 1-4 are approved.
INPUT=$(cat)
TOOL=$(echo "$INPUT" | jq -r '.toolName // ""')
ARGS=$(echo "$INPUT" | jq -r '.toolArgs // ""')

case "$TOOL" in edit|create|write*|str_replace*) ;; *) exit 0 ;; esac
echo "$ARGS" | grep -Eq '(^|[^a-z])(src|tests)/' || exit 0

for s in 1 2 3 4; do
  st=$(jq -r ".stages[\"$s\"].status" .sdlc/state.json)
  if [ "$st" != "approved" ]; then
    jq -n --arg r "HITL gate: Stage $s is '$st'. Human approval is required before touching src/ or tests/." \
      '{permissionDecision:"deny", permissionDecisionReason:$r}'
    exit 0
  fi
done
exit 0