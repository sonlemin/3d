---
name: epics-one-night-game
description: "epics.md draft 0.9 (2026-11-28): epic 2's twelve stories written in full; GD-71 to GD-77; story 2.1 still in review for Sonlm's two listens; story 2.2's file written 2026-12-02 (ready-for-dev); what comes next"
metadata:
  type: project
---

`_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md` is draft 0.9 since 2026-11-28 (gds-create-epics-and-stories). Epics 1 and 2 are written in full ("Epic 1: story detail", "Epic 2: story detail"); epics 3 to 8 are one line per story until each is next (DW-18; DW-22 splits epic 5, DW-23 bounds epic 6).

Epic 2's section starts with "Epic 2: what the stories must cover": the inventory (FR/NFR numbers from the readiness report, A1 to A18 from the architecture's Built-when row, UX rows, deferred inputs), what Sonlm settled, the story map, the elicitation and party-mode additions, the seven GDD rules GD-71 to GD-77 (lesson playing, round draw, place mark, facing at 4 s, waiting into a lull, the two lesson lines, the 80% mark over all trials and over those not starting ahead) and readings R1 to R11. Sonlm took the recommended option in every choice; GD-72 was re-asked after my arithmetic mistake, and GD-77 came from rechecking it ([[recommended-option-is-the-decision]]).

**Why:** the retrospective's order before epic 2 was the UX update, then these stories, then sprint planning.

**How to apply:**
- Story 2.1 was implemented on 2026-11-29 and code-reviewed the same day (commit "Story 2.1: code review fixes"); it stays in `review`. Sonlm owes its two listens: M1 on `39d5ff8` (the preview cuts), M2 on the review-fix commit or later (the re-cuts), both with `-- --show=cry_gallery`. Since the same day both can be heard on the newest commit instead: Sonlm asked for M1 to be put beside M2 (their clone holds only the newest commit), so `-- --show=cry_compare` plays each clip before the re-cut and then after it. That page reads the ear test's clips, the one exception to "the game uses nothing from the ear test", and is removed when the listens are answered (DW-65). At the review Sonlm chose that the game's cry clips are imported uncompressed (Godot's default for a `.wav` is the lossy QOA, which nobody had chosen; DW-64 asks the same for every other game sound when it first arrives) and that the gallery waits 4 s after a below clip.
- Story 2.2's file was written on 2026-12-02 (`2-2-cry-rules-for-a-walking-listener.md`, ready-for-dev). Next: `gds-dev-story` for it. Sonlm chose, each the recommended option: DW-63's way out is that the game leaves cleanly itself (`Main.leave()` frees the screen, waits 0.3 s of real time, quits; CI ends the game's smoke runs with a new `--frames=N` switch, not the engine's `--quit-after`); one story, no 2.2a; until story 2.4 a warning has its full length (6, 8, 40 s) and only its first cry. Trials run while writing it (scratch copy, headless): the left/right swap and mono work exactly through one stereo effect on Master, so AD-18's fallback is not built; that effect does not move the loudness table; a wait counted in frames does not stop the exit leak, 0.1 s of real time does. In mono a side cry is 3 dB quieter than one ahead (DW-66, for story 8.12).
- Sonlm still owes six stand-in ally lines recorded from `RECORDING.md` (made in 2.6), and two or three newcomers by 2.12 (DW-10).
- Epic 2's other sounds are Claude's synthesised `placeholder_*` stand-ins until 5.9; the early listen runs from the editor with `-- --log` ([[laptop-sync-via-git-clone]]).
- GDD and architecture wording for GD-71 to GD-77 is owed: DW-62, with DW-47, DW-59 and DW-61.

Related: [[gdd-one-night-game]], [[ux-one-night-game]], [[architecture-one-night-game]].
