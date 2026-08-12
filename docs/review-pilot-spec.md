# Review Pilot functional specification

Review Pilot resolves active GitHub pull-request feedback with an explicit per-session authority policy. It supports guided decisions, autonomous local resolution, and autonomous end-to-end publication while keeping every GitHub response independent and evidence-based.

## Execution modes

- Guided (`guided`, recommended): evaluate every active thread with the user, one current item at a time, and preserve separate approvals for the evaluation, implementation, publication, and reply.
- Auto Review (`auto-local`): autonomously analyze, implement, and verify all eligible active threads; leave every change local.
- Auto Pilot (`auto-publish`): perform the complete local phase, cross the publication gate, then commit, push, and reply to eligible threads with idempotent recovery while leaving every thread open.

The mode is explicitly selected at startup and applies only to the current session. Human-facing names and common aliases are accepted. When absent, Review Pilot uses a structured selection question when available, otherwise a numbered list, with Guided first and recommended. Publication authority is never inferred or remembered. Authority may be reduced at any time; expanding from local to publication requires explicit authorization.

Guided solution proposals are structured choices rather than open-ended prompts. Genuine options are numbered, the recommendation appears first, and each option has a short name and one-sentence trade-off. A structured question tool is preferred; the fallback accepts an option number.

## Session flow

1. Select the execution mode and identify the PR.
2. Validate authentication, PR identity, branch position, and pre-existing changes.
3. Read full review threads and evidence from the repo, PR, official docs, and available trusted tools.
4. In automatic modes, build an internal inventory with dispositions, clusters, dependencies, and priority. In Guided, build only a metadata queue without evaluating queued comments.
5. In automatic modes, choose the strongest supported resolution and work through all eligible threads without approval gates.
6. Delegate only large independent workstreams under explicit contracts; the lead owns synthesis and publication.
7. Verify proportionally and correct failures caused by session changes.
8. Refresh remote state and incorporate eligible new threads or material drift.
9. In `auto-local`, stop with attributable local changes and verification evidence.
10. In `auto-publish`, cross the publication gate only after the complete local phase succeeds without an outstanding stop condition.
11. Draft an independent contextual reply for every addressed thread and leave every replied thread open. In Guided, handle a selected no-change reply immediately at the current item instead of deferring it to the final response work.

## Decision evidence

Technical decisions prefer repository contracts; current code, tests, history, and diff; complete PR conversations; official dependency documentation; trusted MCPs/connectors; and finally general engineering conventions. Reasoning and operational tooling remain internal. Conflicting authoritative evidence or insufficient proof for a material decision suspends automatic execution.

Repository rules use progressive disclosure. Review Pilot discovers root instruction files such as `REVIEW.md`, `AGENTS.md`, `CLAUDE.md`, and `CONTRIBUTING.md`, loads the minimum root policy needed, then loads nearer scoped instructions and referenced documents only when the current thread or Change Surface makes them applicable. Loaded rules are indexed and reused; the most specific applicable rule wins unless a genuine conflict requires suspension.

GitHub authentication is sandbox-aware. A failed sandbox probe may indicate that the isolated process cannot access host credentials, keychain state, or network. When supported, Review Pilot requests native escalation and repeats the same minimal read-only probe in the host-authenticated environment before declaring access unavailable. Escalation changes only execution environment, never mutation authority; tokens are never printed or copied. If direct `gh` succeeds while a helper subprocess fails, direct `gh` or the matching authenticated environment is used.

## Autonomy boundaries

Automatic modes stop for reviewer or contract conflicts, destructive operations, unsafe branch state, work outside active-thread authority, unclear high-impact changes, insufficient verification, any external or pre-existing verification failure, unavailable permissions, material remote drift, unsafe attribution of local changes, or lack of evidence-backed progress.

A stop condition is internal and never appears in PR comments. The user receives the relevant evidence and concrete choices, then the session resumes from the suspended point after the condition is resolved.

## Local-change safety

Review Pilot snapshots the initial worktree and distinguishes session changes from pre-existing changes. It may continue when attribution is certain, including exact hunk separation, but never stages unrelated work. It never automatically switches branches, stashes, rebases, merges, resets, amends, discards changes, or force-pushes.

## Clustering and delegation

