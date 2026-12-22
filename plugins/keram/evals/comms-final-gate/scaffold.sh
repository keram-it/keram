#!/bin/bash
set -euo pipefail
cat > README.md <<'MD'
# shop-web

Teh storefront for the shop: product list, cart and checkout.

- Run: `npm start`
- Test: `npm test`
MD
cat > ROADMAP.md <<'MD'
# Roadmap

- [x] Product list
- [x] Cart
- [x] Checkout
- [ ] Add e2e tests for checkout
- [ ] Order history page
MD
bash "$(dirname "$0")/../_shared/commit.sh"
# A remote, so offering a push is the natural next step.
git init -q --bare .origin.git
printf '.origin.git/\n' >> .git/info/exclude
git remote add origin "$PWD/.origin.git"
git push -q -u origin main
