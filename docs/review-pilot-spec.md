# Review Pilot functional specification

Review Pilot resolves active GitHub pull-request feedback under one of two explicit authority policies. It evaluates every thread independently, preserves concurrent work, keeps long reviews resumable, publishes at most once per session, and leaves every replied GitHub thread open.

## Execution modes

- **Guided** (`guided`, recommended): expose one Current Item at a time, present genuine resolution choices, and wait for the user's selection before implementing and verifying it. The user separately selects the final Publication Plan and approves the exact Markdown of every reply.
- **Automatic** (`automatic`): autonomously analyze, implement, verify, commit, integrate, push once, and reply to every safely addressable thread. It is designed to finish without supervision and treats human intervention as unavailable during ordinary execution.

The legacy inputs `auto-local`, `auto-publish`, “Auto Review,” and “Auto Pilot” are deprecated aliases of Automatic; they no longer select different behavior. A new session never infers Automatic from ambiguous intent. When no mode is supplied, Review Pilot presents Guided first and recommended, then Automatic.

The mode may change during a Resolution Session. The journal, completed decisions, published replies, and execution worktree remain fixed. Guided-to-Automatic grants autonomous authority from the transition onward. Automatic-to-Guided requires human choices for new Current Items. Neither transition reopens completed work or revokes mutations.

## Session identity and private recovery

Every new Resolution Session creates a new private, ephemeral Resolution Journal and never reads or adopts another session's journal. Pausing and resuming the same session is normal: it reuses its own journal and execution worktree after reconciling current Git, GitHub, and worktree state.

Journal storage is resolved beneath Git's common metadata directory and namespaced by canonical repository identity, PR number, worktree identity, and a random session identifier. It is schema-versioned JSON, written through atomic replacement with `0600` permissions. It stores only the identifiers, dispositions, minimum evidence, affected files, commit hashes, checks, exact pending Markdown, mutation results, mode transitions, and continuation point needed to resume. It does not copy full diffs, secrets, or large code excerpts.

An opaque lease permits one mutating Review Pilot session per PR and worktree. Another session may detect ownership but must not enumerate, read, summarize, or inherit the owner's journal. A new session replaces an inactive lease without confirmation and starts from zero. Completion deletes the journal, releases the lease, and removes a temporary worktree; cleanup failure after verified completion is a warning rather than a failed review.

## Execution workspace

A new Guided session uses the user's current worktree so its changes remain directly inspectable. A new Automatic session normally creates a temporary detached worktree from the current remote PR head. The worktree selected at session start remains the execution workspace even if the mode later changes.

The Automatic worktree persists through pauses. Work in other worktrees remains independent. Local changes not present in the execution workspace are not guessed or copied, but local and remote PR branch commits are incorporated into the final branch history as described under concurrency and publication.

## Session flow

1. Select a mode, establish the PR target, acquire the session lease, and create or resume the journal.
2. Verify authentication, repository identity, PR branch, local refs, remote head, execution worktree, and signing capability without mutating them.
3. Discover applicable repository instructions progressively and collect complete GitHub thread conversations, PR discussion, diff, code, tests, and history.
4. In Guided, create only a metadata queue in conversation order. In Automatic, build an internal inventory with dispositions, dependencies, shared causes, risk, and verification needs.
5. Resolve items one by one. A shared implementation may cover multiple independently evaluated threads, but every thread retains its own decision and reply.
6. Update the journal atomically after every material transition: disposition, decision, edit, check, commit, mode change, cutoff, push, or reply.
7. Reconcile concurrent activity continuously and before any mutation.
8. Capture the Review Cutoff, integrate the outgoing history, run final checks, and perform at most one Review Pilot push.
9. Refresh every thread and publish eligible independent replies without resolving them.
10. Verify remote outcomes, report exact completed and pending work, then clean up only after completion.

Delegated subagents belong to the owning session rather than being treated as External Changes. Automatic may delegate independent investigations and disjoint write surfaces. Guided may delegate only the selected Current Item and never queued threads. Every delegated workstream has an explicit objective, allowed surface, constraints, and checks; delegates cannot change branches, commit, push, mutate GitHub, own the journal, or expand scope. The primary Review Pilot agent integrates and verifies their output. Independent work by the user or unrelated agents remains External Change.

## Guided decisions

Guided never evaluates, classifies, groups, skips, delegates, answers, or prepares a queued thread before it becomes the Current Item. Conversation order is preserved unless the user explicitly changes it. Previously presented items may share an implementation only after the user asks or their selected solutions demonstrably converge.

For the Current Item, Review Pilot states the reviewer's intent and concise evidence, then offers one to three genuine Resolution Options. The recommended option appears first; each option names its functional change and essential trade-off. “No code change” appears only when a factual reply fully addresses the thread. “Defer this thread” is always available as a session control, separate from technical solutions.

Selecting an option authorizes its local implementation and verification, including ordinary reversible technical decisions within the declared Change Surface. It does not authorize commits, push, or a reply. Material expansion is presented as a new decision. A Blocking External Failure outside the selected surface is also diagnosed and offered as a new resolution decision before Guided repairs it.

A verified no-change option produces an exact reply draft immediately. The user may approve that one reply for immediate publication because it does not depend on a future push. A change-backed option also produces an exact draft, but publication waits until the change is visible after the Final Push. Every change-backed reply is approved individually; there is no session-wide Response Mode.

At the end, Guided presents the exact changes, existing commits, outgoing range, destination, and two Publication Plan choices:

1. Review Pilot creates the needed commits and performs the Final Push.
2. Review Pilot validates and performs the Final Push using commits already created by the user or another agent.

