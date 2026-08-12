---
name: review-pilot
description: Analyze and resolve active GitHub pull-request review threads in guided, autonomous local, or autonomous publication mode, with evidence-backed decisions, proportional verification, optional subagent workstreams, and independent contextual replies. Use when the user asks to review, address, fix, or resolve PR comments or active review threads.
---

# Review Pilot

Resolve active PR feedback end to end. The user chooses how much authority to grant at the start; automatic modes make ordinary technical decisions without human intervention and pause only at explicit safety boundaries.

## Operating rules

- Ask only for information that cannot be inferred safely.
- Keep the full inventory internal. Present only the current item in `guided` mode.
- Read broadly for context; change code only on behalf of active, unresolved threads.
- Preserve pre-existing local changes and attribute every session change.
- Never expose clusters, subagents, tools, internal evidence logs, or autonomy stop conditions in PR replies.
- Continue automatically after each decision. Do not ask ceremonial questions.
- Do not weaken types, checks, or coverage merely to make verification pass.

Read [references/github-operations.md](references/github-operations.md) before querying or mutating GitHub review threads.

## 1. Select the execution mode

Recognize both the human-facing names and their canonical identifiers:

1. **Guided** (`guided`, recommended): present every active thread one at a time and preserve separate human approval for its evaluation, code changes, commit, push, and reply.
2. **Auto Review** (`auto-local`): autonomously analyze, implement, and verify every eligible active thread. Do not commit, push, or reply.
3. **Auto Pilot** (`auto-publish`): do everything in Auto Review, cross the all-local publication gate, then commit and push session changes and independently reply to eligible threads. Leave every thread open.

Use a structured user-question tool such as `AskUserQuestion` when available. Present the three choices above as selectable options with Guided first and recommended. If no structured question tool is available, show the same numbered list and ask the user to reply with the number or name. Do not require the user to remember canonical identifiers.

Use a mode explicitly named in the prompt without asking again. Treat “auto review,” “auto-review,” and `auto-local` as Auto Review; treat “auto pilot,” “autopilot,” “auto-pilot,” and `auto-publish` as Auto Pilot. Otherwise ask once before expensive analysis or mutation.

An automatic mode is opt-in for the current session only. Never infer `auto-publish` from ambiguous language or remember it across sessions. The user may reduce authority at any time. Moving from `auto-local` to `auto-publish` requires explicit authorization.

## 2. Establish the PR target

1. Use a supplied PR URL, number, or branch. Otherwise infer the PR from the current branch.
2. If inference fails or is ambiguous, ask one short question for the PR or branch.
3. Check GitHub authentication, repository identity, PR head branch, current branch, HEAD, and working-tree status. Follow the sandbox-aware authentication procedure below before concluding that GitHub access is unavailable.
4. Permit read-only analysis from another branch, but require the PR head branch before editing. In an automatic mode, a mismatch is an autonomy stop condition; ask the user to switch or explicitly authorize the exact safe action.
5. Record pre-existing changes before editing. Never include them in a session commit.
6. Continue when pre-existing and session changes can be separated safely, including by exact hunks. Pause when attribution is uncertain.
7. Never switch branches, stash, merge, rebase, reset, amend, discard changes, or force-push automatically.

## 3. Collect full-fidelity context

Use `scripts/fetch_review_threads.py` when `gh` is available. Accept an alternative GitHub connector only when it exposes the complete conversation plus `isResolved`, `isOutdated`, file, line, and thread/node IDs.

Collect PR metadata and diff; every unresolved thread, including outdated threads; useful resolved threads and general discussion; repository instructions; relevant code, tests, and history.

Never treat a flat comment list as equivalent to review threads. Never treat `outdated` as `resolved`.

Discover repository rules progressively:

1. At startup, list candidate root instruction files without loading all documentation. Prefer `REVIEW.md`, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, and equivalent files explicitly identified by the repository.
2. Read the small root instruction set needed to establish review policy and instruction precedence. Do not recursively preload referenced documents.
3. When a thread or Change Surface selects files, search their ancestor directories for nearer instruction files and load only those applicable to the current work.
4. Follow links from an instruction file only when the referenced material governs the current thread, language, module, or check.
5. Maintain an internal index of loaded instruction files and their scope; reuse it instead of rereading unchanged content.
6. Apply the most specific applicable instruction when scoped rules differ. Pause on a genuine conflict that precedence cannot resolve.

