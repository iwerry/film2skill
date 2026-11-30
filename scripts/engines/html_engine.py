"""Optional deterministic HTML frame renderer using Playwright and FFmpeg.

HTML must define window.film2skillRenderAt = (seconds) => { ... } to seek its animation.
Never automatically install Playwright or Chromium; project HTML is executable code.
"""
import pathlib, shutil, subprocess, tempfile

def render_html(html,output,width,height,fps,duration):
    try: from playwright.sync_api import sync_playwright
    except ImportError as e: raise RuntimeError('HTML engine requires optional Playwright; use FFmpeg layers or install with approval') from e
    if not shutil.which('ffmpeg'): raise RuntimeError('FFmpeg required by HTML engine')
    with tempfile.TemporaryDirectory(prefix='film2skill-frames-') as td, sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=[])
        page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1,service_workers='block')
        # Allow only file navigation. Explicitly block remote network requests.
        page.route('**/*',lambda route:route.abort() if route.request.url.startswith(('http:','https:','ws:','wss:')) else route.continue_())
        page.goto(html.resolve().as_uri(),wait_until='load',timeout=30000)
        if not page.evaluate('typeof window.film2skillRenderAt === "function"'):
            browser.close();raise RuntimeError('HTML scene must provide window.film2skillRenderAt(seconds)')
        count=round(duration*fps)
        for n in range(count):
            page.evaluate('(t) => window.film2skillRenderAt(t)',n/fps)
            page.screenshot(path=str(pathlib.Path(td)/f'frame-{n:06d}.png'),animations='disabled')
        browser.close()
        cp=subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(fps),'-i',str(pathlib.Path(td)/'frame-%06d.png'),'-c:v','libx264','-pix_fmt','yuv420p',str(output)],capture_output=True,text=True)
        if cp.returncode: raise RuntimeError(cp.stderr[-2000:])
