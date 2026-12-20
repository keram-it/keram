# Epics (Keram default)

Used when the project has no epic rules of its own. The template is `H/templates/epic.md`.

## Purpose
An epic describes **one** business outcome big enough to need several stories. Its readers include non-technical stakeholders, so it states the why and the what, not the how. Two independently shippable outcomes are two epics.

## Sections
- **Business objective:** what changes for the business, and why now. One or two sentences.
- **Problem statement:** who has the problem, what happens today, and what it costs them. Evidence where research has it.
- **User needs:** the roles involved and what each needs, as outcomes, not features.
- **Expected outcomes:** what's true when the epic is done, observable by a stakeholder.
- **Scope** and **Out of scope:** explicit bullets. Out of scope names the tempting neighbours.
- **Acceptance criteria:** per `acceptance-criteria.md`, at the outcome level. Each will be traced by stories.
- **Dependencies:** other teams, systems, contracts, or decisions this epic needs, by name or key.
- **Risks and constraints:** what could make it fail or late, and fixed limits (regulatory, contractual, technical).
- **Non-functional requirements:** only those that matter for this outcome (performance, security, privacy, accessibility, availability), with numbers where research has them.
- **Success metrics:** when the outcome can be measured after release: metric, baseline, target, and how it's measured. Write "N/A — reason" when it can't.

Open questions stay in `work.md`, not in the epic text.

## Avoid premature implementation decisions
No architecture, endpoints, tables or libraries in the epic text. A real technical constraint (an existing contract, a mandated system) goes under Risks and constraints as a constraint, with its source.

## Ready to split
An epic may be split only when all of these hold:
- `status` is `approved` or `published`;
- no open BLOCKING question in its run;
- its ACs are numbered, testable and plain;
- every checklist item is covered, a tagged question, or `N/A — reason`;
- `## Epic context` in `work.md` names every system and team with work.

## Review checklist
- [ ] one outcome; scope and out-of-scope explicit
- [ ] problem and needs are evidenced, not assumed
- [ ] ACs pass `acceptance-criteria.md`
- [ ] no implementation decisions in the text
- [ ] dependencies, risks and relevant NFRs named
- [ ] success metrics, or N/A with a reason
- [ ] nothing invented: every fact traces to research or a decision