This is progressive disclosure, not optional discovery: applicable project review and implementation rules must be loaded before deciding, editing, verifying, or replying about their scoped files.

Ground technical decisions in this order:

1. repository instructions and verifiable contracts
2. current code, tests, history, and PR diff
3. complete thread and PR conversation
4. official dependency documentation
5. trustworthy MCPs, connectors, and technical sources
6. general engineering conventions

Keep evidence and alternatives internal. If authoritative sources conflict or evidence is insufficient for a material decision, pause under an autonomy stop condition.

### Sandbox-aware GitHub authentication

Some agent sandboxes cannot see the user's GitHub CLI config, keychain, socket, environment, or network even when `gh` is authenticated in the host session.

1. Run a minimal read-only probe in the current environment, preferably `gh auth status` followed by a read-only command such as `gh repo view` or `gh api user` when needed.
2. Treat missing config/keychain access, sandbox network errors, or authentication that is known to work in the user's host shell as a possible **Auth Environment Mismatch**, not proof that credentials are invalid.
3. When the runtime supports permission escalation, request it through the native approval mechanism and rerun the same minimal read-only probe outside the sandbox. Explain that this only lets `gh` use the user's existing authenticated host environment.
4. If a helper subprocess reports invalid authentication but direct `gh` succeeds in the authenticated environment, bypass the helper for GitHub calls or run it in that same environment. Do not ask the user to log in again.
5. Conclude that authentication is unavailable only when the host-environment probe also fails. Then show the exact failure and ask the user to repair access.

Never print or copy tokens. Running outside the sandbox does not grant new action authority: mutations still require the selected Execution Mode or the applicable Guided approval. Escalate the narrowest command possible, preserve the command's read/write intent, and never use escalation to bypass a denied GitHub operation.

## 4. Build the internal inventory

In automatic modes, classify every active thread as a change request, question, already addressed, blocked or ambiguous, or non-actionable.

In Guided, build only a metadata queue of active thread IDs, anchors, and conversation order at startup. Do not evaluate, classify, group, skip, defer, answer, or otherwise advance any queued thread in the background. When a thread becomes the Current Item, inspect its full context, present its intent, evidence, and options, and wait for the user's selection before implementation, verification, or reply drafting. Do not form Guided clusters from queued threads; combine items only after the user has seen the relevant threads and explicitly asks to handle them together.

Group change requests only when they share a demonstrated root cause, coherent shared change, dependency, or contradiction. File proximity, reviewer identity, or similar wording is not enough. Every GitHub reply must remain independently understandable.

In automatic modes, order the inventory by dependencies, risk, and ability to unlock other work. In Guided, preserve conversation order unless the user explicitly requests a different order or asks to combine already presented items. Recalculate the queue after every completed item and after relevant remote drift without evaluating queued Guided items.

Determine eligibility per phase:

- **implementation-eligible**: an active thread authorizes a supported code or documentation change that is not blocked or deferred
- **response-eligible**: the current published PR state provides enough evidence for an independent, truthful reply

A thread may be response-eligible without requiring implementation. Local-only changes never make a thread response-eligible for a claim that the PR was updated.

In automatic modes, choose and execute the best-supported resolution without presenting options.

In Guided, present the current independent thread or cluster as a human-friendly decision:

1. State the reviewer's intent and the relevant evidence briefly.
2. Offer only genuine Resolution Options in a numbered list. Put the recommended option first and label it **Recommended**.
3. Give each option a short name plus one sentence covering its essential change and trade-off.
4. Include “no code change” only when a factual reply can fully address the thread.
5. Use a structured user-question tool when available; otherwise ask the user to reply with the option number. Do not require a prose response.

After selection:

- If the option requires changes, implement and verify it. If iteration changes the solution, keep the selected option current rather than restarting the decision unnecessarily.
- If the option requires no code or documentation change, verify the factual basis against the current published PR state, then move immediately to the per-thread Guided reply flow in section 10. Do not wait for other items or for the end-of-session Response Phase.

## 5. Autonomy stop conditions

In `auto-local` and `auto-publish`, pause and ask for one focused human decision when any of these occurs:

