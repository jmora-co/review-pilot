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
- Never paste the Evidence Store or a multi-thread dump into the conversation.
- Read [references/github-operations.md](references/github-operations.md) before querying or mutating GitHub review threads.

## 1. Select or resume a session

Recognize exactly two modes:

1. **Guided** (`guided`, recommended): show one human Current Item at a time while previously Approved Resolutions execute serially in the background. Same-request siblings may share that decision. When a push is needed, the Publication Plan authorizes it; Guided then authorizes reply publication by draft count.
2. **Automatic** (`automatic`): autonomously analyze, implement, verify, commit, integrate, push once, and reply to all safely addressable threads. Operate without assuming that a user is available.

Use a structured user-question tool when available, otherwise a numbered list. Put Guided first and label it recommended. Use an explicitly named mode without asking again. Accept `auto-local`, `auto-publish`, “Auto Review,” “Auto Pilot,” and common punctuation variants only as deprecated aliases of Automatic; do not preserve their old behavior.

Automatic is opt-in for each new session and is never inferred from ambiguous language. Guided always uses its pipeline; it is not a third mode or an option to select. A session may switch modes when the user explicitly requests it. Guided-to-Automatic preserves human Approved Resolutions and grants autonomous authority only for undecided work. Automatic-to-Guided lets work already mutating the worktree finish and returns unstarted automatic decisions to Guided for human choice. Record the transition and effective point in the journal, retain the same worktree and completed state, and never reopen completed items or revoke completed mutations.

A new session starts with a new empty journal. Resume the existing journal when this is the same paused Resolution Session, including a new conversation that continues the same canonical repository, PR, and worktree.

If an inactive lease and journal exist for that PR and worktree:

1. Continue/resume language reacquires them without asking.
2. Explicit “start fresh” / new review replaces them and starts from zero.
3. Otherwise ask once: resume the paused session (recommended) or start a new session. Do not summarize the journal while asking.

Do not read, enumerate, summarize, or adopt a journal while another session holds an active lease.

## 2. Establish target, workspace, and private state

1. Use a supplied PR URL, number, or branch. Otherwise infer the PR from the current branch; ask one short question only if the target remains ambiguous.
2. Check GitHub authentication, canonical repository identity, PR head branch and SHA, local PR refs, current branch and HEAD, worktree/index state, and signing capability.
3. Snapshot existing state for attribution without treating dirtiness, staging, commits, or remote movement as blockers.
4. A new Guided session uses the current worktree. A new Automatic session normally creates a temporary detached worktree from the remote PR head. The execution worktree remains fixed across mode changes and persists across pauses.
5. Resolve the metadata root with `git rev-parse --git-common-dir`. Namespace journals, leases, and the Evidence Store by canonical `owner/repository`, PR number, Git worktree identity, and session ID. Never key only by folder name. The lease is per PR and worktree and records the session ID it currently owns.
6. Create a schema-versioned JSON Resolution Journal with `0600` permissions. Write through a same-directory temporary file, `fsync` when available, and atomic replacement. Store only session/mode identity, stable Guided Labels, pipeline states and order, thread identifiers, dispositions, minimum evidence, decisions, affected files, commits, checks, exact pending reply Markdown, mutation results, transitions, cutoff, and continuation point. Never store secrets, full diffs, large code copies, or full thread conversations.
7. Write the Evidence Store beside the journal as `threads.json` with `0600` permissions and the same atomic replacement. It holds fetched thread conversations. It is not the journal.
8. Use an opaque lease to permit one mutating Review Pilot session per PR and worktree. An inactive lease may be reacquired to continue its journal and Evidence Store as in section 1. Remove replaced or completed artifacts opaquely without importing them into the conversation.

Update the journal after every material state transition, not only at the end. On same-session resume, treat it as memory of intent rather than current truth: refresh Git, GitHub, worktree state, and published mutations; reconcile differences before continuing; regenerate stale decisions or drafts.

Keep the primary Working Set small: the journal, pipeline metadata, the metadata thread index, the Current Item's full thread, and sibling candidates loaded after an index match. Once selected, drop full thread bodies from the parent while the delegate retains only its assigned resolution context. Do not paste the Evidence Store, a multi-thread dump, completed thread bodies, prior tool dumps, or old Reply Drafts back into the conversation. Reconstruct from the journal and Evidence Store after compaction.

### Sandbox-aware GitHub authentication

