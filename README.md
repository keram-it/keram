# keram

A software delivery framework for Claude Code: idea → epic → stories → development → verification → PR feedback, from one entry point. It sizes the process to the task, checks quality gates with a script instead of trusting "done", enforces must-have rules in code, and keeps only skills that beat a baseline.

Status: 0.7.0-dev. All seven workflows are in place: create-epic, split-epic, refine-epic, create-issue, develop, review-pr, address-pr-feedback. Next: complex depth and a pilot on a real project. Plan: [docs/01-delivery-framework-plan.md](docs/01-delivery-framework-plan.md). Decisions: [docs/decisions/](docs/decisions/).

## Install

```
/plugin marketplace add keram-it/keram     # or a local path to this repo
/plugin install keram@keram
```

This also installs `keram-ecc-agents`: two agents from [Everything Claude Code](https://github.com/affaan-m/everything-claude-code), pinned to one commit, nothing else from ECC ([ADR-0013](docs/decisions/0013-ecc-curated-subset.md)). Restart Claude Code after installing. To offer it to everyone working in a repo, commit this to the repo's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": { "keram": { "source": { "source": "github", "repo": "keram-it/keram" } } },
  "enabledPlugins": { "keram@keram": true }
}
```


Then, in each repo: `/keram:init` once, and `/keram:help` to see what's available. Starting a new project? `/keram:make Build me <your idea>` (or `/keram:build`). Jira and pull-request commands (`create-epic`, `split-epic`, `refine-epic`, `create-issue`, `review-pr`, `address-pr-feedback`) are manual: you run them yourself, and `/keram:make` tells you which one.

## What you get

| Piece | Where | Turn off |
|---|---|---|
| `/keram:build <idea>`: a new product end to end, with your confirmation at every stage: analyse and research → scope (finished-product checklist, what must not break) → decisions, then architecture → design direction, then mockups → plan → plan review → implement, with your approval after each slice → five-lens review → you decide fixes → fix → tests (unit, integration, emulator or Playwright, stranger test; you compare screens with mockups) → fix, re-review and re-test → a fresh judge until it says ship, then you confirm → interactive docs → retrospective. No Jira, no PRs | `plugins/keram/skills/build/`, `skills/delivery/references/build.md` | don't call it |
| `/keram:research <question>` or `--kickoff <idea>`: cited research, options and a recommendation; kickoff analyses a new project (users, market, stack, architecture, risks, MVP, first epics) | `plugins/keram/skills/research/` | don't call it |
| `/keram:init`: set Keram up in a repo (detects .maister, .agents, CLAUDE.md/AGENTS.md, Spec Kit, Agent OS, OpenSpec, BMAD, ADRs, Jira rules…; refreshes docs; writes config; imports decisions) | `plugins/keram/skills/init/` | don't call it |
| `/keram:help [--detail <name>]`: every command, briefly or in detail (generated from the skills) | `plugins/keram/skills/help/`, `scripts/keram-help` | — |
| `/keram:make <request>`: routes to a workflow at the right depth | `plugins/keram/skills/make/` | don't call it |
| Product workflows: `/keram:create-epic`, `/keram:split-epic`, `/keram:refine-epic`, `/keram:create-issue` (also reached through `/keram:make` or plain requests) | `plugins/keram/skills/product/` (hub) + one entry skill each | don't call them |
| PR workflows: `/keram:review-pr` (read-only review), `/keram:address-pr-feedback` (decide, fix, draft replies; posts nothing without approval) | `plugins/keram/skills/delivery/references/pr.md` + one entry skill each | don't call them |
| Development workflow: `/keram:develop` (feature, bug, refactor), also through `/keram:make` | `plugins/keram/skills/delivery/` (hub) + `skills/develop/` | don't call it |
| Functional verifier (runs, never edits) | `plugins/keram/agents/verifier.md` | — |
| Independent reviewer for backlog drafts | `plugins/keram/agents/requirements-reviewer.md` | — |
| Run state and gate checks (`keram-state`) | `plugins/keram/scripts/keram-state`, gates in `gates.json` | used by workflows only |
| Engineering principles, added at session start | `plugins/keram/core/AGENTS.md` | `KERAM_CONSTITUTION=off` |
| Approvals bound to your answers: hooks record what you type or pick, and `keram-state approve` needs a fresh answer from you (ADR-0017) | `plugins/keram/hooks/answers.py` | `KERAM_APPROVALS=trust` (headless/CI only) |
| Resume after compaction: where active runs stand | `plugins/keram/hooks/resume.py` | — |
| Command guard for the main agent and all subagents | `plugins/keram/hooks/guard.py`, rules in `policy.json` | `KERAM_GUARD=off`, or per rule: `KERAM_GUARD_OFF_RULES=git-discard-changes,...` |

### The `.agents/` folder: audit trail and memory

Every workflow run leaves a folder in `.agents/tasks/<type>/<date-slug>/`, meant to be committed with the work:
- `state.json`: which gates passed, and the evidence for each (command, exit code, file)
- `work.md`: the input, decisions (D-n, with who decided), open questions, review log
- plan, summary, research notes, review reports, verification evidence and drafted PR replies, when the depth calls for them

Later runs search it (`keram-state recall <terms>`), so a decision made once isn't asked again, and a conflict with it is raised instead of silently overridden. `.agents/docs/` holds project docs and standards, and `.agents/product/` holds backlog drafts. In a repo that already has `.maister/docs/`, Keram uses `.maister/` instead (ADR-0009). Decision: [ADR-0015](docs/decisions/0015-agents-folder-audit-and-memory.md).

### Product workflows

Idea → epic → stories, with gates where you decide: the subject and depth (G1), open blocking questions (G2), the split proposal (G3), approval of the full text (G4), and publishing (G5). Nothing reaches Jira outside G5; without a Jira MCP you get paste-ready payloads. Runs are resumable across sessions and kept in `.agents/tasks/` (see above).

Out of the box they use Keram's generic rules and templates. To use your team's own, add `.agents/config.yml`:

```yaml
product:
  rules: jira/rules/           # your AC, epic, story and split rules
  templates: jira/templates/
  output: jira/output/         # where approved drafts are committed
  jira: { project: ABC, mapping: jira/config.md }
