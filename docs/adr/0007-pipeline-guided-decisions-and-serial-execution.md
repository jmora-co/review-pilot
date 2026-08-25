# Pipeline Guided decisions over serial execution

Guided used to keep one Current Item open until its implementation and verification finished, leaving the user idle even when an Implementation Delegate was available. Guided now advances immediately after each human choice: Approved Resolutions queue without a fixed limit while one In-Flight Resolution mutates the shared worktree at a time. Serial writes, pre-execution revalidation, and human reconsideration of material drift preserve correctness without adding another execution mode or allowing Automatic decisions inside Guided.
