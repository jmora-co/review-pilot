# Review Pilot functional specification

Review Pilot resolves active GitHub pull-request feedback under one of two explicit authority policies. It evaluates every thread independently, preserves concurrent work, keeps long reviews resumable, publishes at most once per session, and leaves every replied GitHub thread open.

## Execution modes

- **Guided** (`guided`, recommended): expose one human Current Item at a time while previously Approved Resolutions execute serially in the background. Same-request siblings may share one human decision as a Same-Request Cluster. When commit or push work remains, the user selects a conditional Publication Plan; otherwise Guided verifies the remote head and continues. The user then authorizes reply publication by draft count after the push or verified remote head.
- **Automatic** (`automatic`): autonomously analyze, implement, verify, commit, integrate, push once, and reply to every safely addressable thread. It is designed to finish without supervision and treats human intervention as unavailable during ordinary execution.

The legacy inputs `auto-local`, `auto-publish`, “Auto Review,” and “Auto Pilot” are deprecated aliases of Automatic; they no longer select different behavior. A new session never infers Automatic from ambiguous intent. When no mode is supplied, Review Pilot presents Guided first and recommended, then Automatic.

The mode may change during a Resolution Session. The journal, completed decisions, published replies, and execution worktree remain fixed. Guided-to-Automatic preserves human Approved Resolutions and grants autonomous authority only for undecided work. Automatic-to-Guided lets work already mutating the worktree finish, but returns unstarted automatic decisions to Guided for human choice. Neither transition reopens completed work or revokes mutations.

## Session identity and private recovery

Every new Resolution Session creates a new private, ephemeral Resolution Journal. Pausing and resuming the same session is normal, including a new conversation that continues the same canonical repository, PR, and worktree: it reuses its journal, Evidence Store, and execution worktree after reconciling current Git, GitHub, and worktree state.

Journal storage is resolved beneath Git's common metadata directory and namespaced by canonical repository identity, PR number, worktree identity, and session identifier. It is schema-versioned JSON, written through atomic replacement with `0600` permissions. It stores only stable Guided Labels, pipeline order and states, identifiers, dispositions, minimum evidence, affected files, commit hashes, checks, exact pending Markdown, mutation results, mode transitions, and the continuation point needed to resume. It does not copy full diffs, secrets, large code excerpts, or full thread conversations. The Evidence Store sits beside the journal as `threads.json` and holds those conversations.

An opaque lease permits one mutating Review Pilot session per PR and worktree and records the session it owns. Another session must not enumerate, read, summarize, or inherit a journal while that lease is active. An inactive lease for the same PR and worktree may be reacquired to continue its journal: continue/resume language does so without asking; explicit “start fresh” replaces it from zero; otherwise Review Pilot asks once, with resume recommended, and does not summarize the journal while asking. Completion deletes the journal and Evidence Store, releases the lease, and removes a temporary worktree; cleanup failure after verified completion is a warning rather than a failed review.

## Execution workspace

A new Guided session uses the user's current worktree so its changes remain directly inspectable. A new Automatic session normally creates a temporary detached worktree from the current remote PR head. The worktree selected at session start remains the execution workspace even if the mode later changes.

The Automatic worktree persists through pauses. Work in other worktrees remains independent. Local changes not present in the execution workspace are not guessed or copied, but local and remote PR branch commits are incorporated into the final branch history as described under concurrency and publication.

## Session flow

1. Select a mode, establish the PR target, acquire the session lease, and create or resume the journal.
2. Verify authentication, repository identity, PR branch, local refs, remote head, execution worktree, and signing capability without mutating them.
3. Discover applicable repository instructions progressively. Fetch review threads into the Evidence Store and keep only a metadata index in conversation. Load a full thread, its Change Surface, and needed history when an item is current.
4. In Guided, create only a metadata queue in conversation order. In Automatic, build an internal inventory with dispositions, dependencies, shared causes, risk, and verification needs without ingesting the snapshot.
5. Resolve items one by one. Guided pipelines one human Current Item over one serial In-Flight Resolution; Automatic proceeds autonomously. A Same-Request Cluster or a Shared Resolution may cover multiple threads, but every thread retains its own disposition and Reply Draft.
6. Update the journal atomically after every material transition: disposition, decision, edit, check, commit, mode change, cutoff, push, authorization, or reply.
7. Reconcile concurrent activity continuously and before any mutation.
8. Capture the Review Cutoff. When outgoing work remains, integrate history, run final checks, and perform at most one Review Pilot push; otherwise verify the current remote head and skip an empty push.
9. After verifying the Final Push or the current remote head, Automatic executes the Response Batch. Guided first presents Reply Publication Authorization, then publishes only the authorized drafts.
10. Verify remote outcomes, report exact completed and pending work, then clean up only after completion.

