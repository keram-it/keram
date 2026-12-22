# Explainer pages

An explainer is one self-contained HTML page that answers **one question** for the user before they decide. It sits beside the document it explains, in the run folder, and the gate question links to it.

| Where | File | The question it answers |
|---|---|---|
| build, stage 1 | `product-explainer.html` | What are we building, for whom, and what's out? |
| build, stage 2 | `architecture-explainer.html` | How will it be built, and why this way? |
| build, stage 3 | `plan-explainer.html` | In what order, and how will we know each part works? |
| develop, finalize (standard and complex) | `change-explainer.html` | What changed, is it safe to merge, and what's left? |

## Contents
- **The answer first:** two or three sentences at the top.
- **Diagrams over prose:** Mermaid from a pinned CDN build (`https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js`). For example a C4 container view, a key user flow as a sequence diagram, the slice order as a flowchart, or the data model as an ER diagram.
- **Tables** for options and trade-offs, requirements, decisions (D-n, and who decided), risks, and open questions.
- **Sourced figures only:** every number links to its source (research note, test output, file). No invented metrics.
- **Links** to the full documents (`product-summary.md`, `architecture.md`, `plan.md`, `summary.md`) and to the run's `dashboard.html`.

## Form
- One file, light and dark following the system, readable on a phone, no tracking, no secrets or personal data.
- At most one short paragraph per section; the reader decides in two minutes.
- Regenerate it whenever the document it explains changes, including after a Revise.

At the gate, give its path first, and open it in the browser the user's instructions name if there is one.