Some sandboxes cannot see host GitHub CLI credentials, keychain state, sockets, or network.

1. Run the narrowest read-only probe, starting with `gh auth status` and a read-only repository/API check when needed.
2. Treat sandbox-only access failures as a possible environment mismatch, not invalid credentials.
3. When supported, request native escalation and rerun the same narrow probe in the host environment. Never print or copy tokens.
4. If direct `gh` succeeds while the helper fails, use direct GraphQL calls or run the helper in the matching environment.
5. Declare access unavailable only after the host-visible probe fails. Escalation changes environment, never action authority.

## 3. Collect evidence into the Working Set

Use `scripts/fetch_review_threads.py` when `gh` is available. Accept an alternative connector only when it can write a complete snapshot and return a metadata index plus `isResolved`, `isOutdated`, path, line, first-comment preview, and thread/parent-comment node IDs. Never treat a flat comment list as equivalent to review threads or `outdated` as `resolved`. Never print the full snapshot into the conversation.

Refresh the Evidence Store with `--output` so stdout is the metadata index. Load one full thread with `--from-snapshot` and `--thread`. For the Current Item, read that thread and the code, tests, and history that govern its Change Surface — not the entire PR diff. Load relevant resolved threads or general discussion only when the Current Item needs them.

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

Treat each eligible thread as a premise to validate, not an instruction. A thread becomes eligible when it is the Guided Current Item or Automatic selects it from the inventory. Perform a Critical Assessment before proposing, choosing, implementing, or drafting a response:

1. Read the complete thread, relevant PR change, and current governing behavior or contract.
2. Inspect callers, tests, and authoritative sources when they can materially confirm or challenge the premise. When origin or intent matters, trace change lineage with `git blame` and the introducing commit or pull request. Treat lineage as context, never a verdict; current requirements, contracts, and observable behavior govern.
3. Identify the premise as valid, partial, invalid, or uncertain. Keep conflicts between reliable sources explicit instead of choosing the source that agrees with the reviewer.
4. Stop when you can explain the premise, current reality, and effect of each relevant action without a material assumption. Use no confidence score.
5. Rank concrete actions by functional correctness and contracts; security, data integrity, and compatibility; architecture; maintainability and verification; relevant measurable performance; then convenience.

Code predating the PR is evidence of lineage, not automatic proof that feedback is out of scope. Determine whether the PR changed its contract, made the concern relevant, or depends on that code.

## 4. Build the inventory without violating mode boundaries

In Guided, collect only a metadata queue of active thread IDs, stable session-local `G#` labels, anchors, and conversation order. Never renumber or reuse a label during the session. Do not inspect, evaluate, classify, group, skip, defer, answer, delegate, or draft for queued items except the same-request sibling scan of the Current Item in section 5. Preserve order unless the user explicitly changes it. Recalculate membership after completed items and relevant drift without evaluating queued content; add new pre-cutoff threads immediately.

In Automatic, classify every active thread as a change request, question, already addressed, clarification requested, blocked or ambiguous, or non-actionable. Use the metadata index and load full threads from the Evidence Store one at a time, or delegate that classification when subagents are available. Do not ingest the snapshot. Order work by dependencies, risk, and ability to unlock other work. A thread is implementation-eligible only when evidence supports a change; it is response-eligible only when current published state supports a truthful reply.

One implementation may address multiple threads only when they are an accepted Same-Request Cluster or a demonstrated root cause, contract, dependency, or coherent shared solution justifies it. Similar wording, author, or file proximity is insufficient. Evaluate and reply to every included thread independently.

Delegated subagents are part of the current session, not External Changes. When subagents are available:

- **Guided**: after the user selects the Current Item's option, enqueue it as an Approved Resolution. Run at most one mutating Implementation Delegate for the In-Flight Resolution while the parent presents later Current Items. The parent still asks every question, writes the journal, and mutates GitHub. Do not delegate a no-code factual reply that only needs a Reply Draft. Never let a delegate inspect queued threads or propose options for an unselected item.
- **Automatic**: delegate disjoint write surfaces and large independent investigations, including inventory classification against the Evidence Store.

Give every delegate an explicit objective, allowed surface, constraints, and checks. Delegates may not change branches, create commits, push, mutate GitHub, own the journal, expand scope, or return full snapshots. They return affected files, Verification Evidence, and Reply Drafts. The primary agent integrates and verifies. Guided has one writer: never start another mutating delegate until the In-Flight Resolution reaches a safe terminal state. When subagents are unavailable, the primary agent does the same serial work inside the Working Set. Work produced independently by the user or another agent outside that contract remains External Change and follows section 7.

