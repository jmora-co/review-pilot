# GitHub review-thread operations

Use GitHub review-thread nodes rather than flat pull-request comments.

Only the Resolution Lead may mutate GitHub. `auto-local` performs read operations only. `auto-publish` authorizes commits, pushes, and the reply mutation below only after the complete local implementation and verification phase succeeds without an outstanding autonomy stop condition. In `guided`, publish a no-change reply immediately only after the user approves its exact draft; this approval does not authorize any other reply. Review Pilot never resolves review threads. The `auto-publish` gate is atomic, but the sequence of Git and GitHub mutations is not transactional; recover partial success idempotently.

## Authentication environment

Start with a minimal read-only `gh auth status` probe. If it fails in a sandbox because credentials, keychain state, environment, socket, or network are unavailable, request native permission escalation and retry the same narrow read-only probe in the host environment before treating authentication as invalid. Do not expose tokens or ask for login until the host probe also fails.

If the bundled Python helper cannot see authentication but direct `gh` succeeds, use direct `gh api graphql` calls or execute the helper in the matching authenticated environment. Permission escalation does not authorize mutation: replies, commit, and push still follow the Execution Mode and Guided approval boundaries, and thread resolution remains prohibited.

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

Pass the Markdown body as a GraphQL variable using a JSON input file or an equivalently lossless API mechanism. Never interpolate it into a shell command: command substitution and quoting can corrupt backticks, links, fenced code, or emphasis. When a body contains Markdown-sensitive content, fetch the created comment and verify that GitHub stored the intended body.

## Thread state

Replies and thread resolution are distinct GitHub mutations. Review Pilot uses only `addPullRequestReviewThreadReply`; it never calls `resolveReviewThread`. A successful reply remains visible in an open thread for the reviewer to assess.

Do not retry a mutation blindly after an ambiguous network failure. Refresh first to avoid duplicate replies.

## Publication contract

Immediately before publication, refresh PR head SHA, head branch, thread states, and the local worktree. Stop when drift makes the prepared changes or target unsafe.

Stage only session-attributable files or hunks. Create new coherent commits; never amend, rebase, merge, reset, stash, discard changes, or force-push automatically. Push only to the verified PR head branch.

After push, verify that the new head contains the published commits before claiming that changes are visible or replying that a change was made. If commit or push outcome is ambiguous, refresh local and remote state before any retry.

For replies that depend on Session Changes, reply to each thread independently after the push is verified. For an approved Guided no-change reply, the existing PR state is already the publication basis, so refresh and publish it at the current item without waiting for a push or the end of the review. Refresh the thread before every mutation and skip it if another participant resolved it. Leave every replied thread open. A partially completed response phase must be reported accurately; never duplicate successful replies while recovering.
