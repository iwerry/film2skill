# Film2Skill v1.1 — Editable-first, provider-neutral architecture

## Design decision

Preserve the v1.0 `canvas`, `duration`, `layers`, `assets/*`, relative paths, and `keyframes` contract; accept old projects without a `schemaVersion`. Add an optional `schemaVersion`, `metadata`, richer easing, a local editor server, validation and a strongly coupled preview/approval/render sequence. Never replace local FFmpeg with a proprietary or mandatory model.

```
Idea / reference / user footage
   -> discovery of real native AI, MCP, local capabilities and cost
   -> treatment / shot list / audio and visual design
   -> project.json + original assets + optional generated clips (editable shot boundaries)
   -> Studio visual timeline + inspector + JSON source
   -> media/preview-REV.mp4  [proxy 480px max dimension, 24fps max]
   -> ffprobe QA / visual human review
   -> approval.json  [SHA-256 over normalized JSON and all used asset bytes; SHA-256 preview]
   -> renders/final-REV.mp4 + QA JSON  [native resolution, CRF 18]
```

The project source is not a flattened MP4. Generated images/video are editable as individual clips, not at a pixel/semantic level. Typography and procedural graphics remain editable independently.

## Four contracts

1. `Project`: `project.json` is portable authoring source. Unmodified v1.0 JSON validates; layer ordering controls stacking order. Paths are relative and confined to project root. Assets are never overwritten.
2. `Preview`: `media/preview-<revision>.mp4` + `media/preview.json`, with `revision`, timestamp, file, and `ffprobe` QA. Previews are review output, **not** source footage.
3. `Approval`: `approval.json` records `human_approved`, project-and-assets SHA-256 revision, approved preview path and preview byte hash. No generic boolean alone; any change in JSON/assets invalidates permission to export.
4. `Render`: `renders/final-<revision>.mp4` + similarly named JSON QA, produced only after approval and revision verification. Output is never placed in `media`.

## Engines and capability resolution

`ffmpeg` (required for runnable local pipeline): shapes, titles, images, video, audio, x/y keyframes and easing; video is H.264 MP4, audio AAC. Free/open, no account or API calls. Important: only explicitly supported properties are rendered; advanced transforms must fail rather than silently disappear.

`html` (optional): an HTML scene in a layer with `kind:"html"` and `src:"assets/scene.html"`, deterministic `window.film2skillRenderAt(seconds)` callback, Playwright Chromium capture for each requested frame, then FFmpeg encode and composition. Installation of Playwright/browsers must be separately approved by the user; no auto-install, network requests blocked during capture. **Only run trusted local HTML**: generated or downloaded scripts can execute. Avoid remote JS/CSS, use local copies and appropriate licenses. Capture visual only; separate audio layers stay in JSON. Browser capture timing is determined by explicit seconds, not wall-clock animation.

Future optional adapters: SVG/Canvas/GLSL/Three.js via HTML, external professional editor integration, native NLE project export, and connected image/video/audio models through host capability discovery. They are *not* shipped as working adapters in v1.1. Name the selected engine per shot. If a tool/provider is missing, remain on FFmpeg and original procedural graphics.

## Compatibility matrix

| Layer / feature | FFmpeg baseline | HTML scene |
|---|---|---|
| Text, image, shape, video, separate audio | Yes | Via project and underlying FFmpeg |
| x/y keyframes + linear, hold, ease-in/out, smoothstep | Yes | Scene-defined JS |
| Scale/rotation/opacity keyframes/masks | Explicit error | Can be authored as procedural HTML/JS |
| Generated model-native video | As replaceable video clip | Can be composited as clip |
| Deterministic frame seeking | Deterministic FFmpeg expressions | `film2skillRenderAt(t)` required |
| Free no-install (other than FFmpeg) | Yes | No (Chromium/Playwright optional) |

## Local security and privacy

- HTTP server binds `127.0.0.1` with ephemeral port. Mutating endpoints require per-session CSRF token and same-origin requests; do not expose server publicly.
- Host controls the browser; user must trust the project files they open. HTML snippets may execute arbitrary JavaScript in local browser and must be treated as untrusted before review.
- Only normalized relative file paths inside the project are accepted. No HTTP URL asset source for baseline. No keys, tokens or provider credentials in JSON.
- No side-effectful external model calls, source downloads or installs happen automatically.
- Avoid storing confidential footage in world-readable directories or logging private media paths publicly.

## API

`GET /api/token`, `GET /api/status`; `POST /api/save` with complete JSON document; `POST /api/preview`, `POST /api/approve`, `POST /api/render`. POST requires `X-Film2Skill-Token` and same-origin. Errors returned as JSON with 4xx status. Long renders are synchronous in this minimal server; future versions may implement cancellable job IDs, progress and queues.

## Non-goals and known limitations

- No embedded multi-track audio waveform editor, timeline drag handles, or native keyframe curve UI yet. Inspector edits are form-based, and keyframes use JSON.
- Preview is low-resolution full render, not an interactive Chromium scene editor. Browser live canvas preview supports only basic shapes, text and source image/video, not the optional HTML scene; review HTML scenes via generated proxy.
- Audio source track is intentionally separate. In a video file with embedded audio, the visual layer does not automatically include its original soundtrack. If needed extract/attach audio as a separate `audio` layer (no silent replacement).
- Browser HTML rendering requires Playwright and a locally installed Chromium. Tests here may not have browser binary.
- Font rendering can differ between canvas preview and FFmpeg unless a dedicated `fontFile` is supplied and installed/available; QA visually.
- Model capability detection is manual in agent instruction, not automatic introspection of secret third-party APIs.
- Project hash reads source asset bytes (correctness over speed). Very large multi-GB footage takes longer to hash.

## Attribution and licensing

The implementation is original, built using architectural reference patterns only; no files from upstream repositories were copied. See `references/sources.md`. OpenMontage is AGPL-3.0 and should not be integrated as a copied component without a separate legal review; MIT and Apache-2.0 dependencies also require license notice preservation when shipping their code. The new Film2Skill repository needs its own owner-approved LICENSE decision before publication.