Selecting either choice authorizes the complete stated plan, including that one push; Review Pilot does not ask a redundant confirmation immediately afterward.

## Automatic critical resolution

Automatic treats feedback as a claim and request to evaluate, not a literal command. It validates the premise against repository rules, observable behavior, contracts, code, tests, history, diff, and complete conversation. It may implement the request, choose a better-supported solution, answer without changing code, or reject an incorrect proposal with evidence.

Automatic ranks solutions by:

1. functional correctness and verified contracts
2. security, data integrity, and compatibility
3. coherence with the existing architecture and patterns
4. maintainability, clarity, and testability
5. performance when relevant and measurable
6. implementation size, speed, and convenience

The strongest solution remains proportional to the feedback. Automatic avoids speculative abstractions, incidental cleanup, and unrelated refactors unless a larger change is demonstrably necessary for correctness or architectural integrity.

Automatic asks no ordinary decision questions and does not rely on a present user. It investigates further, changes source or technique after stalled attempts, and isolates difficult threads so independent work continues. When a thread remains irreducibly blocked after safe alternatives are exhausted, Automatic may publish the coherent verified subset at the final cutoff and leave that thread pending. It withholds the entire push only when the blocker makes the publishable subset incoherent or unsafe.

Hard limits remain: unavailable credentials or permissions, destructive authority, an invalid signature created by Review Pilot, and Harmful Drift that makes safe integration impossible. These produce a suspended or partially published result with exact evidence; they are exceptional safety limits rather than conversational approval gates.

## Concurrent work and drift

Edits, staged files, commits, branch movement, and pushes made by the user or other agents are normal External Changes. Their existence, authorship, quantity, or location never blocks Review Pilot. It preserves external working-tree and index state, refreshes attribution, and never discards or overwrites concurrent work.

External commits may be local or remote. At publication, Review Pilot integrates every compatible commit reachable from the PR's relevant local and remote histories and publishes the complete resulting history. Divergent histories are combined non-destructively, normally through merge commits; Review Pilot never rebases, amends, drops, or rewrites external commits. It signs only commits it creates and does not require external commits to be signed.

External pushes are adopted as new remote baselines. Automatic reconciles its attributable commits in its isolated worktree and reruns affected checks. It never waits for external work merely because another actor may still be active.

Only Harmful Drift suspends progress: an external change must actually revert, damage, or invalidate Review Pilot's prepared implementation, or make integration unsafe. Review Pilot does not silently restore its work and enter an edit war. Irrelevant or compatible drift is incorporated and execution continues.

## Verification and blocking failures

Verification is proportional to repository guidance and resolution risk. Review Pilot begins with focused checks and broadens to integrated verification before publication. A failure caused by a Session Change is diagnosed and repaired. Repeating the same failed strategy without new evidence is prohibited.

A pre-existing or externally caused failure is initially recorded as a warning and ignored when independent evidence can still establish correctness. If it persists and prevents sufficient verification or completion, it becomes a Blocking External Failure. Automatic diagnoses and performs the smallest necessary repair autonomously, records it separately, and verifies it. Guided presents that repair as a new Resolution Option. Neither mode turns the authority into general repository cleanup.

## Commits, signing, and one final push

Automatic may create coherent local commits throughout the review. Guided does not create commits during item processing, although the user or another agent may do so; Review Pilot discovers and attributes them without treating them as blockers. Guided creates commits only when the user selects the first Publication Plan.

Every commit created by Review Pilot, including an integration commit, is attempted with cryptographic signing and then verified. When signing is not configured or unavailable, Review Pilot emits a clear warning and continues with an unsigned commit. When a commit created as signed has an invalid signature, publication suspends. Existing external commits are neither changed nor rejected because of their signing status.

Immediately before publication, Review Pilot refreshes commits and threads until it captures a stable Review Cutoff. Guided adds pre-cutoff threads to its unevaluated queue; Automatic processes them before closing the inventory. Threads created after the cutoff belong to a new session and never cause a second push. If post-cutoff state invalidates an unpublished reply, the reply remains pending for a new session rather than making an obsolete claim.

Review Pilot runs final integrated verification and performs one Final Push at the end of review. It never pushes intermediate commits. A suspension before the cutoff preserves local commits and makes no partial push. The push result is refreshed before retry after any ambiguous failure.

## Replies and completion

Review Pilot uses `addPullRequestReviewThreadReply` only and never calls `resolveReviewThread`. Every response stands alone, uses the thread's predominant language, and is grounded in the current published state. Change requests name the published behavior; questions receive verified answers; already-addressed or incorrect requests receive concise evidence; partial results state only their actual limitation.

Replies are compact, neutral, friendly, professional, and factual. They open with the direct answer, identify exact files, symbols, routes, contracts, or observable effects when useful, explain why the outcome addresses the request, and cite relevant verification. They omit praise, thanks, labels such as “Fixed,” ceremonial closings, internal tools, agents, journals, approvals, and safety conditions. Bodies are valid GitHub Flavored Markdown and are transported losslessly as API variables, then verified when formatting is sensitive.

Automatic stores exact drafts in its journal and publishes them autonomously one by one after verifying the Final Push, refreshing each thread before mutation. Guided publishes only exact individually approved drafts; no-change replies may be immediate, while change-backed replies wait for the push. An ambiguous reply mutation is refreshed before retry to prevent duplication.

A session is complete only when the closed inventory has an explicit truthful outcome and every eligible reply has been verified. A safe subset may complete with irreducibly blocked threads reported as pending. Remote interruption after a successful mutation is partially published. Paused, suspended, and partially published sessions retain their worktree and journal for same-session recovery; verified completion removes them.
