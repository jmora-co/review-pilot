<div align="center">

# 🤖 Review Pilot

**PR feedback in. Verified fixes out.**

An agent skill that critically reviews active GitHub threads, implements evidence-backed resolutions, survives long or concurrent review sessions, verifies the result, pushes once, and replies without closing reviewer threads.

</div>

## Install

```bash
npx skills add jmora-co/review-pilot --skill review-pilot
```

Review Pilot uses the GitHub CLI to read and update PR threads:

```bash
gh auth login
```

## Choose your flight mode

| Mode | What it does |
| --- | --- |
| Guided (`guided`) — recommended | Critically assesses one human decision at a time while approved resolutions execute serially in the background, pushes once, then publishes replies after a count authorization. |
| Automatic (`automatic`) | Critically resolves all threads without supervision, makes verified commits, integrates compatible parallel work, pushes once at the end, and replies to every safely addressable thread. |

The old names `auto-local`, `auto-publish`, Auto Review, and Auto Pilot are accepted as deprecated aliases of `automatic`; they no longer select different behaviors. You can switch modes during the same resumable review.

## Use it

From a repository associated with the pull request:

```text
Use $review-pilot in guided mode for https://github.com/acme/store/pull/42.
```

```text
Use $review-pilot in automatic mode for PR #2841.
```

If you omit the mode, Review Pilot asks once and recommends `guided`.

## Designed for real review sessions

- Long reviews keep private, ephemeral progress outside the worktree, store full thread bodies beside the journal instead of in the chat, and can resume the same paused session from a new conversation.
- Guided never decides ahead: it presents one thread or same-request cluster at a time, while its unbounded queue of human-approved resolutions drains through one writer.
- Every eligible thread is validated against its current contract and PR context; relevant change lineage informs the decision without becoming an automatic verdict.
- External edits, staging, commits, and pushes coexist with the review and are not blockers by themselves.
- Automatic normally works in an isolated temporary worktree and integrates compatible local and remote history non-destructively.
- Review Pilot performs only one push at the final review cutoff, avoiding repeated CI runs.
- Guided shows how many reply drafts will publish after that push and waits for one authorization; Automatic publishes the batch without that confirmation. No thread is resolved.
- Every commit Review Pilot creates is signed and verified when signing is available; missing signing configuration warns and continues unsigned.
- Existing external commits are preserved regardless of their signing status.
- Every thread receives its own factual Markdown reply and remains open for reviewer assessment.
- Automatic chooses the strongest functional and architectural resolution, not merely the quickest edit.
- Internal reasoning, private journals, tools, and safety state never leak into PR comments.

<div align="center">

**You choose the autonomy. Review Pilot preserves the route.**

</div>
