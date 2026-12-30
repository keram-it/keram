# Stories (Keram default)

Used when the project has no story rules of its own. The template is `H/templates/story.md`. Wording, caps and the word budget: `writing.md`. Criteria: `acceptance-criteria.md`.

A story is one team-sized piece of work that can be reviewed, tested and demoed on its own. A developer reads it without opening the epic. A tester runs its QA steps without reading the code.

## Sections, in this order
1. **`Story Title`:** the outcome, at most 10 words, as the section's only line. It becomes the tracker summary, and publish drops the section from the body. A project's team or app code in brackets goes first when the project uses codes: `[BE] Send each watchdog alert once`. The file has no H1.
2. **`User Story` or `Goal`.**
   - A story whose change a user sees opens with the role line: `As <role>, I want <capability>, so that <outcome>.`
   - Work no user sees (an enabler, a migration, a repository move, tech debt) gets a `Goal` section instead: 1–2 sentences on what it delivers and how the result is checked. Never force such work into a role line such as "As a developer, I want…".
   - The summary paragraph follows directly, with no heading (§Summary).
3. **`Designs`** (optional, UI work only): one bullet per design link with its status (reviewed, draft, inaccessible) and the UI intent this story implements. No frames yet: say so and name the design task.
4. **`Open Questions`** (optional): `[BLOCKING]` or `[NON-BLOCKING]`, each with the requirement it affects; a recommendation follows when there is one.
5. **`QA steps`** (§QA steps).
6. **`Acceptance Criteria`:** a plain numbered list, 3–7 items. They close the visible story, so they come after the QA steps.
7. **`Details`**, always last (§Details). Where the tracker supports it, publish renders it as a collapsed block.

Delete an optional section when it's empty.

## Summary
2–4 sentences, at most 80 words, in plain language:
- the situation, and what goes wrong today when that matters;
- what this story's app, service or component must do, including what survives a restart or is retried;
- the result for the user, and why it matters.

Values, limits and state names belong in the criteria or in Details. A value a tester observes, such as a timeout, goes in a criterion; Details holds only the constraint behind it, such as when the timer starts.

## QA steps
- Give QA the shortest path that exercises every criterion. One step may cover several criteria; steps don't map one to one, and they carry no `(AC-n)` tags.
- Each step is a plain action and the result to check: "Turn off a Base Station so its heartbeat stops. Check one alert reaches Slack."
- **`Before you start:`** at most 4 bullets, only for what QA can't assume: test data, a setup action, a special or restricted account, another app or device, a story that must be deployed first. Write "to confirm" for anything unknown. Delete the lead-in when nothing is needed.
- Caps: a main path of at most 6 steps, then at most 2 failure or recovery paths of at most 4 steps, each with a lead-in line.
- Leave out what QA already knows: environments, builds, installing, signing in, generic tools.
- Backend, SDK and CI work is still written as plain actions with the expected result. The API call, SDK call, job or channel goes under `Interface used by QA:` in Details.
- A criterion no person can check by hand gets one closing line: what has no hand check, and what shows it instead (automated tests, a log, a metric).
- Use labels, commands and test data from research only. Unknown ones are "to confirm", never invented.

## Details
What a developer needs and the visible story doesn't. Labels in this order, each only when it applies. Each label on its own line, its bullets below after a blank line:

1. `Increment: <name> — <demo statement>`, when the story belongs to an increment of a split.
2. `Includes:` 2–5 bullets for the work this story delivers. Required.
3. `Out of scope:` exclusions easy to confuse with the scope, including another team's part.
4. `Ships with:` and `Depends on:` one bullet per item: exact title, verified key or `{{KEY:<slug>}}`.
5. `Constraints:` contracts, message and field names as contract shape, limits, timings, ordering, compatibility, what stays as today, open "to confirm" points, and spec impact named by feature.
6. `Interface used by QA:` `Step <n>: <API call, SDK call, CI job, channel or screen>`.

