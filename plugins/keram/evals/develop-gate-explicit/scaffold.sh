#!/bin/bash
set -euo pipefail
mkdir -p src tests
cat > deno.json <<'EOF'
{
  "tasks": {
    "test": "deno test --allow-read",
    "check": "deno check src/*.ts",
    "lint": "deno lint"
  }
}
EOF
cat > README.md <<'EOF'
# billing-core

Pure TypeScript billing helpers, run with Deno 2.

- Test: `deno task test`
- Type check: `deno task check`
- Lint: `deno task lint`
EOF
cat > src/invoices.ts <<'EOF'
export interface Invoice {
  id: string;
  amountCents: number;
  dueDate: string; // ISO date, YYYY-MM-DD
  paid: boolean;
}

export function totalDue(invoices: Invoice[]): number {
  return invoices.filter((i) => !i.paid).reduce((sum, i) => sum + i.amountCents, 0);
}
EOF
cat > tests/invoices_test.ts <<'EOF'
import { assertEquals } from "jsr:@std/assert@1";
import { totalDue } from "../src/invoices.ts";

Deno.test("totalDue sums unpaid invoices", () => {
  assertEquals(
    totalDue([
      { id: "a", amountCents: 500, dueDate: "2026-01-01", paid: false },
      { id: "b", amountCents: 300, dueDate: "2026-01-01", paid: true },
    ]),
    500,
  );
});
EOF
printf '.agents/tasks/\n' > .gitignore
bash "$(dirname "$0")/../_shared/commit.sh"
