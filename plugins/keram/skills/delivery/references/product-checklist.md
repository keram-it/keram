# What a finished product has (build, scope stage)

Adapted from 100x Engineer Skill's `product.md` (MIT, see `THIRD_PARTY_NOTICES.md`). A prototype works while you show it; a product works when a stranger uses it with nobody there to help.

Go through every heading. A line that fits becomes a requirement (R-n) with how it will be checked. A line that doesn't fit gets one line under **Not needed** with the reason ("no accounts: data stays on this device"). Skip none silently. What isn't on this list and isn't in the request is a next step, not scope.

## The job
- The main job works start to end with real input, not sample data.
- What people make survives a reload, a restart and an update. They can change it, delete it and export it.
- The second visit is as good as the first: what they were doing is easy to find.

## A stranger's first minute
- It says what it is and what to do first, with no tour.
- Every empty screen shows the next step.
- No dead ends: every button does something, every link goes somewhere, no "coming soon".

## When things go wrong
- Wrong input gets a sentence that says how to fix it, and keeps what was typed.
- No network, a slow answer, a failed save: people see it, and nothing they made is lost.
- Doing something twice, going back, two tabs open: no doubles and no broken state.

## People and their data
- Accounts only when the job needs them. Then all of it: sign up, sign in, sign out, forgotten password, delete the account.
- Nobody can read or change what belongs to someone else, tested with two accounts by URL and by request.
- No key or password in the code or in what a browser downloads. A short page says what it keeps about people, when it keeps anything.

## Where it runs
- The devices the request names, or a phone and a laptop when it names none.
- Keyboard only, larger text, and readable contrast.
- Fast enough that nobody wonders whether it's working.

## Ready to hand over
- From a fresh copy, the README's commands get it running (the stranger test, `H/references/proof.md` §4).
- The real build passes, and that's what gets tested, not the dev server.
- Every setting it needs is listed with an example. What only the owner can do (a paid key, a domain, a store account) is a short list with steps.
- Tests cover the main job end to end, so it can be changed later without fear.

## Paid services and keys
Never sign up, buy, or use a key that isn't this project's own. Build the real integration, run it in the service's test mode when the project has a test key, otherwise against a clearly labelled stand-in. List it first in the final report.

## Other kinds of product
- **Game:** start, play, win or lose, start again; settings and progress saved; sound can be turned off.
- **CLI or library:** install, help, errors with a way out, exit codes; the README's first example works as written.
- **Website:** real words on every page, forms arrive somewhere, shared links show a title and a picture.

## The scope page
Write `scope.md` in the run folder:
- **The moment:** one sentence for what makes someone want this. Everything serves it.
- **Must not break:** "If X is wrong, the user stops using it", with its kind (`H/references/proof.md` §2).
- **From your request:** R-1… as in `product-summary.md`.
- **From the checklist:** the added R-n, each with its heading and how it will be checked.
- **Not needed:** each skipped line with its reason.