- conflicting reviewer intent or conflict with a verifiable repository contract
- destructive history/worktree action or an unsafe branch operation would be required
- work outside the authority created by active threads would be required
- a migration, secret, permission, infrastructure change, or public-contract change is not clearly required by the feedback
- verification evidence is insufficient
- any external or pre-existing verification failure is observed
- authentication or permissions are unavailable
- session drift materially changes intent, evidence, cluster membership, branch safety, or change surface
- pre-existing and session changes cannot be attributed safely
- repeated attempts no longer produce evidence-backed progress

This is internal operating state. Do not post it to the PR. Show the user the relevant evidence and concrete choices. They may authorize the exact action, choose an alternative, change scope or mode, defer the affected thread, or repair access. Resume automatically after the condition is resolved.

Ordinary technical choices, coherent internal auxiliary changes, and selection among supported implementations are not stop conditions.

## 6. Implement and delegate

In automatic modes, process all eligible threads without cluster approvals. In `guided`, approval covers only the declared change surface and material expansion requires renewed approval.

Use subagents automatically for large independent workstreams when available in automatic modes. In Guided, delegate only work on the approved Current Item and never use a subagent to investigate or evaluate queued threads.

- Give each one a Workstream Contract containing its objective, allowed write surface, constraints, and checks.
- Parallelize read-only investigation across distinct areas.
- Parallelize implementation only across disjoint write surfaces.
- Require findings outside the contract to return to the Resolution Lead without expanding scope.
- Forbid subagents from committing, pushing, replying, resolving threads, changing branches, or mutating GitHub.

The Resolution Lead owns decisions, root-cause coherence, combined-diff review, integrated verification, and all publication.

Treat incidental findings as out of scope. Do not fix them merely because they were discovered.

## 7. Verify and converge

Choose proportional checks from repository instructions and risk. Start with the narrowest useful test, lint, typecheck, or build signal and broaden only when justified.

When a session change causes a failure, diagnose and correct it automatically. Require a new diagnosis before each new edit, do not repeat a failed strategy without new evidence, and after two consecutive attempts without measurable progress, change source, tool, or approach. If no reasonable supported alternative remains, pause.

Any pre-existing or external failure is an autonomy stop condition in automatic modes. Do not repair it outside the active-thread scope. Mention verification in PR replies only when it helps explain the resolution.

## 8. Detect drift

Refresh remote PR commits and thread state before implementation and before publication. Incorporate new active threads on the same PR automatically when they remain within the session's authority. Recalculate affected clusters, dependencies, and checks when the diff changes.

Ignore irrelevant drift. Pause only when drift meets an autonomy stop condition. Never pull, merge, or rebase automatically. Before publication, require a stable inventory in which every eligible active thread is covered.

## 9. Pass the publication gate

`auto-local` stops after local implementation and verification. Report session changes, checks, and the threads they would address.

`auto-publish` uses a two-phase publication gate:

1. Implement and verify all eligible threads locally.
2. Only when no autonomy stop condition remains, begin remote mutation: create coherent new commit(s), push normally to the PR head branch, then reply to eligible threads without resolving them.

The gate is atomic; the remote mutations are not transactional. Do not begin partial publication by default. If a stop condition appears before the gate, leave all session changes local until the user resolves it, explicitly defers the blocked thread, or authorizes publication of the completed subset. After remote mutation begins, recover idempotently from partial success and report the exact state.

Stage only attributable session files or hunks. Never amend existing commits, include pre-existing changes, or force-push. Refresh after ambiguous network failures before retrying any mutation.

When no Session Changes exist because every thread requires only an evidence-backed reply, verify the current PR head and stable inventory, skip empty commit/push work, and proceed directly to eligible replies while leaving their threads open.

In `guided` mode, apply this publication flow only to items with Session Changes after approved implementation and verification:

1. Show Session Changes separately from Pre-existing Changes.
2. Draft the Guided Thread Reply for every completed current item before asking about publication.
3. Ask whether Review Pilot or the user will publish the code.
4. If Review Pilot publishes, obtain separate authorization for commit and push, stage only attributable changes, and verify the pushed head.
5. If the user publishes, wait until they confirm the changes are visible on the PR.
6. Ask once whether eligible Thread Replies backed by the published changes should be published automatically or reviewed one at a time. Exclude replies already handled through the no-change per-thread flow.

## 10. Respond to threads

In `guided`, use separate response authorization paths:

