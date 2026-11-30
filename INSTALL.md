# Film2Skill — host portability and installation

The `film2skill/` folder is a complete Agent Skill. It can be referenced by any host that supports Agent Skills, but the running host controls activation, file access, shell execution, MCPs, image/video/audio generation and approvals. **Installing the skill does not install FFmpeg or connect model providers.**

## Core local runtime

- Python >= 3.10; `ffmpeg` and `ffprobe` executables in PATH.
- `python scripts/film.py capabilities` checks local FFmpeg and optional Playwright visibility.
- `python scripts/film.py init PATH` creates a new project; `python scripts/film.py serve PATH` hosts the loopback editor. Do not initialize on an existing project path.
- Optional HTML scenes: after manual review and separate installation permission, install Playwright + Chromium according to their official documentation. The renderer does **not** auto-install them and no provider API calls are automatic.
- **If a host cannot run Python or open localhost:** have it write `project.json`, HTML/SVG code, asset references, storyboard and rendering commands; transfer the project to a computer with FFmpeg and preview/approve there. Do not claim exports were run.

## Agent Skills hosts

- **Claude Code:** place the `film2skill` folder in your project's `.claude/skills/` or user skill directory `~/.claude/skills/`. Host availability and permission policies apply.
- **Codex and other Agent Skills readers:** use the Agent Skills directory that the installed host documents (often `.agents/skills/` for project scope). Check the installed client documentation; locations vary.
- **Cursor:** place under project `.cursor/skills/film2skill/` where supported.
- **ChatGPT:** attach/import ZIP in environments that support Agent Skills. Access to the local editor depends on available execution and browser permissions; importing alone does not expose your local Windows files.
- **Gemini / Copilot / other hosts:** import skill files or place the folder where documented; in text-only environments follow manual production procedure without running tools.

## Upgrading existing Film2Skill v1.0 projects

1. Back up the full original workspace. Do **not** replace source assets, `project.json`, `media/`, `renders/` or external design skills like `.github/skills/designerx`.
2. Replace/merge the runtime (`scripts/film.py`, `scripts/server.py`, `scripts/engines/html_engine.py`) and editor (`editor.html`), after comparing local modifications. The v1.0 archive had an older editor embedded in `assets/editor.html`; v1.1 offers a real local HTTP API.
3. Test `python scripts/film.py validate <existing-project>` before opening.
4. Preview; visually review; approve; then final render. Prior unapproved renders do not grant a new approval.
5. Keep relative source paths (forward-slash JSON paths work on Windows and Linux). Do not assume drive letters will remain portable.

## Portable manual fallback

If file execution is unavailable, the AI can still prepare script, treatment, storyboard, `project.json` and procedural source code. It should be explicit that preview, human approval and final encoding were not executed. This matches the host-neutral recommendations in `creator-skill-universal` without falsely claiming uniform runtimes.
