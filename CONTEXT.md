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
The sole Guided decision currently presented to the user: one Active Thread, or a Same-Request Cluster the user may accept instead of splitting. It remains human-owned until a Resolution Option is selected; cluster Session Controls may change its membership without resolving a thread.
_Avoid_: Full inventory, review dashboard

**Guided Queue**:
The conversation-ordered, metadata-only list of Active Threads waiting to become the Current Item. Membership does not imply classification, priority, or a proposed answer. Guided may inspect queued threads only after one is current, and only to find same-request siblings of that item.
_Avoid_: Background triage, automatic evaluation, full-queue grouping

**Guided Pipeline**:
Guided's fixed pacing model: one human Current Item at a time while previously Approved Resolutions execute serially in the background. It changes execution timing, never Guided authority or the two-mode model.
_Avoid_: Third mode, parallel Guided fan-out, automatic decision

**Guided Label**:
A session-stable `G#` identifier assigned to one Active Thread and never renumbered or reused. A thread may also be identified by its GitHub URL, node ID, or an unambiguous description.
_Avoid_: Queue position, cluster ID

**Approved Resolution**:
A Guided Resolution Option selected by the user and authorized for local implementation and verification. Approved Resolutions form an unbounded, conversation-ordered execution queue and remain replaceable until verified.
_Avoid_: Automatic decision, published change, completed item

**In-Flight Resolution**:
The sole Approved Resolution currently being implemented or verified. A changed decision supersedes it at a safe boundary; Review Pilot preserves and reconciles useful work instead of reverting it automatically.
_Avoid_: Current Item, parallel implementation

**Same-Request Cluster**:
Active Threads whose Critical Assessments establish the same premise, context, Change Surface, and Resolution Options, offered as one Guided decision unit after a thread is current. Guided presents its Resolution Options in the same turn as controls to drop members or split the cluster; choosing an option accepts the current membership.
_Avoid_: Similarity grouping, comment batch, related-by-file, pre-built inventory grouping

**Execution Mode**:
The current authority policy of a Resolution Session. Guided (`guided`) requires a human Resolution Option for each Current Item; Automatic (`automatic`) authorizes self-directed end-to-end resolution, one final push, and independent replies. A session may change mode without becoming a new session.
_Avoid_: Auto Review, Auto Pilot, auto-local, auto-publish, remembered preference

**Resolution Option**:
A genuine, concrete action that addresses the Current Item, stated with its functional effect and meaningful trade-off. It may change or preserve code, refactor a bounded surface, answer with evidence, or request specific missing information; selecting it authorizes local execution and verification, but not publication in Guided mode.
_Avoid_: Artificial alternative, passive defer, exhaustive design, session control

**Session Control**:
A Guided choice that changes Same-Request Cluster membership rather than resolving its threads. Drop-from-cluster and split-cluster appear in the same turn as Resolution Options.
_Avoid_: Resolution Option, extra membership turn

**Critical Assessment**:
An evidence-backed determination of how an Active Thread's premise fits the current pull request, governing behavior or contracts, and relevant change lineage. It identifies a valid, partial, invalid, or uncertain premise and retains only the decisive context needed to choose an action.
_Avoid_: Reviewer agreement, confidence score, history as verdict

**Critical Resolution**:
The best-supported action for an Active Thread after its Critical Assessment. It may implement the request differently, preserve code and answer with evidence, or request missing information.
_Avoid_: Literal compliance, quickest fix

**Thread Disposition**:
The evidence-backed classification of an Active Thread as a change request, question, already addressed, clarification requested, blocked or ambiguous, or non-actionable. Automatic assigns dispositions internally; Guided does so only for the Current Item with the user.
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
The private, ephemeral record owned by one Resolution Session that preserves stable Guided Labels, pipeline state, decisions, minimum evidence, commits, checks, and exact reply drafts across pauses. A new conversation may continue the same paused session by reacquiring its inactive lease; it is never adopted while another session holds the lease and is never used for a different PR or worktree. It is deleted after verified completion.
_Avoid_: Shared review history, audit log, repository artifact, full thread dump

**Session Lease**:
An opaque ownership marker that prevents concurrent Review Pilot mutation of the same pull request in the same worktree without exposing the owning session's Resolution Journal. An inactive lease for that PR and worktree may be reacquired to continue the paused session.
_Avoid_: Shared journal, review summary

