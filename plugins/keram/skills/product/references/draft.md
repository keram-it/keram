# Draft: write the epic or the single issue

**Goal:** one complete draft on disk that reflects every decision, invents nothing, and passes its own checklist before anyone else reads it.

**Modes:** create-epic and create-issue. Split-epic uses `split.md`.

## 1. Load rules and template
Read in full, every time. Project files when `product.rules` / `product.templates` exist, otherwise:
- **Epic:** `H/rules/epic.md`, `H/rules/acceptance-criteria.md`, `H/templates/epic.md`.
- **Story:** `H/rules/story.md`, `H/rules/acceptance-criteria.md`, `H/templates/story.md`.
- **Task, bug, spike:** `H/rules/acceptance-criteria.md`, `H/templates/<type>.md`, and, when the project has no story rules, `H/rules/story.md` §What stays out of a story.
- **Always:** `H/rules/writing.md`.

For an issue in an epic, read the epic draft; its decisions are settled.

## 2. Write the draft
- **Path and frontmatter** per `SKILL.md` §Project configuration, with `status: draft` and today's `updated`.
- **Write the full draft,** every template section in order. Approval shows exactly this text.
- **An existing local file is refined in place.** A content edit to an approved or published draft sets it back to `draft`.
- **Drafted from an existing issue:** set `tracker_key` to that key now. The issue exists, so publish will comment on it or edit it, never create it again.

## 3. Content discipline
- **Derive, don't invent.** Every key, label, permission, limit, contract and UI string traces to a `research/` file or a D-n. If it doesn't, it's an open question, not a sentence in the draft.
- **Decisions land; rejected options vanish.** Walk `## Decisions` and check each one is reflected. A rejected option must not survive as a requirement.
- **Checklist areas marked covered** show up in the section that owns them. `N/A` reasons stay in `work.md`.
- **Acceptance criteria** follow the AC rules: a plain numbered list, testable, observable, no implementation detail, within the count limits for the type, with no `(epic AC-n)` tags.
- **No premature implementation decisions in an epic.** Name the outcome and the constraints; leave the design to development.
- **Open questions:** a story, task, bug or spike lists its still-open questions as `[BLOCKING]` or `[NON-BLOCKING]`, without their Q-n ids, or drops the section. An epic's questions stay in `work.md`.
- **Epic context** (epics only, in `work.md`): systems and teams with work, contract order, constraints, dependencies, assumptions, risks, out of scope, non-functional requirements, success metrics, related items. The epic text has the title and four sections only; the rest lives here. It's what split-epic reads.
- **Cross-references** use an exact title, a verified key, or `{{KEY:<slug>}}` for an item not yet published.
- **Tracker-bound text** has no local file links, agent notes or HTML comments, and refers to people by role. Technical constraints go under `Constraints:` in Details. Code pointers (file paths, script, workflow or class names, places to edit) stay in `research/`, process work goes to the definition of done or a proposed task, and epic-level work stays in the epic (`H/rules/story.md` §What stays out of a story).

## 4. Pre-check
Run the tightening pass (`writing.md` §Tightening pass). Walk the review checklist in the rules for this type, item by item, and fix every failure. Then the mechanical checks:
- the word budget: `wc -w` over the visible sections (`writing.md` §Length), with the count in your report;
- no template placeholder (`<…>`) or HTML comment left;
- every `{{KEY:<slug>}}` names an existing or planned item;
- no secret, personal data or person's name.

The pre-check isn't the review. Don't log its fixes in `## Review log`.

## 5. Report
Tell the user the path, the title, a 2–3 line summary, the AC count, and the open questions carried into the draft. Say that review comes next. Don't paste the draft; approval shows it in full. For a refinement, list the changed sections.

Then `keram-state gate <run> draft draft-written passed --artifact <draft path>` and `keram-state advance <run>`.

**If the pre-check can't pass without a fact nobody has,** add a Q-n and go back to `decide.md`. If the item is too large for its type, propose the cut as a BLOCKING question in decide. Never narrow scope on your own.
