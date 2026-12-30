# Writing tracker text (Keram default)

## Plain language
- **Lead with the outcome.** The first sentence says what changes and for whom.
- **Short sentences:** at most about 25 words, one idea each, active voice that names who acts.
- **The words the team already uses.** Define a term or an abbreviation the first time a stakeholder might not know it: "Base Station (BS)". Then use that one term for that one thing.
- **Exact names.** UI labels, roles and system names exactly as research has them, in backticks for UI text.
- **Concrete:** say what happens, the visible result or the number. Cut a sentence that would fit any ticket.
- **No filler:** no "this story aims to", "it is important that", "as mentioned above", "in order to", "leverage", "crucial".
- **Punctuation:** no parentheses or dashes inside sentences, except to define an abbreviation; use a full stop or a comma. Colons only before a list or an example. Bold only a lead-in. The em dash in an `Increment:` line is part of its format.
- **One fact, one place.** Don't restate the summary in the criteria or the criteria in Details.

## Length
| Item | Budget | Caps |
|---|---|---|
| Story | about 350 visible words, at most 385 | title 10 words; summary 2–4 sentences, at most 80 words; QA steps per `story.md`; 3–7 criteria |
| Epic | about 450 body words, at most 495 | per `epic.md` |
| Task, bug, spike | about 250 visible words | 1–5 criteria |

- Visible text is everything outside `Details`, minus `Designs` and `Open Questions`. Count it with `wc -w` over the lines of those sections, without their heading lines; list markers count.
- The budget binds even when every cap holds. Over it, move constraints to `Details` and other detail to `work.md`; if it's still over, the item is too big: propose a split as a question. Never cut a fact silently.
- `Details` has no word cap. It gets one tightening pass that keeps every constraint.

## Tightening pass
The last step of drafting, on the visible text: cut wording, never facts. Keep criteria, keys, labels, exact titles and dictated text as they are. Stop when only required content is left.

## Tracker-bound text never contains
Anywhere, `Details` included: local file links; code file paths, script, workflow or class names; line numbers; agent notes; HTML comments; D-n or Q-n ids; secrets; personal data; people's names (use roles). The one exception is a path that is itself the requirement (`story.md` §What stays out of a story).
