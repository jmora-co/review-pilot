---
status: accepted
---

# Keep full thread bodies out of the parent conversation

Collecting every review conversation into the primary agent filled the context of long sessions even though Guided only needs a metadata queue. Full thread snapshots now live in a session-private Evidence Store beside the journal. The parent working set is the journal, a metadata index, the Current Item, and sibling candidates loaded after an index match. Implementation and verification run in a disposable delegate when subagents exist; the parent still owns questions, the journal, and GitHub mutations. A briefing worker that proposes Guided options is deferred.
