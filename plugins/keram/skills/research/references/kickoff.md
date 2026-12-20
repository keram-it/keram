# Kickoff: analyse a new project before building it

Use with `research.md`: the same frame → gather → analyse → report → adopt steps, applied to a whole project idea. Default depth is complex; lightweight only for a throwaway prototype. Use the slug `kickoff-<product>`.

## Frame: what to pin down first
Ask (with proposed answers) only what changes the analysis:
- who it's for, and the problem in their words;
- platforms (web, mobile, desktop, API), and whether offline matters;
- constraints: budget, team skills, timeline, hosting or data-residency rules, regulated data (health, payments, children);
- what success looks like after the first release.

Unknown answers become labelled assumptions, never silent guesses.

## Gather: the sub-questions
Research in parallel (standard and complex), each with cited, dated sources:
1. **Users and problem:** who has it, how they solve it today, and evidence that it hurts (forums, reviews, reports).
2. **Market and prior art:** direct competitors and adjacent tools. Their features, pricing, gaps and common complaints (app-store and review sites). Open-source projects worth reusing.
3. **Technology:** stack options that fit the platforms and the team (language, framework, data store, hosting, auth, payments, notifications or whatever the idea needs), with maintenance, cost and lock-in.
4. **Risks and constraints:** legal and compliance (privacy, accessibility, store rules), scaling and cost drivers, third-party dependency risks.

## Report: sections
Write `summary.md` with these sections:

1. **Answer:** should this be built, and how, in 3–4 sentences.
2. **Problem and users:** the personas and their needs as outcomes; the evidence.
3. **Market:** a competitor table (product · audience · key features · pricing · gaps), and where this project can differ.
4. **Requirements draft:** must-have capabilities for the MVP, explicit non-goals, and non-functional needs (performance, privacy, accessibility, offline).
5. **Stack options and recommendation:** an options table and a recommendation, per `research.md` §3.
6. **Architecture sketch:** a Mermaid diagram of the main components, data stores and external services, with one line per component. No detailed design.
7. **Risks:** each with likelihood, impact and mitigation.
8. **MVP scope and milestones:** the thinnest release that proves the idea, then 2–3 follow-ups.
9. **Suggested first epics:** title and one-line outcome each, ready for `/keram:create-epic`.
10. **Assumptions and open questions.**

## Adopt
Show the decisions in three groups: choices the request already made (with evidence for and against), product and business decisions (users, MVP scope and non-goals, monetisation and licensing, privacy posture, first integrations), and technical decisions (stack details, architecture). Each has a recommendation and the main alternative. Ask one question per decision area. Choices given in the request are confirmed, not assumed. Adopted items become D-n in `work.md`. Offer ADRs for the stack and architecture choices, and offer to start the first epic with `/keram:create-epic`. Nothing is created without the user's yes.
