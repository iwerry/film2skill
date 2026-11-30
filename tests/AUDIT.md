# Film2Skill v1.1 audit — 2026-11-30

Based on `creator-skill-universal` 12-point rubric; assessment is not a formal cross-host certification.

| Criterion | Score / 5 | Evidence / caveat |
|---|---:|---|
| Triggering | 5 | Specific motion-video activation and negative boundaries in frontmatter |
| Focus | 4 | One editable audiovisual-production competence, but many media skills are routed |
| Concision | 4 | Nine steps, progressive docs; more advanced editors can be split later |
| Progressive disclosure | 5 | `references/`, `docs/` and `scripts/` consulted only for relevant steps |
| Executability | 5 | Real free CLI/editor/FFmpeg preview → approve → render pipeline |
| Reliability | 4 | ffprobe, hash of timeline+assets, source path confinement, visual checks manual |
| Examples | 5 | Coffee Break, Pulso de Luz and AI character short examples |
| Robustness | 4 | Missing assets/invalid JSON fail; optional engine missing fails honestly |
| Portability | 4 | Agent instruction host-neutral; runnable pipeline still requires local Python/FFmpeg |
| Security | 4 | Loopback API, same-origin token, no paid calls, no auto install; untrusted HTML risk |
| Maintainability | 5 | v1.1 schema optional, versioned references and distinct engine interface |
| Testability | 5 | Positive/negative triggers plus real-media regressions and API checks |

**Self-evaluation: 4.50 / 5**, no criterion below 4. Host trigger prompts are documented, **not** tested across all hosts. Browser Chromium playback in this environment was not runnable because the Playwright Chromium binary was absent, despite the Python package. This is not a limitation of baseline FFmpeg. No paid model/MCP integration or native NLE export was executed.

## Evidence

- FFmpeg and ffprobe real-media tests: `tests/regression.py` tests Coffee Break, Pulso de Luz portrait, audio+image, video, approval mutation and unsafe paths.
- HTTP API test: `tests/api_regression.py` tests CSRF denial, asset listing/upload, proxy QA, approval, render and stale approval rejection.
- JS syntax: `node --check` against extracted Studio inline JavaScript.
- Provider and legal research: ten official GitHub README and repository metadata records summarized in `references/sources.md`; reference code not copied.

## Known risks

- Browser UI interaction not verified with an actual Chromium session here. Editor correctness requires real local manual QA.
- Only the FFmpeg backend was actually exercised; HTML engine only validated as schema and is gated by optional Chromium.
- Color/typography consistency between browser and FFmpeg can differ, especially fonts.
- Subjective scene rhythm, sound taste, motion blur, letterforms and pixel quality need human review.
- Long-running render is synchronous and server has no cancellation/job progress.
- License of Film2Skill itself is an owner decision before public GitHub release.
