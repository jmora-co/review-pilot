# GitHub review-thread operations

Use GitHub review-thread nodes rather than flat pull-request comments. Only the primary Review Pilot agent that owns the session may mutate GitHub. Review Pilot never resolves review threads.

Guided and Automatic both defer every reply until the review's publication phase. After the Final Push is verified, Automatic executes the Response Batch. Guided first presents Reply Publication Authorization — the eligible draft count, with optional exclusion — and publishes only the authorized drafts. No mode authorizes `resolveReviewThread` or per-reply approval.

## Authentication environment

Start with a minimal read-only `gh auth status` probe. If it fails in a sandbox because credentials, keychain state, environment, socket, or network are unavailable, request native permission escalation and retry the same narrow read-only probe in the host environment before treating authentication as invalid. Do not expose tokens or ask for login until the host probe also fails.

If the bundled Python helper cannot see authentication but direct `gh` succeeds, use direct `gh api graphql` calls or execute the helper in the matching authenticated environment. Permission escalation never expands the current Execution Mode or Guided approval.

## Read contract

Write the full snapshot to the Evidence Store. Keep only a metadata index in the conversation. The minimum index record contains thread node ID, `isResolved`, `isOutdated`, path, line data, comment count, and the first comment's node/database ID, author, and body. A loaded Current Item still needs the complete conversation: every comment in chronological order with comment node/database ID, author, body, URL, and timestamps.

Refresh the store (stdout is the index, not the snapshot):

```sh
python3 scripts/fetch_review_threads.py --pr 123 --repo owner/name --active-only --output /path/to/threads.json
```

Load one thread:

```sh
python3 scripts/fetch_review_threads.py --from-snapshot /path/to/threads.json --thread THREAD_ID
```

Omit `--repo` inside the target repository. The script uses `gh repo view` to infer it. Never paste the snapshot or a multi-thread dump into the conversation. Without `--output`, the helper still dumps every thread to stdout; do not use that path in a Resolution Session.

## Reply mutation

Before replying, refresh without `--active-only` and confirm that the recorded first comment node ID remains present in the complete thread and the thread remains unresolved. Absence from an `--active-only` result proves only that the thread is ineligible; use the complete refreshed snapshot and the recorded parent comment ID to confirm removal. When the parent comment was removed, skip that reply, record and report the removal to the user, preserve all implementation changes, and continue the Response Batch. A removed parent is not a blocker. Use GraphQL mutation `addPullRequestReviewThreadReply` with the thread node ID and the independently drafted GitHub Flavored Markdown body.

```graphql
mutation Reply($threadId: ID!, $body: String!) {
  addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $threadId, body: $body}) {
    comment { id url }
  }
}
```

Pass the Markdown body as a GraphQL variable using a JSON input file or an equivalently lossless API mechanism. Never interpolate it into a shell command: command substitution and quoting can corrupt backticks, links, fenced code, or emphasis. Fetch Markdown-sensitive replies after creation and verify that GitHub stored the intended body.

Replies and thread resolution are distinct mutations. Review Pilot uses only `addPullRequestReviewThreadReply`; it never calls `resolveReviewThread`. GitHub has no first-class batch-reply mutation. A Response Batch is one mutation per thread; multiple replies may be aliased in one GraphQL request. Do not retry a mutation blindly after an ambiguous or partial failure. Refresh first and compare published identities/body; retry only unpublished threads.

## Concurrent history and final publication

Review Pilot performs no intermediate push. Immediately before the Final Push, refresh the PR head SHA, head branch, local PR refs, remote refs, thread states, execution worktree, and index. Capture the stable thread inventory as the Review Cutoff.

External edits, staging, commits, and pushes do not block publication by themselves. Preserve every compatible local and remote PR commit. When histories diverge, integrate them non-destructively, normally through a merge; never rebase, amend, drop, reset, discard, or force-push external history. Only drift that actually reverts, damages, invalidates, or makes unsafe Review Pilot's implementation suspends publication.

Review Pilot attempts to sign and verifies every commit it creates, including integration commits. If signing is unavailable or unconfigured, warn and continue with an unsigned commit. If a signature created by Review Pilot is invalid, stop before push. Do not impose signing requirements on external commits.

Run final integrated verification, then make one normal push to the verified PR head branch. After push, verify that the remote head contains the complete intended history before claiming that changes are visible. If the outcome is ambiguous, refresh remote state before retrying.

Threads created after the Review Cutoff belong to a new session and do not cause a second push. If post-cutoff state invalidates a reply that has not been published, leave it pending instead of making an obsolete claim.

Publish replies only after the Final Push is verified, or after the current remote head is verified when Guided skipped an empty Publication Plan and push. When there is no outgoing history, verify the current remote head and skip an empty push. Automatic then starts the Response Batch. Guided starts it only after Reply Publication Authorization. Apply the parent-publication and unresolved checks above before every mutation, continue past skipped replies, and leave every replied thread open. Do not ask for per-reply approval or resolve any thread.