**Evidence Store**:
The session-private snapshot of fetched review threads, written beside the Resolution Journal. It holds full conversations so the primary agent does not ingest them. It is not the journal and is deleted with it.
_Avoid_: Chat dump, journal copy, repository artifact

**Working Set**:
The only review evidence the primary agent may keep in conversation: the Resolution Journal, metadata for the Guided Pipeline, the Current Item's full thread, and same-request sibling candidates loaded after an index match. Selected and completed thread bodies, prior tool dumps, and the Evidence Store as a whole are outside it.
_Avoid_: Full review transcript, snapshot paste

**Implementation Delegate**:
A disposable subagent that implements and verifies the In-Flight Resolution when subagents are available. It cannot inspect the Guided Queue, mutate GitHub, commit, push, own the journal, or run beside another mutating delegate in Guided. When subagents are unavailable, the primary agent does this work.
_Avoid_: Briefing worker, concurrent writer, External Change

**Review Cutoff**:
The final stable inventory captured immediately before the session's only push. Threads created after it belong to a new Resolution Session and cannot cause another push in the current one.
_Avoid_: Initial inventory, moving finish line

**Published Change**:
A change reachable from the pull request's remote head and therefore inspectable by its participants.
_Avoid_: Local fix, committed change

**Publication Plan**:
The Guided authorization at the end of review for commit and push work that still needs doing. It offers Create commits and/or Publish existing only when each would do real work (0, 1, or 2 choices). Selecting a choice authorizes that path's Final Push, not the Thread Replies. When neither applies, there is no plan menu: after Review Cutoff and remote-head verification, Guided goes to Reply Publication Authorization.
_Avoid_: Always-two-option menu, empty push confirmation, Response Mode, per-comment push, silent reply publication

**Final Push**:
The single push performed by Review Pilot after the Review Cutoff and integrated verification. It preserves and publishes the complete non-destructive branch history, including compatible external commits.
_Avoid_: Incremental push, session-only push

**Thread Reply**:
An independent Markdown response explaining the verified outcome of one Active Thread, filled from that thread's Reply Shape. Publishing it never resolves the thread.
_Avoid_: Thread resolution, collective response

**Reply Draft**:
The exact unpublished Thread Reply Markdown for one Active Thread. Review Pilot completes its Reply Shape and checks its Response Style before storing it. Guided shows newly verified drafts together at the next safe transition, separately from its next Current Item, and never repeats drafts already shown.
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
The required voice of every Thread Reply in the thread's predominant language. The opening sentence states the concrete verified outcome — what changed or the direct answer, and where when needed — before any warmth or playfulness. Prefer 1–3 short sentences; use a list only for three or more changes, conditions, or checks. Use active voice, one idea per sentence, and one consistent term per concept. Preserve necessary code identifiers and domain terms exactly, and define an uncommon term only when the reviewer needs it to understand the outcome. A sentence normally has at most 25 words, but precision takes priority when splitting would change or obscure its meaning. Simplification preserves uncertainty, current relevance, conditions, and scope; it never increases certainty or adds an unsupported cause. Replies do not use semicolons. For English, apply ASD-STE100 in STE-flavored mode when that skill is available; otherwise apply the same structural clarity rules. For Spanish, apply that same structural contract without claiming STE compliance. The voice is warm, clear, professional, and factual, with light playfulness and meaningful GitHub Flavored Markdown. Include at most one emoji that fits the outcome and emotion and does not contradict the opening fact; any emoji is allowed when it fits. Omit the emoji or keep it sober for decline, non-actionable, partial/blocked, and security or data-integrity outcomes. No praise, thanks, ceremony, vague status labels, emoji chains, or internal-process narration. Voice never replaces a Reply Shape.
_Avoid_: Great catch, Updated, Fixed, let me know what you think, emoji chains, flattery

**Signing Outcome**:
The verified result of attempting to sign a commit created by Review Pilot: signed, unavailable, or invalid. Unavailable signing produces a warning and an unsigned commit; an invalid Review Pilot signature suspends publication.
_Avoid_: External commit policy, assumed signature

**Auth Environment Mismatch**:
A condition where an isolated process cannot access GitHub authentication or network state available to the user's host environment. It requires a narrow host-environment probe before access is declared unavailable and never expands mutation authority.
_Avoid_: Invalid token without host verification, authentication bypass
