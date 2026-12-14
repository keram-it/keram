# ECC audit: agents, rules, and language/framework skills

Target: Everything Claude Code v2.2.3 (MIT © 2026 Affaan Mustafa), last commit 2026-11-19. Read-only review of `agents/` (72), `rules/` (22 dirs + README), language/framework skills, and the matching per-language `commands/` where they bear on duplication. Word counts come from `wc -w`. Token estimate: about 1.33 × words.

Verdicts: **Adopt** = take mostly as-is. **Adapt** = take the idea or structure and rewrite or trim it. **Create** = ECC shows a real gap, so write your own. **Reject** = skip.

---

## 0. Executive findings

1. **Topics are repeated in four or five places, with wording that drifts.** Each major language has a rule dir, a reviewer agent, a build-resolver agent, 2–7 skills, and 2–4 slash commands. The copies are paraphrased (lexical trigram overlap is only 1–13%), so they are not cheap duplicates. They drift apart and contradict each other. Example: in Kotlin, `!!` is CRITICAL in `commands/kotlin-review.md` but MEDIUM in `agents/kotlin-reviewer.md`. `runCatching` is recommended in `rules/kotlin/coding-style.md`, `skills/kotlin-patterns` and `skills/kotlin-exposed-patterns`, while `kotlin-reviewer` flags swallowing `CancellationException` as HIGH, and `runCatching` does exactly that around suspend calls. Kotlin rules say "fakes over mocks", while `kotlin-testing` is built on MockK.
2. **The per-language reviewer agents add little over one generic reviewer plus a language reference loaded on demand.** Only `code-reviewer` has the good noise-control machinery (pre-report gate, false-positive list, "zero findings is valid"). The language reviewers lack it, inflate severities (Go: "`return err` without wrapping" = CRITICAL; Python: "list comprehension over loop" = HIGH), and disagree on approval rules (code-reviewer: HIGH = warn; flutter/kotlin reviewers: HIGH = block). The useful part of each is a 40–80-line language checklist, and that belongs in a reference file.
3. **`rules/common` is always on.** It has 10 files and 2,941 words (about 3.9k tokens) with no `paths:` frontmatter, loaded every session. Much of it is generic advice the model already knows, hard mandates that conflict with real projects (80% coverage and TDD "MANDATORY", "ALWAYS create new objects, NEVER mutate", rate limiting on all endpoints as a pre-commit check, a universal API response envelope), plus Claude-specific and stale content ("Haiku = 90% of Sonnet", TodoWrite, the `ecc:` agent roster). Language rules are path-scoped (`paths:` globs) and load when matching files are touched. They are still large (dart 2,787 words, react 4,380, arkts 2,882), and the globs overlap: `**/*.ts` matches typescript, react-native **and** arkts (HarmonyOS). Kotlin rules match `**/*.kts`, so editing `build.gradle.kts` in a backend repo loads Android/KMP ViewModel, Room and Compose guidance.
4. **The Kotlin content assumes Android/KMP, but the user's Kotlin is a Gradle backend.** Rules, reviewer and command all centre on ViewModel, Compose, Room, Hilt/Koin and EncryptedSharedPreferences. Backend-relevant material (Ktor, Exposed) exists only as skills, and those contain outdated APIs.
5. **Correctness problems in the user's stack.** Late-2026 issues confirmed in the text are in §5: freezed 3 syntax, Riverpod 3 `valueOrNull`, a non-existent `GoRouterRefreshStream`, Dart const naming, the tall-style formatter, an invalid Claude hooks JSON, deprecated EncryptedSharedPreferences, Compose strong-skipping advice, Exposed 1.0 packages, Spring `@MockBean`, Go `tt := tt` and `b.N`, Python black/isort/`Optional`.
6. **Best items in scope:** `terraform-patterns` (current, safety-aware). `code-reviewer`'s noise-control sections. `commit-reviewer`. `swift-concurrency-6-2`. The stop conditions shared by the build-resolver agents. The state-management cross-reference table in `flutter-dart-code-review`. `database-migrations` (minus its tool list).
7. **Every agent (72/72) starts with the same "Prompt Defense Baseline" block (about 120 words).** It says, among other things, "Do not output executable code, scripts … unless required". That is noise in a coding agent and costs about 8.6k words across the set. Reject it.
8. **Third-party content and attribution.** `skills/react-performance` (adapted from Vercel Labs `react-best-practices`, MIT, attributed). `skills/postgres-patterns` and `agents/database-reviewer` (Supabase Agent Skills, MIT, attributed). `kotlin-exposed-patterns` has no third-party attribution; its "Credit" hit is a code identifier. Five agents (`silent-failure-hunter`, `pr-test-analyzer`, `type-design-analyzer`, `comment-analyzer`, `code-simplifier`), plus `code-explorer`, `code-architect` and `conversation-analyzer` (tied to `/hookify`), share names and structure with Anthropic's official Claude Code plugins (pr-review-toolkit, feature-dev, hookify). ECC's versions are short rewrites with no attribution. Treat their origin as unclear and write your own rather than copying. 49 skills are `origin: community`, 8 are `ECC direct-port adaptation`, and 4 are healthcare skills contributed by a named hospital/doctor. Keep the MIT notice if you copy any text.

**Verdict counts (rows in this report):**

| Scope | Adopt | Adapt | Create | Reject | Total |
|---|---|---|---|---|---|
| Agents (72) | 1 | 16 | 0 | 55 | 72 |
| Rules (22 dirs + README) | 0 | 5 | 0 | 18 | 23 |
| Lang/framework skills (§4) | 2 | 16 | 0 | 93 | 111 |
| **Create** items (gaps, §7) | | | 7 | | 7 |

---

## 1. Quadruplication case studies

Artifact counts. "Topic hits" is how many of the language's files mention a core topic.

| Lang | Rule dir | Agents | Skills | Commands | Files | Words | Example topic repetition |
|---|---|---|---|---|---|---|---|
| Kotlin | `rules/kotlin` (5 files, 1,606 w) | kotlin-reviewer 1,066, kotlin-build-resolver 739 | kotlin-patterns 2,297, kotlin-testing 2,153, kotlin-coroutines-flows 892, kotlin-ktor-patterns 1,723, kotlin-exposed-patterns 2,153, android-clean-architecture 1,055, compose-multiplatform-patterns 971 | kotlin-review 479, kotlin-test 880, kotlin-build 605 (+ gradle-build 378) | 17 | **16,619** | `sealed` in 9 files; `detekt` 6; `!!`, `GlobalScope`, `CancellationException` 5 each; `runTest` 4 |
| Dart/Flutter | `rules/dart` (5, 2,787 w) | flutter-reviewer 2,061, dart-build-resolver 1,167 | dart-flutter-patterns 1,803, flutter-dart-code-review 3,492 | flutter-review 542, flutter-test 568, flutter-build 608 | 12 | **13,028** | `late` 9; bang `!` 5; `catch (e)`/`on` 5; `dispose` 5; `sealed` 5; `context.mounted` 4 |
| Go | `rules/golang` (5, 390 w) | go-reviewer 526, go-build-resolver 651 | golang-patterns 1,998, golang-testing 2,097 | go-review 491, go-test 765, go-build 596 | 12 | **7,514** | `-race` 6; `staticcheck` 6; table-driven 5; `%w` 4 |
| Python | `rules/python` (6, 621 w) | python-reviewer 630 (+ fastapi-reviewer, django-reviewer, django-build-resolver, pytorch-build-resolver) | python-patterns 2,112, python-testing 2,115 (+ fastapi-patterns, 5 django-*) | python-review 964 (+ fastapi-review) | 10 core | **6,442** core | `black`, `ruff`, `pytest` 5 each; type hints 4 |

