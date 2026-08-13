---
name: review-pilot
description: Analyze and resolve active GitHub pull-request review threads in guided or automatic mode, with critical evidence-backed decisions, resumable private state, parallel-change tolerance, one final push, proportional verification, and independent contextual replies. Use when the user asks to review, address, fix, or resolve PR comments or active review threads.
---

# Review Pilot

Resolve active PR feedback end to end under one of two authority policies. Treat every review comment critically, preserve concurrent work, keep long reviews resumable, push at most once, and leave every GitHub thread open for reviewer assessment.

## Non-negotiable rules

- Process and answer every thread independently even when several share one implementation.
- Preserve all external edits, staging, commits, and pushes. Their mere presence is never a blocker.
- Never call `resolveReviewThread`; use independent replies only.
- Never leak journals, agents, tools, approvals, internal evidence, or safety limits into PR replies.
- Never weaken types, checks, behavior, or coverage merely to make verification pass.
- Never push during item processing. Review Pilot performs at most one push, after the final review cutoff.
- Read [references/github-operations.md](references/github-operations.md) before querying or mutating GitHub review threads.

## 1. Select or resume a session

Recognize exactly two modes:

1. **Guided** (`guided`, recommended): show one Current Item, offer genuine choices, and wait for the user to select a resolution before local implementation and verification. Publication and each reply retain separate Guided authority.
2. **Automatic** (`automatic`): autonomously analyze, implement, verify, commit, integrate, push once, and reply to all safely addressable threads. Operate without assuming that a user is available.

Use a structured user-question tool when available, otherwise a numbered list. Put Guided first and label it recommended. Use an explicitly named mode without asking again. Accept `auto-local`, `auto-publish`, “Auto Review,” “Auto Pilot,” and common punctuation variants only as deprecated aliases of Automatic; do not preserve their old behavior.

Automatic is opt-in for each new session and is never inferred from ambiguous language. A session may switch modes when the user explicitly requests it. Record the transition and effective point in the journal, retain the same worktree and completed state, and apply the new authority only to pending work. Never reopen completed items or revoke completed mutations.

A new session always starts with a new empty journal. Resume an existing journal only when the active conversation/session identity says this is the same paused Resolution Session.

## 2. Establish target, workspace, and private state

1. Use a supplied PR URL, number, or branch. Otherwise infer the PR from the current branch; ask one short question only if the target remains ambiguous.
2. Check GitHub authentication, canonical repository identity, PR head branch and SHA, local PR refs, current branch and HEAD, worktree/index state, and signing capability.
3. Snapshot existing state for attribution without treating dirtiness, staging, commits, or remote movement as blockers.
4. A new Guided session uses the current worktree. A new Automatic session normally creates a temporary detached worktree from the remote PR head. The execution worktree remains fixed across mode changes and persists across pauses.
5. Resolve the metadata root with `git rev-parse --git-common-dir`. Namespace journals and leases by canonical `owner/repository`, PR number, Git worktree identity, and random session ID. Never key only by folder name.
6. Create a schema-versioned JSON Resolution Journal with `0600` permissions. Write through a same-directory temporary file, `fsync` when available, and atomic replacement. Store only session/mode identity, thread identifiers and snapshots, dispositions, minimum evidence, decisions, affected files, commits, checks, exact pending reply Markdown, mutation results, transitions, cutoff, and continuation point. Never store secrets, full diffs, or large code copies.
7. Use an opaque lease to permit one mutating Review Pilot session per PR and worktree. Do not read, enumerate, summarize, or adopt another session's journal. Replace an inactive lease without asking and start from zero; remove its artifacts opaquely without importing them.

Update the journal after every material state transition, not only at the end. On same-session resume, treat it as memory of intent rather than current truth: refresh Git, GitHub, worktree state, and published mutations; reconcile differences before continuing; regenerate stale decisions or drafts.

### Sandbox-aware GitHub authentication

