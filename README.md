# Film2Skill v1.1.0

**Idea → structured editable `project.json` → Film2Skill Studio → preview in `media/` → human approval → MP4 in `renders/`.**

Provider-neutral agent skill and working local pipeline. Uses FFmpeg as minimal renderer, with optional Playwright/Chromium for authored HTML scenes. It does not require paid APIs, installation of upstream referenced engines or any proprietary model. AI host adapts by discovering its actual native image, video, audio, coding and MCP capabilities.

## Quick start

Requirements: Python 3.10+, FFmpeg and ffprobe on PATH. No Python packages for the baseline.

```bash
python scripts/film.py capabilities
python scripts/film.py init my-film
python scripts/film.py serve my-film
```

Open the loopback URL printed by the server (localhost). Edit timeline/layers, save, make preview, review, approve and render. JSON and all assets stay in the project. The Studio has timeline and selected-layer inspector; editing keyframe arrays is supported through its JSON panel. The project folder can be edited directly and validated by CLI.

### CLI

```bash
python scripts/film.py validate my-film
python scripts/film.py preview my-film           # generates media/preview-REV.mp4
python scripts/film.py approve my-film           # only after human reviews preview
python scripts/film.py render my-film            # generates renders/final-REV.mp4
python scripts/film.py qa my-film                # verifies latest proxy with ffprobe
```

## Optional HTML scenes

Add a layer `{"id":"motion","kind":"html","src":"assets/scene.html","start":0,"duration":3,"x":0,"y":0,"w":1,"h":1}`. The HTML scene must provide:

```js
window.film2skillRenderAt = (seconds) => {
  const el = document.querySelector('#art');
  el.style.transform = `translateX(${seconds*100}px)`;
};
```

For this engine only, separately install `playwright` and the Chromium browser with the user's permission. HTML render is deterministic screenshot-per-frame, then FFmpeg compositing. Imported HTML runs JavaScript; only use trusted sources. No automatic downloads or external requests during capture.

## Architecture and references

- `SKILL.md`: host-neutral creative direction, model routing, editable project protocol.
- `docs/architecture.md`: schema, approval fingerprint, engine contracts, security, limitations.
- `references/sources.md`: evidence and licenses of ten upstream references, no copied code.
- `references/engines.md`: AI capabilities, MCP routing, cost guardrails.
- `references/approval.md`: revision-specific approval and QA.
- `scripts/film.py`: CLI, validation, renderer, proxy, fingerprint, ffprobe QA.
- `scripts/server.py`: local-only editor API and real save, preview, approve, render routes.
- `scripts/engines/html_engine.py`: optional Chromium adapter.
- `assets/editor.html`: project Studio with timeline, inspector, canvas, proxy player.
- `tests/regression.py`: FFmpeg and security/regression cases.

## Migration from v1.0

The old `project.json` with `canvas`, `duration`, `layers` and x/y `keyframes` works without conversion. Keep and re-use your original `assets/`, `sources/` and JSON. New `schemaVersion` and `metadata` are optional. Old direct `render` commands now require current human approval; call `preview` and `approve` first. `media` and `renders` are created by init. Do not overwrite existing workspace projects with `init`.

## Limits

FFmpeg supports layer shapes, text, images, footage, audio and x/y keyframes with basic easing. Other transforms (rotation/scale/keyframed opacity etc.) raise an error rather than silently changing creative intent. Rich transform work is possible by authoring a dedicated HTML scene, not by adding unsupported JSON fields to FFmpeg layers. Browser preview does not reproduce rich HTML scenes live; review them via generated proxy. Native NLE project export and direct paid-provider adapters are not in this package. Composer and image generation depend on the installed AI host and connected tools.

Created by Daniel Rodrigues / Draft Creative Studio. Licensing of this original package must be selected by its owner before publishing. Reference repositories retain their original licenses.

## Example projects

`examples/coffee-break/` and `examples/pulso-de-luz/` include their editable JSON timelines and **real** FFmpeg proxy previews. They are intentionally **not approved** or pre-rendered as final MP4; open them with `python scripts/film.py serve examples/coffee-break` (or `examples/pulso-de-luz`), review and approve yourself. They demonstrate horizontal and vertical editing without commercial APIs. Preview contact sheets in `media/` are included for inspection.

Studio asset upload supports files up to 16 MiB; for larger production footage, copy the source into `assets/` or `sources/` manually and reference it by relative path. The editor lists available project assets and lets you attach them to a selected image/video/audio layer.

**Updating an existing local workspace:** back up `project.json`, media, renders and `.github/skills/designerx`; replace only the Film2Skill skill runtime and editor as desired, keeping the original workspace layout and source materials. Local Windows directories such as `D:\\WWW\\Film2Skill` are not accessed by the ZIP generator. The prior v1.0 archive did not include a standalone `server.py`; this version introduces one as the editor's local HTTP API.
