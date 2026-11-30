#!/usr/bin/env python3
import base64, json, pathlib, re, subprocess, sys, tempfile, time, unittest, urllib.request, urllib.error
ROOT=pathlib.Path(__file__).resolve().parents[1];SCRIPT=ROOT/'scripts'/'film.py'
class LocalAPI(unittest.TestCase):
    def test_endpoints_and_approval(self):
        with tempfile.TemporaryDirectory(prefix='film2skill-http-') as t:
            project=pathlib.Path(t)/'test'
            subprocess.run([sys.executable,str(SCRIPT),'init',str(project)],check=True,capture_output=True)
            server=subprocess.Popen([sys.executable,'-u',str(SCRIPT),'serve',str(project)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            try:
                line=server.stdout.readline();match=re.search(r'http://127.0.0.1:(\d+)/',line)
                self.assertIsNotNone(match,line);base='http://127.0.0.1:'+match.group(1)
                def get(path):return json.loads(urllib.request.urlopen(base+path).read())
                token=get('/api/token')['token'];self.assertGreater(len(token),20)
                status=get('/api/status');self.assertTrue(status['revision']);self.assertFalse(status['approved'])
                def post(path,data={},valid=True):
                    req=urllib.request.Request(base+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json',**({'X-Film2Skill-Token':token} if valid else {})},method='POST')
                    return urllib.request.urlopen(req)
                with self.assertRaises(urllib.error.HTTPError) as ctx:post('/api/approve',valid=False)
                self.assertEqual(ctx.exception.code,403)
                with self.assertRaises(urllib.error.HTTPError) as ctx:post('/api/render')
                self.assertEqual(ctx.exception.code,422)
                blob=base64.b64encode(b'test-upload').decode()
                uploaded=json.loads(post('/api/upload',{'name':'test.png','base64':blob}).read())
                self.assertEqual(uploaded['path'],'assets/test.png')
                self.assertEqual(get('/api/assets')['assets'][0]['path'],'assets/test.png')
                p=json.loads(post('/api/preview').read());self.assertEqual(p['qa']['status'],'passed')
                self.assertTrue((project/p['qa']['contact_sheet']).exists())
                approval=json.loads(post('/api/approve').read());self.assertEqual(p['revision'],approval['revision'])
                rendered=json.loads(post('/api/render').read());self.assertEqual(rendered['qa']['status'],'passed')
                d=json.loads((project/'project.json').read_text());d['layers'][1]['text']='Changed';post('/api/save',d)
                self.assertFalse(get('/api/status')['approved'])
                with self.assertRaises(urllib.error.HTTPError) as ctx:post('/api/render')
                self.assertEqual(ctx.exception.code,422)
                self.assertTrue((project/'renders').is_dir())
            finally:
                server.terminate()
                try:server.wait(timeout=4)
                except subprocess.TimeoutExpired:server.kill()
                server.stdout.close()
if __name__=='__main__':unittest.main(verbosity=2)