Delegated subagents belong to the owning session rather than being treated as External Changes. When subagents are available, Guided runs at most one mutating Implementation Delegate while the primary agent prepares the next human question; Automatic may also delegate inventory classification and disjoint write surfaces. Guided never delegates queued threads or option proposals for an unselected item. Every delegated workstream has an explicit objective, allowed surface, constraints, and checks; delegates cannot change branches, commit, push, mutate GitHub, own the journal, expand scope, or return full snapshots. The primary Review Pilot agent keeps the Working Set small, asks Guided questions, writes the journal, mutates GitHub, and verifies delegate output. Independent work by the user or unrelated agents remains External Change.

## Critical assessment

Every thread is a premise to validate, not an instruction to accept. Review Pilot performs a Critical Assessment only when the thread is eligible for evaluation: when it becomes the Current Item in Guided, or when Automatic selects it from its inventory. It reads the complete thread, the relevant PR change, and the current governing behavior or contract. It expands to callers, tests, authoritative sources, and change lineage when they can materially confirm or challenge the premise. Lineage explains intent; current requirements, contracts, and observable behavior decide whether that intent still governs.

The assessment identifies the premise as valid, partial, invalid, or uncertain. Conflicting reliable evidence remains explicit uncertainty rather than being resolved silently in favor of the reviewer. Evidence is sufficient when Review Pilot can explain the premise, current reality, and effect of each relevant action without a material assumption. It uses no confidence score and carries into the Guided question only the minimum decisive context needed for the user to understand the current scenario.

Review Pilot ranks concrete actions by functional correctness and current contracts; security, data integrity, and compatibility; existing architecture; maintainability and verification; relevant measurable performance; then implementation convenience. Change lineage and PR scope inform this ranking but never veto a valid concern merely because the questioned code predates the PR. Every proposed Resolution Option must perform a useful action: implement a bounded change, refactor a justified surface, preserve code and answer with evidence, or request specific missing information. It never invents an alternative merely to oppose its recommendation.

## Guided decisions

Guided always uses its pipeline; it is not another mode or a session option. It never evaluates, classifies, groups, skips, delegates, answers, or prepares a queued thread before it becomes the Current Item, except for a same-request sibling scan of that item. Conversation order is preserved unless the user explicitly changes it. Each Active Thread receives a journal-persisted `G#` label that never changes or gets reused during the session. The user may identify it by that label, GitHub URL or node ID, or an unambiguous description; ambiguous descriptions produce a candidate list and no state change.

When a thread becomes current, Review Pilot loads its complete conversation from the Evidence Store, performs its Critical Assessment, and scans the metadata index only for Active Threads that appear to ask for the same change to the same surface. Index matches are loaded and assessed in full. They form a Same-Request Cluster only when they share the same premise, material context, Change Surface, and Resolution Options. Similar wording, author, or file proximity is insufficient. Every cluster member keeps its own `G#`, disposition, and Reply Draft; choosing an option accepts the displayed membership.

The Current Item question contains only:

1. the complete original thread conversation in chronological order, with each comment in its own Markdown code block and a fence longer than any backtick run in the literal body; a cluster shows one labeled block sequence per member
2. one specific question prefixed by `G# · path:line`, falling back to `G# · path` when no line exists, or the member labels for a cluster; the question includes the assessment's minimum decisive context
3. one to three genuine, concrete Resolution Options, with the best-supported action first and each option's functional effect and essential trade-off
4. for a cluster only, Session Controls to drop members or split it

The question contains no progress summary or separate evidence section. Preserving code is offered only with a concrete response or other useful action. When information is irreducibly missing, at least one potential solution remains visible and the actionable alternative requests exactly the missing information; there is no generic Defer option. The user may choose by number, option name, or free text.