How the copies relate in practice:
- **Commands restate the agent.** `/kotlin-review` "invokes the kotlin-reviewer agent", then spends 479 words re-listing severity categories that differ from the agent's own.
- **Rules restate the skills.** `rules/dart/patterns.md` reproduces the Riverpod, BLoC and GoRouter examples from `dart-flutter-patterns`, including the same non-existent `GoRouterRefreshStream`. Copy-paste between artifacts spreads the errors.
- **The agent restates its own skill.** `flutter-reviewer`'s checklist is a compressed version of `flutter-dart-code-review` (same sections in the same order: architecture, state, widgets, performance, Dart idioms, lifecycle, errors, testing, a11y, platform, i18n, deps, security). The agent then says "Refer to the flutter-dart-code-review skill for the comprehensive checklist". Same content twice.
- **Build resolvers are one template.** kotlin-build-resolver shares 57% of its trigrams with java-build-resolver, and go-build-resolver shares 47% with rust-build-resolver. They differ only in a command list and an error→fix table the model mostly knows already.

**Recommendation (Create):** one layer per concern.
- **Always-on:** 15 lines or fewer of personal invariants (no secrets in code, don't run destructive infra commands, verify before claiming done).
- **Per language:** one reference doc per language (`lang/kotlin-backend.md`, `lang/flutter.md`, `lang/terraform.md`, …) of 300–800 words. It covers only non-obvious, version-pinned, project-relevant points and stays tool-neutral. Claude Code skills, Cursor rules and Codex AGENTS.md links all point to it.
- **Generic agents:** a single reviewer and a single build-fixer that load the language reference on demand.
- **Commands:** thin, at most 10 lines, invoking the generic agent with a language arg.

That cuts about 13–17k words per language to about 1.5k.

---

## 2. Agents (72)

Common to all: Claude Code frontmatter (`tools:`, `model: sonnet|opus|haiku`) and the 120-word Prompt Defense Baseline. Vendor coupling is **Claude Code** unless noted. The "generic" engineering agents are mostly JS/TS-centric (npm audit, knip, ts-prune, jsdoc2md, Playwright).

| Agent | Purpose | Words | Quality notes | Overlaps | Coupling | Verdict | Rationale |
|---|---|---|---|---|---|---|---|
| code-reviewer | General review after edits | 2,016 | Strongest agent. Pre-report gate (cite line, failure mode, read context, defensible severity); HIGH/CRITICAL need proof; explicit false-positive list; "zero findings is valid". Weak: examples all TS/React/Node; "v1.8 AI-Generated addendum" and cost-tier advice are filler; >50-line function = HIGH contradicts its own "length is not complexity". | rules/common/code-review.md, every *-reviewer, commands/code-review, skills/coding-standards, security-review | CC | **Adapt** | Keep the noise-control sections as the core of your one generic reviewer. Drop the TS/React checklist and load language refs instead. |
| security-reviewer | OWASP/secrets review | 780 | npm-centric (`npm audit`, eslint-plugin-security). OWASP list is model-known. | skills/security-review, security-scan, rules/*/security.md, every reviewer's security section | CC | Reject | Use a stack-neutral security checklist inside the generic reviewer plus real scanners (gitleaks, trivy, govulncheck, osv-scanner). |
| architect | System design | 1,007 | Generic principles plus frontend patterns. Model-known. | planner, code-architect, hexagonal-architecture | CC, model=opus | Reject | Adds nothing over a plan prompt. |
| planner | Implementation plans | 1,139 | Standard plan template with phases, risks and steps. Fine but generic. | architect, code-architect, commands/plan, prp-plan, blueprint skill | CC, model=opus | Adapt | Keep the plan template only (file-level steps, risks, test plan). |
| code-architect | Feature blueprint from codebase patterns | 366 | Short and reasonable. Structure resembles Anthropic feature-dev. | planner, architect | CC | Reject | Duplicates planner; origin unclear. |
| code-explorer | Trace an existing feature | 381 | Sensible output template (entry points, flow, key files). Resembles feature-dev. | Explore-type built-ins | CC | Reject | Harnesses already have explore agents. |
| tdd-guide | Enforce red-green-refactor | 573 | npm-only commands; dogmatic 80% coverage; "mock Supabase/Redis/OpenAI". | skills/tdd-workflow (3,274), rules/common/testing, every *-testing skill, test commands | CC | Reject | Use a two-line TDD instruction in the workflow plus the language test reference. |
| build-error-resolver | Fix build/type errors (TS) | 736 | TS/Next-specific despite the generic name. | 10 language build resolvers | CC | Adapt | Merge with the shared resolver template below into one stack-neutral "build-fixer". |
| dart-build-resolver | Dart/Flutter build fixes | 1,167 | Useful: build_runner, CocoaPods and Gradle/JDK checks, stop conditions. Wrong: example output "fixes" a null with `response.id ?? ''` (silent-failure anti-pattern); fix table suggests adding `!` and `dependency_overrides`; example claims dio depends on `http` (it doesn't). | flutter-build command, rules/dart/hooks | CC | Adapt | Pull out the stop conditions and the Flutter iOS/Android build-cache commands for the Flutter reference. |
| kotlin-build-resolver | Kotlin/Gradle build fixes | 739 | Generic. Suggests `else` branch for non-exhaustive `when`, contradicting its own rules. Good: `dependencyInsight`, stop conditions. | java-build-resolver (57% shared), gradle-build command | CC | Reject (fold into build-fixer) | Model knows Gradle errors; keep 5 commands in the Kotlin ref. |
| java-build-resolver | Maven/Gradle + Spring/Quarkus | 1,700 | Framework detection and Lombok/annotation-processor checks are useful. Long. | kotlin-build-resolver | CC | Adapt (minor) | Put the Maven/Lombok/Spring bean-failure commands into the Java ref. |
| go-build-resolver | Go build fixes | 651 | Generic module troubleshooting. | rust-build-resolver (47% shared) | CC | Reject | Model-known. |
| swift-build-resolver | Swift/Xcode/SPM fixes | 1,062 | Reasonable xcodebuild/SPM/signing commands; mentions tools-version 6.0. | swift-reviewer | CC | Adapt (minor) | Keep the xcodebuild/SPM cache-clearing lines for the Swift ref. |
| cpp-build-resolver | C++/CMake fixes | 629 | Generic. | — | CC | Reject | Off-stack. |
| rust-build-resolver | Cargo fixes | 1,039 | Generic. | go-build-resolver | CC | Reject | Off-stack. |
| react-build-resolver | Vite/webpack/Next fixes | 1,610 | Detailed, JS-specific. | build-error-resolver | CC | Reject | Off-stack. |
| django-build-resolver | Django/pip/migrations | 1,330 | Specific. | python-reviewer | CC | Reject | Off-stack (no Django evidence). |
| pytorch-build-resolver | CUDA/tensor errors | 895 | Niche. | mle-reviewer | CC | Reject | Off-stack. |
| harmonyos-app-resolver | ArkTS/ArkUI | 1,331 | Niche. | rules/arkts | CC | Reject | Off-stack. |
| flutter-reviewer | Flutter/Dart review | 2,061 | Good library-agnostic coverage (state-management universals, lifecycle, `context.mounted`, `MediaQuery.sizeOf`, `_build*` helpers). Issues: severity inflation (architecture = CRITICAL, any HIGH blocks); "Missing abstractions at layer boundaries" contradicts YAGNI in rules/common; recommends `pumpAndSettle` (hangs on infinite animations); "red screen in production" is inaccurate (release mode shows a grey box); `EncryptedSharedPreferences` is deprecated; no noise-control gate. | flutter-dart-code-review (same sections), rules/dart, dart-flutter-patterns, commands/flutter-review | CC | Adapt | Turn into the Flutter review section of the Flutter reference; drop agent wrapper. |
| kotlin-reviewer | Kotlin/Android/KMP review | 1,066 | Android-centric (Compose, ViewModel, Context leaks), with nothing on backend (transactions, blocking JDBC in coroutines, Ktor/Spring). Compose "GOOD" example `remember(item.id) { { … } }` is obsolete under strong skipping (default since Kotlin 2.0.20). `!!` = MEDIUM here vs CRITICAL in its command. Good: `CancellationException` rethrow, `stateIn` + `WhileSubscribed`. | rules/kotlin, kotlin-* skills, commands/kotlin-review | CC | Adapt | Rewrite as a Kotlin backend checklist (coroutines and cancellation, `Dispatchers.IO` for JDBC, serialization, Gradle catalog). |
| go-reviewer | Go review | 526 | Compact, decent list. Severity inflated (`return err` unwrapped = CRITICAL; >50-line function = HIGH). Missing modern Go: loopvar semantics (1.22), iterators, `slog`, `errors.Join`, `wg.Go` (1.25), `govulncheck` is there. | golang-patterns, rules/golang, commands/go-review | CC | Adapt | Use as the seed of a 1-page Go reference; fix severities. |
| python-reviewer | Python review | 630 | Dated: black, `Optional` (vs `X \| None`), no uv/ruff-format, no pyright. "Comprehensions over loops" = HIGH. | python-patterns, rules/python, commands/python-review | CC | Adapt (light) | Python is secondary; 1-page reference is enough. |
| java-reviewer | Spring/Quarkus review | 1,702 | Framework detection is good; covers JPA N+1, transactional boundaries, Panache. Long; partly duplicates springboot-* skills. | java-coding-standards, springboot-*, jpa-patterns, rules/java | CC | Adapt (light) | Extract JPA/transaction checks into the Java ref. |
| swift-reviewer | Swift review | 1,023 | Reasonable (ARC cycles, actors, Sendable). | rules/swift, swift-* skills | CC | Adapt (light) | Fold into the Swift ref. |
| typescript-reviewer | TS/JS review | 1,247 | Solid but off-stack. | code-reviewer TS content | CC | Reject | Off-stack. |
| react-reviewer | React review | 1,520 | Off-stack. | react-* skills | CC | Reject | — |
| vue-reviewer | Vue review | 2,076 | Off-stack. | vue-patterns | CC | Reject | — |
| fastapi-reviewer | FastAPI review | 500 | Fine, niche. | rules/python/fastapi.md, fastapi-patterns | CC | Reject | — |
| django-reviewer | Django review | 1,069 | Niche. | django-* | CC | Reject | — |
| cpp-reviewer / csharp-reviewer / fsharp-reviewer / php-reviewer / ruby-reviewer / rust-reviewer / gdscript-reviewer | Per-language review | 541 / 770 / 781 / 784 / 1,047 / 781 / 1,192 | Same template, off-stack. | respective rules/skills | CC | Reject ×7 | — |
| database-reviewer | PostgreSQL review | 753 | Good concrete PG checks (index FK columns, RLS, `EXPLAIN`). Adapted from Supabase (MIT, attributed). Supabase-flavoured. | postgres-patterns, database-migrations | CC | Adapt | Merge with postgres-patterns into one DB reference. |
| e2e-runner | E2E via Vercel agent-browser/Playwright | 1,095 | Tool-specific (`agent-browser` npm global). | e2e-testing, browser-qa | CC + npm tool | Reject | Off-stack (Flutter uses integration_test/patrol). |
| refactor-cleaner | Dead-code removal | 548 | knip/depcheck/ts-prune only. | code-simplifier | CC | Reject | JS-only. |
| code-simplifier | Simplify recent code | 318 | Thin; JS-flavoured ("remove console.log"). Resembles Anthropic pr-review-toolkit. | refactor-cleaner | CC | Reject | Write your own if needed. |
| silent-failure-hunter | Swallowed errors, bad fallbacks | 294 | Good focus, thin body (bullets only). | code-reviewer, error-handling skill | CC | Adapt | Fold its five hunt targets into the generic reviewer as a "silent failure" lens; this pattern is valuable for Flutter `catch (_) {}` and Kotlin `runCatching`. |
| pr-test-analyzer | Test-coverage quality of a PR | 285 | Thin but right framing (behavioural coverage, gap severity). | tdd-guide | CC | Adapt | Fold into the generic reviewer as a "tests" lens. |
| type-design-analyzer | Illegal-states-unrepresentable review | 275 | Thin. | — | CC | Reject | Model-known; one line in the reviewer suffices. |
| comment-analyzer | Comment rot | 293 | Thin. | doc-updater | CC, haiku | Reject | Low value. |
| commit-reviewer | Draft Conventional Commit from staged diff | 671 | Good: measures repo's own subject length and scope norms from `git log`, flags mixed-concern diffs, never commits itself. | rules/common/git-workflow, commands/prp-commit | CC (easily portable) | **Adopt** | Tool-neutral logic, real value. |
| doc-updater | Codemaps/README updates | 604 | Tied to ECC `scripts/codemaps/generate.ts`, madge, jsdoc2md. | update-docs commands | CC + ECC scripts | Reject | ECC-internal. |
| docs-lookup | Answer via Context7 MCP | 659 | Hard-wired to `mcp__context7__*`. | documentation-lookup skill | CC + Context7 | Adapt (concept) | "Look up versioned docs before using an API" is worth one line in the always-on layer; no agent needed. |
| performance-optimizer | Perf analysis | 1,958 | Mostly web bundle/render perf. | react-performance | CC | Reject | Off-stack. |
| a11y-architect | WCAG 2.2 across web/native | 998 | Generic; Flutter only implicitly. | accessibility, frontend-a11y skills | CC | Reject | Flutter a11y belongs in the Flutter ref. |
| spec-miner | Extract behavioural specs into OpenSpec format | 2,156 | Elaborate; tied to OpenSpec layout. | — | CC + OpenSpec | Reject | Only if you adopt OpenSpec. |
| agent-evaluator | Score agent output on a 5-axis rubric | 1,252 | Meta tooling. | agent-eval, eval-harness skills | CC | Reject (other auditor's scope) | — |
| harness-optimizer | Tune harness config via evals | 672 | ECC-meta. | — | CC | Reject | — |
| loop-operator | Supervise autonomous loops | 274 | ECC-meta. | autonomous-loops | CC | Reject | — |
| conversation-analyzer | Mine transcripts for hookify rules | 346 | Tied to `/hookify`. | hookify-rules | CC | Reject | — |
| gan-planner / gan-generator / gan-evaluator | Generator–evaluator harness | 643 / 871 / 1,298 | Playwright MCP tool names hard-coded. | gan-style-harness skill | CC + Playwright MCP | Reject ×3 | ECC-specific workflow. |
| opensource-forker / opensource-packager / opensource-sanitizer | Fork → strip → package for OSS release | 989 / 1,130 / 2,583 | Sanitizer has a careful secret/PII regex set and a binary-file walk. Niche. | opensource-pipeline skill | CC | Reject ×3 (sanitizer: optional Adapt) | Use gitleaks/trufflehog instead. |
| chief-of-staff | Email/Slack/LINE triage | 901 | Non-engineering. | — | CC + messaging tools | Reject | Out of scope. |
| marketing-agent / seo-specialist | Marketing copy / SEO | 1,105 / 417 | Non-engineering. | marketing skills | CC + web tools | Reject ×2 | — |
| healthcare-reviewer | Clinical/PHI review | 651 | Domain-specific. | healthcare-* skills | CC | Reject | — |
| mle-reviewer / rag-pipeline-reviewer | ML/RAG review | 1,402 / 1,265 | Off-stack. | mle-workflow | CC | Reject ×2 | — |
| homelab-architect / network-architect / network-config-reviewer / network-troubleshooter | Network design/ops | 671 / 658 / 646 / 617 | Off-stack. | homelab-*, network-* skills | CC | Reject ×4 | — |
| bengali-reviewer | Bengali Unicode text handling | 1,603 | Niche. | bengali-nlp | CC | Reject | — |

Count check, agents: Adopt 1 (commit-reviewer). Adapt 16: code-reviewer, planner, build-error-resolver, dart-build-resolver, java-build-resolver, swift-build-resolver, flutter-reviewer, kotlin-reviewer, go-reviewer, python-reviewer, java-reviewer, swift-reviewer, database-reviewer, silent-failure-hunter, pr-test-analyzer, docs-lookup. Reject 55 (opensource-sanitizer counted as Reject).

### Per-language reviewer vs generic reviewer

The language reviewers repeat the same scaffolding: gather the diff, read files, a checklist with severities, an output format, a summary table, approval criteria. That scaffolding is 40–60% of each file. The language-specific value is about 30–60 checklist bullets, which a reference doc can hold. Dedicated agents also cost something:
- **Drift.** Severities and approval rules differ per agent.
- **Weaker noise control.** The false-positive and proof requirements exist only in code-reviewer.
- **More routing.** The model must choose among 20 reviewers and "MUST BE USED" descriptions.
- **No polyglot diffs.** A Flutter app with a Kotlin platform channel, or Terraform plus Go, needs two agents.

A separate agent pays off only for a different *mode* (read-only, isolated context, different model) or a different *lens* (security, tests, silent failures), not for a different language. **Recommendation:** one generic reviewer with lenses, loading `lang/<x>.md` for each language in the diff.

---

## 3. Rules (22 dirs + README)

Mechanics: `common/` has no frontmatter, so it is always on once installed. The language dirs use Claude Code `paths:` globs, so they load when matching files are read. The install is opt-in per language (`./install.sh kotlin`). `paths:` is Claude Code-specific; Cursor `.mdc` uses `globs:`, and Codex has no glob scoping. Vendor coupling is moderate: hooks files reference `~/.claude/settings.json`, and `common/agents.md`, `performance.md` and `hooks.md` are Claude-only.

| Rule dir | Words | Purpose | Quality notes | Overlaps | Verdict | Rationale |
|---|---|---|---|---|---|---|
| README.md | 716 | Install and layering doc | Lists only 12 of 21 languages; describes `common` as "always install". | — | Reject | Documentation only. |
| common/ (10 files) | 2,941 (always-on, ≈3.9k tok) | Universal style, testing, security, workflow, agents | Mostly model-known (KISS/DRY/YAGNI, AAA tests). Absolutist mandates: "ALWAYS create new objects, NEVER mutate", 80% coverage plus unit, integration **and** E2E "ALL required", rate limiting on all endpoints before ANY commit, universal API envelope, "GitHub code search first" before any implementation. JS leaks ("No console.log"). Stale/vendor: "Haiku (90% of Sonnet capability)", TodoWrite, `ecc:` agent roster, effort-level settings for specific Claude models. Good bits: Delegation Completion Contract (agents.md), YAGNI "no interface before the second caller" clause, "symptom-level bug fix: check the function's other callers". | Duplicated by code-reviewer, tdd-guide, security-reviewer, coding-standards, tdd-workflow, verification-loop | **Adapt** (cherry-pick about 10 lines) | Keep the delegation contract, YAGNI clause and callers-check; drop the rest. Token cost is not justified. |
| dart/ | 2,787 | Dart/Flutter style, patterns, security, testing, hooks | Mixed. Good: `context.mounted`, `unawaited`, sealed + exhaustive switch, deep-link validation, webview_flutter v4, `--dart-define` "not truly secret". Wrong or outdated: **`SCREAMING_SNAKE_CASE` for constants** (Effective Dart uses lowerCamelCase; the `constant_identifier_names` lint flags it). "Trailing commas … to improve formatting" (the Dart 3.7 tall-style formatter manages trailing commas itself). freezed example lacks the `abstract`/`sealed` modifier required by freezed 3. `GoRouterRefreshStream` is not a go_router API. Hooks JSON is invalid for Claude Code (`matcher` is a string, `$CLAUDE_FILE_PATHS` does not exist). `flutter_dotenv` for secrets bundles `.env` into the app. Opinionated: forces `test/unit/widget/golden` layout and Clean Architecture with use cases. | flutter-reviewer, flutter-dart-code-review, dart-flutter-patterns, flutter-* commands | **Adapt** | Seed for your Flutter ref after fixes; cut patterns.md (BLoC + Riverpod + get_it + ChangeNotifier samples) to the one stack you use. |
| kotlin/ | 1,606 | Kotlin style, patterns, security, testing | Android/KMP-only framing (Koin/Hilt, ViewModel, Room, EncryptedSharedPreferences, BiometricPrompt, ProGuard). For a backend this is mostly noise and loads on every `.kts`. Errors: recommends `runCatching` and also "never catch CancellationException" (`runCatching` catches it); "`SCREAMING_SNAKE_CASE` for constants (`const val` or `@JvmStatic`)" (`@JvmStatic` is unrelated); `EncryptedSharedPreferences` is deprecated (androidx.security-crypto 1.1.0); Room `@Query("… '$input'")` "BAD" example would not compile (annotation args must be constant). Good: `stateIn(..., WhileSubscribed(5_000))`, exhaustive `when`. | kotlin-reviewer, 7 kotlin skills, 3 commands | **Adapt** | Rewrite as a Kotlin-backend reference. |
| golang/ | 390 | Go basics | Thin and correct but model-known (gofmt, `%w`, `-race`, accept interfaces). | go-reviewer, golang-* | Adapt (merge) | Small enough to merge into the Go ref; add modern-Go items. |
| python/ (6 incl. fastapi.md) | 621 | Python basics + FastAPI | black + isort + ruff (ruff format replaces both); no uv. fastapi.md is decent but its globs (`**/app/**/*.py`, `*_api.py`) fire on non-FastAPI code. | python-reviewer, python-* | Reject (write a short ref) | Dated and generic. |
| java/ | 1,805 | Java 17/21 idioms, Spring testing | Reasonably current (records, sealed, pattern switch); `ApiResponse<T>(success,data,error)` envelope repeated. | java-reviewer, java-coding-standards, springboot-* | Reject (fold notable bits into Java ref) | Secondary stack; model knows modern Java. |
| swift/ | 710 | Swift 6 style | Current (typed throws, strict concurrency, swift-format bundled in Xcode 16). Short. | swift-reviewer, swift-* skills | Adapt (merge) | Fine base for a short Swift ref. |
| typescript/, react/, react-native/, web/, vue/, nuxt/, angular/ | 884 / 4,380 / 2,645 / 2,170 / 1,427 / 1,398 / 2,379 | Front-end stacks | Off-stack. Glob collisions: typescript, react-native and arkts all match `**/*.ts`; web matches `*.tsx`/`*.vue`/`*.html`. A TS file can load four rule sets (about 8.5k words). | many | Reject ×7 | Off-stack; also shows the glob-collision design flaw. |
| arkts/ | 2,882 | HarmonyOS | Matches all `**/*.ts`. | harmonyos-app-resolver | Reject | Off-stack, and harmful if installed. |
| cpp/, csharp/, fsharp/, perl/, php/, ruby/, rust/ | 685 / 912 / 1,430 / 771 / 790 / 1,306 / 2,151 | Other languages | Template rules; off-stack. | respective agents/skills | Reject ×7 | — |

Rules count (23 items): Adapt 5 (common, dart, kotlin, golang, swift). Reject 18 (README, python, java, 7 web/front-end dirs, arkts, 7 other-language dirs).

---

## 4. Language/framework skills (in scope)

Skills have only `name`/`description` frontmatter (plus `metadata.origin`), so they are portable to any harness that reads SKILL.md. Some embed `allowed-tools` or reference `ecc:` agents.

### 4a. User-stack skills, read closely

| Skill | Words | Purpose | Quality notes | Overlaps | Verdict | Rationale |
|---|---|---|---|---|---|---|
| terraform-patterns | 2,600 | TF/OpenTofu layout, state, modules, safe workflow | **Best in scope.** Current: `use_lockfile` S3 locking (≥1.10), `removed` blocks (≥1.7), `import` blocks, ephemeral and write-only attributes, `for_each` over `count`, plan `-out` then apply the same plan, explicit "agent must not run apply/destroy", plan-reading checklist, `-target` as exception only. Minor: AWS provider `~> 5.40` (6.x has been GA since mid-2025); no `terraform test`/`check` blocks; GitHub Actions only. | None (no TF rule or agent) | **Adopt** (light edits) | Bump the provider example, add `terraform test`, keep the safety rules. |
| dart-flutter-patterns | 1,803 | Flutter idioms + BLoC/Riverpod/GoRouter/Dio samples | Outdated: `@freezed class User with _$User` (freezed 3 needs `abstract`/`sealed`); `.valueOrNull` (removed in Riverpod 3); `GoRouterRefreshStream` (not in go_router); `ErrorWidget.builder` set inside `build()` (belongs in `main`); `cartNotifierProvider` naming may not match riverpod_generator 3 output (verify). Good: Dio refresh-once interceptor, `firstWhereOrNull`, global error hooks. Mixes two state libraries. | rules/dart/patterns (same samples), flutter-reviewer | **Adapt** | Fix and trim to your state library; merge into the Flutter ref. |
| flutter-dart-code-review | 3,492 | Library-agnostic review checklist | Comprehensive and well sourced (Effective Dart and flutter.dev links). Best part: the state-management cross-reference table (BLoC/Riverpod/Provider/GetX/MobX/Signals). Problems: `always_use_package_imports` + `avoid_catches_without_on_clauses` presented as must-haves (opinions); `pumpAndSettle` advice; `prefer_const_constructors` justified as "performance" (marginal). 3.5k words is too much to load per review. | flutter-reviewer (compressed copy), rules/dart | **Adapt** | Keep about 40% as the Flutter review section. |
| kotlin-patterns | 2,297 | General Kotlin idioms + Gradle | Solid idioms (scope functions, delegation, DSLs, sequences). Versions current (Ktor 3.4.0, Exposed 1.0.0, Kotest 6.1.4, Kover 0.9.7, `jvmToolchain(21)`). **Bug:** `suspend fun createUser(...) = runCatching { … }` swallows cancellation, which the companion reviewer flags HIGH. Mostly model-known. | rules/kotlin, kotlin-reviewer | Adapt | Keep the Gradle block and the cancellation-safe Result helper (after fixing it); drop the tutorial content. |
| kotlin-ktor-patterns | 1,723 | Ktor server routing/auth/DI/testing | Relevant if the backend is Ktor. Reasonable `testApplication`, StatusPages, JWT. Custom `InstantSerializer` for `java.time.Instant` (fine; kotlinx-datetime's Instant has moved into the stdlib as `kotlin.time.Instant` with 2.1+/2.2; worth a note). Koin-centric. | kotlin-patterns (Gradle deps), kotlin-testing | Adapt | Use only if Ktor is your framework; otherwise Reject. |
| kotlin-exposed-patterns | 2,153 | Exposed DSL/DAO + HikariCP + Flyway | Pins Exposed 1.0.0 but uses the 0.x API surface. 1.0 moved packages to `org.jetbrains.exposed.v1.*`, and `newSuspendedTransaction` is superseded by `suspendTransaction` (verify against your version). Wraps `newSuspendedTransaction` in `runCatching` (same cancellation bug). H2 for tests (prefer Testcontainers PG). | kotlin-patterns | Adapt (if Exposed) | Version-check before use. |
| kotlin-testing | 2,153 | Kotest/MockK/Kover | Competent, current versions. Conflicts with rules/kotlin ("fakes over mocks", kotlin.test/JUnit). | rules/kotlin/testing, commands/kotlin-test | Adapt | Pick one testing stance and keep it. |
| kotlin-coroutines-flows | 892 | Coroutines/Flow for Android/KMP | Correct basics (structured concurrency, `stateIn`, Turbine). Android-scoped. | kotlin-patterns coroutines section, rules/kotlin | Adapt (merge) | Merge the backend-relevant 30% into the Kotlin ref. |
| android-clean-architecture | 1,055 | Android/KMP module layering | Off your backend stack. | rules/kotlin/patterns | Reject | — |
| compose-multiplatform-patterns | 971 | Compose/KMP UI | Pre-strong-skipping advice (`@Stable`/`@Immutable` emphasis). rules/dart cites it for "KMP/Flutter interop", but it contains none. | kotlin-reviewer Compose section | Reject | Off-stack. |
| golang-patterns | 1,998 | Go idioms | Correct but textbook (errgroup, functional options, `bytes.Clone`). Missing 1.21–1.25 features (slog, iterators, `min`/`max`, `wg.Go`). | go-reviewer, rules/golang | Adapt | Reduce to "modern Go deltas" plus project conventions. |
| golang-testing | 2,097 | Go testing/bench/fuzz | Outdated: `tt := tt` (unneeded since Go 1.22; the `copyloopvar` linter flags it); `for i := 0; i < b.N; i++` instead of `b.Loop()` (1.24); CI `go-version: '1.22'`; no `testing/synctest` (GA 1.25). Golden files and fuzz sections fine. | rules/golang/testing, commands/go-test | Adapt | Fix and trim. |
| swift-concurrency-6-2 | 1,088 | Swift 6.2 Approachable Concurrency | Current and specific (SE-0466 default MainActor isolation, SE-0461, `@concurrent`, isolated conformances). Explains a non-obvious recent change, which is exactly what a skill should do. | rules/swift | **Adopt** | High signal, low model-prior. |
| swiftui-patterns | 848 | SwiftUI state/navigation | Uses `@Observable`; mentions ObservableObject only as legacy. OK. | swift-reviewer | Adapt (light) | Only if you write SwiftUI. |
| swift-actor-persistence | 658 | Actor-based persistence layer | Narrow pattern. | — | Reject | Niche. |
| swift-protocol-di-testing | 759 | Protocol DI for tests | Model-known. | rules/swift/testing | Reject | — |
| liquid-glass-design | 1,019 | iOS 26 Liquid Glass UI | Current-API reference (iOS 26). | — | Adapt (only if building iOS-native UI) | Fresh API the model may lack. |
| foundation-models-on-device | 1,061 | Apple Foundation Models framework | New API (iOS 26). | — | Reject unless needed | Niche. |
| java-coding-standards | 1,333 | Java/Spring/Quarkus conventions | `@MockBean` (deprecated in Boot 3.4, removed in Boot 4.0; use `@MockitoBean`). | rules/java, java-reviewer | Reject | Model-known plus outdated bits. |
| springboot-patterns / -security / -tdd / -verification | 1,056 / 899 / 367 / 626 | Spring Boot | `@MockBean` in tdd and verification; problem-details tip fine. verification's SpotBugs/PMD/Checkstyle/OWASP loop is a reasonable "verify" recipe. | java-* | Reject ×3, Adapt verification (if Maven/Spring) | Secondary stack. |
| jpa-patterns | 530 | JPA/Hibernate | Short, correct (N+1, fetch joins, Testcontainers). | java-reviewer JPA section | Adapt (merge into Java ref) | — |
| quarkus-patterns / -security / -tdd / -verification | 1,686 / 1,187 / 1,933 / 1,326 | Quarkus | `@QuarkusTestResource` (superseded by `@WithTestResource`). No evidence of Quarkus use. | java-reviewer | Reject ×4 | — |
| mybatis-patterns / tinystruct-patterns | 2,466 / 3,890 | MyBatis / tinystruct framework | Niche; tinystruct is `upstream: tinystruct==1.7.37`. | — | Reject ×2 | — |
| python-patterns / python-testing | 2,112 / 2,115 | Python idioms / pytest | Dated (black, isort, `Optional[...]`, pip installs, `requirements.txt`); pytest content fine. | rules/python, python-reviewer | Reject ×2 (Create a 1-page ref) | — |
| fastapi-patterns, django-patterns / -security / -tdd / -verification / -celery, pytorch-patterns, generating-python-installer | 1,451 / 1,758 / 1,760 / 1,886 / 1,601 / 1,684 / 1,279 / 2,958 | Python frameworks | Off-stack. | — | Reject ×8 | — |
| docker-patterns | 2,178 | Dockerfiles/Compose | Node-centric examples; odd "Hardened CLI Installer Harnesses" section (ECC-internal use). Non-root user, healthcheck and .dockerignore are fine but model-known. | deployment-patterns | Reject | Generic. |
| kubernetes-patterns | 2,777 | K8s manifests/RBAC/HPA/PDB | Correct baseline (securityContext, readOnlyRootFilesystem, probes, PDB). Model-known; no evidence of K8s use. | deployment-patterns | Reject (Adapt if you run K8s) | — |
| deployment-patterns | 1,425 | CI/CD, health checks, rollback | Generic web-app checklist. | docker-patterns | Reject | — |
| postgres-patterns | 608 | PG indexing/RLS quick ref (Supabase-derived, MIT, attributed) | Compact and useful (index types, covering, partial, RLS `(select auth.uid())`). Supabase bias. | database-reviewer | Adapt | Merge with database-reviewer into a DB reference. |
| database-migrations | 2,118 | Expand-contract, concurrent indexes, batched backfills | Principles are good and stack-neutral. Tool sections cover only Prisma/Drizzle/Kysely/Django/golang-migrate; **no Flyway/Liquibase** (your JVM stack). | kotlin-exposed-patterns (Flyway) | Adapt | Keep the principles; add Flyway. |
| mysql-patterns / redis-patterns / clickhouse-io / prisma-patterns | 1,723 / 1,511 / 1,260 / 2,219 | Datastores | Off-stack or model-known. | — | Reject ×4 | — |
| hexagonal-architecture | 1,389 | Ports & adapters | Multi-language mapping incl. Kotlin/Go; textbook. | rules/dart/patterns layering, android-clean-architecture | Reject | Model-known; encode your project's actual layering in project docs instead. |
| backend-patterns | 1,613 | Node/Express/Next backend | Node-only despite the name. | api-design | Reject | — |
| api-design | 1,629 | REST conventions | Model-known; repeats the envelope. | rules/common/patterns | Reject | — |
| error-handling | 1,366 | TS/Py/Go errors, retries | Generic. | silent-failure-hunter | Reject | — |
| coding-standards | 1,721 | Baseline conventions (TS/React-heavy) | Duplicates rules/common. | rules/common, code-reviewer | Reject | — |
| contract-first | 1,373 | Contract-first API dev | Generic. | api-design | Reject | — |
| tdd-workflow | 3,274 | TDD process | Very long; JS examples; 80% dogma. | tdd-guide, rules/common/testing | Reject | — |
| verification-loop | 606 | Build → types → lint → test → security grep → diff report | Useful *shape* (phase list + PASS/FAIL report) but npm commands. | springboot-verification, django-verification, quality-gate cmd | Adapt | Make a stack-neutral "verify before done" checklist that calls per-language commands. |
| e2e-testing | 833 | Playwright POM/CI | Web-only; Web3 wallet section. | e2e-runner | Reject | Flutter uses integration_test or Patrol. |
| browser-qa | 633 | Post-deploy UI smoke via browser MCP | Tool-specific (claude-in-chrome/Playwright/Puppeteer). | e2e-runner | Reject | — |
| windows-desktop-e2e | 3,358 | Windows UI automation | Off-stack. | — | Reject | — |
| ai-regression-testing | 1,682 | Regression tests for AI-written code | Process-meta. | — | Reject (other auditor) | — |
| accessibility | 874 | WCAG 2.2 web/iOS/Android mapping | No Flutter mapping (Semantics, MergeSemantics). | a11y-architect, frontend-a11y | Reject | Put Flutter a11y bullets in the Flutter ref. |
| design-system | 423 | Extract tokens into design-tokens.json | Web/CSS-oriented. | ui-canvas, frontend-design-direction | Reject | — |
| typescript-patterns, react-patterns, react-performance (Vercel-derived, MIT), react-testing, react-native-patterns, frontend-patterns, frontend-a11y, frontend-design-direction, frontend-slides, vue-patterns, ui-to-vue, nuxt4-patterns, nextjs-turbopack, vite-patterns, nestjs-patterns, angular-developer, bun-runtime, motion-foundations, motion-patterns, motion-advanced, make-interfaces-feel-better, i18n-sync | 3,333 / 1,502 / 2,507 / 1,693 / 1,542 / 1,692 / 1,434 / 1,275 / 1,069 / 1,787 / 736 / 685 / 462 / 2,291 / 767 / 1,291 / 792 / 1,360 / 1,646 / 2,291 / 708 / 919 | Front-end/web | Off-stack. react-performance is a well-attributed MIT port. | many | Reject ×22 | Off-stack. |
| rust-patterns, rust-testing, cpp-coding-standards, cpp-testing, csharp-testing, dotnet-patterns, fsharp-testing, perl-patterns, perl-security, perl-testing, laravel-patterns, laravel-security, laravel-tdd, laravel-verification, laravel-plugin-discovery, rails-patterns, rails-security, godot-patterns, godot-testing, nodejs-keccak256 | 1,764 / 1,442 / 3,235 / 1,045 / 841 / 961 / 1,029 / 1,686 / 1,803 / 1,597 / 1,094 / 2,825 / 1,530 / 590 / 877 / 1,997 / 2,028 / 1,390 / 1,340 / 347 | Other languages | Off-stack. | respective agents/rules | Reject ×20 | — |
| security-review / security-scan / web-perimeter-owasp-2025-audit | 1,786 / 624 / 2,172 | Security checklists | Web/JS-centric; OWASP-2025 audit is web-perimeter only. | security-reviewer | Reject ×3 | — |
| flox-environments / uncloud | 1,890 / 1,306 | Flox env manager / Uncloud deploy tool | Tool-specific. | — | Reject ×2 | — |
| ios-icon-gen | 780 | Generate iOS icons | Utility. | — | Reject | — |

Skill count (111 skills): Adopt 2 (terraform-patterns, swift-concurrency-6-2). Adapt 16: dart-flutter-patterns, flutter-dart-code-review, kotlin-patterns, kotlin-ktor-patterns (if Ktor), kotlin-exposed-patterns (if Exposed), kotlin-testing, kotlin-coroutines-flows, golang-patterns, golang-testing, swiftui-patterns, liquid-glass-design, springboot-verification, jpa-patterns, postgres-patterns, database-migrations, verification-loop. Reject 93 (kubernetes-patterns counted as Reject; it becomes Adapt if you run K8s).

---

## 5. Correctness spot-check: Flutter/Dart and Kotlin (as of Dec 2026)

| # | Where | Claim in ECC | Status | Correct guidance |
|---|---|---|---|---|
| F1 | rules/dart/coding-style.md | "`SCREAMING_SNAKE_CASE` for constants declared with `const` at top level" | **Wrong** | Effective Dart: lowerCamelCase for constants (`constant_identifier_names` lint). |
| F2 | rules/dart/coding-style.md | "Trailing commas on multi-line lists to improve formatting" | **Outdated** (Dart 3.7 tall style) | The formatter adds and removes trailing commas itself; set `formatter: page_width` in analysis_options if needed. |
| F3 | rules/dart/patterns.md, dart-flutter-patterns | `@freezed class UserState with _$UserState` | **Breaks on freezed ≥3.0** | `@freezed abstract class UserState with _$UserState` (or `sealed class` for unions). |
| F4 | dart-flutter-patterns | `ref.watch(p).valueOrNull` | **Removed in Riverpod 3** | Use `.value` (returns null while loading/error in 3.x). |
| F5 | rules/dart/patterns.md, dart-flutter-patterns | `GoRouterRefreshStream(authCubit.stream)` | **Not a go_router API** (removed long ago; users must hand-roll it) | Provide your own `ChangeNotifier` adapter or `Listenable` (e.g., a cubit-backed notifier). |
| F6 | rules/dart/hooks.md | `"matcher": {"tool_name": "Edit", "file_paths": [...]}` and `dart format $CLAUDE_FILE_PATHS` | **Invalid Claude Code hooks schema** | `matcher` is a tool-name regex string; read the file path from stdin JSON (`tool_input.file_path`). |
| F7 | dart-flutter-patterns | `ErrorWidget.builder = …` inside `App.build()` | Bad practice | Set once in `main()` before `runApp`. |
| F8 | flutter-reviewer, flutter-dart-code-review | "use `pumpAndSettle` … not timing assumptions" | Risky | `pumpAndSettle` times out on looping animations (ECC's own flutter-test command says so); prefer explicit `pump(duration)`, or `fakeAsync`. |
| F9 | flutter-reviewer, rules/dart/security | Android storage via `EncryptedSharedPreferences` | **Deprecated** (androidx.security-crypto 1.1.0) | flutter_secure_storage ≥10 moved off ESP to custom ciphers; reference "platform keystore-backed storage". |
| F10 | rules/dart/security | `flutter_dotenv` + `.env` for secrets | Misleading | `.env` is bundled as an asset and is extractable; no client-side secrets at all. |
| F11 | flutter-reviewer | "Red screen in production" | Inaccurate | Release builds show a grey box; the point (customize `ErrorWidget.builder`) still stands. |
| F12 | dart-build-resolver | Example fix `response.id ?? ''`; table suggests `!` / `dependency_overrides` | Anti-pattern | Fix at the source type or propagate an error; don't mask nulls. |
| F13 | rules/dart, flutter-dart-code-review | `cartNotifierProvider` naming with riverpod_generator | Verify | Check generated names against your riverpod_generator 3.x output. |
| K1 | rules/kotlin/coding-style.md, kotlin-patterns, kotlin-exposed-patterns | `runCatching {}` for suspend work, alongside "never catch CancellationException" | **Self-contradictory, real bug** | `runCatching` catches `CancellationException`. Use a `suspendRunCatching` that rethrows it, or try/catch with an explicit rethrow. |
| K2 | kotlin-reviewer | `val onClick = remember(item.id) { { … } }` as the "GOOD" Compose pattern | **Outdated** | Strong skipping (default since Kotlin 2.0.20 Compose compiler) memoizes lambdas automatically. |
| K3 | rules/kotlin/security, kotlin-reviewer | `EncryptedSharedPreferences` | **Deprecated** | Keystore-backed AEAD (Tink) or DataStore + Keystore. Backend: irrelevant. |
| K4 | kotlin-exposed-patterns | Exposed `1.0.0` deps + `newSuspendedTransaction`, no `v1` imports | **API mismatch** | Exposed 1.0 packages are `org.jetbrains.exposed.v1.*`; check `suspendTransaction` vs the deprecated `newSuspendedTransaction` for your version. |
| K5 | rules/kotlin/coding-style.md | "SCREAMING_SNAKE_CASE for constants (`const val` or `@JvmStatic`)" | Partly wrong | Kotlin convention covers `const val` and top-level/object `val` holding deeply immutable data; `@JvmStatic` is a Java-interop annotation, unrelated. |
| K6 | commands/kotlin-review vs agents/kotlin-reviewer | `!!` = CRITICAL vs MEDIUM | Inconsistent | Pick one (MEDIUM, CRITICAL only in a proven crash path). |
| K7 | kotlin-build-resolver | Fix non-exhaustive `when` with "missing branches or `else`" | Contradicts rules ("no else") | Add the branches; `else` defeats sealed-type exhaustiveness. |
| K8 | rules/kotlin/testing vs kotlin-testing | Fakes and kotlin.test/JUnit vs Kotest + MockK | Inconsistent | Pick one. |
| J1 | springboot-tdd, springboot-verification, java-coding-standards | `@MockBean` | **Removed in Spring Boot 4.0** (deprecated 3.4) | `@MockitoBean` / `@MockitoSpyBean`. |
| G1 | golang-testing | `tt := tt` | Obsolete since Go 1.22 | Remove. |
| G2 | golang-testing | `for i := 0; i < b.N; i++` | Superseded (Go 1.24) | `for b.Loop() { … }`. |
| P1 | rules/python, python-patterns, python-reviewer | black + isort; `Optional[...]` | Dated | `ruff format` + `ruff check --select I`; `X \| None`; uv. |
| C1 | rules/common/performance.md | "Haiku (90% of Sonnet capability, 3x cost savings)" | Stale, vendor-specific | Drop. |

---

## 6. Non-engineering domain skills: bulk verdict

**Reject all for the engineering toolkit.** They are off-domain, often long (logistics and manufacturing skills run 2.4–4.4k words each), several are community- or third-party-contributed, and some are tied to specific services. None relates to Flutter, Kotlin, Terraform or Go work.

- **Marketing, content, growth:** marketing-campaign, market-research, brand-discovery, brand-voice, content-engine, article-writing, crosspost, social-publisher, social-graph-ranker, short-video-distribution, seo, growth-log, lead-intelligence, competitive-platform-analysis, competitive-report-structure, connections-optimizer, investor-materials, investor-outreach, product-lens, product-capability.
- **Logistics, operations, legal:** logistics-exception-management, returns-reverse-logistics, carrier-relationship-management, customs-trade-compliance, inventory-demand-planning, production-scheduling, quality-nonconformance, energy-procurement, counterparty-channel-discipline, master-agreement-generator, esign-field-placement, visa-doc-translate, project-flow-ops.
- **Finance, billing, crypto/DeFi, trading:** finance-billing-ops, customer-billing-ops, agent-payment-x402, roundhouse-x402, defi-amm-security, evm-token-decimals, llm-trading-agent-security, prediction-market-oracle-research, prediction-market-risk-review, ito-baskets, ito-compute, ito-inference, ito-training.
- **Healthcare:** healthcare-cdss-patterns, healthcare-emr-patterns, healthcare-eval-harness, healthcare-phi-compliance (4 contributed by a hospital/doctor), hipaa-compliance.
- **Homelab and networking:** homelab-network-readiness, homelab-network-setup, homelab-pihole-dns, homelab-vlan-segmentation, homelab-wireguard-vpn, cisco-ios-patterns, netmiko-ssh-automation, network-bgp-diagnostics, network-config-validation, network-interface-health.
- **Video, media, 3D:** video-editing, videodb, remotion-video-creation, manim-video, tasteforge-video, fal-ai-media, blender-motion-state-inspection.
- **Scientific and research:** scientific-db-openalex-database, scientific-db-pubmed-database, scientific-db-uspto-database, scientific-pkg-gget, scientific-thinking-literature-review, scientific-thinking-scholar-evaluation, osint-investigation, deep-research, exa-search, research-ops.
- **Email, messaging, workspace:** email-ops, messages-ops, mailtrap-email-integration, google-workspace-ops, unified-notifications-ops, x-api, jira-integration, knowledge-ops.
- **Other niche:** bengali-nlp, yoruba-localization-testing, openclaw-persona-forge, nutrient-document-processing, data-scraper-agent, recsys-pipeline-architect, leanrea, token-card, taste/taste-application/taste-distillation, ui-canvas, ui-demo, plan-canvas.

---

## 7. What to Create (gaps ECC exposes)

1. **`lang/flutter.md`** (about 800 words, version-pinned). Cover your one state library, freezed 3 and Riverpod 3 syntax, `context.mounted`, lifecycle and dispose rules, error-capture setup, testing stance (fakes, `pump` vs `pumpAndSettle`, goldens policy), analysis_options baseline, the build_runner command, and the iOS/Android build-cache recovery commands. Merge the fixed best parts of rules/dart, flutter-reviewer and flutter-dart-code-review.
2. **`lang/kotlin-backend.md`** (about 700 words). Cover cancellation-safe error handling (`suspendRunCatching`), dispatcher rules for JDBC, your actual framework (Ktor or Spring) and DB layer (Exposed 1.x or JPA) with verified current imports, Flyway, Gradle version catalog and toolchain, test stance (one of Kotest/JUnit5, MockK or fakes), detekt/ktlint commands.
3. **`lang/terraform.md`**: adopt terraform-patterns, trimmed, plus your provider/backends and a hard rule: plan only, never apply.
4. **`lang/go.md`, `lang/swift.md`, `lang/python.md`**: one page each of modern-version deltas (Go 1.22–1.25, Swift 6.2, ruff/uv).
5. **One generic `reviewer` agent.** Use code-reviewer's gate and false-positive list, plus lenses (security, silent-failure, tests), plus "load `lang/*.md` for each language in the diff". Use one severity scale and one approval rule.
6. **One generic `build-fixer` agent.** Use the shared resolver template (surgical fixes; no suppressions, `dynamic`, `!` or `else` to silence errors; stop after 3 failed attempts or on architectural change), plus per-language commands from `lang/*.md`.
7. **Tiny always-on core** (≤15 lines). Include the Delegation Completion Contract, "check other callers before a symptom-level fix", "verify library API versions against docs before use", "never run destructive infra/DB commands without approval", and the YAGNI second-caller rule. Make it portable as AGENTS.md (Codex/Cursor) and CLAUDE.md (Claude Code).

---

## 8. Third-party and attribution summary (in scope)

| Item | Source | License or attribution in file |
|---|---|---|
| skills/react-performance | Vercel Labs `agent-skills/react-best-practices` v1.0.0 | MIT, attributed (lines 10, 573) |
| skills/postgres-patterns, agents/database-reviewer | Supabase Agent Skills / postgres-best-practices | MIT, attributed |
| skills/tinystruct-patterns | `upstream: tinystruct==1.7.37` | metadata only |
| 49 skills `origin: community`; 8 `ECC direct-port adaptation` (api-connector-builder, dashboard-builder, defi-amm-security, evm-token-decimals, hipaa-compliance, llm-trading-agent-security, nodejs-keccak256, security-bounty-hunter); 4 healthcare skills contributed by Health1 / Dr. Keyur Patel; 8 `author: evos` | Community | Covered by repo MIT; provenance of ported text unknown |
| agents silent-failure-hunter, pr-test-analyzer, type-design-analyzer, comment-analyzer, code-simplifier, code-explorer, code-architect, conversation-analyzer | Names and structure match Anthropic's official Claude Code plugins (pr-review-toolkit, feature-dev, hookify) | No attribution; ECC versions are short rewrites. Don't copy; write your own or use the originals under their own terms. |
| Whole repo | © 2026 Affaan Mustafa | MIT: keep the notice in anything copied verbatim |
