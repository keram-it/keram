# GitHub adapter

GitHub access is through the `gh` CLI. Without it (not installed, or not logged in), work from what the user pastes or exports, and say so.

## Reads
- PR: `gh pr view <n> --json number,title,body,baseRefName,headRefName,headRefOid,url,closingIssuesReferences,statusCheckRollup`
- Diff: `git diff <base>...<head>` when the branch is local (fetch it first if needed), otherwise `gh pr diff <n>`
- Unresolved review threads (GraphQL, read-only):

```
gh api graphql -F owner=<owner> -F repo=<repo> -F n=<number> -f query='
query($owner:String!,$repo:String!,$n:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$n){
  reviewThreads(first:100){nodes{id isResolved isOutdated path line
    comments(first:50){nodes{databaseId author{login} body createdAt url}}}}}}}'
```

  Keep the threads with `isResolved: false`. An outdated thread still counts; check whether the current code already resolves it.
- General PR comments (not attached to lines): `gh pr view <n> --json comments`.
- People: refer to reviewers by role in drafts that leave the session; their login may appear in the ledger.

## Writes (only after the user's go-ahead for that action)
The keram guard asks for confirmation on each of these too.
- Reply in a thread: `gh api graphql -f query='mutation($id:ID!,$body:String!){addPullRequestReviewThreadReply(input:{pullRequestReviewThreadId:$id,body:$body}){comment{url}}}' -F id=<thread id> -F body=@<reply file>`
- General comment: `gh pr comment <n> --body-file <file>`
- Review: `gh pr review <n> --comment|--request-changes|--approve --body-file <file>`. Never approve or request changes unless the user chose that verdict.
- Resolve a thread, only when asked: `resolveReviewThread(input:{threadId:...})`.
- Never merge, close or edit the PR, and never push, unless the user asked for that specific action.
