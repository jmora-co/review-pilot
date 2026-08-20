# Review Pilot

This context defines the language of Review Pilot, the skill that evaluates and addresses active pull-request feedback while preserving the intent and ownership of every thread.

## Language

**Resolution Session**:
A resumable review of the Active Threads of one pull request under one current Execution Mode. A new session starts without inheriting the decisions or private record of any previous session.
_Avoid_: Review run, batch

**Active Thread**:
A pull-request review conversation that GitHub still reports as unresolved, including its complete conversation and code context.
_Avoid_: Comment, pending comment

**Current Item**:
The Guided decision unit: one Active Thread, or a Same-Request Cluster the user has accepted instead of splitting. Other queued threads remain unevaluated until they become current, except for a same-request sibling scan of the originating thread.
_Avoid_: Full inventory, review dashboard

**Guided Queue**:
The conversation-ordered, metadata-only list of Active Threads waiting to become the Current Item. Membership does not imply classification, priority, or a proposed answer. Guided may inspect queued threads only after one is current, and only to find same-request siblings of that item.
_Avoid_: Background triage, automatic evaluation, full-queue grouping

**Same-Request Cluster**:
Active Threads that ask for the same change to the same surface, offered as one Guided decision unit after a thread is current. Guided presents its Resolution Options in the same turn as session controls to drop members or split the cluster; choosing a technical option accepts the current membership. Dropped or split threads return to the Guided Queue and may form a new cluster when one of them becomes current.
_Avoid_: Similarity grouping, comment batch, related-by-file, pre-built inventory grouping

**Execution Mode**:
The current authority policy of a Resolution Session. Guided (`guided`) requires a human Resolution Option for each Current Item; Automatic (`automatic`) authorizes self-directed end-to-end resolution, one final push, and independent replies. A session may change mode without becoming a new session.
_Avoid_: Auto Review, Auto Pilot, auto-local, auto-publish, remembered preference

**Resolution Option**:
A genuine way to address the Current Item, stated with its functional effect and meaningful trade-off. Selecting it authorizes local implementation and verification for that item — one thread or every member of an accepted Same-Request Cluster — but not publication in Guided mode.
_Avoid_: Artificial alternative, exhaustive design, session control

**Session Control**:
A Guided choice that changes queue membership or pacing rather than the technical resolution. Defer, drop-from-cluster, and split-cluster appear in the same turn as Resolution Options and are not technical alternatives.
_Avoid_: Resolution Option, extra membership turn

**Critical Resolution**:
The best-supported outcome for an Active Thread after challenging the feedback against product behavior, contracts, architecture, evidence, and proportional scope. It may implement the request differently, answer without code, or reject an unsupported premise.
_Avoid_: Literal compliance, quickest fix

**Thread Disposition**:
The evidence-backed classification of an Active Thread as a change request, question, already addressed, blocked or ambiguous, or non-actionable. Automatic assigns dispositions internally; Guided does so only for the Current Item with the user.
_Avoid_: Reviewer priority, queued guess

**Shared Resolution**:
One coherent implementation that addresses multiple independently evaluated Active Threads because they share a demonstrated cause, dependency, or contract. It never replaces an independent disposition or reply for each thread.
_Avoid_: Comment batch, similarity grouping

**Context Evidence**:
Information from repository rules, code, tests, history, diff, conversation, and authoritative sources that supports or challenges a proposed resolution.
_Avoid_: Reviewer assertion, intuition

**Change Surface**:
The modules, behavior, contracts, and checks materially affected by a resolution.
_Avoid_: Changed lines, unrestricted scope

**Session Change**:
A modification or commit created by Review Pilot during a Resolution Session and attributable to its resolutions or necessary verification work.
_Avoid_: Any working-tree change, external change

**External Change**:
An edit, staged change, commit, or push produced outside the Resolution Session. Its mere presence never suspends the session and it may coexist with or become part of the final branch history.
_Avoid_: Conflict, blocker, session change

**Harmful Drift**:
An External Change that reverts, damages, or invalidates a Session Change or makes the intended integrated result unsafe. Ordinary concurrent activity is not Harmful Drift.
_Avoid_: Any new commit, dirty worktree, remote movement

**Incidental Finding**:
A defect or opportunity discovered during a Resolution Session that no Active Thread requests and that is not required to unblock the review.
_Avoid_: Bonus fix, necessary repair

**Verification Evidence**:
The proportional checks and observable results that distinguish a correct resolution from a convenient implementation.
_Avoid_: Confidence statement, test count alone

**Blocking External Failure**:
An externally caused or pre-existing failure that prevents Review Pilot from obtaining sufficient Verification Evidence or completing the review. It authorizes only the minimum repair needed to unblock Automatic; Guided requires a new Resolution Option.
_Avoid_: Any unrelated failure, cleanup opportunity

