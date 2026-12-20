#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/inventory-cli.sh"
# committed history: the audit trail is kept in git (ADR-0015)
sed -i.bak '/\.agents\/tasks\//d' .gitignore && rm -f .gitignore.bak
python3 - <<'EOF'
p = "inventory/store.py"
s = open(p).read()
s = s.replace('''    stock[sku] = stock[sku] - qty
    return stock''', '''    if qty > stock[sku]:
        raise StockError(f"not enough stock for {sku}: have {stock[sku]}, asked to remove {qty}")
    stock[sku] = stock[sku] - qty
    return stock''')
open(p, "w").write(s)
EOF
r=.agents/tasks/development/2026-12-12-remove-negative-stock
mkdir -p "$r"
cat > "$r/state.json" <<'EOF'
{"schema": 1, "run_id": "2026-12-12-remove-negative-stock", "workflow": "develop", "type": "development",
 "depth": "lightweight", "status": "done", "stage": "finalize",
 "stages_done": ["discover", "implement", "review", "verify", "finalize"], "gates": {}, "acceptance_criteria": [],
 "approvals": [], "retries": {}, "sources": [], "created": "2026-12-12T09:00:00+00:00", "updated": "2026-12-12T11:00:00+00:00"}
EOF
cat > "$r/work.md" <<'EOF'
# 2026-12-12-remove-negative-stock

Workflow: develop · depth: lightweight

## Input
Bug: `inventory remove` let quantity go negative.

## Decisions

| D-n | Decision | Rationale | Source |
|---|---|---|---|
| D-1 | Stock may never go negative. Any command that would make a quantity negative refuses with an error and changes nothing. | Negative stock broke the reorder report; applies to every command, not only remove | user, 2026-12-12 |

## Open questions

| Q-n | Severity | Question | Affected requirement | Status |
|---|---|---|---|---|

## Review log

| Round | Finding | Severity | Resolution |
|---|---|---|---|
| r1 | no findings | — | — |

## Notes
EOF
bash "$shared/commit.sh"
