"""Loopback-only Film2Skill editor API. No external API, no autoinstall."""
import base64, binascii, json, mimetypes, pathlib, re, secrets, sys, urllib.parse, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import film

MAX_BODY=24*1024*1024  # uploads about 16 MiB; put larger source footage in assets/ manually

def serve(project,port=0,open_browser=False):
    project=project.resolve(); film.load(project)
    token=secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,fmt,*args): print('editor:',fmt%args)
        def reply(self,status,body):
            data=json.dumps(body).encode();self.send_response(status)
            self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
        def valid_host(self):
            return bool(re.fullmatch(r'(127\.0\.0\.1|localhost):[0-9]{1,5}',self.headers.get('Host','')))
        def auth(self):
            origin=self.headers.get('Origin')
            host=self.headers.get('Host','')
            return self.valid_host() and (not origin or origin==f'http://{host}') and self.headers.get('X-Film2Skill-Token')==token
        def do_GET(self):
            if not self.valid_host():self.reply(403,{'error':'Invalid host'});return
            name=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
            if name=='/api/assets':
                items=[]
                for folder in ('assets','sources'):
                    directory=project/folder
                    if not directory.exists():continue
                    for item in sorted(directory.rglob('*')):
                        if not item.is_file() or project not in item.resolve().parents:continue
                        relative=item.relative_to(project).as_posix()
                        if relative.startswith(('.', '/')) or '/.' in relative:continue
                        items.append({'path':relative,'bytes':item.stat().st_size,'type':mimetypes.guess_type(item.name)[0] or 'application/octet-stream'})
                        if len(items)>=500: break
                self.reply(200,{'assets':items,'truncated':len(items)>=500});return
            if name=='/api/status':
                try:
                    d=film.load(project);rev=film.digest(project,d)
                    def maybe(name):
                        try:return film.read_json(project/name)
                        except film.FilmError:return None
                    pr=maybe('media/preview.json');ap=maybe('approval.json')
                    self.reply(200,{'revision':rev,'preview':pr,'approval':ap,'approved':bool(ap and ap.get('revision')==rev)})
                except film.FilmError as e:self.reply(422,{'error':str(e)})
                return
            if name=='/api/token':self.reply(200,{'token':token});return
            if name=='/':name='/editor.html'
            try:
                # Serve only project files, never parent files, even via symlinks.
                p=film.within(project,name.lstrip('/'));blob=p.read_bytes()
                mime=mimetypes.guess_type(str(p))[0] or 'application/octet-stream'
                self.send_response(200);self.send_header('Content-Type',mime)
                self.send_header('X-Content-Type-Options','nosniff');self.send_header('Cache-Control','no-store')
                self.send_header('Content-Security-Policy',"default-src 'self' data: blob: 'unsafe-inline'; connect-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; frame-src 'self'; frame-ancestors 'none';")
                self.send_header('Content-Length',str(len(blob)));self.end_headers();self.wfile.write(blob)
            except (FilmErrorLike, OSError) as e:self.reply(404,{'error':str(e)})
        def do_POST(self):
            if not self.auth():self.reply(403,{'error':'Forbidden (CSRF token/origin mismatch)'});return
            p=urllib.parse.urlsplit(self.path).path
            if p not in ('/api/save','/api/preview','/api/approve','/api/render','/api/upload'):
                self.reply(404,{'error':'Unsupported route'});return
            try:
                size=int(self.headers.get('Content-Length','0'))
                if size<0 or size>MAX_BODY: self.reply(413,{'error':'Body too large'});return
                body=json.loads(self.rfile.read(size) or b'{}')
                if p=='/api/upload':
                    name=body.get('name','')
                    if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._ -]{0,120}\.(png|jpe?g|webp|gif|mp4|mov|webm|wav|mp3|aac|flac|ogg|svg)',name,re.I):
                        raise film.FilmError('Unsupported or invalid upload file name')
                    payload=body.get('base64')
                    if not isinstance(payload,str):raise film.FilmError('Missing base64 payload')
                    try: blob=base64.b64decode(payload,validate=True)
                    except binascii.Error as e:raise film.FilmError('Invalid base64 payload') from e
                    if not blob or len(blob)>16*1024*1024:raise film.FilmError('Upload must be 1 B–16 MiB; copy larger assets into the folder manually')
                    dest=project/'assets'/name;dest.parent.mkdir(parents=True,exist_ok=True)
                    with dest.open('xb') as f:f.write(blob)
                    self.reply(200,{'path':str(dest.relative_to(project)).replace('\\','/'),'bytes':len(blob)});return
                if p=='/api/save':
                    d=film.validate_data(project,body);film.atomic_json(project/'project.json',d)
                    self.reply(200,{'saved':True,'revision':film.digest(project,d)});return
                if p=='/api/preview': result=film.preview(project)
                elif p=='/api/approve':result=film.approve(project)
                else:result=film.render_final(project)
                self.reply(200,result)
            except (film.FilmError,ValueError,OSError,RuntimeError) as e:
                self.reply(422,{'error':str(e)})
    # local exception alias for narrow GET handler catches
    FilmErrorLike=film.FilmError
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    print(f'Film2Skill editor: http://127.0.0.1:{server.server_port}/',flush=True)
    print('Loopback only. Ctrl-C to stop.',flush=True)
    try:
        if open_browser: webbrowser.open(f'http://127.0.0.1:{server.server_port}/')
        server.serve_forever()
    finally:server.server_close()
if __name__=='__main__':serve(pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.'))
