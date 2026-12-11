#!/usr/bin/env bash
# Final setup check for the agentic SDLC scaffolding.
pass=0; fail=0; warn=0
ok(){ echo "  PASS  $1"; pass=$((pass+1)); }
bad(){ echo "  FAIL  $1"; fail=$((fail+1)); }
wrn(){ echo "  WARN  $1"; warn=$((warn+1)); }

echo "== 1. Required files exist and are not empty"
for f in \
  .github/copilot-instructions.md \
  .github/instructions/src.instructions.md \
  .github/instructions/tests.instructions.md \
  .github/instructions/docs.instructions.md \
  .sdlc/state.json .sdlc/input/user-story.md \
  docs/requirements.md scripts/gate-check.sh; do
  [ -s "$f" ] && ok "$f" || bad "$f missing or empty"
done

echo "== 2. Agents: 9 files, valid frontmatter, LF endings"
for n in requirements architect design-reviewer planner implementer code-reviewer verifier pr-author sdlc-orchestrator; do
  f=".github/agents/$n.agent.md"
  if [ ! -s "$f" ]; then bad "$f missing or empty"; continue; fi
  [ "$(head -c 3 "$f")" = "---" ] || { bad "$f does not start with ---"; continue; }
  grep -q $'\r' "$f" && { bad "$f has CRLF"; continue; }
  grep -q '^description:' "$f" || { bad "$f has no description"; continue; }
  ok "$f"
done

echo "== 3. Skills: folder name matches name:, valid frontmatter"
for n in hitl-gate doc-templates review-checklist stage-1-requirements stage-2-architecture stage-3-design-review stage-4-impl-plan stage-5-implementation stage-6-code-review stage-7-verify stage-8-pr; do
  f=".github/skills/$n/SKILL.md"
  if [ ! -s "$f" ]; then bad "$f missing or empty"; continue; fi
  [ "$(head -c 3 "$f")" = "---" ] || { bad "$f bad frontmatter"; continue; }
  grep -q "^name: $n\$" "$f" || { bad "$f name does not match folder"; continue; }
  grep -q $'\r' "$f" && { bad "$f has CRLF"; continue; }
  ok "$f"
done

echo "== 4. Legacy prompts removed"
[ -d .github/prompts ] && bad ".github/prompts still exists" || ok "no .github/prompts"

echo "== 5. JSON and state"
jq . .sdlc/state.json >/dev/null 2>&1 && ok "state.json valid" || bad "state.json invalid"
echo "     current_stage: $(jq -r .current_stage .sdlc/state.json)"
for s in 1 2 3 4 5 6 7 8; do echo "     stage $s: $(jq -r ".stages[\"$s\"].status" .sdlc/state.json)"; done

echo "== 6. Gate script"
[ "$(git ls-files -s scripts/gate-check.sh | cut -c1-6)" = "100755" ] && ok "gate-check.sh is 100755 in git" || bad "gate-check.sh not executable in git"
out=$(echo '{"toolName":"edit","toolArgs":"src/app.py"}' | bash scripts/gate-check.sh)
echo "$out" | grep -q '"deny"' && ok "gate denies src/ write while stages 1-4 not approved" || wrn "gate did not deny (expected only if stages 1-4 are approved)"
out=$(echo '{"toolName":"view","toolArgs":"docs/requirements.md"}' | bash scripts/gate-check.sh)
[ -z "$out" ] && ok "gate allows reads and docs/ access" || bad "gate blocks reads: $out"
command -v jq >/dev/null && ok "jq installed" || bad "jq missing"

echo "== 7. Hook file"
if [ -f .github/hooks/hitl-gate.json ]; then ok "hook enabled"; jq . .github/hooks/hitl-gate.json >/dev/null 2>&1 || bad "hook JSON invalid"
elif [ -f .github/hooks/hitl-gate.json.disabled ]; then wrn "hook is DISABLED. Re-enable before Stage 5."
else bad "no hook file"; fi

echo "== 8. requirements.md content"
r=docs/requirements.md
grep -qi "10 minutes" $r && bad "NFR still says 10 minutes" || ok "no 10-minute target"
sed "/## Out of Scope/,\$d" $r | grep -qi "reorder" && bad "reorder still present" || ok "reorder removed"
grep -qi "photo\|image" $r && ok "photo/image exclusion listed" || bad "photo/image exclusion missing"
grep -qi "locali\|language" $r && ok "localization exclusion listed" || bad "localization exclusion missing"
grep -qi "sharing\|emailing" $r && ok "sharing exclusion listed" || bad "sharing exclusion missing"
grep -qiE "500 ?(ms|milli)" $r && ok "save target 500 ms present" || bad "save target missing"

echo "== 9. Git"
[ -z "$(git status --porcelain)" ] && ok "working tree clean" || wrn "uncommitted changes (run git status)"
git ls-files --error-unmatch .env >/dev/null 2>&1 && bad ".env is tracked" || ok ".env not tracked"

echo
echo "RESULT: $pass passed, $fail failed, $warn warnings"
[ $fail -eq 0 ] && echo "Ready for the next stage." || echo "Fix the FAIL lines first."

