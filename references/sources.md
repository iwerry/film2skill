# Film2Skill research ledger — verified 2026-11-30

References were inspected via the public GitHub repository API and upstream README, and used **for concepts only**. License values below reflect the API's repository license field and/or the README; check specific source files before reuse. No upstream code copied.

| Repository | Verified license* | Relevant pattern | Film2Skill adaptation |
|---|---|---|---|
| [Every Frame Is Code](https://github.com/kiselas/every-frame-is-code) | MIT | A frame as deterministic function of time; Canvas/WebGL/Web Audio, frame capture | `film2skillRenderAt(t)` for optional HTML engine; visual QA |
| [Motion Graphics Skills](https://github.com/Mort1d/motion-graphics-skills) | README: MIT; API: NOASSERTION | Storyboard before rendering; beat-grid scoring, motion blur, repeated critique | Creative direction and planned auditory/visual QA; no copied soundtrack scripts |
| [GiveMotion](https://github.com/givemotion/givemotion) | MIT | Agent-authored HTML/CSS, render/check frame loop | HTML scene adapter planned, explicit iterative review |
| [Anidoodle](https://github.com/alexgreensh/anidoodle) | Apache-2.0 | Reproducible procedural illustration and sound | Procedural vector animation guidance |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Apache-2.0 | Studio, storyboards, HTML compositing, multi-scene | Editable project / inspector / modular scene separation |
| [Line Art Animation](https://github.com/JDhruv14/line-art-animation) | MIT | SVG line art motion primitives and parameterized timing | Suggested original SVG assets and keyframes |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | AGPL-3.0 | Large modular pipelines, production skill graph and QA | Modular orchestration concepts only; **do not copy source** |
| [OpenVideoHarness](https://github.com/ZLHad/OpenVideoHarness) | MIT | Controlled studio/director approvals, multi-engine architecture | Explicit hash approval gate and capability routing |
| [OpenMotion](https://github.com/nexu-io/openmotion) | Apache-2.0 | Reference-video workflows, brand kits, editable motion | Project-scoped brand tokens, source provenance and editing guidance |
| [html-video](https://github.com/nexu-io/html-video) | Apache-2.0 | Pluggable HTML rendering backends, templates | Optional engine boundary, no required vendor |

*Repository-level license is not proof every sample asset, font or dependency is redistributable. Audit individual files before incorporation. README and metadata were checked at time stated; links may evolve.

## Practical takeaways

- **Deterministic media:** base animations on absolute media time and frame number, not browser timers, randomness or uncontrolled live API data. Save model prompts, seeds where supported and source hashes in production ledger.
- **Editor-first:** save a structured timeline, scene assets and styling before preview; avoid taking a flattened render as project source.
- **Free baseline:** all basic editing/rendering on local FFmpeg, with optional browser engine gated by availability.
- **Creative QA:** inspect first/middle/last and representative transition frames; compare references for motion rhythm, legibility, sonic peaks and typography; never claim subjective grade without human/actual review.
- **Legal:** reference project architectures, do not bundle entire upstream apps or re-license code without reviewing obligations. Download references only when licensing and access permit.

## Real implementation status

Installed baseline: `scripts/film.py` (FFmpeg + approval hash), `scripts/server.py` (loopback API), `assets/editor.html` (Studio), `scripts/engines/html_engine.py` (optional Playwright Chromium). No authored connector that directly invokes paid generative models, no full vector timeline animation system, and no FFmpeg replacement engine shipped.
