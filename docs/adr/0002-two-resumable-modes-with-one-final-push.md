---
status: accepted
---

# Use two resumable modes with one final push

Review Pilot has only Guided and Automatic modes because “autonomous but local” was an operational stage rather than a user goal. Guided keeps each thread resolution under human control and pushes once at the end; Automatic is self-sustaining and end-to-end. A session may change mode without moving its worktree, records resumable progress in a private ephemeral journal, tolerates ordinary edits, staging, commits, and pushes from other actors, and performs only one final Review Pilot push to avoid triggering CI repeatedly. Compatible external history is preserved non-destructively; only drift that damages the prepared implementation suspends progress. Delaying all replies until the pushed state is verifiable prevents responses from describing code that is not yet visible on the PR. Guided reply publication after that push is a count authorization, not silent batching and not per-reply approval; see ADR-0004.
