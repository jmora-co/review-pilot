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
The only Active Thread presented for a human decision in Guided mode. Other queued threads remain unevaluated until they become current.
_Avoid_: Full inventory, review dashboard

**Guided Queue**:
The conversation-ordered, metadata-only list of Active Threads waiting to become the Current Item. Membership does not imply classification, priority, or a proposed answer.
_Avoid_: Background triage, automatic evaluation

**Execution Mode**:
The current authority policy of a Resolution Session. Guided (`guided`) requires a human Resolution Option for each Current Item; Automatic (`automatic`) authorizes self-directed end-to-end resolution, one final push, and independent replies. A session may change mode without becoming a new session.
_Avoid_: Auto Review, Auto Pilot, auto-local, auto-publish, remembered preference

**Resolution Option**:
A genuine way to address the Current Item, stated with its functional effect and meaningful trade-off. Selecting it authorizes local implementation and verification, but not publication in Guided mode.
_Avoid_: Artificial alternative, exhaustive design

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
The private, ephemeral record owned by one Resolution Session that preserves its progress, decisions, evidence, commits, checks, and exact reply drafts across pauses. It is never inherited or read by another session and is deleted after verified completion.
_Avoid_: Shared review history, audit log, repository artifact

**Session Lease**:
An opaque ownership marker that prevents concurrent Review Pilot mutation of the same pull request in the same worktree without exposing the owning session's Resolution Journal.
_Avoid_: Shared journal, review summary

**Review Cutoff**:
The final stable inventory captured immediately before the session's only push. Threads created after it belong to a new Resolution Session and cannot cause another push in the current one.
_Avoid_: Initial inventory, moving finish line

**Published Change**:
A change reachable from the pull request's remote head and therefore inspectable by its participants.
_Avoid_: Local fix, committed change

**Publication Plan**:
The Guided choice made at the end of review: Review Pilot either creates any needed commits and pushes, or validates and pushes commits that already exist. Either choice authorizes one final push.
_Avoid_: Response Mode, per-comment push

**Final Push**:
The single push performed by Review Pilot after the Review Cutoff and integrated verification. It preserves and publishes the complete non-destructive branch history, including compatible external commits.
_Avoid_: Incremental push, session-only push

**Thread Reply**:
An independent Markdown response explaining the verified outcome of one Active Thread. Publishing it never resolves the thread.
_Avoid_: Thread resolution, collective response

**Reply Approval**:
Guided authorization to publish the exact Markdown of one Thread Reply. Automatic reply authority comes from the current Execution Mode.
_Avoid_: Blanket response mode, implementation approval

**Response Style**:
The required voice of every Thread Reply: compact, specific, friendly, neutral, professional, and factual, with meaningful Markdown and no praise, ceremony, or internal-process narration.
_Avoid_: Great catch, Updated, Fixed, let me know what you think

**Signing Outcome**:
The verified result of attempting to sign a commit created by Review Pilot: signed, unavailable, or invalid. Unavailable signing produces a warning and an unsigned commit; an invalid Review Pilot signature suspends publication.
_Avoid_: External commit policy, assumed signature

**Auth Environment Mismatch**:
A condition where an isolated process cannot access GitHub authentication or network state available to the user's host environment. It requires a narrow host-environment probe before access is declared unavailable and never expands mutation authority.
_Avoid_: Invalid token without host verification, authentication bypass
