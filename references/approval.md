# Approval, preview and render integrity

1. Save project JSON and all source assets in project folder.
2. `python scripts/film.py preview PROJECT` checks validity, renders a proxy to `media/`, writes preview provenance with the SHA-256 revision and `ffprobe` QA.
3. Inspect the actual proxy in Studio; compare first/middle/end and scene boundaries. Fix issues and repeat preview after every change.
4. `python scripts/film.py approve PROJECT` after the human genuinely reviews the preview; it stores project/asset revision and preview file hash in `approval.json`. Browser UI approval is a user click; CLI command should only be used following explicit real-world user authorization.
5. `python scripts/film.py render PROJECT` independently recomputes SHA-256 of project and all referenced assets and checks approved preview bytes. Any mismatch blocks render. Final MP4 and QA live in `renders/` only.
6. Never forge approval, render a final export on a stale preview, silently discard unsupported transforms, or claim QA passed without inspecting actual video output.
