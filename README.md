# keram

Evidence-driven AI engineering workflows for Claude Code. It sizes the process to the task, enforces must-have rules in code, and keeps only skills that beat a baseline.

Status: 0.1.0, skeleton. Principles and the command guard work; skills come next. Design: [docs/00-audit-and-architecture.md](docs/00-audit-and-architecture.md). Decisions: [docs/decisions/](docs/decisions/).

## Install

```
/plugin marketplace add <github-user>/keram     # or a local path to this repo
/plugin install keram@keram
```

Restart Claude Code after installing. To offer it to everyone working in a repo, commit this to the repo's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": { "keram": { "source": { "source": "github", "repo": "<github-user>/keram" } } },
  "enabledPlugins": { "keram@keram": true }
}
```

## What you get

| Piece | Where | Turn off |
|---|---|---|
| Engineering principles, added at session start | `plugins/keram/core/AGENTS.md` | `KERAM_CONSTITUTION=off` |
| Command guard for the main agent and all subagents | `plugins/keram/hooks/guard.py`, rules in `policy.json` | `KERAM_GUARD=off`, or per rule: `KERAM_GUARD_OFF_RULES=git-discard-changes,...` |

### Guard rules

| Rule | Decision | Examples |
|---|---|---|
| `rm-catastrophic` | deny | `rm -rf /`, `rm -fr ~`, `sudo rm -rf /usr` |
| `disk-destroy` | deny | `dd of=/dev/disk2`, `mkfs`, `diskutil eraseDisk` |
| `git-push-force-protected` | deny | `git push -f origin main`, `git push origin +main`, `--mirror` |
| `git-delete-protected` | deny | `git push origin :main`, `--delete main` |
| `git-no-verify` | deny | `git commit -n`, `--no-verify`, `-c core.hooksPath=…` |
| `rm-recursive-outside` | ask | `rm -rf ..`, `rm -rf .`, `xargs rm -rf`, paths outside the working dir |
| `git-push-force` | ask | force-push to a non-protected branch |
| `git-discard-changes` | ask | `reset --hard`, `checkout -- path`, `restore`, `clean -f`, `stash drop/clear` |
| `git-branch-force-delete` | ask | `git branch -D` |
| `find-delete` | ask | `find … -delete`, `find … -exec rm` |
| `pipe-to-shell` | ask | `curl … \| sh`, `base64 -d \| bash` |

Protected branches: `main`, `master`, `develop`, `release`, `production`. A denied command can still be run by you with the `!` prefix.

### Guard limits

It's a seatbelt against agent mistakes, not a sandbox against an adversary. It can't see:
- a script written to disk and then executed
- shell aliases and functions
- commands built at runtime from variables
- command substitution inside double quotes (`echo "$(...)"`)

Heredoc bodies may cause a rare false positive. For hard isolation use Claude Code's sandbox and permission rules.

## Develop

```
make test        # guard corpus (stdlib python3)
make validate    # claude plugin validate --strict
```

Try a working copy without installing: `claude --plugin-dir plugins/keram`.