Some sandboxes cannot see host GitHub CLI credentials, keychain state, sockets, or network.

1. Run the narrowest read-only probe, starting with `gh auth status` and a read-only repository/API check when needed.
2. Treat sandbox-only access failures as a possible environment mismatch, not invalid credentials.
3. When supported, request native escalation and rerun the same narrow probe in the host environment. Never print or copy tokens.
4. If direct `gh` succeeds while the helper fails, use direct GraphQL calls or run the helper in the matching environment.
5. Declare access unavailable only after the host-visible probe fails. Escalation changes environment, never action authority.

## 3. Collect full-fidelity evidence

Use `scripts/fetch_review_threads.py` when `gh` is available. Accept an alternative connector only when it returns complete conversations plus `isResolved`, `isOutdated`, path, line, and thread/node IDs. Never treat a flat comment list as equivalent to review threads or `outdated` as `resolved`.

Collect PR metadata and diff; all unresolved threads including outdated ones; relevant resolved threads and general discussion; current code, tests, and history; and authoritative dependency documentation when needed.

Discover project instructions progressively:

1. List root candidates such as `REVIEW.md`, `AGENTS.md`, `CLAUDE.md`, and `CONTRIBUTING.md` without preloading the documentation tree.
2. Read the minimum root policy necessary to establish precedence.
3. When a Current Item or Automatic disposition identifies files, find nearer instruction files and load only the applicable ones.
4. Follow referenced material only when it governs the current thread, language, module, or check.
5. Cache file scope and content identity; reread only after relevant drift.
6. Apply the most specific applicable rule and investigate genuine conflicts.

Prefer decision evidence in this order:

1. repository instructions and verifiable product/API contracts
2. current code, tests, history, and PR diff
3. complete thread and PR conversation
4. official dependency documentation
5. trustworthy connected sources
6. general engineering conventions

## 4. Build the inventory without violating mode boundaries

In Guided, collect only a metadata queue of active thread IDs, anchors, and conversation order. Do not inspect, evaluate, classify, group, skip, defer, answer, delegate, or draft for queued items. Preserve order unless the user explicitly changes it. Recalculate membership after completed items and relevant drift without evaluating queued content.

In Automatic, classify every active thread as a change request, question, already addressed, blocked or ambiguous, or non-actionable. Order work by dependencies, risk, and ability to unlock other work. A thread is implementation-eligible only when evidence supports a change; it is response-eligible only when current published state supports a truthful reply.

One implementation may address multiple threads only when a demonstrated root cause, contract, dependency, or coherent shared solution justifies it. Similar wording, author, or file proximity is insufficient. Evaluate and reply to every included thread independently.

Delegated subagents are part of the current session, not External Changes. In Automatic, delegate large independent investigations or disjoint write surfaces when available. In Guided, delegate only after the user selects the Current Item's option and never let a subagent inspect queued threads. Give every delegate an explicit objective, allowed surface, constraints, and checks. Delegates may not change branches, create commits, push, mutate GitHub, own the journal, or expand scope; the primary Review Pilot agent integrates and verifies their work. Work produced independently by the user or another agent outside that contract remains External Change and follows section 7.

## 5. Resolve a Guided Current Item

When a thread becomes current:

1. Inspect its complete context and applicable rules.
2. State the reviewer's intent and decisive evidence briefly.
3. Offer one to three genuine Resolution Options. Put the recommended option first and label it **Recommended**. Give each a short name plus one sentence covering its functional effect and essential trade-off.
4. Offer “no code change” only when a factual reply fully addresses the thread.
5. Always offer “defer this thread” as a session control separate from technical options.
6. Use a structured question when available; otherwise accept the option number.

The selected option authorizes local implementation and verification, including ordinary reversible decisions inside its stated Change Surface. It does not authorize commit, push, or reply. If the required surface expands materially, present that expansion as a new option rather than assuming authority.