## 5. Resolve a Guided Current Item

When a thread becomes current:

1. Load its full thread from the Evidence Store and inspect applicable rules. Do not load the rest of the snapshot.
2. Perform its Critical Assessment. Scan the metadata index only for siblings that appear to ask for the same change to the same surface. Load and assess index matches in full; form a Same-Request Cluster only when they share premise, material context, Change Surface, and Resolution Options. Similar wording, author, or file proximity is insufficient.
3. Build one decision card containing only:
   - the complete original conversation in chronological order, each comment in its own Markdown code block using a fence longer than any backtick run in the literal body; for a cluster, show one labeled block sequence per member
   - one specific question prefixed by `G# · path:line`, falling back to `G# · path` when no line exists, or all member labels for a cluster; include only the Critical Assessment context needed to understand the scenario
   - one to three genuine, concrete Resolution Options, best-supported first, each with its functional effect and essential trade-off
   - for a cluster only, Session Controls to drop members or split
4. Every Resolution Option performs a useful action: implement a bounded change, refactor a justified surface, preserve code and answer with evidence, or request exact missing information. When evidence remains insufficient, show at least one potential solution with its unresolved assumption and an option that asks for the missing information. Offer no generic Defer option and never invent an alternative merely to oppose the recommendation.
5. Use a structured question only when it preserves this exact card; otherwise use a plain numbered choice. Accept a number, option name, or free-text alternative.
6. Choosing an option accepts the displayed cluster membership. Dropped or split threads return to the Guided Queue and may form a new cluster when one becomes current.

The selected option becomes an Approved Resolution and immediately releases the parent to open the next conversation-ordered Current Item. The Approved queue has no fixed limit. Selection authorizes local execution and verification, including ordinary reversible decisions inside its stated Change Surface; it does not authorize commits, push, or replies.

Apply the Critical Assessment to a free-text alternative before execution. Accept it without another question when it is coherent, safe, and within the stated surface. Restate it with its effect and trade-off when it materially expands that surface or conflicts with material evidence. Refuse an action with a clear security, data-loss, or proven contract-breaking risk and propose the closest safe action.

Drain Approved Resolutions in original order through one In-Flight Resolution. Before execution, revalidate its premise, evidence, and effect against the current worktree and completed results. Execute without another question when the conclusion remains valid. If it changed materially, return it as the next Current Item after the user's current question. The decision lane may read the live worktree when evidence is stable; wait only when an in-flight result is necessary to formulate truthful options. File or module overlap alone is not a dependency.

Allow the user to replace an Approved Resolution by `G#`, GitHub URL/node ID, or an unambiguous description. If a description matches multiple items, show labeled candidates and change nothing. A pending replacement keeps its queue position unless the user reprioritizes it. For an In-Flight replacement, stop at a safe boundary, record partial work, reuse what remains valid, and prioritize the replacement; never revert partial work automatically.

An ordinary blocker pauses only its resolution, lets independent approved work continue, and returns as the next Current Item at a safe transition. Interrupt a question only when new evidence invalidates its options, reveals a security or data-integrity risk, or establishes Harmful Drift that makes continuation unsafe.

After each resolution, save one exact Reply Draft per affected thread, filled from its Reply Shape; never copy a sibling body. At the next safe transition, show every newly verified result with its checks and drafts once, separately before the next decision card. A completed result does not interrupt a current question unless it meets the critical threshold. Do not publish during item processing, including a factual no-change reply. There is no Response Mode or per-reply approval.

When interaction pauses, continue draining already Approved Resolutions until another human choice is required. If the process itself stops, persist the exact pipeline state; same-session recovery reconciles partial work and resumes authorized resolutions without asking again.

Do not create commits during Guided item processing. The user or another agent may edit, stage, or commit at any time; refresh attribution and continue unless that activity creates Harmful Drift.

## 6. Resolve critically in Automatic

Apply the same Critical Assessment autonomously. Choose among implementing the request, implementing a better-supported action, preserving code and answering with evidence, or requesting exact missing information when that is a safe resolution.

Choose the best outcome within the feedback's demonstrated scope. Do not create speculative abstractions, incidental cleanup, or unrelated refactors. A larger solution wins only when evidence shows the smaller one would remain incorrect or architecturally degraded.