```

### Guard rules

| Rule | Decision | Examples |
|---|---|---|
| `rm-catastrophic` | deny | `rm -rf /`, `rm -fr ~`, `sudo rm -rf /usr` |
| `disk-destroy` | deny | `dd of=/dev/disk2`, `mkfs`, `diskutil eraseDisk` |
| `git-push-force-protected` | deny | `git push -f origin main`, `git push origin +main`, `--mirror` |
| `git-delete-protected` | deny | `git push origin :main`, `--delete main` |
| `git-no-verify` | deny | `git commit -n`, `--no-verify`, `-c core.hooksPath=…` |
| `rm-recursive-outside` | ask | `rm -rf ..`, `rm -rf .`, `xargs rm -rf`, paths outside the git worktree. Paths under `/tmp`, `$TMPDIR` and `$CLAUDE_JOB_DIR/tmp` pass; `cd` and `VAR=…` earlier in the command are followed |
| `git-push-force` | ask | force-push to a non-protected branch |
| `git-discard-changes` | ask | `reset --hard`, `checkout -- path`, `restore` of a directory or pattern (named files pass), `clean -f`, `stash drop/clear` |
| `git-branch-force-delete` | ask | `git branch -D` |
| `find-delete` | ask | `find … -delete`, `find … -exec rm` |
| `pipe-to-shell` | ask | `curl … \| sh`, `base64 -d \| bash` |
| `gh-pr-write` | ask | `gh pr comment`, `gh pr review`, `gh pr merge`, `gh pr create`, `gh pr update-branch` |
| `gh-issue-write` | ask | `gh issue comment`, `gh issue create`, `gh issue close` |
| `gh-api-write` | ask | `gh api` with POST/PATCH/PUT/DELETE or fields, GraphQL mutations (also from a file) |
| `gh-repo-write` | ask | release, repo, workflow, run, secret, variable, label, gist, cache and ruleset writes |

Protected branches: `main`, `master`, `develop`, `release`, `production`. A denied command can still be run by you with the `!` prefix.

### Guard limits

It's a seatbelt against agent mistakes, not a sandbox against an adversary. It can't see:
- a script written to disk and then executed
- shell aliases and functions
- commands built at runtime from variables (it follows plain `VAR=…` and `cd`, nothing more)
- command substitution inside double quotes (`echo "$(...)"`)

Heredoc bodies are skipped unless they're fed to a shell (`bash <<EOF`). For hard isolation use Claude Code's sandbox and permission rules.

## Develop

```
make test        # guard corpus + keram-state tests (stdlib python3)
make lint        # budgets, wording, capability map, router vs gates.json
make validate    # claude plugin validate --strict
```

Try a working copy without installing: `claude --plugin-dir plugins/keram`.
