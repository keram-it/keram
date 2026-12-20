# Acceptance criteria (Keram default)

Used when the project has no AC rules of its own.

## Shape
- Numbered and unique within the item: `AC-1`, `AC-2`, … Story ACs that trace to an epic name it: `AC-2 (epic AC-4)`. Numbers of a published item are frozen; new ones are appended, never renumbered.
- **Counts:** epic 3–8; story 3–7; task, bug and spike 1–5. More means the item is too big: propose a split.
- Each criterion is one or two plain sentences, from the point of view of someone who can observe the result.

## Tests every criterion must pass
1. **Checkable:** a person (or a test) can do something and observe whether it holds. "Fast", "intuitive", "robust" fail. "The list shows the first 50 results within 2 seconds on the staging dataset" passes.
2. **Adds information:** it states a value, state, actor or condition the summary doesn't already state. Restating the summary as a sentence fails.
3. **Only what this item changes:** write permission, validation, error, offline or empty-state criteria only when this item introduces or changes that behaviour. Never restate generic behaviour, such as existing sign-in or standard error pages.
4. **Observable, not implementation:** state the effect; put a real technical constraint in technical notes. "Data is stored in Redis" fails. "A refresh shows the same cart" passes.
5. **Measurable where it matters:** limits, timings, sizes and counts carry numbers, with their source in research or a decision. If no source has the number, it's a question, never a guess.
6. **Not about process:** tests, docs, code review and spec updates belong in the definition of done, not in criteria.

## Format
Given/When/Then is fine when a sequence matters. Plain statements are fine otherwise. Don't mix both styles within one item.

## Bugs
A bug's criteria state the corrected behaviour plus a regression criterion: "A test that reproduces the original steps fails before the fix and passes after it."

## Spikes
A spike's criteria name its output: the question answered, the decision or recommendation, and its evidence. For example: "A written comparison of options A and B against criteria X, Y and Z, with a recommendation." Spikes are time-boxed; the box goes in the item.

## Review checklist
- [ ] numbered, unique, within the count for the type
- [ ] each passes tests 1–6
- [ ] numbers have a source
- [ ] a bug has its regression criterion; a spike names its output and time-box