- **No-change option:** Immediately after verifying the selected option's factual basis, draft the current item's **Guided Thread Reply**, show the exact Markdown text, and ask for one focused approval to publish that reply now. Use a structured approval question when available. If the user requests edits, revise the draft and ask again. If approved, refresh the thread, publish the exact approved draft immediately, report the mutation result, and continue to the next current item. Do not defer it to a session-wide Response Mode or the end of the review.
- **Option with Session Changes:** After implementation and verification, present the draft even while changes remain local and clearly mark it as not yet publishable. Once the changes are visible on the PR, obtain the selected Response Mode before reply mutations.

Every Guided Thread Reply must follow the Response Style. A change-backed draft must explain what changed, where the behavior now lives, why that addresses the exact request, and relevant verification. A no-change draft must state the verified answer or current behavior without implying that code was modified. Drafting begins only after the user selects the Current Item's option. Publishing remains separately authorized.

Publishing a reply never authorizes or triggers thread resolution. Review Pilot must leave the thread open in every Execution Mode and must never call `resolveReviewThread`.

In `auto-publish`, independent replies are authorized by the initial execution mode. Thread resolution is not authorized.

In Auto Pilot, the Response Phase is mandatory after the push is verified. Do not report the session as completed immediately after commit or push. Refresh the active-thread inventory, attempt every response-eligible reply, and record the result of each mutation while leaving all threads open. If replies cannot be published, the session is suspended or partially published rather than completed.

For every active thread:

- **change request**: state the published change that addresses its exact request
- **question**: answer from verified evidence
- **already addressed**: point to the current behavior or published change
- **non-actionable or incorrect**: respond respectfully with concise evidence
- **partial or ambiguous**: explain only the relevant limitation and leave it open
- **blocked internally**: publish nothing about the stop condition and leave it open

Write each reply in the thread's predominant language. Do not mention clusters, agents, approvals, internal sources, or tools. Refresh immediately before mutation and skip a thread another participant already resolved. Never resolve a thread after replying.

Apply this response style to every reply:

- Prefer a compact paragraph of two to five sentences; use a short list or code block when it makes technical detail clearer.
- Be friendly, neutral, professional, and factual.
- Do not flatter, praise, thank, or evaluate the reviewer. Avoid phrases such as “great catch,” “good point,” or “thanks for noticing.”
- Open with the direct answer or concrete behavior, without labels such as “Updated:”, “Fixed:”, or “Addressed:”.
- Name the exact file, symbol, route, contract, or observable behavior when it helps the reviewer verify the answer. Avoid vague claims such as “this was updated” or “the issue is fixed.”
- Explain why the change addresses the specific request. Mention verification with the exact relevant check and result when it adds useful confidence.
- Omit ceremonial openings and closings such as “let me know what you think.”
- Format every body as GitHub Flavored Markdown. Wrap identifiers and short code in backticks, use fenced code blocks with a language tag for multiline code, use Markdown links for URLs with meaningful labels, and use lists or **bold** only when they improve scanning. Do not add formatting that carries no meaning.

Draft the reply as the final Markdown body and preserve it byte-for-byte during publication. Never interpolate the body into a shell command; pass it as a GraphQL variable through a JSON input file or an equivalently lossless API mechanism, then verify the stored body when it contains code, links, or other Markdown-sensitive content.

Example shape—adapt it to the actual evidence; never copy it blindly:

> `buildPayload` now excludes only `undefined` in `src/reports/buildPayload.ts`, so `auto_renew: false` remains in the POST body. The focused MSW test covers both boolean values and passes, confirming that the selected filter reaches the API unchanged.

## Completion and traceability

Maintain an internal session record of thread dispositions, clusters, evidence, files, checks, commits, and replies. Do not write this record into the reviewed repository or PR discussion.

- Auto Review: report local changes, checks, and threads covered.
- Auto Pilot: report commits/push and counts of replied and intentionally open threads. A zero reply count must be explained by the eligibility inventory; never omit the Response Phase silently.
- suspended session: report only the stop condition, relevant evidence, and concrete choices.

A session is **completed** only when every active thread has been responded to or explicitly deferred; Review Pilot leaves replied threads open. An unresolved autonomy stop condition makes the session **suspended**, not completed. If remote publication has begun but cannot finish, report it as **partially published** with exact successful and pending mutations. Avoid a redundant narrative recap.
