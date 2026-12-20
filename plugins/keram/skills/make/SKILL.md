---
name: make
description: Keram's entry point for software delivery work. Routes a request (epic, stories, refinement, issue, code change, PR review, PR feedback) to the matching workflow at the right depth. Invoked as /keram:make <request>.
disable-model-invocation: true
argument-hint: <request>
---

# make

Request: $ARGUMENTS

You route; the workflow does the work. Don't draft, code, review, or fetch more than routing needs.

## 1. Workflow

| Intent | Workflow |
|---|---|
| Turn an idea into an epic | `create-epic` |
| Break an epic into stories | `split-epic` |
| Critique an existing epic and its stories, check coverage | `refine-epic` |
| Write one story, task, bug or spike | `create-issue` |
| Change code: implement, fix, refactor | `develop` |
| Review a pull request without changing it | `review-pr` |
| Act on review comments on a pull request | `address-pr-feedback` |
| Anything else: a question, an explanation, work with no delivery artifact | none |

- "Create a bug for X" writes an issue (`create-issue`). "Fix X" changes code (`develop`).
- A bare issue key with "implement", "build" or "do" goes to `develop`.
- When two workflows fit equally, ask one question with both as options. Otherwise don't ask.
- Setting up Keram in a repo, or asking what Keram can do: tell the user to run `/keram:init` or `/keram:help` (both are slash commands).

## 2. Handles
Pick out issue keys (`ABC-123`), PR numbers or URLs, file paths and pasted requirements. Don't fetch their content; the workflow does, except an issue's type (epic or story) when the choice depends on it and a Jira tool is available.

## 3. Resume
For each handle, run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/keram-state" find <handle>`. If an active or paused run of the chosen workflow exists, ask once: resume it, or start a new run.

## 4. Depth
Choose `lightweight`, `standard` or `complex` using `${CLAUDE_PLUGIN_ROOT}/policies/depth.md`, from the request alone; don't scan the repo. A `--depth` in the request wins.

## 5. Hand over
Print exactly one line:

`Route: <workflow> · depth: <depth> · <reason, at most 15 words>`

or `Route: none · <reason>`, then answer or do the request directly.

Then call the Skill tool with skill `keram:<workflow>` and args: the original request, `--depth <depth>`, and `--run <run-id>` when resuming.

If that skill isn't available, say `keram:<workflow> isn't built yet` and stop. Don't do the workflow's job in its place.
