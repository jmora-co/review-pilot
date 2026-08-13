# GitHub review-thread operations

Use GitHub review-thread nodes rather than flat pull-request comments. Only the primary Review Pilot agent that owns the session may mutate GitHub. Review Pilot never resolves review threads.

Guided permits an immediate no-change reply only after the user approves its exact Markdown. Change-backed Guided replies require individual exact-draft approval after the Final Push. Automatic authorizes commit, one Final Push, and independent replies. No mode authorizes `resolveReviewThread`.

## Authentication environment

Start with a minimal read-only `gh auth status` probe. If it fails in a sandbox because credentials, keychain state, environment, socket, or network are unavailable, request native permission escalation and retry the same narrow read-only probe in the host environment before treating authentication as invalid. Do not expose tokens or ask for login until the host probe also fails.

If the bundled Python helper cannot see authentication but direct `gh` succeeds, use direct `gh api graphql` calls or execute the helper in the matching authenticated environment. Permission escalation never expands the current Execution Mode or Guided approval.

## Read contract

The minimum usable thread record contains:

- thread node ID
- `isResolved`
- `isOutdated`
- path and current/original line data
- every comment in chronological order
- comment node/database ID, author, body, URL, and timestamps

Run:

```sh
python3 scripts/fetch_review_threads.py --pr 123 --repo owner/name
```

Omit `--repo` inside the target repository. The script uses `gh repo view` to infer it.

## Reply mutation

Before replying, refresh the thread and confirm it remains unresolved. Use GraphQL mutation `addPullRequestReviewThreadReply` with the thread node ID and the independently drafted GitHub Flavored Markdown body.

```graphql
mutation Reply($threadId: ID!, $body: String!) {
  addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $threadId, body: $body}) {
    comment { id url }
  }
}
```

Pass the Markdown body as a GraphQL variable using a JSON input file or an equivalently lossless API mechanism. Never interpolate it into a shell command: command substitution and quoting can corrupt backticks, links, fenced code, or emphasis. Fetch Markdown-sensitive replies after creation and verify that GitHub stored the intended body.

Replies and thread resolution are distinct mutations. Review Pilot uses only `addPullRequestReviewThreadReply`; it never calls `resolveReviewThread`. Do not retry a mutation blindly after an ambiguous network failure. Refresh first and compare published identities/body to avoid duplicates.

## Concurrent history and final publication

Review Pilot performs no intermediate push. Immediately before the Final Push, refresh the PR head SHA, head branch, local PR refs, remote refs, thread states, execution worktree, and index. Capture the stable thread inventory as the Review Cutoff.

External edits, staging, commits, and pushes do not block publication by themselves. Preserve every compatible local and remote PR commit. When histories diverge, integrate them non-destructively, normally through a merge; never rebase, amend, drop, reset, discard, or force-push external history. Only drift that actually reverts, damages, invalidates, or makes unsafe Review Pilot's implementation suspends publication.

Review Pilot attempts to sign and verifies every commit it creates, including integration commits. If signing is unavailable or unconfigured, warn and continue with an unsigned commit. If a signature created by Review Pilot is invalid, stop before push. Do not impose signing requirements on external commits.

Run final integrated verification, then make one normal push to the verified PR head branch. After push, verify that the remote head contains the complete intended history before claiming that changes are visible. If the outcome is ambiguous, refresh remote state before retrying.

Threads created after the Review Cutoff belong to a new session and do not cause a second push. If post-cutoff state invalidates a reply that has not been published, leave it pending instead of making an obsolete claim.

For replies backed by changes, reply independently only after the Final Push is verified. A Guided no-change reply may be published immediately from current PR evidence after exact approval. Refresh every thread before mutation, skip it if another participant resolved it, and leave every replied thread open.
