---
name: make
description: Keram's entry point for software delivery work. Routes a request to the matching workflow at the right depth, or names the manual command to run. Invoked as /keram:make <request>.
disable-model-invocation: true
argument-hint: <request>
---

# make

Request: $ARGUMENTS

You route; the workflow does the work. Fetch only what routing needs.

## 1. Workflow

| Intent | Workflow |
|---|---|
| Build a new product, app or tool from an idea, end to end | `build` |
| Change code in this project: implement, fix, refactor | `develop` |
| Research a question, compare options, analyse an idea without building | `research` |
| Jira work (epics, stories, issues) or pull requests (review, comments) | manual command, below |
| Anything else: a question, an explanation | none |

- "Build / make me an app that…", or a whole product, goes to `build`, even if it also mentions Jira or PR skills. A change to an existing codebase goes to `develop`.
- A bare issue key with "implement", "build" or "do" goes to `develop`.
- When two fit equally, ask one question with both as options. Otherwise don't ask.

**Manual commands** (only the user starts them). Print the route line and reply with the exact command, filled in; don't do the work: `/keram:create-epic` (epic from an idea), `/keram:split-epic` (epic into stories), `/keram:refine-epic` (critique an epic), `/keram:create-issue` (story, task, bug or spike), `/keram:review-pr` (review a PR), `/keram:address-pr-feedback` (act on PR comments), `/keram:init` (set up Keram), `/keram:help` (what Keram can do).

## 2. Handles
Pick out issue keys, PR numbers or URLs, file paths and pasted requirements. Don't fetch their content.

## 3. Resume
For each handle, run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/keram-state" find <handle>`. If an active or paused run of the chosen workflow exists, ask once: resume it, or start a new run.

## 4. Depth
Choose `lightweight`, `standard` or `complex` using `${CLAUDE_PLUGIN_ROOT}/policies/depth.md`, from the request alone. A `--depth` in the request wins.

## 5. Hand over
Print exactly one line:

`Route: <workflow> · depth: <depth> · <reason, at most 15 words>`

`Route: none · <reason>` means answer or do the request directly. For a manual command: `Route: <command name> (manual) · <reason>`, then the command to run, and stop.

Otherwise call the Skill tool with skill `keram:<workflow>` and args: the original request, `--depth <depth>`, and `--run <run-id>` when resuming. Don't do the workflow's job in its place.