Automatic asks no ordinary questions and must be self-sustaining. Investigate further, consult another authoritative source, minimize the problem, and change technique after stalled attempts. If reliable evidence remains contradictory, change no code and publish no speculative reply for that thread. Isolate it and continue independent work. At the cutoff, publish the coherent verified subset and leave the exact uncertainty pending; withhold the whole push only when the subset itself is unsafe or incoherent.

Exceptional hard limits are unavailable credentials/permissions, destructive action without authority, an invalid signature created by Review Pilot, and Harmful Drift that cannot be integrated safely. Record exact evidence and suspend only the affected boundary; do not invent successful outcomes.

## 7. Coexist with parallel changes

Refresh the worktree, local PR refs, remote PR head, Evidence Store, and metadata index before each item, before commits, before cutoff, before push, and before every reply. Load a full thread only when it is current or an index-matched sibling. Treat all of the following as normal and non-blocking by themselves:

- external unstaged or staged changes
- commits created locally by the user or another agent
- commits created in other worktrees
- remote pushes and branch movement
- additional compatible changes to files Review Pilot also touches

Preserve external index and worktree state. Attribute Session Changes with the initial snapshot, journal, patches, and commit hashes. Never discard or overwrite external work merely to simplify attribution.

At final integration, include every compatible commit reachable from relevant local and remote PR branch histories. If histories diverge, preserve them through non-destructive integration, normally a merge, and never rebase, amend, drop, reset, or rewrite external commits. Reconcile Automatic's commits in its isolated worktree, then rerun affected checks. Do not wait for external actors to finish and do not treat their unsigned commits as a problem.

Only actual Harmful Drift blocks: an external change must revert, damage, invalidate, or make unsafe Review Pilot's prepared result. Do not silently restore the implementation or enter an edit war. Record the evidence and suspend the unsafe boundary.

## 8. Verify and repair blockers

Choose proportional checks from repository rules and risk. In Guided, each resolution runs the narrowest useful check that can catch its regression; after its pipeline drains, run justified shared or expensive checks once over the integrated result. Diagnose and correct failures caused by Session Changes. If two approved outcomes conflict, repair autonomously only when both functional decisions remain intact; otherwise return the conflict as a new Current Item. Require new evidence before repeating a failed strategy; after stalled attempts, change source, tool, or approach.

Record pre-existing or external failures as warnings and continue when independent evidence still verifies the resolution. If a failure persists and genuinely prevents verification or completion, diagnose it as a Blocking External Failure:

- Automatic repairs the minimum necessary cause autonomously, records it separately, and verifies it.
- Guided presents the diagnosis and repair as a new Resolution Option before editing outside the selected surface.

Never turn blocker repair into general repository cleanup.

## 9. Commit, sign, cut off, and push once

Automatic may create coherent local commits during review. Guided waits until every Approved Resolution is verified, blocked, or returned for a new human decision, then shows Session Changes, external changes, existing commits, outgoing history, and destination. Present a conditional Publication Plan — only options that would do real work:

1. **Create commits and publish** — only when Review Pilot would commit something: uncommitted Session Changes, or external uncommitted paths that intersect this session's resolution edit surfaces. It stages and commits that commit-eligible subset only, preserves unrelated external uncommitted state, integrates history, verifies, and performs the Final Push.
2. **Publish existing commits** — only when outgoing history exists. It validates commits already created by the user or another agent, integrates history, verifies, and performs the Final Push. It does not stage or commit leftover related uncommitted work; warn explicitly what stays out of the push.

Show both when both apply, one when only one applies, and none when neither applies. A merge or integration commit required only by divergent history does not by itself show Create commits; either selected path may create it during integration. Selecting a shown plan authorizes its full stated flow including one push, not the Thread Replies. Do not ask a redundant push confirmation. When no plan options apply, skip the Publication Plan, capture the Review Cutoff, verify the current remote head, skip an empty push, and proceed to Reply Publication Authorization.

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

Automatic may publish a verified safe subset when independent threads remain irreducibly blocked. Record exactly which items are pending. Guided performs the Final Push only after all Current Items and Approved Resolutions have settled and, when a Publication Plan was required, its selected plan is ready. When no plan was required, Guided still captures the Review Cutoff and verifies the remote head before reply authorization. Reply publication still requires Reply Publication Authorization.

