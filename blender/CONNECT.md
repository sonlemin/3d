# How Claude reaches Blender on Windows

Read on the makers' pages on 2026-12-22. Nothing here was tried on a Windows machine yet; the tools themselves were tested on Linux with Blender 5.2.6 and 5.3.1. If a step is different on your screen, tell Claude what you see.

## 1. Claude Code and background Blender (best for building)

- Install Blender 5.2 LTS from blender.org. No add-on.
- Open Claude Code in the `3d` folder and paste a prompt from `START.md`.
- Claude calls Blender by its full path, usually `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`. If it is somewhere else, tell Claude where.
- Several Blenders can work side by side, one for each model. This is the way for the swarm.
- `kit.py list` and `kit.py check` also run without Blender, with Python and numpy.

## 2. Claude Desktop and the official connector (best for looking together)

- Made by the Blender project itself; in Claude's list of connectors it is called "Blender".
- In Claude Desktop: browse the connectors, search for "Blender", add it.
- Open the [Blender MCP Server page](https://www.blender.org/lab/mcp-server/) beside Blender. Drag its install link into the Blender window: Blender asks to add the "lab" repository, allow it. Drag the same link in a second time: that installs the add-on.
- In Blender: Edit > Preferences > Add-ons, find BlenderMCP, switch it on and click "start MCP server". Do this again each time you open Blender.
- The steps are from [Anthropic's guide](https://academy.claude.com/tutorials/using-the-blender-connector-in-claude). It names Blender 4.2 as the oldest version, the add-on's own list says 5.1; 5.2 LTS is right for both.
- One call may take 300 seconds. Claude sees the Blender window through screenshots. It cannot open picture files by itself, so it calls `kit.show("side_beam_a")` first, and then takes a screenshot.

## 3. The community add-on

"MCP for Blender" by ahujasid can also search free asset sites. More trouble on Windows is reported for it, and four security holes were found in 2026. Take it only if you miss something in way 2, use the newest version, and set `DISABLE_TELEMETRY=true`.

## Keep safe

- The makers of the official add-on say it runs Claude's code "without any guards". Save your .blend first. Keep passwords and private files off that machine, or use a second Windows account.
- There is no undo for what Claude does through a connector. The scripts in `make/` are the way back: they build every model again.
- Never let two Claudes work in one open Blender.
