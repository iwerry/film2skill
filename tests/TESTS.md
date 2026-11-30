# Film2Skill v1.1 activation, regression and acceptance test suite

## Positive triggers (must activate)

1. “Create a 15-second motion graphic from this idea, editable before final MP4.”
2. “Turn my camera clip into a cinematic vertical ad with titles and original audio.”
3. “Build a storyboard and editable animation of a glowing pulse.”
4. “Use my connected image model only for shots needing it; otherwise animate via code.”
5. “Import my reference clips, create proxy and show me a preview to approve.”
6. “Create a character-based short with editable overlays and a final render.”

## Negative near-misses (must not activate)

1. “Write an Instagram caption for this finished movie.”
2. “What is the best budget GPU for local AI models?”
3. “Help me rewrite one paragraph of a film review.”
4. “Buy a camera lens.”

## Executable and observable operational cases

- Coffee Break: horizontal clip, scene text and shape compositing, preview at reduced resolution, approved full-res MP4.
- Pulso de Luz: vertical clip, eased x/y keyframes and correct portrait dimensions.
- Source footage: video input asset mixed onto timeline, final MP4.
- Audio: image with sine-tone WAV layer, AAC output and peak sample recorded; no accidental omission.
- Security: reject path traversal, missing assets and unauthorized API POST.
- Approval: reject render without approval; reject stale approval after JSON/asset change.
- Studio API: correct asset upload, listing, preview QA, approval and final render via localhost.
- HTML optional: schema validates, real Chromium frame render depends on installed Playwright browser. Do not mark optional runtime as passed without browser.

## Commands

```bash
python -m unittest discover -s tests -p '*regression.py' -v
node --check /path/to/extracted-studio-script.js  # optional manual JS syntax check
python scripts/film.py capabilities
```

Passing unit/FFmpeg tests does not prove all hosts, visual quality, browser UX or provider connectors work. Manual human visual review still required.