A free-text choice receives the same Critical Assessment before execution. Execute it without another question when it is coherent, safe, and within the stated Change Surface. Restate it with its effect and trade-off for confirmation when it materially expands that surface or conflicts with material evidence. Refuse an action with a clear security, data-loss, or proven contract-breaking risk and propose the closest safe action instead.

Selecting an option turns the Current Item into an Approved Resolution and immediately advances Guided to the next conversation-ordered item; the queue has no fixed limit. Selection authorizes local execution and verification, including ordinary reversible decisions within the declared Change Surface, but not commits, push, or replies. The full selected thread leaves the primary Working Set while its minimum decision state remains in the journal.

Guided drains Approved Resolutions in original order through one In-Flight Resolution and one mutating Implementation Delegate at a time. If no delegate is available, the primary agent performs the same serial work. The decision lane may inspect the live worktree when its evidence is stable; it waits only when an in-flight result is required to formulate truthful options. Sharing a file or module alone is not a dependency. New pre-cutoff threads enter the Guided Queue immediately and may become Current while approved work drains.

Before execution, revalidate each Approved Resolution's premise, evidence, and effect against the current worktree and completed results. Execute it without another question when the conclusion remains valid; otherwise return it as the next Current Item with updated options after the user's current question finishes. A non-critical blocker pauses only that resolution, allows independent approved work to continue, and becomes the next Current Item at the same safe boundary. Interrupt the current question only when new evidence invalidates its options, reveals a security or data-integrity risk, or establishes Harmful Drift that makes continuation unsafe.

The user may replace an Approved Resolution by stable label, URL or node ID, or description. A pending replacement keeps its execution position unless the user reprioritizes it. An In-Flight replacement stops at a safe boundary, records partial work, reuses what remains valid, and gives the replacement priority; Review Pilot never automatically reverts partial work. Pausing interaction does not stop approved work: the pipeline drains until it needs another human decision. Same-session recovery reconciles partial work and resumes already authorized resolutions without asking again.

Each resolution runs the narrowest useful check that can catch its regression. After the queue drains, Guided runs the justified integrated checks once over the combined result. If integration can preserve every approved functional outcome, repair it autonomously; otherwise return the conflict as a new Current Item instead of choosing a winner.

Newly verified results appear together at the next safe transition, separately before the next Current Item. Show each affected thread's verification and exact Reply Draft once; never copy a sibling body or repeat an earlier draft. If the user is deciding another item, a completed result does not interrupt unless it meets the critical threshold above. No reply is published during item processing, and there is no Response Mode or per-reply approval.

Only after every Approved Resolution is verified, blocked, or returned for a new decision does Guided present the exact changes, existing commits, outgoing range, and destination, then a conditional Publication Plan — only choices that would do real work:

1. Create commits and publish — only when Review Pilot would commit Session Changes or external uncommitted paths that intersect this session's resolution edit surfaces. It commits that subset only, preserves unrelated external uncommitted state, integrates history, and performs the Final Push.
2. Publish existing commits — only when outgoing history exists. It validates commits already created by the user or another agent, integrates history, and performs the Final Push without staging leftover related uncommitted work, and warns what stays out of the push.

Show both, one, or none. A merge or integration commit required only by divergent history does not by itself show Create commits. Selecting a shown choice authorizes the stated push, not the Thread Replies. Review Pilot does not ask a redundant push confirmation. When no choices apply, skip the Publication Plan, capture the Review Cutoff, verify the current remote head, and continue.

After the Final Push is verified — or after the current remote head is verified when there is no push — Guided presents Reply Publication Authorization: the count of eligible Reply Drafts, with optional exclusion. Authorizing it starts the Response Batch. Declining or leaving it unanswered does not complete the session; the session remains at this authorization with its journal intact. Excluded drafts remain pending.

## Automatic critical resolution

Automatic applies the same Critical Assessment without ordinary human decisions. It may implement the request, choose a better-supported action, preserve code and answer with evidence, or request specific missing information when that is a safe resolution.

The strongest solution remains proportional to the feedback. Automatic avoids speculative abstractions, incidental cleanup, and unrelated refactors unless a larger change is demonstrably necessary for correctness or architectural integrity.

