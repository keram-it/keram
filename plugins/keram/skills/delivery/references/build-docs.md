# Build documentation: visual first

**Goal:** documentation people use, led by diagrams, screenshots and tables, with short prose. No walls of text.

## What to write

| File | Contents |
|---|---|
| `README.md` (repo root) | What it is (2 sentences), a screenshot, quick start (install, run, test), the project layout as a tree, links to the rest |
| `docs/architecture.md` | C4 context and container diagrams (Mermaid `C4Context`/`C4Container`, or `flowchart`); one sequence diagram per key flow (`sequenceDiagram`); the data model as an ER diagram (`erDiagram`) and key types as a class diagram (`classDiagram`); module boundaries; a decisions table linking the ADRs |
| `docs/adr/NNNN-*.md` | One ADR per significant D-n, in the repo's existing ADR folder if there is one |
| `docs/user-guide.md` | Each main flow as numbered steps with a screenshot per step (from `evidence/screens/`, copied to `docs/images/`) |
| `docs/testing.md` | How to run each test level, what each covers, the requirements-coverage table, and known gaps |
| `docs/index.html` | **The interactive page** (below) |

Plus any documents the request asked for in specific places (for example `docs/research/...`).

## The interactive page (`docs/index.html`)
One self-contained HTML file that opens from disk:
- **Navigation** across Overview · Architecture · Data model · Flows · Screens · Requirements · Decisions · Testing.
- **Diagrams** rendered with Mermaid from a pinned CDN build (for example `https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js`), reusing the diagram sources from `docs/architecture.md`.
- **A screen gallery** of the screenshots with captions, where clicking one enlarges it.
- **A requirements table** (R-n · status · tests · evidence), filterable by status.
- **A decisions table** (D-n · decision · reason · ADR link).
- Light and dark themes following the system; readable on a phone.
- No other external dependencies, no tracking, no secrets or personal data.

Open it for the user with the browser their instructions name (or tell them the path). Ask them to look at it before finishing.

## Rules
- Every diagram is drawn from the code as built (modules, imports, schema), not from the plan. If they differ, the docs show the code and the difference is listed.
- Prose: one short paragraph per section at most. Tables and diagrams carry the detail.
- Keep the Markdown and the HTML consistent: the Markdown is the source; the HTML presents it.
