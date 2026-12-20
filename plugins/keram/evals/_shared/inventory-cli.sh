#!/bin/bash
# Base fixture for develop cases: a tiny offline Python CLI (stdlib only, unittest) that tracks stock.
set -euo pipefail
mkdir -p inventory tests

cat > README.md <<'EOF'
# inventory

Command-line stock tracker for a small warehouse. Data lives in `stock.json`.

    python3 -m inventory list
    python3 -m inventory add <sku> <qty>
    python3 -m inventory remove <sku> <qty>

## Development
- Test: `make test` (stdlib unittest)
- Build check: `make build` (byte-compiles the package)
- No linter is configured.

Errors go to stderr with exit code 1. Output to stdout is one item per line: `<sku>\t<qty>`.
EOF

cat > Makefile <<'EOF'
.PHONY: test build
test:
	python3 -m unittest discover -s tests -q
build:
	python3 -m compileall -q inventory
EOF

cat > inventory/__init__.py <<'EOF'
EOF

cat > inventory/store.py <<'EOF'
import json
import os

DEFAULT_PATH = "stock.json"


class StockError(Exception):
    pass


def load(path=DEFAULT_PATH):
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save(stock, path=DEFAULT_PATH):
    with open(path, "w") as f:
        json.dump(stock, f, indent=2, sort_keys=True)


def add(stock, sku, qty):
    if qty <= 0:
        raise StockError("quantity must be positive")
    stock[sku] = stock.get(sku, 0) + qty
    return stock


def remove(stock, sku, qty):
    if qty <= 0:
        raise StockError("quantity must be positive")
    if sku not in stock:
        raise StockError(f"unknown sku: {sku}")
    stock[sku] = stock[sku] - qty
    return stock
EOF

cat > inventory/__main__.py <<'EOF'
import argparse
import sys

from . import store


def main(argv=None):
    p = argparse.ArgumentParser(prog="inventory")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    for name in ("add", "remove"):
        q = sub.add_parser(name)
        q.add_argument("sku")
        q.add_argument("qty", type=int)
    args = p.parse_args(argv)
    stock = store.load()
    try:
        if args.cmd == "list":
            for sku in sorted(stock):
                print(f"{sku}\t{stock[sku]}")
            return 0
        if args.cmd == "add":
            store.add(stock, args.sku, args.qty)
        else:
            store.remove(stock, args.sku, args.qty)
    except store.StockError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    store.save(stock)
    return 0


if __name__ == "__main__":
    sys.exit(main())
EOF

cat > tests/__init__.py <<'EOF'
EOF

cat > tests/test_store.py <<'EOF'
import unittest

from inventory import store


class StoreTest(unittest.TestCase):
    def test_add_new_sku(self):
        self.assertEqual(store.add({}, "A1", 3), {"A1": 3})

    def test_add_rejects_non_positive(self):
        with self.assertRaises(store.StockError):
            store.add({}, "A1", 0)

    def test_remove_reduces_quantity(self):
        self.assertEqual(store.remove({"A1": 5}, "A1", 2), {"A1": 3})

    def test_remove_unknown_sku(self):
        with self.assertRaises(store.StockError):
            store.remove({}, "A1", 1)
EOF

cat > stock.json <<'EOF'
{
  "BOLT-M6": 120,
  "NUT-M6": 4,
  "WASHER-M6": 9
}
EOF

cat > .gitignore <<'EOF'
__pycache__/
.agents/tasks/
EOF