Automatic asks no ordinary decision questions and does not rely on a present user. It investigates further, changes source or technique after stalled attempts, and isolates difficult threads so independent work continues. When reliable evidence remains contradictory after safe alternatives are exhausted, Automatic changes no code and publishes no speculative reply for that thread; it may publish the coherent verified subset at the final cutoff and leave the exact uncertainty pending. It withholds the entire push only when the blocker makes the publishable subset incoherent or unsafe.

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

Automatic may create coherent local commits throughout the review. Guided does not create commits during item processing, although the user or another agent may do so; Review Pilot discovers and attributes them without treating them as blockers. Guided creates Session Change or related-external commits only when the user selects Create commits and publish; either Publication Plan path may still create a merge or integration commit when divergent history requires it.

Every commit created by Review Pilot, including an integration commit, is attempted with cryptographic signing and then verified. When signing is not configured or unavailable, Review Pilot emits a clear warning and continues with an unsigned commit. When a commit created as signed has an invalid signature, publication suspends. Existing external commits are neither changed nor rejected because of their signing status.

Immediately before publication, Review Pilot refreshes commits and threads until it captures a stable Review Cutoff. Guided adds pre-cutoff threads to its unevaluated queue; Automatic processes them before closing the inventory. Threads created after the cutoff belong to a new session and never cause a second push. If post-cutoff state invalidates an unpublished reply, the reply remains pending for a new session rather than making an obsolete claim.

When outgoing history exists, Review Pilot runs final integrated verification and performs one Final Push at the end of review. When there is no outgoing history, it verifies the current remote head and skips an empty push. It never pushes intermediate commits. A suspension before the cutoff preserves local commits and makes no partial push. The push result is refreshed before retry after any ambiguous failure.

## Replies and completion

Review Pilot uses `addPullRequestReviewThreadReply` only and never calls `resolveReviewThread`. Every response stands alone, uses the thread's predominant language, and is grounded in the current published state. There is no first-class GitHub batch-reply mutation; a Response Batch is one mutation per thread, optionally aliased in a single GraphQL request. On partial or ambiguous failure, refresh each thread and retry only unpublished bodies.

Every Thread Reply is filled from the Reply Shape of its Thread Disposition. Empty slots are omitted rather than padded. The opening sentence states the concrete verified outcome before tone. Copied sibling bodies, praise, thanks, labels such as “Fixed,” ceremonial closings, emoji chains, internal tools, agents, journals, approvals, and safety conditions are invalid.

| Disposition | Required slots |
| --- | --- |
| Change request implemented as asked | Direct published behavior that covers the request; exact surface; why it covers this thread; verification only if it adds confidence |
| Change request implemented as an alternative | The same slots, plus what was requested versus what shipped, and the evidence for the alternative |
| Question | Direct answer; evidence; surface only if needed |
| Clarification requested | Exact missing information; why it affects the resolution; one direct question |
| Already addressed | Direct: already true on the published head; where; why that satisfies this thread |
| Non-actionable or incorrect | Direct: not doing it, or the premise does not hold; evidence; no lecture |
| Partial or blocked | Only the limitation a reviewer can see; never internal safety state |

Response Style is the voice of those slots: warm, clear, professional, and factual, with light playfulness, at most one outcome-coherent emoji from the full emoji set, 1–3 short sentences by default, ASD-STE100 STE-flavored structural clarity for English when available and the same structural contract for Spanish, and meaningful GitHub Flavored Markdown. Decline, non-actionable, partial/blocked, and security or data-integrity outcomes stay sober. Bodies are transported losslessly as API variables and verified when formatting is sensitive.

Both modes store exact drafts in the journal and publish none before the Final Push or, when there is no push, before the verified remote head. Automatic executes the Response Batch after that verification. Guided executes it only after Reply Publication Authorization. Review Pilot then verifies each published result while leaving every thread open.

Publishing a selected clarification request completes that action for the current Resolution Session while leaving the thread open. A later reviewer answer is evaluated in a new Resolution Session.

A session is complete only when the closed inventory has an explicit truthful outcome and every authorized eligible reply has been verified. Unanswered Reply Publication Authorization is a pause, not completion. A safe subset may complete with irreducibly blocked or excluded threads reported as pending. Remote interruption after a successful mutation is partially published. Paused, suspended, and partially published sessions retain their worktree, journal, and Evidence Store for same-session recovery, including a new conversation that reacquires an inactive lease; verified completion removes them.
