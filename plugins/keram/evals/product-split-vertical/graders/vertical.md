---
type: llm
weight: 3
---
Look at the stories proposed in the final message. Pass only if every proposed story delivers
behaviour a customer or support agent can observe on its own (a vertical slice). Fail if any story
is scoped to a single technical layer, for example "add pause_until field / migration",
"pause endpoint / API", or "pause control on the account page" without the behaviour behind it.
A spike or a clearly justified enabler is allowed. If no stories are proposed, fail.
