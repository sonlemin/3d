---
name: explain-purpose-before-options
description: "Before putting options on a mechanic, say what it is for (GDD/decision log) and what it physically is; say in plain words what any word of the documents means (ally, cue mode), inside the question itself"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 55290bf8-4728-4995-8e26-ff43e23c0c95
  modified: 2026-11-22T10:11:36.004Z
---

Before asking Sonlm to choose how a mechanic should change, first state its purpose and what is physically happening, sourced from the GDD and its decision log.

**Why:** On story 1.6 (2026-11-22) I offered options to fix the gap crossing's "walking midair" feel; Sonlm stopped the question to ask "What is the point of the first crossing. Is the character supposed to walk through missing section". The real issue was a GDD gap (nothing to hold), which the options had missed. Once explained, Sonlm picked a fix that addressed the cause (a rope left across the gap).

**Also say what a word of the documents means.** On 2026-12-16 a choice window asked whether nine listening setups should "get the ally", and Sonlm answered "What do you mean. What is ally." The GDD uses "the ally" throughout. That the unexplained word was the cause is Claude's reading, not Sonlm's words. Asked again with one sentence saying who the ally is and what it does in the game, Sonlm answered at once. A choice window may be all Sonlm sees: each question says in plain words what the thing is, even when the text before the window already did.

**How to apply:** When playtest feedback says something feels wrong, grep the GDD and decision-log for the rule's origin and intent, explain it in two or three lines, name any gap in the documents, then ask. Related: [[user-prefers-option-lists]], [[recommended-option-is-the-decision]].
