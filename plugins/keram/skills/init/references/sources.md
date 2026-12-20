# What init looks for

Detection is by file presence, not version guessing. Read these folders and files; never write to them (except `.maister/docs/`, which `onboard` may refresh in place). Adding a row here is the whole cost of supporting a new layout.

| Family | Paths | What to take |
|---|---|---|
| Keram | `.agents/config.yml`, `.agents/docs/`, `.agents/product/`, `<root>/tasks/` | Existing configuration, docs, drafts and runs: on `--refresh`, update rather than recreate |
| Maister | `.maister/docs/INDEX.md`, `.maister/docs/{project,standards}/`, `.maister/tasks/<type>/<date-slug>/` (`analysis/requirements.md`, `implementation/spec.md`, `implementation-plan.md`, `work-log.md`, `verification/*.md`) | Root in compatibility mode; standards; decisions and constraints recorded in specs and work logs |
| Agent instruction files | `CLAUDE.md`, `.claude/rules/`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules/*.mdc`, `.cursorrules`, `.github/copilot-instructions.md`, `.github/instructions/`, `.windsurf/rules/`, `.clinerules`, `CONVENTIONS.md` | Stated rules and commands; contradictions with the code are drift |
| Claude Code project setup | `.claude/settings.json`, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`, `.claude/commands/` | Existing project skills, especially ones whose names collide with Keram's (`create-epic`, `review` …): report the collision |
| Tracker rules | `jira/rules/`, `jira/templates/`, `jira/config.md`, `.jira/`, `docs/jira/`, issue templates in `.github/ISSUE_TEMPLATE/` | Team rules, templates and a confirmed tracker mapping: candidates for `product.rules`, `product.templates`, `product.jira` |
| Agent OS | `agent-os/` (`product/`, `standards/index.yml`, `specs/<date-slug>/`), `.agent-os/` | Product mission and stack, standards, specs |
| GitHub Spec Kit | `.specify/memory/constitution.md`, `specs/NNN-feature/{spec,plan,tasks}.md` | Constitution as principles; specs and their decisions |
| Kiro | `.kiro/steering/*.md`, `.kiro/specs/<feature>/{requirements,design,tasks}.md` | Steering as standards; specs |
| OpenSpec | `openspec/specs/`, `openspec/changes/<id>/{proposal,design,tasks}.md`, `openspec/config.yaml` | Current specs; open changes |
| BMAD | `_bmad-output/{planning-artifacts,implementation-artifacts}/`, `docs/prd.md`, `docs/architecture.md`, `docs/stories/` | PRD and architecture; stories |
| Task Master | `.taskmaster/` (tasks, PRD) | Open tasks and the PRD |
| ADRs | `docs/adr/`, `doc/adr/`, `docs/decisions/`, `docs/architecture/decisions/`, `adr/` | Decisions with their status (accepted, superseded) |
| Other docs | `docs/`, `README*`, `CONTRIBUTING*`, `ARCHITECTURE*` | Project purpose, architecture, contribution rules |

Never read `.env*`, keys, credentials or other secrets, even if they sit inside these folders.
