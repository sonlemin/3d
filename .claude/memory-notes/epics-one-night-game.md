---
name: epics-one-night-game
description: "epics.md draft 0.9 (2026-11-28): epic 2's twelve stories written in full; GD-71 to GD-77; story 2.1 in review since 2026-11-29, what comes next"
metadata:
  type: project
---

`_bmad-output/planning-artifacts/gdds/gdd-3d_game-2026-11-19/epics.md` is draft 0.9 since 2026-11-28 (gds-create-epics-and-stories). Epics 1 and 2 are written in full ("Epic 1: story detail", "Epic 2: story detail"); epics 3 to 8 are one line per story until each is next (DW-18; DW-22 splits epic 5, DW-23 bounds epic 6).

Epic 2's section starts with "Epic 2: what the stories must cover": the inventory (FR/NFR numbers from the readiness report, A1 to A18 from the architecture's Built-when row, UX rows, deferred inputs), what Sonlm settled, the story map, the elicitation and party-mode additions, the seven GDD rules GD-71 to GD-77 (lesson playing, round draw, place mark, facing at 4 s, waiting into a lull, the two lesson lines, the 80% mark over all trials and over those not starting ahead) and readings R1 to R11. Sonlm took the recommended option in every choice; GD-72 was re-asked after my arithmetic mistake, and GD-77 came from rechecking it ([[recommended-option-is-the-decision]]).

**Why:** the retrospective's order before epic 2 was the UX update, then these stories, then sprint planning.

**How to apply:**
- Story 2.1 was implemented on 2026-11-29 and is in `review` (two commits: `39d5ff8` on the preview clips, then `6a54bd3`, the re-cut from the originals; DW-11 done). Sonlm owes its two listens with `-- --show=cry_gallery`: M1 on `39d5ff8`, M2 on `6a54bd3`. Next: `gds-code-review` for 2.1, then `gds-create-story` for 2.2.
- Before story 2.2's show-me setups, settle DW-63: Godot logs a leak when the game quits while a sound plays, and CI fails a smoke run on it.
- Sonlm still owes six stand-in ally lines recorded from `RECORDING.md` (made in 2.6), and two or three newcomers by 2.12 (DW-10).
- Epic 2's other sounds are Claude's synthesised `placeholder_*` stand-ins until 5.9; the early listen runs from the editor with `-- --log` ([[laptop-sync-via-git-clone]]).
- GDD and architecture wording for GD-71 to GD-77 is owed: DW-62, with DW-47, DW-59 and DW-61.

Related: [[gdd-one-night-game]], [[ux-one-night-game]], [[architecture-one-night-game]].
