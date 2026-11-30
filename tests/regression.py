#!/usr/bin/env python3
"""Run zero-cost Film2Skill local regression suite. Real FFmpeg output is inspected."""
import copy, json, pathlib, subprocess, sys, tempfile, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import film

class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import shutil
        if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):raise unittest.SkipTest('FFmpeg/ffprobe unavailable')
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(prefix='film2skill-regression-')
        self.addCleanup(self.t.cleanup)
        self.p=pathlib.Path(self.t.name)/'project';film.init(self.p)
    def replace(self,d):film.atomic_json(self.p/'project.json',d)
    def run_cycle(self,d):
        self.replace(d);f=film.preview(self.p)
        self.assertEqual(f['qa']['status'],'passed')
        with self.assertRaises(film.FilmError):film.render_final(self.p)
        a=film.approve(self.p);self.assertEqual(a['revision'],f['revision'])
        r=film.render_final(self.p)
        self.assertEqual(r['qa']['status'],'passed')
        self.assertEqual(r['qa']['dimensions'],[d['canvas']['width'],d['canvas']['height']])
        self.assertEqual(r['qa']['expected_duration'],d['duration'])
        self.assertTrue((self.p/r['file']).exists())
        return r
    def test_coffee_break_horizontal(self):
        d=film.load(self.p);d['duration']=2;d['layers']=[{'id':'background','kind':'shape','start':0,'duration':2,'x':0,'y':0,'w':1,'h':1,'color':'#4c3429'},{'id':'coffee','kind':'text','text':'COFFEE BREAK','start':0,'duration':2,'x':.10,'y':.40,'color':'#ffffff','fontSize':38}];self.run_cycle(d)
    def test_pulso_de_luz_vertical(self):
        d=film.load(self.p);d['canvas'].update(width=360,height=640);d['duration']=1.5;d['layers']=[{'id':'pulse','kind':'shape','start':0,'duration':1.5,'x':.12,'y':.45,'w':.42,'h':.04,'color':'#ffbc58','keyframes':[{'time':.75,'x':.4,'y':.48,'easing':'ease-in-out'}]},{'id':'title','kind':'text','start':0,'duration':1.5,'x':.1,'y':.20,'text':'PULSO DE LUZ','fontSize':25,'color':'#ffffff'}];self.run_cycle(d)
    def test_audio_plus_image(self):
        image=self.p/'assets'/'still.png';audio=self.p/'assets'/'tone.wav'
        subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','color=c=blue:s=320x180','-frames:v','1',str(image)],check=True)
        subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','sine=frequency=440:duration=1','-c:a','pcm_s16le',str(audio)],check=True)
        d=film.load(self.p);d['duration']=1;d['layers']=[{'id':'bg','kind':'image','src':'assets/still.png','start':0,'duration':1,'x':0,'y':0,'w':1,'h':1},{'id':'snd','kind':'audio','src':'assets/tone.wav','start':0,'duration':1,'volume':.3}]
        out=self.run_cycle(d);self.assertTrue(out['qa']['has_audio'])
    def test_prevent_stale_approval_and_missing_assets(self):
        d=film.load(self.p);self.replace(d);film.preview(self.p);film.approve(self.p)
        d['layers'][1]['text']='UNAPPROVED CHANGE';self.replace(d)
        with self.assertRaises(film.FilmError):film.render_final(self.p)
        d['layers'].append({'id':'missing','kind':'video','src':'assets/nothing.mp4','start':0,'duration':1})
        self.replace(d)
        with self.assertRaises(film.FilmError):film.load(self.p)
    def test_path_escape_and_unsupported_motion(self):
        d=film.load(self.p);d['layers'].append({'id':'escape','kind':'image','src':'../../etc/passwd','start':0,'duration':1})
        self.replace(d)
        with self.assertRaises(film.FilmError):film.load(self.p)
        d['layers'].pop();d['layers'][0]['rotation']=40;self.replace(d)
        with self.assertRaises(film.FilmError):film.preview(self.p)
    def test_audio_and_video_source(self):
        video=self.p/'assets'/'clip.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','testsrc2=s=320x180:r=24:d=1','-c:v','libx264','-pix_fmt','yuv420p',str(video)],check=True)
        d=film.load(self.p);d['duration']=1;d['layers']=[{'id':'source','kind':'video','src':'assets/clip.mp4','start':0,'duration':1,'x':0,'y':0,'w':1,'h':1}];self.run_cycle(d)
    def test_html_optional_contract(self):
        html=self.p/'assets'/'scene.html';html.write_text('<!doctype html><div id="screen">A</div><script>window.film2skillRenderAt=t=>document.getElementById("screen").textContent=t.toFixed(2)</script>')
        d=film.load(self.p);d['layers']=[{'id':'html','kind':'html','src':'assets/scene.html','start':0,'duration':3}];film.validate_data(self.p,d)
        try: import playwright.sync_api # noqa
        except ImportError:self.skipTest('Playwright not installed (optional HTML engine)')

if __name__=='__main__': unittest.main(verbosity=2)