After implementation, verify proportionally and draft the exact Thread Reply. For a no-change resolution, verify against the current published PR, show the exact Markdown, and ask for approval to publish it immediately. For a change-backed resolution, show the draft without implying publication; it remains pending until after the Final Push and requires individual exact-draft approval. There is no Response Mode or blanket reply approval.

Do not create commits during Guided item processing. The user or another agent may edit, stage, or commit at any time; refresh attribution and continue unless that activity creates Harmful Drift.

## 6. Resolve critically in Automatic

Treat every comment as a request to validate, not an order to implement literally. Test its premise against contracts and evidence. Choose among implementing it as requested, implementing a better-supported alternative, answering without code, or rejecting an incorrect/non-actionable premise with concise evidence.

Rank alternatives by:

1. functional correctness and verified contracts
2. security, data integrity, and compatibility
3. existing architecture and established patterns
4. maintainability, clarity, and testability
5. relevant measurable performance
6. implementation size, speed, and convenience

Choose the best outcome within the feedback's demonstrated scope. Do not create speculative abstractions, incidental cleanup, or unrelated refactors. A larger solution wins only when evidence shows the smaller one would remain incorrect or architecturally degraded.

Automatic asks no ordinary questions and must be self-sustaining. Investigate further, consult another authoritative source, minimize the problem, and change technique after stalled attempts. Isolate an irreducibly blocked thread and continue independent work. At the cutoff, publish the coherent verified subset and leave blocked items pending; withhold the whole push only when the subset itself is unsafe or incoherent.

Exceptional hard limits are unavailable credentials/permissions, destructive action without authority, an invalid signature created by Review Pilot, and Harmful Drift that cannot be integrated safely. Record exact evidence and suspend only the affected boundary; do not invent successful outcomes.

## 7. Coexist with parallel changes

Refresh the worktree, local PR refs, remote PR head, and thread state before each item, before commits, before cutoff, before push, and before every reply. Treat all of the following as normal and non-blocking by themselves:

- external unstaged or staged changes
- commits created locally by the user or another agent
- commits created in other worktrees
- remote pushes and branch movement
- additional compatible changes to files Review Pilot also touches

Preserve external index and worktree state. Attribute Session Changes with the initial snapshot, journal, patches, and commit hashes. Never discard or overwrite external work merely to simplify attribution.

At final integration, include every compatible commit reachable from relevant local and remote PR branch histories. If histories diverge, preserve them through non-destructive integration, normally a merge, and never rebase, amend, drop, reset, or rewrite external commits. Reconcile Automatic's commits in its isolated worktree, then rerun affected checks. Do not wait for external actors to finish and do not treat their unsigned commits as a problem.

Only actual Harmful Drift blocks: an external change must revert, damage, invalidate, or make unsafe Review Pilot's prepared result. Do not silently restore the implementation or enter an edit war. Record the evidence and suspend the unsafe boundary.

## 8. Verify and repair blockers

Choose proportional checks from repository rules and risk. Start with the narrowest useful test, lint, typecheck, build, or observable contract and broaden before publication when justified. Diagnose and correct failures caused by Session Changes. Require new evidence before repeating a failed strategy; after stalled attempts, change source, tool, or approach.

Record pre-existing or external failures as warnings and continue when independent evidence still verifies the resolution. If a failure persists and genuinely prevents verification or completion, diagnose it as a Blocking External Failure:

- Automatic repairs the minimum necessary cause autonomously, records it separately, and verifies it.
- Guided presents the diagnosis and repair as a new Resolution Option before editing outside the selected surface.

Never turn blocker repair into general repository cleanup.

## 9. Commit, sign, cut off, and push once

Automatic may create coherent local commits during review. Guided waits until all Current Items are processed, then shows Session Changes, external changes, existing commits, outgoing history, destination, and exactly two Publication Plan choices:

1. **Create commits and publish**: Review Pilot creates the needed commits, integrates history, verifies, and performs the Final Push.
2. **Publish existing commits**: Review Pilot validates commits already created by the user or another agent, integrates history, verifies, and performs the Final Push.

Selecting either plan authorizes its full stated flow including one push; do not ask a redundant confirmation.

For every commit Review Pilot creates, including merge/integration commits:

1. Attempt cryptographic signing using the repository/user configuration.
2. Verify the resulting commit signature.
3. If signing is not configured or unavailable, warn clearly and recreate/continue with an unsigned commit without stopping.
4. If a Review Pilot commit intended as signed has an invalid signature, suspend publication.

Never change or require signatures on external commits.

Immediately before publication, refresh commits and threads until a stable inventory can be captured as the Review Cutoff. In Guided, pre-cutoff threads enter the queue and must be processed one at a time. In Automatic, process them autonomously. After the cutoff:

- new threads belong to a new Resolution Session
- no event may cause a second Review Pilot push
- an unpublished draft invalidated by new state remains pending rather than being published falsely

Integrate all compatible local and remote PR history non-destructively, run final integrated verification, and perform one normal push to the verified PR head branch. Do not force-push. If suspended before cutoff, preserve local commits and do not push a subset. After an ambiguous push failure, refresh remote state before retrying.

Automatic may publish a verified safe subset when independent threads remain irreducibly blocked. Record exactly which items are pending. Guided publishes only after all non-deferred Current Items and its selected Publication Plan are ready.

## 10. Publish independent replies

Use `addPullRequestReviewThreadReply` only. Never call `resolveReviewThread`, before or after replying. Refresh each thread immediately before mutation; skip mutation if another participant resolved it.

In Guided:

- publish an approved no-change reply immediately after its exact draft is approved
- after the Final Push is verified, show and obtain individual approval for each exact change-backed draft before publishing it

In Automatic, store exact drafts in the journal, verify the Final Push, then refresh and publish every response-eligible reply autonomously one by one. A response phase is mandatory even when no code changed. Do not declare completion after commit or push alone.

For each disposition:

- **change request**: identify the published behavior that addresses the exact request
- **question**: answer from verified evidence
- **already addressed**: point to the current published behavior
- **non-actionable or incorrect**: explain the evidence respectfully
- **partial or blocked**: state only the externally meaningful limitation when a truthful reply is possible; never expose internal safety state

Use the thread's predominant language. Keep replies compact, friendly, neutral, professional, and factual. Open with the direct answer or concrete behavior. Name exact files, symbols, routes, contracts, or observable behavior when useful; explain why the result addresses the request and cite exact verification when it adds confidence. Do not flatter, thank, evaluate the reviewer, use vague status labels such as “Fixed,” or add ceremonial closings.

Format bodies as GitHub Flavored Markdown. Pass the exact body as a GraphQL variable through JSON or another lossless API mechanism; never shell-interpolate Markdown. Verify stored bodies containing code, links, fences, or other sensitive formatting. After an ambiguous mutation failure, refresh before retry to prevent duplicate replies.

## 11. Pause, resume, and complete

On pause, suspension, or partial publication, persist the continuation point and keep the session journal and temporary worktree. On same-session resume:

1. reacquire/renew its lease
2. refresh Git, GitHub, worktree state, threads, commits, and published mutations
3. reconcile compatible external activity
4. revalidate decisions, checks, and drafts affected by drift
5. continue from the first incomplete truthful transition

Do not retry a remote operation merely because the journal says it was pending; inspect the remote result first.

Report completion compactly with mode transitions, changes/commits, verification, Final Push result, replied threads, and exact pending or deferred items. A verified safe subset may complete with irreducible items explicitly pending. An unsafe boundary is suspended; interrupted remote mutation is partially published.

After verified completion, delete the journal, release the lease, and remove the temporary Automatic worktree. Cleanup failure is a warning and does not retroactively fail the review. Never leave a durable summary for future sessions and never expose another session's private record.
