---
name: ask-listens-as-plain-questions
description: a listening check is asked as a plain question about what was heard, with options; never "does it read as"
metadata:
  type: feedback
---

Ask Sonlm a listening check as a plain question about what was heard, with options to pick from: when does the sound come, how many creatures does it sound like, do the sobs come closer together over one round. Say what the setup plays first, and offer "will listen again".

**Why:** On 2026-12-10 Sonlm answered story 2.4's M2 ("do the two shrieks read as one threat overhead?") with "What do you mean. It overlap or something" and M3 ("are the sobs heard to quicken, and do they stay as loud?") with "What". Put again as plain questions with options, both were answered at once. That the wording was the cause is Claude's reading, not Sonlm's words.

**How to apply:** In story files, `WATCH.md` and messages, word each manual check for the ear as one plain question per thing to judge, not two or three in one line. When an answer comes back as a question or as one word for a check with several parts, put the parts again one by one as options and record which words were typed and which were picked. 

On 2026-12-22, given the four run switches of story 2.7 with one line each and a pointer to `game/WATCH.md`, Sonlm asked: "Give me more detailed guides to test". So a request to play something carries the whole guide in the message: how to open and stop it in the editor, then for each run where you stand, what comes at which second and from where, which keys to hold and for how long, and one question at a time with what to compare. Check the seconds against the setup's printed trace first.

The guide that followed (five runs, about 20 minutes, all 14 checks) got: "Isn't this way too much playtest. What is this story about". So detailed means clear steps, not every check: first say in two sentences what the story is for, then ask for one short run (a few minutes) and about three questions that only a person can answer (is it seen, is it understood, is it comfortable). What tests and frames already hold is not handed to Sonlm; say what is left unjudged by a person. In `gds-create-story`, write few manual checks for the same reason.

See [[user-prefers-option-lists]] and [[epics-one-night-game]].
