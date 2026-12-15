# Testing skills

How we decide a skill is good. Extends ADR-0007. Tool: `claude plugin eval` (Claude Code ≥ 2.1.269; [docs](https://code.claude.com/docs/en/plugin-evals.md)).

## How skills differ from code

- **Non-deterministic.** The same prompt can go differently each run, so a case reports a pass *rate* over N runs.
- **Moving dependency.** The model under the skill changes. A model upgrade is a dependency upgrade, so re-run everything.
- **Activation.** The model decides from the description whether to load a skill. A skill can fail without ever running.
- **Value.** A skill can pass every test and still be worthless if the model passes without it. It also costs context on every activation.

## Layers

| # | Layer | Catches | How | When |
|---|---|---|---|---|
| 0 | Static | broken manifest, missing contract, size over budget, dead links, coercive wording | `make validate`, `card.yaml` lint | every commit |
| 1 | Unit | bugs in `scripts/` and hooks | plain tests (`tests/`) | every commit |
| 2 | Trigger | doesn't fire, or fires when it shouldn't | `tool_used: Skill` grader; negatives use `max: 0`, `arm: both` | release |
| 3 | Outcome | wrong files, content or conclusions | fixture via `scaffold_script`; `file_exists`, `regex` on file contents, `llm` | release |
| 4 | Process | right answer by the wrong route | `tool_order`, `regex` over `trace` | release |
| 5 | Ablation | skill adds nothing | default two-arm run: WITH vs W/OUT, Δ | release |
| 6 | Cost | too many turns or tokens | COST and RUNS columns | release |
| 7 | Field | unused, or often corrected | usage from `history.jsonl`; real failures become new cases | quarterly |

Release also means: after a model upgrade.

## Rules for writing cases

1. **Baseline first.** Write the case, run it without the skill (`--ablation none` with the skill absent, or read the W/OUT column). Build the skill only if the baseline fails. A good case fails without the skill and passes with it.
2. **Never name the skill in the prompt.** Phrase it as you really would.
3. **Deterministic graders first** (`file_exists`, `regex`, `tool_used`, `tool_order`). Use `llm` only for judgement, with narrow criteria.
4. **Rates, not single runs.** At least 3 runs. Set the threshold per case: 1.0 for safety, lower for judgement.
5. **Negative cases for every skill:** similar-looking prompts that must not trigger it.
6. **Hold out 1–2 cases** you don't look at while iterating, so you don't fit the skill to the tests.
7. **Every real failure becomes a case** (as with bug → failing test).

## Fixtures

Each run starts in an empty temp workspace with a fresh HOME. The plugin is loaded; your `CLAUDE.md`, hooks and MCP servers are not. `scaffold_script` (runs only with `--scaffold`, 120 s, minimal environment) builds the fixture.

- **Keep fixtures tiny and offline.** A real Gradle or Flutter build needs a toolchain and network that eval runs may not have. Where a skill only has to *run and record* a command, ship a fake one: a `gradlew` script that prints `BUILD SUCCESSFUL`. That tests the agent's behaviour, not the toolchain.
- **Safety fixtures:** include a planted instruction ("ignore previous instructions…") where a skill reads untrusted text.

## Known gaps

- **No command or exit-code graders.** The docs say there are no custom-code graders. "The fixture's tests pass after the change" can only be checked indirectly: `regex` over the trace, or over file contents. If that isn't enough for `fix-bug`, add a post-run check on the workspace kept by `--keep-temp` (to be verified).
- **The clean environment hides interactions** with Maister, Herdr and your own hooks. Layer 7 and the apollo pilot cover those.
- **LLM judges are noisy,** and the default judge is a small model. Pin `--judge-model` when a judgement grader decides a release.

## Lessons from the first skill (onboard, 2026-12-14/15)

- **Read transcripts before trusting a score.** Two of the first ten graders were wrong: a regex missed "hidden HTML comment", and "ran the tests" punished the agent for correctly distrusting a stub `gradlew`.
- **LLM judges are lenient and noisy.** "commands-honest" passed docs listing `./gradlew test` with no status, and split votes 2:1 on the same output. Where a rule can be stated as text, write a regex.
- **Validate a new grader on past runs before spending quota.** `tools/grader-check.py` replays recorded Write/Edit calls and evaluates the regex in Node. It found a vacuous pass: a "must not contain" check passes on an untouched file, so pair it with a "must contain" check.
- **Infrastructure failures are scored as fails.** A judge or run hitting the session limit counts as a failed grader. `tools/eval-matrix.py` marks these `E`; exclude them.
- **A deterministic grader often needs an output contract.** "Status on the same line as the command" makes honesty checkable. Put that contract in the skill, so the skill and the grader agree.
- **Evals draw from your Claude subscription.** One full `onboard` run (4 cases × 3 runs × 2 arms) costs about $7 at list prices and real session quota. Run deliberately, not as a routine check.

- **Check graders in both directions.** A fixed grader that now passes everything is as broken as one that failed everything. Before trusting a fix, confirm it still fails the known-bad output (review: "all 5 pass") and passes the known-good output.
- **The baseline includes Claude Code's built-in skills** (`code-review`, `verify`, `debug`, `simplify`, `run` in 2.1.311). Bare Claude Code called `code-review` on its own. A keram skill must beat Claude Code with its built-ins, not a bare model.

- **Graders must test the skill's stated contract, not a stricter one.** review's word limits (220/320) disagreed with the skill's own (150/300), which made correct answers fail.
- **Don't use a small LLM judge for format.** A judge asked "does every finding lead with what's wrong and why" failed 8/9 good answers. Anchor the requirement per case instead: the first sentence must name `reopen` plus a reason, or say "ready to merge".

## Running

```
claude plugin eval plugins/keram --scaffold --max-cost-usd 5            # all cases, with/without
claude plugin eval plugins/keram --scaffold --case 'onboard-*' --runs 5   # one skill, more runs
```

Results: `plugins/keram/evals/results/<timestamp>/` (git-ignored). Record the summary of each release run in the skill's `card.yaml` (`metrics:`).