## 10. Publish the response batch

Use `addPullRequestReviewThreadReply` only. Never call `resolveReviewThread`, before or after replying. Immediately before each mutation, refresh the complete thread and confirm its recorded parent comment remains published and the thread remains unresolved. If the parent comment was removed, skip its reply, report that removal to the user, preserve all implementation changes, and continue the Response Batch; this is not a blocker. Skip mutation if another participant resolved the thread.

In both modes, store exact drafts in the journal throughout the review. Publish none before the Final Push or, when there is no push, before the verified remote head. When there is no outgoing history, verify the current remote head and skip an empty push. Do not declare completion after commit or push alone.

After the push — or the current remote head when there is no push — is verified:

- **Automatic**: execute one Response Batch. Refresh and publish every response-eligible reply. No further approval.
- **Guided**: present Reply Publication Authorization — the count of eligible Reply Drafts, with optional exclusion. Authorizing it starts the Response Batch for the remaining drafts. Declining or leaving it unanswered is a pause, not completion; keep the journal. Excluded drafts remain pending. There is no per-reply approval and no required body review.

A Response Batch is one mutation per thread. GitHub has no first-class batch-reply mutation; multiple replies may be aliased in one GraphQL request. On partial or ambiguous failure, refresh each thread and retry only unpublished bodies.

Fill every Thread Reply from the Reply Shape of its disposition. Each slot is a fact about that thread; omit empty slots instead of padding. Never copy a sibling body. Open with the concrete verified outcome for this thread before tone.

| Disposition | Required slots |
| --- | --- |
| Change request implemented as asked | Direct published behavior that covers the request; exact surface; why it covers this thread; verification only if it adds confidence |
| Change request implemented as an alternative | The same slots, plus what was requested versus what shipped, and the evidence for the alternative |
| Question | Direct answer; evidence; surface only if needed |
| Clarification requested | Exact missing information; why it affects the resolution; one direct question |
| Already addressed | Direct: already true on the published head; where; why that satisfies this thread |
| Non-actionable or incorrect | Direct: not doing it, or the premise does not hold; evidence; no lecture |
| Partial or blocked | Only the limitation a reviewer can see; never internal safety state |

Use the thread's predominant language. Prefer 1–3 short sentences; list only for three or more changes, conditions, or checks. Voice is warm, clear, professional, and factual, with light playfulness. For English, apply ASD-STE100 STE-flavored when available; otherwise the same structural clarity. For Spanish, use that same structural contract. At most one emoji that fits the outcome and emotion and does not contradict the opening fact; any emoji is allowed when it fits. Omit or keep the emoji sober for decline, non-actionable, partial/blocked, and security or data-integrity outcomes. Do not flatter, thank, evaluate the reviewer, use vague status labels such as “Fixed,” chain emojis, or add ceremonial closings. See [assets/reply-examples.md](assets/reply-examples.md).

Publishing a selected clarification request completes that action for the current Resolution Session while leaving the thread open. Evaluate a later reviewer answer in a new Resolution Session.

Format bodies as GitHub Flavored Markdown. Pass the exact body as a GraphQL variable through JSON or another lossless API mechanism; never shell-interpolate Markdown. Verify stored bodies containing code, links, fences, or other sensitive formatting.

## 11. Pause, resume, and complete

On pause, suspension, or partial publication, persist the continuation point and keep the session journal, Evidence Store, and temporary worktree. On same-session resume, including a new conversation that reacquires an inactive lease:

1. reacquire/renew its lease
2. refresh Git, GitHub, worktree state, threads, commits, and published mutations
3. reconcile compatible external activity
4. revalidate decisions, checks, and drafts affected by drift
5. reconcile any partial In-Flight Resolution, preserving useful work
6. resume Approved Resolutions without repeating human authorization and continue from the first incomplete truthful transition

Do not retry a remote operation merely because the journal says it was pending; inspect the remote result first.

Report completion compactly with mode transitions, changes/commits, verification, Final Push result, replied threads, and exact pending or excluded items. Unanswered Reply Publication Authorization is a pause, not completion. A verified safe subset may complete with irreducible items explicitly pending. An unsafe boundary is suspended; interrupted remote mutation is partially published.

After verified completion, delete the journal and Evidence Store, release the lease, and remove the temporary Automatic worktree. Cleanup failure is a warning and does not retroactively fail the review. Never leave a durable summary for future sessions and never expose another session's private record.
