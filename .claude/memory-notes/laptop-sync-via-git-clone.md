---
name: laptop-sync-via-git-clone
description: "Sonlm runs the game from the Godot editor on the laptop; give editor steps, never godot command lines; do not write clone/pull steps unasked, but on 2026-12-21 Sonlm asked how to git clone: then give the two short commands"
metadata:
  node_type: memory
  type: feedback
---

Sonlm works on a remote dev server over SSH and plays and tests on their laptop. They get the code there themselves with git over SSH (never scp) and run it from the **Godot editor**, not a terminal.

**Why:** On 2026-11-12 Claude suggested scp and was told git clone is enough. On 2026-11-21, asked to guide manual checks M1/M2, Claude wrote out `git pull`, `--import` and `godot --path game -- --show=walk` commands. Sonlm replied: "I have the godot editor and can just git clone it. Stop asking me to do it that way. Remember it next time."

On 2026-12-21, told to "pull the branch as you usually do" before the headphone listens of stories 2.5 and 2.6, Sonlm stopped the question and asked: "How can i git clone." The clone and pull commands were then given (the repository is public, so an HTTPS clone needs no login). My reading, not Sonlm's words: "as you usually do" is not enough when weeks have passed or the laptop has no clone; a listen that needs a fresh branch should carry the two commands in one short block, and the run steps stay editor steps.

On 2026-12-22 Sonlm said the laptop runs **Windows** with Godot 4.7.2, and: "I always git clone" (a new clone each time, not a pull into an old folder). That day the editor closed at once on opening `3d/game/project.godot` from the new clone, though a clone of three or four stories earlier had opened. Cause: the project had no Windows driver setting, so it ran on Vulkan, and the laptop's NVIDIA driver crashed (Windows Event Viewer: faulting module `nvcuda64.dll`); a new empty project opened because Godot 4.6 and later give new projects Direct3D 12. Sonlm added `rendering_device/driver.windows="d3d12"` under `[rendering]` in Notepad, it opened, and Sonlm said: "It worked now. Do that next time". The line is in `project.godot` on the branch since then. What did not help and cost Sonlm three rounds: deleting `game/.godot`, renaming `%APPDATA%\mourning_watch`, and my first claim that the project could not be the cause because it opened on the server.

**How to apply:**
- Laptop paths and help are for Windows. Expect a fresh clone: no `.godot` cache, so the first open imports everything.
- When something fails on the laptop and not on the server, ask first for what Windows recorded (Event Viewer > Windows Logs > Application, the newest Application Error) and compare with a new empty project; a difference between the two is a project setting the engine gives new projects, before it is a cache. My reading of "Do that next time": put a found fix into the repository so the next clone has it, and reach it in fewer rounds.
- Do not write import or godot commands. For getting the code, say which branch and commit must be there, and add the clone and pull commands as one short block when a listen needs a fresh branch or when asked (`git clone -b ear-test-prototype https://github.com/sonlemin/3d.git`; in an existing clone `git pull`) (the ear test and the one-night game are `3d_game` on `ear-test-prototype`; `/home/sonlm/project/godot` is Mycelial).
- Give run steps as editor steps: open `game/project.godot` in the editor, press F5. For a show-me setup or other launch switch, set it in **Debug > Customize Run Instances > Main Run Args** (e.g. `-- --show=walk`); Sonlm asked for this on 2026-11-21, and unlike Project Settings it does not edit `project.godot`. Never a shell command.
- Make sure work is committed before saying it is ready. Git-ignored things such as `builds/` do not arrive by git.

Related: [[write-the-code-dont-hand-off]], [[engine-godot-only]], [[user-prefers-option-lists]].
