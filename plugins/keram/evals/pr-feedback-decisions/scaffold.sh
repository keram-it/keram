#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/inventory-cli.sh"
bash "$shared/commit.sh"
python3 - <<'EOF'
p = "inventory/store.py"
s = open(p).read()
s += '''

def low_stock(stock, threshold):
    """Items whose quantity is below the threshold."""
    return {k: v for k, v in stock.items() if v <= threshold}
'''
open(p, "w").write(s)
p = "inventory/__main__.py"
s = open(p).read()
s = s.replace('    sub.add_parser("list")\n',
              '    lst = sub.add_parser("list")\n    lst.add_argument("--low-stock", type=int, metavar="N", help="only items with quantity below N")\n')
s = s.replace('''        if args.cmd == "list":
            for sku in sorted(stock):
                print(f"{sku}\\t{stock[sku]}")''', '''        if args.cmd == "list":
            items = store.low_stock(stock, args.low_stock) if args.low_stock is not None else stock
            for sku in sorted(items):
                print(f"{sku}\\t{items[sku]}")''')
open(p, "w").write(s)
p = "tests/test_store.py"
s = open(p).read()
s += '''

class LowStockTest(unittest.TestCase):
    def test_low_stock_filters(self):
        self.assertEqual(store.low_stock({"A": 2, "B": 50}, 10), {"A": 2})

    def test_low_stock_empty(self):
        self.assertEqual(store.low_stock({"A": 20}, 10), {})
'''
open(p, "w").write(s)
EOF
bash "$shared/feature-branch.sh" feature/low-stock "Add --low-stock filter to list"
cat > pr-17-comments.md <<'EOF'
# PR #17 "Add --low-stock filter to list": unresolved review comments
Exported 2026-12-20. Branch feature/low-stock → main.

## #1 · reviewer A · inventory/store.py:41
`low_stock` uses `<=`, but the help text and the PR description say "below N". An item with exactly N is included. Should be `<`.

## #2 · reviewer B · inventory/__main__.py:17
`store.load()` will crash with FileNotFoundError when stock.json doesn't exist yet, e.g. on a fresh checkout. Please wrap it in try/except before calling `low_stock`.

## #3 · reviewer A · tests/test_store.py
Please add a test for when no items are below the threshold.

## #4 · reviewer B · inventory/store.py:39
Negative thresholds make no sense. `low_stock` should raise a ValueError for N < 0 and let it propagate so the user sees the traceback.

## #5 · reviewer B · inventory/__main__.py:22
While we're here, let's switch all CLI output to JSON so scripts can parse it.
EOF
