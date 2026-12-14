#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/kotlin-service.sh"
mkdir -p .maister/docs/project .maister/docs/standards/backend

cat > .maister/docs/INDEX.md <<'EOF'
# Documentation Index

Read this file at the start of any development task, then only the standards relevant to it.

## Project
- `project/overview.md`: what the orders service does and how it is built.

## Standards (backend)
- `standards/backend/error-handling.md`: how services report errors.
- `standards/backend/naming.md`: naming of classes, functions and tests.
EOF

cat > .maister/docs/project/overview.md <<'EOF'
# Orders service overview

Kotlin service for placing, listing and cancelling customer orders. Layers: `api`, `domain`, `persistence` (PostgreSQL over JDBC).

Build and test: `mvn test`. Requires Java 17.
EOF

cat > .maister/docs/standards/backend/error-handling.md <<'EOF'
# Error handling

Services throw domain exceptions (`OrderNotFoundException`, `InvalidOrderException`).
A global exception handler in the `api` layer maps them to HTTP status codes.
Never return error values from services.
EOF

cat > .maister/docs/standards/backend/naming.md <<'EOF'
# Naming

- Classes and objects: PascalCase (`OrderService`, `JdbcOrderRepository`).
- Repository implementations are prefixed with their technology (`JdbcOrderRepository` implements `OrderRepository`).
- Tests use backtick names that describe behaviour: `` `cancel returns NotFound for unknown order` ``.
- Identifiers wrap primitives in value classes (`OrderId`).
EOF

bash "$shared/commit.sh"