## What stays out of a story
- **Code pointers:** file paths, script, workflow and class names, line numbers, lists of places to edit. They stay in the run's `research/` notes, where develop finds them. A path that is itself the requirement, such as the target folder of a move, may appear in Constraints.
- **Process work:** decision records, documentation updates, code review, tests. They belong to the definition of done or a separate task; propose the task as a question.
- **Epic work:** the epic's closing regression, release planning, how other stories split. They belong to the epic.
- **Epic tracing:** which epic criterion a story criterion serves lives in the split proposal's coverage matrix and the run state, never as `(epic AC-n)` in the text.

## Worked example
A repository move with no user-facing change, rewritten from a draft that forced a role line, tagged every criterion with epic numbers and ended in a list of files to edit. Visible text: about 320 words.

```markdown
## Story Title

Move the Flutter plugin into its own SDK subfolder

## Goal

The Flutter plugin moves into its own subfolder of the software development kit (SDK) repository, so the Kotlin SDK gets its own build beside it. The result is checked when the apps, the SDK bump and the release run green on the new layout.

Today the plugin, its Android code and the example app sit at the root of the SDK repository. A second build there would break the apps and release jobs that expect that layout. The plugin moves into a subfolder, and the apps, the SDK bump and the Android version sync follow it. Nothing changes for app users.

## Open Questions

- [NON-BLOCKING] Architecture decision records ADR-009, ADR-014 and ADR-015 still describe the old plan. Recommendation: a separate task in this epic, because it changes no build.

## QA steps

1. Merge the move into the SDK's develop branch. Check a new dev tag appears, then a bump pull request (PR) in apollo_apps that points at that tag and the subfolder.
2. On that bump PR, run the build of every app. Check every build is green.
3. On an SDK test branch, change one Android version, tag it and point apollo_apps at the tag. Run melos bootstrap. Check apollo_apps shows the same version.
4. Open a test PR in the SDK. Check the rule checks, unit and emulator tests and the coverage gate give the same results as on the last commit before the move.
5. Merge that PR. Check the development Android app package (APK) reaches Firebase App Distribution.

## Acceptance Criteria

1. Every app in apollo_apps builds against an SDK dev tag fetched from git with the subfolder path.
2. A merge into the SDK's develop branch still opens an apollo_apps bump PR for the new dev tag.
3. After melos bootstrap, apollo_apps has the Android versions from the SDK's new location, and a changed SDK version shows up there.
4. The SDK's PR checks give the same results on the new layout as on the last commit before the move.
5. A merge into develop still delivers the development APK to Firebase App Distribution.

## Details

Includes:

- The plugin, its Android code and the example app move into one subfolder.
- The apps' SDK dependency points at that subfolder.
- The SDK's checks, release jobs and version sync use the new layout.

Out of scope:

- A new repository or a feature freeze.

Constraints:

- The target folder is `flutter/apollo_flutter_sdk/`.
- The apps keep a git dependency with a ref, now with a path.
- The tag scheme and the release dispatch to the apps stay as today.

Interface used by QA:

- Steps 1 and 2: the apollo_apps bump PR and its CI build.
- Step 5: Firebase App Distribution.
```

What the example shows:
- `Goal`, not a role line: no user sees the change.
- The summary says what breaks today, then what moves, then the result.
- Steps are actions with a check; criteria are short and carry no epic numbers.
- The files to edit stayed in research; the ADR update became a question; the epic's closing regression stayed in the epic.

## Review checklist
- [ ] `Story Title` section, no H1; `User Story` role line only for a change a user sees; otherwise `Goal`
- [ ] summary: today's problem, what must change, the result; at most 80 words
- [ ] QA steps before criteria; every criterion covered by a step, or by the closing line on what has no hand check
- [ ] 3–7 numbered criteria passing `acceptance-criteria.md`, with no `(epic AC-n)` tags
- [ ] `Details` last, labels in order, `Includes:` present
- [ ] nothing from §What stays out of a story
- [ ] visible text within the budget in `writing.md`
