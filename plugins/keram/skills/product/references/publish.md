# Publish: one gated write to the tracker, or paste-ready payloads

**Goal:** every approved item the user picks reaches the tracker exactly once, with keys written back and placeholders resolved. Without a tracker: paste-ready payload files and a way to record keys later.

Publishing reaches everyone watching the project, so **nothing is written outside G5,** in any permission mode.

Read `P/adapters/jira.md` now: mapping, payload format, write order. Other trackers: config `product.tracker: none` means offline payloads only.

## 1. Re-detect the MCP
MCP tools load per session; detect again. Load only read and search tools until G5 is confirmed.
- **Found:** a connected run. **None:** an offline run. Say so, and say that connecting the server is the user's job.

## 2. Record keys
When `## Publish log` has `offline` create rows with no key:
- The user types `id: KEY` pairs. Echo them with each item's summary and ask for one confirmation. Take keys only from the user's text; never infer one.
- For each pair: write `tracker_key` and `status: published` into the draft, fill `epic_key` in the stories of a recorded epic, resolve `{{KEY:<slug>}}` in drafts and unpasted payload files, and log a `record` row.
- An offline comment or edit row gets one question instead: "Was it pasted?" Yes logs `record` and sets `published`; No makes it a candidate again.

## 3. Mapping (G0)
Only when connected and the project has no confirmed mapping (`product.jira.mapping` missing, or marked fallback): discover read-only the issue types, required fields, the parent mechanism and the description format. Propose a mapping.

**G0:** Confirm mapping (Recommended) / Edit mapping / Not now (stay offline this run). Write the confirmed mapping where config points, or to `.agents/product-tracker.md`. Store the project key, the mapping and the field ids only: no site host, URL or cloud id.

## 4. Reconcile the publish log
Before building anything, settle items whose last write may have landed. Take each item's latest row, ignoring `skipped`:
- **`attempting`, or an error that doesn't prove nothing was written** (timeout, server error), on a create: search read-only for an issue with exactly the draft's title created since that row's date. One exact match: offer to record its key (Recommended). No match: log `not created`; the item is a candidate again.
- **The same on a comment or edit:** read the issue to see whether it landed.
- **A key in the log but not in the draft:** write it back.
- **Can't reconcile** (offline, or several matches): exclude the item from G5 and name it.

**Never create an item that has a `tracker_key`.**

## 5. Build the payloads
Candidates are this run's reconciled `approved` items. A `draft` item is never listed; offer approve instead.
- **Action:** no `tracker_key` → create. A key → comment, or edit-description on an explicit override at G5.
- **Format** per the adapter. Payload files go to the run folder's `payload/`, written only for items confirmed at G5.
- **References close over the batch:** an unpublished parent or `{{KEY:<slug>}}` target is auto-included when approved. Otherwise the referencing item is held, naming what to approve or publish first.
- **Pre-check:** scan every payload for secrets, personal data, people's names, local links and agent notes. A hit removes the item: fixing it is a content edit, so the draft goes back for review and approval.

## G5 — Publish
Show the numbered list (id · action · type · summary · parent · flags such as auto-included, held, existing issue), then the full payloads. Ask:
- **Publish all (Recommended).**
- **Pick by ids:** for example `00, 01, 03-05`; `00:edit` switches an existing issue from comment to edit-description, which replaces its description. Echo the resolved list and ask for one confirmation.
- **Publish none:** log each item as `skipped`.

Offline, the same gate decides which payload files to write. Log them `offline` and explain the loop: paste the epic first, record its key (§2), which rewrites the parent placeholder, then paste the stories in order. Offer Record keys now (Recommended) / Later.

After a confirmed choice: `keram-state approve <run> publish --note "<ids>"`.

## 6. Execute
Load the write tools now. Process the epic first, then stories in order:
1. **Guard:** re-read the draft's `tracker_key`. If it's set, never create.
2. **Resolve** placeholders whose target got a key earlier in this batch.
3. **Log first:** append `attempting` to `## Publish log` before each write.
4. **Write** through the MCP, using the mapping.
5. **Log the result:** the key, or the error, noting whether the error proves nothing was written.
6. **Write back:** `tracker_key`, `status: published`, `updated`; `epic_key` in the epic's stories; resolve `{{KEY:<slug>}}` everywhere. These are mechanical edits and never reset a status.

Then create the planned links, logging each one the same way.

**On any error:** log it, stop, and report what succeeded, what failed and what wasn't attempted. Never retry a create blindly; the next run reconciles first.

## 7. Close
- Everything confirmed published or skipped: `keram-state gate <run> publish published passed`.
- Items written offline: `keram-state gate <run> publish published not_executed --reason "offline: payloads written, keys pending"`. The user accepts this with `keram-state approve <run> gate:publish.published` once they've seen it.
- Then `keram-state finish <run> done`, and report the keys, the payload files, and held or unreconciled items.

Only create, comment, edit-description and adding labels are allowed, and only through G5. Never transition, assign, or set sprints, watchers or attachments.