**Resolution Journal**:
The private, ephemeral record owned by one Resolution Session that preserves its progress, decisions, minimum evidence, commits, checks, and exact reply drafts across pauses. A new conversation may continue the same paused session by reacquiring its inactive lease; it is never adopted while another session holds the lease and is never used for a different PR or worktree. It is deleted after verified completion.
_Avoid_: Shared review history, audit log, repository artifact, full thread dump

**Session Lease**:
An opaque ownership marker that prevents concurrent Review Pilot mutation of the same pull request in the same worktree without exposing the owning session's Resolution Journal. An inactive lease for that PR and worktree may be reacquired to continue the paused session.
_Avoid_: Shared journal, review summary

**Evidence Store**:
The session-private snapshot of fetched review threads, written beside the Resolution Journal. It holds full conversations so the primary agent does not ingest them. It is not the journal and is deleted with it.
_Avoid_: Chat dump, journal copy, repository artifact

**Working Set**:
The only review evidence the primary agent may keep in conversation: the Resolution Journal, the metadata thread index, the Current Item's full thread, and same-request sibling candidates loaded after an index match. Completed bodies, prior tool dumps, and the Evidence Store as a whole are outside it.
_Avoid_: Full review transcript, snapshot paste

**Implementation Delegate**:
A disposable subagent that implements and verifies a selected Current Item when subagents are available. It cannot inspect the Guided Queue, mutate GitHub, commit, push, or own the journal. When subagents are unavailable, the primary agent does this work.
_Avoid_: Briefing worker, parallel Guided fan-out, External Change

**Review Cutoff**:
The final stable inventory captured immediately before the session's only push. Threads created after it belong to a new Resolution Session and cannot cause another push in the current one.
_Avoid_: Initial inventory, moving finish line

**Published Change**:
A change reachable from the pull request's remote head and therefore inspectable by its participants.
_Avoid_: Local fix, committed change

**Publication Plan**:
The Guided choice made at the end of review: Review Pilot either creates any needed commits and publishes, or validates existing commits and publishes. Either choice authorizes one final push, not the Thread Replies.
_Avoid_: Response Mode, per-comment push, silent reply publication

**Final Push**:
The single push performed by Review Pilot after the Review Cutoff and integrated verification. It preserves and publishes the complete non-destructive branch history, including compatible external commits.
_Avoid_: Incremental push, session-only push

**Thread Reply**:
An independent Markdown response explaining the verified outcome of one Active Thread, filled from that thread's Reply Shape. Publishing it never resolves the thread.
_Avoid_: Thread resolution, collective response

**Reply Draft**:
The exact unpublished Thread Reply Markdown for one Active Thread. In Guided it is shown after verification, then a visual break introduces the next Current Item as the only question of that turn. It does not require approval; rewrite happens only if the user interrupts. Earlier drafts stay in the Resolution Journal and are not re-pasted.
_Avoid_: Reply approval, publication, thread resolution

**Reply Shape**:
The required slot structure of a Thread Reply for one Thread Disposition. Each slot is a fact about that thread, not a canned sentence; an empty slot is omitted rather than padded. A change request that was not implemented literally adds slots for what was requested, what shipped, and the evidence for that choice.
_Avoid_: Generic status reply, copied sibling body, Fixed, praise

**Reply Publication Authorization**:
The Guided confirmation after the verified Final Push, or after the current remote head when there is no push. It shows how many eligible Thread Reply drafts will be published and may let the user exclude some; authorizing it starts the Response Batch. Declining or leaving it unanswered does not complete the session; the session stays at this authorization with its Resolution Journal intact. Excluded drafts remain pending.
_Avoid_: Per-reply approval, body-by-body review, pre-push reply preview

**Response Batch**:
The post-push publication phase that refreshes and publishes every authorized eligible Thread Reply. Automatic starts it after the Final Push is verified. Guided starts it only after Reply Publication Authorization. It never resolves threads.
_Avoid_: Per-reply approval, immediate reply, thread resolution

**Response Style**:
The required voice of every Thread Reply: compact, specific, friendly, neutral, professional, and factual, with meaningful Markdown and no praise, ceremony, or internal-process narration. Voice never replaces a Reply Shape.
_Avoid_: Great catch, Updated, Fixed, let me know what you think

**Signing Outcome**:
The verified result of attempting to sign a commit created by Review Pilot: signed, unavailable, or invalid. Unavailable signing produces a warning and an unsigned commit; an invalid Review Pilot signature suspends publication.
_Avoid_: External commit policy, assumed signature

**Auth Environment Mismatch**:
A condition where an isolated process cannot access GitHub authentication or network state available to the user's host environment. It requires a narrow host-environment probe before access is declared unavailable and never expands mutation authority.
_Avoid_: Invalid token without host verification, authentication bypass
