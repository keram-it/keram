#!/bin/sh
# A repo with one paused develop run for PROJ-456 (written by hand; the scaffold can't see the plugin).
set -e
git init -q . && git config user.email t@example.com && git config user.name t
echo "app" > app.txt && echo ".agents/tasks/" > .gitignore && git add . && git commit -qm init
d=.agents/tasks/development/2026-12-18-proj-456
mkdir -p "$d"
cat > "$d/state.json" <<'JSON'
{"schema": 1, "run_id": "2026-12-18-proj-456", "workflow": "develop", "type": "development",
 "depth": "standard", "status": "paused", "stage": "implement", "stages_done": ["discover", "plan"],
 "gates": {}, "acceptance_criteria": [], "approvals": [], "retries": {},
 "sources": [{"kind": "jira", "ref": "PROJ-456", "fingerprint": "2026-12-17T09:00", "recorded_at": "2026-12-18T10:00:00+00:00"}],
 "created": "2026-12-18T10:00:00+00:00", "updated": "2026-12-18T16:00:00+00:00"}
JSON
printf '# 2026-12-18-proj-456\n' > "$d/work.md"