Clusters are internal analysis and implementation units justified by a shared cause, coherent solution, dependency, or conflict. They never replace thread-specific replies. Automatic modes do not require cluster approval. Guided does not classify or cluster queued threads in the background: it analyzes a thread only when it becomes current and combines previously presented threads only when the user explicitly asks.

In automatic modes, subagents may investigate distinct areas or edit disjoint surfaces under Workstream Contracts. In Guided, they may work only on the approved Current Item and cannot inspect queued comments. They cannot commit, push, change branches, mutate GitHub, or expand scope. The Resolution Lead reviews the combined diff and owns integrated verification and all remote actions.

## Verification and convergence

Checks are proportional to repository guidance and change risk. Session-caused failures are diagnosed and repaired autonomously. An unchanged failed strategy is not repeated without new evidence; stalled work changes approach and eventually suspends when no supported route remains. Any external or pre-existing failure suspends automatic execution and is not repaired under incidental authority.

## Publication gate

`auto-publish` completes implementation and verification for all implementation-eligible threads before any remote mutation. With no outstanding stop condition, it crosses an atomic gate: stage only attributable session changes, create coherent new commits, push normally to the PR head, then reply to eligible threads. When no Session Changes are needed, it verifies the current PR head and proceeds without an empty commit. It never resolves review threads.

The gate prevents intentionally starting a partial publication; Git and GitHub mutations themselves are not transactional. Partial publication requires idempotent recovery and exact reporting. A pre-gate stop requires a new explicit decision. Ambiguous mutation failures are refreshed before retry to prevent duplicate commits or replies.

Eligibility is phase-specific: implementation eligibility requires an authorized supported change; response eligibility requires enough published evidence for a truthful independent reply.

## Thread outcomes

Change requests receive published changes; questions receive evidence-backed answers; already-addressed or non-actionable threads receive concise explanations. Partial or ambiguous threads stay open. Internal stop conditions are never disclosed or replied to. Every response stands alone, uses the thread's language, and omits clusters, tools, agents, and internal reasoning.

Auto Pilot cannot complete at commit or push. After verifying the pushed head, it refreshes the inventory and executes the mandatory Response Phase for every response-eligible thread without calling `resolveReviewThread`. A failed or skipped response phase suspends the session or leaves it partially published; a zero reply count requires an eligibility-based explanation.

Responses prefer a compact paragraph of two to five sentences, with a short list or code block when that improves technical clarity. Their tone is friendly, neutral, professional, and factual, with no flattery, praise, thanks, reviewer evaluation, ceremonial opening, or unnecessary closing. They open with the direct answer or concrete behavior instead of labels such as “Updated:”, identify exact files, symbols, routes, contracts, or observable effects when useful, explain why the result addresses the request, and cite the exact relevant verification when it adds confidence. Vague claims such as “this was updated” or “the issue is fixed” are not sufficient.

Every response body is valid GitHub Flavored Markdown. Identifiers and short code use backticks, multiline code uses a fenced block with a language tag, URLs use descriptive Markdown links, and lists or emphasis are used only when they improve scanning. The final Markdown body is passed losslessly as a GraphQL variable rather than interpolated into a shell command, and Markdown-sensitive bodies are verified after publication.

In Guided, Review Pilot does not automatically evaluate, classify, group, skip, or advance queued comments. Each thread is analyzed only when it becomes the Current Item; the user sees its evidence and options and selects one before implementation, verification, or reply drafting. A selected option with Session Changes then produces a Thread Reply draft after implementation and verification, including concrete detail about what changed, why it addresses the request, and relevant verification. The draft is shown even while changes are local, but it cannot claim publication and is not posted without separate response authorization.

When the user selects a no-code-change option, Review Pilot verifies that the current published PR state supports a factual reply, immediately drafts the Thread Reply, and presents its exact Markdown text for approval. An approved draft is refreshed against the live thread and published immediately; it is not queued for the end of the review or a session-wide Response Mode. Draft revision and reply publication remain distinct decisions, and the replied thread remains open.

## Traceability and completion

The session internally tracks dispositions, evidence, files, checks, commits, and replies without writing an audit artifact into the reviewed repo or PR. User-facing completion is compact and mode-specific. A session is complete only when each active thread has been responded to or explicitly deferred; replied threads remain open for reviewer assessment. An outstanding stop condition suspends the session; a remote phase interrupted after a successful mutation is partially published.
