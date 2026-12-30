# Jira adapter

How product workflows talk to Jira. Plain-text input and offline payloads always work, and this adapter is only needed for reads and publishing.

## Detection
- ToolSearch with `+atlassian jira` and `jira issue`, or matching tools already listed. Never hardcode tool names; pick them by name from the result.
- Load read and search tools only, except in publish after G5.
- Several servers: ask which one. None: continue offline. Never edit `.mcp.json`.
- Resolve a cloud id at runtime when the tools need one; never store it, the site host or URLs.

## Reads
- An issue: summary, description, acceptance criteria field if the project has one, type, status, parent, labels, links, attachment names, comments.
- Children of an epic: JQL `parent = <KEY> ORDER BY key ASC`. Older projects may use an Epic Link field; the mapping says which.
- Duplicate search: JQL on the project for the key terms of the title, read-only.

## Mapping
Stored where `product.jira.mapping` points (for example `jira/config.md`), or in `.agents/product-tracker.md`:

```markdown
status: confirmed            # or fallback
project: ABC
issue_types: { epic: Epic, story: Story, task: Task, bug: Bug, spike: Spike }   # spike may map to Task + label
labels: { spike: [spike] }   # extra labels per type
parent: parent               # or epic-link:<field id>
description_format: markdown # or adf
required_fields: { <field id>: <fixed value | from-draft | ask> }
links: { depends_on: Blocks }
```

Use only issue types and labels the mapping lists. Never add a label it doesn't map.

## Payload format
One file per item, `payload/<id>-<slug>.md`. The epic is `00`, stories `01…` in delivery order, a standalone issue `S`.

```markdown
# <id> — <action> — <summary>

| Field | Value |
|---|---|
| Action | create / comment / edit-description |
| Project | <key> |
| Issue type | <from mapping> |
| Labels | <from mapping, or —> |
| Summary | <draft title> |
| Parent | <epic key, {{KEY:<epic-slug>}}, or —> |
| Target key | <for comment and edit, or —> |
| Links | <type · inward · outward, or —> |
| Source draft | <local path> |

Description — paste below this line

<the body>
```

- **Body:** the draft without frontmatter, without its title section (`## Story Title`, `## Epic Title`, `## Title`, or an H1 in an older draft), without HTML comments, with known placeholders resolved, in the mapped description format. A story's `Details` becomes a collapsed `expand` block in ADF; in markdown and offline payloads it stays a `Details` heading. An `Increment:` line keeps the name only, with any leading number stripped. For a comment, the same body is the comment text.
- **`Ships with:` and `Depends on:`** entries whose target has a key, or is created in this batch, become links and leave Details; the rest stay as bullets, and a label with no bullets left is dropped.
- **The header table is local metadata.** It's never pasted.
- **Labels on an existing issue:** add missing mapped labels (union with current ones); never remove a label.

## Writes (after G5 only)
Allowed: create, comment, edit-description (explicit override), add labels, create links. Nothing else: no transitions, assignments, sprints, watchers or attachments.
