---
status: accepted
---

# Make the Guided Publication Plan conditional

Guided previously always offered exactly two Publication Plan choices, which produced empty confirmations when the session had nothing to commit or push. The plan is now conditional: offer Create commits only when Review Pilot would commit Session Changes or related external uncommitted paths (intersection with this session's resolution surfaces); offer Publish existing only when outgoing history exists; offer both when both apply; offer none when neither applies. With zero options, skip the plan, capture the Review Cutoff, verify the current remote head, and proceed to Reply Publication Authorization. A required merge or integration commit for divergent history does not by itself show Create commits; either selected path may create it. Publish existing never stages or commits leftover related uncommitted work and must warn what stays out of the push. See ADR-0004 for reply authorization after push or verified remote head.
