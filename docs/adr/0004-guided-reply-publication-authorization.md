---
status: accepted
---

# Authorize Guided replies by count after the Final Push

ADR-0002 delayed every reply until after the Final Push so responses would describe published code. Silent publication of Guided drafts left no gate if a draft was wrong; restoring per-reply approval would recreate the prompt fatigue that ADR-0002 removed. When a push is needed, the Publication Plan authorizes only that push (conditionally; see ADR-0009). After the push is verified — or after the current remote head is verified when there is no push — Guided shows how many eligible Reply Drafts will be published, may let the user exclude some, and requires one Reply Publication Authorization before the Response Batch. Declining pauses the session at that authorization with its journal intact. Automatic still runs the batch without that confirmation. There is no per-reply approval and no pre-push body review.
