---
title: <outcome, at most 10 words>
type: story
status: draft
tracker_key:
epic: <epic slug or empty>
epic_key:
updated: <YYYY-MM-DD>
---
<!-- Rules: rules/story.md. Wording and budget: rules/writing.md. Visible text (User Story or Goal with its summary, QA steps, Acceptance Criteria) is about 350 words, at most 385. No H1. Delete every placeholder, HTML comment and empty optional section. -->

## Story Title

<[CODE] when the project uses team or app codes> <outcome, at most 10 words>

## User Story

<!-- Nothing changes for a user (an enabler, a migration, a repository move, tech debt): rename this section to "Goal", say in 1–2 sentences what it delivers and how the result is checked. -->
As <role>, I want <capability>, so that <outcome>.

<summary: 2–4 sentences, at most 80 words. What goes wrong today, what this story's component must do, the result for the user. No values or limits.>

<!-- optional: only for UI work -->
## Designs

- <design link> · <reviewed | draft | inaccessible>: <UI intent this story implements>

<!-- optional -->
## Open Questions

- [BLOCKING] <question and the requirement it affects>
- [NON-BLOCKING] <question> Recommendation: <proposed answer and its reason>

## QA steps

<!-- At most 4 bullets under "Before you start:" (delete the lead-in when nothing is needed), at most 6 main steps, at most 2 extra paths of 4 steps. One step may cover several criteria. -->
Before you start:

- <test data, setup, a special account, another app or device, or a story that must be deployed first; "to confirm" when unknown>

1. <plain action>. Check <observable result>.
2. <plain action>. Check <observable result>.

<What has no hand check, and what shows it instead. Delete when every criterion has a step.>

## Acceptance Criteria

1. <checkable outcome>
2. <checkable outcome>
3. <checkable outcome>

## Details

<!-- Labels in this order, each only when it applies; Includes is required. Each label on its own line with its bullets below. No file paths, script, workflow or class names (rules/story.md §What stays out of a story). -->
Increment: <increment name> — <demo statement>

Includes:

- <work this story delivers>

Out of scope:

- <exclusion easy to confuse with the scope>

Ships with:

- <exact title or {{KEY:<slug>}}>

Depends on:

- <exact title, verified key or {{KEY:<slug>}}>

Constraints:

- <contract, ordering, compatibility, what stays as today, or spec impact by feature name>

Interface used by QA:

- Step <n>: <API call, SDK call, CI job or channel where the result shows; "to confirm" when unknown>
