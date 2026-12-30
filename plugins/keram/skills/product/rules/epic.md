# Epics (Keram default)

Used when the project has no epic rules of its own. The template is `H/templates/epic.md`. Wording and the word budget: `writing.md`.

## Purpose
An epic describes **one** business outcome big enough to need several stories. Its readers include non-technical stakeholders, so it states the why and the what, not the how, in about 450 words. Two independently shippable outcomes are two epics.

## Sections
The title and four sections, no others, with no role line and no Details block:
- **Epic Title:** the outcome in product terms, at most 10 words, as the section's only line. Publish drops it from the body. The file has no H1.
- **Business Goal:** why the epic exists and which business or operational result it supports. 1–3 sentences.
- **User Problem:** who has the problem today, what happens, and what it costs them. Evidence where research has it. 1–3 sentences.
- **Desired Outcome:** what is true after delivery, observable by a stakeholder. 3 bullets or 3 sentences. The only place that may sum up what the criteria test.
- **Epic Description:** a summary paragraph of 2–4 sentences, at most 80 words, then two subsections:
  - **Scope:** at most 8 bullets, one sentence each, each described by its effect for users.
  - **Acceptance criteria:** 3–7, per `acceptance-criteria.md`, at the outcome level. Each will be traced by stories.

## What goes to `## Epic context` in `work.md`
The epic text stays short; everything a developer or split-epic needs beyond it goes to `## Epic context`:
- systems and teams with work, and the contract order between them;
- dependencies on other teams, systems, contracts or decisions, by name or key;
- risks and fixed constraints (regulatory, contractual, technical), each with its source;
- out of scope: the tempting neighbours;
- non-functional requirements that matter for this outcome, with numbers where research has them;
- success metrics: metric, baseline, target and how it's measured, or "N/A — reason";
- assumptions and related items.

Open questions stay in `work.md` too. A fact that doesn't fit a capped section goes to `## Epic context`, never to an extra subsection.

## Avoid premature implementation decisions
No architecture, endpoints, tables, libraries, file paths or job names in the epic text. A real technical constraint goes to `## Epic context`, with its source.

## Ready to split
An epic may be split only when all of these hold:
- `status` is `approved` or `published`;
- no open BLOCKING question in its run;
- its ACs are numbered, testable and plain;
- every checklist item is covered, a tagged question, or `N/A — reason`;
- `## Epic context` in `work.md` names every system and team with work. Dependencies, risks and out of scope are recorded there, or in the text of an epic written in an older shape; either source counts.

## Review checklist
- [ ] one outcome; the four sections only, within their caps and the word budget
- [ ] problem and outcome are evidenced, not assumed
- [ ] scope bullets describe effects for users; ACs pass `acceptance-criteria.md`
- [ ] no implementation decisions in the text
- [ ] `## Epic context` holds dependencies, risks, constraints, out of scope, relevant NFRs and success metrics, or N/A with a reason
- [ ] nothing invented: every fact traces to research or a decision
