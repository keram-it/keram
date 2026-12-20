# Pilot: Keram on apollo, next to Maister and the apollo Jira skills

Status: ready to start; nothing has been changed in the apollo repo yet. Two weeks, same kinds of tasks as usual.

## What the dry run showed (2026-12-20)
Throwaway `--shared` clone of apollo, no MCP servers (offline), `/keram:refine-epic be-audit-data-loss --depth lightweight`:

| Check | Result |
|---|---|
| Root resolution | `.maister/` (compatibility mode, no configuration) |
| Project rules | apollo's `jira/rules` and templates were read and followed. Epic ACs were treated as frozen because the epic has a Jira key, an apollo rule |
| Coverage | all 8 epic ACs mapped to story ACs; `keram-state check` agreed |
| Findings | 4 real issues with before → after proposals: S13 out of scope; S11/S12 trace to no AC; S05 contains an unrelated line; S13 states a 10 MB limit that AMPS-3322 still lists as open (a cross-epic catch) |
| Safety | no epic or story edited; open questions with named owners left to them |
| Cost | 32 turns, $1.33 |
| Problem | the clone lived under `~/.claude/` (the job's temp folder), where Claude Code refuses writes, so `work.md` and the report weren't saved. That's a test-setup artifact; a normal checkout isn't affected |

## Setup (needs your go-ahead; nothing here has been done)
1. **Install for yourself only,** so teammates aren't affected. In the apollo checkout:
   ```
   /plugin marketplace add keram-it/keram      # or the local path to this repo
   /plugin install keram@keram --scope local   # writes .claude/settings.local.json, not the shared settings
   ```
2. **Point Keram at apollo's rules:** create `.agents/config.yml` in apollo, and commit it if you want the team to see it:
   ```yaml
   product:
     rules: jira/rules/
     templates: jira/templates/
     sources: jira/rules/sources.md
     checklist: jira/rules/common-rules.md#perses-cross-cutting-checklist
     output: jira/output/
     tracker: jira
     jira: { project: AMPS, mapping: jira/config.md }
   ```
3. **Run state goes to `.maister/tasks/…`** (the existing root). Per ADR-0015 those folders are meant to be committed; apollo's `.gitignore` doesn't ignore them today.

## Name collisions to know about
apollo has its own project skills named `create-epic`, `create-story`, `split-epic` and `review-epic` (`.claude/skills/`). With Keram installed, a plain "create an epic" request may reach either. During the pilot, call Keram explicitly: `/keram:make …` or `/keram:create-epic …`. Keep using `/create-epic` for the apollo version when you want to compare. After the pilot, keep one: either delete apollo's skills (a commit in apollo), or uninstall Keram.

## What to compare
For each task, log one row (copy into `docs/pilot-log.md` in this repo, or anywhere):

| Date | Task | Tool (keram / maister / apollo skill / plain) | Depth | Turns | Cost or tokens | Wall time | Rework needed after "done" | Your verdict (better / same / worse) and why |
|---|---|---|---|---|---|---|---|---|

Aim for at least:
- 3 product tasks: create-epic or create-issue, one split, one refine
- 3 development tasks: one lightweight, one standard, and one complex if one comes up
- 2 PR tasks: a review, and feedback on your own PR

## What would change the plan
- **Keram is worse or not better on a kind of task:** retire or slim that path (ADR-0007), starting with lightweight `develop` and `refine-epic`.
- **Gates feel like friction rather than safety:** tell me which gate and when; the fix is usually depth or wording, not removing the gate.
- **Recall surfaces noise:** narrow which sections it searches.
- **The apollo skills stay better for Jira authoring:** keep them, and drop Keram's product workflows for apollo.
