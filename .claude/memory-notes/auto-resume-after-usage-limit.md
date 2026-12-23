---
name: auto-resume-after-usage-limit
description: "When the usage limit ends a long job, resume by itself: set an hourly wake-up at the start, delete it when done"
metadata:
  node_type: memory
  type: feedback
---

Sonlm, 2026-12-24, in the middle of the long Blender work: "Btw when usage ends, automatically resume". A long job must go on by itself after the usage limit is over, without Sonlm typing "Continue".

**Why:** long jobs (hours of drawing, helper agents) stopped at the limit and stood still until Sonlm came back and typed "Continue".

**How to apply:** at the start of work that takes hours, load CronCreate with ToolSearch and set one hourly job (an odd minute, for example "17 * * * *") whose prompt says to go on with the unfinished work and to do nothing if it is finished. Tell Sonlm once: it works only while this Claude window stays open and the computer stays awake. Delete the job with CronDelete when the work is done or when only an answer from Sonlm is missing. Keep the state on disk too, because background jobs of a stopped session are gone. See [[blender-pack-base-game-models]].
