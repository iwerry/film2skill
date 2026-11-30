#!/usr/bin/env python3
"""Film2Skill editable-first local renderer; no third-party Python packages required."""
import argparse, copy, hashlib, json, math, pathlib, shutil, subprocess, sys, tempfile, re
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
KINDS = {'shape','text','image','video','audio','html'}
SUPPORTED_EASING = {'linear','hold','ease-in','ease-out','ease-in-out'}
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')

class FilmError(Exception): pass

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        raise FilmError((p.stderr or p.stdout or 'command failed')[-4000:])
    return p.stdout

def read_json(path):
    try: return json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, OSError) as e: raise FilmError(f'Cannot read {path}: {e}') from e

def atomic_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False,suffix='.json') as f:
        json.dump(data,f,indent=2,ensure_ascii=False); f.write('\n'); tmp=pathlib.Path(f.name)
    tmp.replace(path)

def within(project, relative, must_exist=True):
    if not isinstance(relative,str) or not relative or '\\' in relative or '\x00' in relative or relative.startswith(('/','~')):
        raise FilmError(f'Invalid relative asset path: {relative!r}')
    fp=(project/relative).resolve()
    if fp == project.resolve() or project.resolve() not in fp.parents:
        raise FilmError(f'Asset outside project: {relative}')
    if must_exist and not fp.is_file(): raise FilmError(f'Missing asset: {relative}')
    return fp

def finite(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def validate_data(project, d):
    if not isinstance(d,dict): raise FilmError('Project must be a JSON object')
    c=d.get('canvas')
    if not isinstance(c,dict): raise FilmError('Missing canvas')
    for k in ('width','height','fps'):
        v=c.get(k)
        if type(v)!=int or v<1 or v>8192: raise FilmError(f'Invalid canvas.{k}')
    if c['width']%2 or c['height']%2 or c['fps']>120: raise FilmError('Canvas width/height must be even; FPS <= 120')
    if not HEX.fullmatch(c.get('background','')): raise FilmError('canvas.background must be #RRGGBB')
    D=d.get('duration')
    if not finite(D) or not 0<D<=3600: raise FilmError('duration must be positive and at most 3600 seconds')
    layers=d.get('layers')
    if not isinstance(layers,list) or len(layers)>1000: raise FilmError('layers must be an array of <=1000 elements')
    ids=set()
    for n,l in enumerate(layers):
        if not isinstance(l,dict): raise FilmError(f'layer {n} invalid')
        name=l.get('id')
        if not isinstance(name,str) or not name or name in ids: raise FilmError(f'Duplicate/invalid layer id {name!r}')
        ids.add(name); kind=l.get('kind')
        if kind not in KINDS: raise FilmError(f'{name}: unsupported kind {kind!r}')
        start=l.get('start'); dur=l.get('duration')
        if not finite(start) or not finite(dur) or not 0<=start<D or not 0<dur<=D-start+1e-6: raise FilmError(f'{name}: invalid start/duration')
        if kind in {'image','video','audio','html'}: within(project,l.get('src'))
        if kind=='text' and not isinstance(l.get('text'),str): raise FilmError(f'{name}: text missing')
        if kind in {'shape','text'} and not HEX.fullmatch(l.get('color','#ffffff')): raise FilmError(f'{name}: invalid color')
        if 'fontFile' in l: within(project,l['fontFile'])
        for k in ('x','y','w','h','opacity','volume','scale','rotation','fontSize'):
            if k in l and not finite(l[k]): raise FilmError(f'{name}: nonfinite {k}')
        if not 0<=l.get('opacity',1)<=1 or l.get('w',1)<=0 or l.get('h',1)<=0 or l.get('scale',1)<=0 or not 0<=l.get('volume',1)<=10: raise FilmError(f'{name}: invalid visual/audio values')
        ks=l.get('keyframes',[])
        if not isinstance(ks,list): raise FilmError(f'{name}: keyframes must be array')
        last=-1
        for k in ks:
            if not isinstance(k,dict) or not finite(k.get('time')) or k['time']<=last or k['time']<0 or k['time']>dur: raise FilmError(f'{name}: keyframes must have strictly ascending times in layer bounds')
            last=k['time']
            if k.get('easing','linear') not in SUPPORTED_EASING: raise FilmError(f'{name}: unsupported easing')
            for prop,val in k.items():
                if prop!='easing' and not finite(val): raise FilmError(f'{name}: invalid keyframe {prop}')
    return d

def load(project): return validate_data(project, read_json(project/'project.json'))

def digest(project,d=None):
    d = d or load(project)
    h=hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
    files={l['src'] for l in d['layers'] if l.get('src')} | {l['fontFile'] for l in d['layers'] if l.get('fontFile')}
    for fn in sorted(files):
        h.update(fn.encode('utf-8'))
        with within(project,fn).open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def ff_color(col): return '0x'+col[1:]

def filter_path(path):
    # ffmpeg drawtext requires escaping colon, quote, comma, bracket and backslash
    return str(path).replace('\\','\\\\').replace(':','\\:').replace("'", "\\'").replace(',','\\,').replace('[','\\[').replace(']','\\]')

def interp_expr(layer,prop,dimension):
    points=[(0.0,layer.get(prop,0.0),'linear')]
    for k in layer.get('keyframes',[]):
        if prop in k: points.append((float(k['time']),float(k[prop]),k.get('easing','linear')))
    points.sort(key=lambda x:x[0]); compact=[]
    for x in points:
        if compact and x[0]==compact[-1][0]: compact[-1]=x
        else: compact.append(x)
    t=f'(t-{layer["start"]})'; expr=f'{compact[-1][1]*dimension:.6f}'
    for (a,x,_),(b,y,easing) in reversed(list(zip(compact,compact[1:]))):
        pct=f'max(0,min(1,({t}-{a})/{b-a}))'
        if easing=='hold': pct='0'
        elif easing=='ease-in': pct=f'pow({pct},2)'
        elif easing=='ease-out': pct=f'(1-pow(1-{pct},2))'
        elif easing=='ease-in-out': pct=f'({pct}*{pct}*(3-2*{pct}))'
        expr=f'if(lt({t},{b}),{x*dimension:.6f}+({(y-x)*dimension:.6f})*{pct},{expr})'
    return expr

def ffmpeg_render(project,d,output,preview=False):
    if not shutil.which('ffmpeg'): raise FilmError('FFmpeg executable not installed')
    W,H,F=(d['canvas'][k] for k in ('width','height','fps')); D=d['duration']
    if preview:
        limit=480
        scale=min(1,limit/max(W,H)); W=max(2,int(W*scale)//2*2);H=max(2,int(H*scale)//2*2)
        F=min(F,24)
    args=['ffmpeg','-y','-hide_banner','-loglevel','error','-filter_complex_threads','1','-f','lavfi','-i',f'color=c={ff_color(d["canvas"]["background"])}:s={W}x{H}:r={F}:d={D}']
    filters=[]; last='0:v'; audio=[]; in_idx=1
    with tempfile.TemporaryDirectory(prefix='film2skill-') as tmp:
        tmp=pathlib.Path(tmp)
        for i,l in enumerate(d['layers']):
            kind=l['kind']; start=l['start']; dur=l['duration']; end=start+dur
            if kind=='html':
                from engines.html_engine import render_html
                html_out=tmp/f'html-{i}.mp4'
                try: render_html(within(project,l['src']),html_out,W,H,F,dur)
                except Exception as e: raise FilmError(f'HTML engine error in layer {l["id"]}: {e}') from e
                kind='video'; src=html_out
            elif kind in {'image','video','audio'}: src=within(project,l['src'])
            else: src=None
            if kind=='audio':
                args+=['-i',str(src)]; filters.append(f'[{in_idx}:a]atrim=duration={dur},asetpts=PTS-STARTPTS,volume={l.get("volume",1)},adelay={round(start*1000)}:all=1[a{i}]')
                audio.append(f'[a{i}]');in_idx+=1;continue
            tag=f'v{i}'; enable=f"enable='gte(t,{start})*lt(t,{end})'"; x=interp_expr(l,'x',W); y=interp_expr(l,'y',H)
            opacity=l.get('opacity',1); color=ff_color(l.get('color','#ffffff'))
            w=max(2,round(l.get('w',1)*W));h=max(2,round(l.get('h',1)*H))
            if any(k in l for k in ('rotation','scale','mask')) or any(any(k in fr for k in ('rotation','scale','opacity','w','h')) for fr in l.get('keyframes',[])):
                raise FilmError(f'{l["id"]}: rotation/scale/animated opacity require HTML engine (do not silently flatten)')
            if kind=='text':
                txt=tmp/f'text-{i}.txt';txt.write_text(l['text'],encoding='utf-8')
                font=f":fontfile='{filter_path(within(project,l['fontFile']))}'" if l.get('fontFile') else ''
                size=max(1,round(l.get('fontSize',48)*(W/d['canvas']['width'])))
                filters.append(f"[{last}]drawtext=textfile='{filter_path(txt)}':expansion=none:fontsize={size}:fontcolor={color}@{opacity}{font}:x='{x}':y='{y}':{enable}[{tag}]")
            else:
                if kind=='shape': args+=['-f','lavfi','-i',f'color=c={color}:s={w}x{h}:r={F}:d={dur}']
                elif kind=='image': args+=['-loop','1','-framerate',str(F),'-i',str(src)]
                elif kind=='video': args+=['-i',str(src)]
                else: raise FilmError(f'Unsupported layer kind {kind}')
                filters.append(f'[{in_idx}:v]scale={w}:{h},format=rgba,colorchannelmixer=aa={opacity},trim=duration={dur},setpts=PTS-STARTPTS+{start}/TB[o{i}]');in_idx+=1
                filters.append(f"[{last}][o{i}]overlay=x='{x}':y='{y}':eof_action=pass:repeatlast=0:{enable}[{tag}]")
            last=tag
        if audio:
            if len(audio)>1: filters.append(''.join(audio)+f'amix=inputs={len(audio)}:normalize=0,apad,alimiter=limit=0.95[aout]')
            else: filters.append(f'{audio[0]}apad,alimiter=limit=0.95[aout]')
        if filters: args+=['-filter_complex',';'.join(filters)]
        args+=['-map',f'[{last}]' if last!='0:v' else '0:v']
        if audio: args+=['-map','[aout]','-c:a','aac','-b:a','160k']
        args+=['-t',str(D),'-r',str(F),'-c:v','libx264','-preset','veryfast' if preview else 'medium','-crf','28' if preview else '18','-pix_fmt','yuv420p','-movflags','+faststart',str(output)]
        output.parent.mkdir(parents=True,exist_ok=True)
        run(args)
        if not output.is_file() or output.stat().st_size<100: raise FilmError('FFmpeg did not create valid output')
    return output

def probe(file):
    if not shutil.which('ffprobe'): raise FilmError('ffprobe is required to inspect rendered files')
    return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))

def qa(project,d,output):
    info=probe(output); vids=[v for v in info.get('streams',[]) if v['codec_type']=='video']
    if not vids: raise FilmError('QA: video track missing')
    duration=float(info['format'].get('duration',0));expected=d['duration']; allowed=max(.15,2/d['canvas']['fps'])
    if abs(duration-expected)>allowed: raise FilmError(f'QA: duration {duration:.3f} differs from {expected}')
    if output.stat().st_size<1000: raise FilmError('QA: unexpectedly small output')
    return {'status':'passed','duration':duration,'expected_duration':expected,'dimensions':[vids[0]['width'],vids[0]['height']],'bytes':output.stat().st_size,'codec':vids[0]['codec_name'],'has_audio':any(x['codec_type']=='audio' for x in info['streams'])}

def contact_sheet(output, target, duration):
    """Sample approximately six positions across the entire film for human review."""
    target.parent.mkdir(parents=True,exist_ok=True)
    fps=max(0.05,6.0/max(0.1,float(duration)))
    # Limit sampling to the actual duration; partial tiles are filled on EOF.
    try:
        run(['ffmpeg','-y','-hide_banner','-v','error','-i',str(output),'-vf',f'fps={fps:.8f},scale=240:-2,tile=3x2','-frames:v','1',str(target)])
        return str(target) if target.exists() else None
    except FilmError: return None

def audio_peaks(output):
    """Non-fatal peak measurements for an independent auditory QA pass."""
    if not shutil.which('ffmpeg'):return None
    cp=subprocess.run(['ffmpeg','-hide_banner','-i',str(output),'-vn','-af','volumedetect','-f','null','-'],capture_output=True,text=True)
    vals=re.findall(r'max_volume:\s*([-+\d.]+) dB',cp.stderr)
    return float(vals[-1]) if vals else None

def preview(project):
    d=load(project); rev=digest(project,d)
    path=project/'media'/f'preview-{rev[:16]}.mp4'
    if not path.exists(): ffmpeg_render(project,d,path,preview=True)
    assessment=qa(project,d,path)
    sheet=contact_sheet(path,project/'media'/f'contact-{rev[:16]}.jpg',d['duration'])
    assessment['contact_sheet']=str(pathlib.Path(sheet).relative_to(project)) if sheet else None
    if assessment['has_audio']: assessment['peak_dbfs']=audio_peaks(path)
    metadata={'revision':rev,'file':str(path.relative_to(project)).replace('\\','/'),'qa':assessment,'created_at':datetime.now(timezone.utc).isoformat()}
    atomic_json(project/'media'/'preview.json',metadata)
    # Any new preview invalidates approval for an old project revision (render always checks equality).
    return metadata

def approve(project):
    d=load(project); rev=digest(project,d); prev=read_json(project/'media'/'preview.json')
    if prev.get('revision')!=rev: raise FilmError('Project or assets changed after preview; generate a fresh preview')
    preview_file=within(project,prev['file'])
    if prev.get('qa',{}).get('status')!='passed' or not preview_file.exists(): raise FilmError('Preview QA missing or failed')
    with preview_file.open('rb') as f: preview_hash=hashlib.file_digest(f,'sha256').hexdigest()
    approval={'revision':rev,'preview_file':prev['file'],'preview_sha256':preview_hash,'approved_at':datetime.now(timezone.utc).isoformat(),'human_approved':True}
    atomic_json(project/'approval.json',approval);return approval

def check_approval(project,d):
    ap=read_json(project/'approval.json')
    if not ap.get('human_approved') or ap.get('revision')!=digest(project,d): raise FilmError('Project modified since approval; new preview and approval required')
    prev=within(project,ap['preview_file'])
    with prev.open('rb') as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
    if sha != ap['preview_sha256']: raise FilmError('Approved preview modified; approval rejected')
    return ap

def render_final(project,output=None):
    d=load(project);approval=check_approval(project,d)
    output=(output or (project/'renders'/f'final-{approval["revision"][:12]}.mp4')).resolve()
    if project.resolve() not in output.parents: raise FilmError('Final render must be inside project/renders')
    if (project/'renders').resolve() not in output.parents: raise FilmError('Final render must be inside renders/')
    ffmpeg_render(project,d,output); result=qa(project,d,output)
    sheet=contact_sheet(output,output.with_name(output.stem+'-contact.jpg'),d['duration'])
    result['contact_sheet']=str(pathlib.Path(sheet).relative_to(project)) if sheet else None
    if result['has_audio']: result['peak_dbfs']=audio_peaks(output)
    report={'file':str(output.relative_to(project)),'revision':approval['revision'],'qa':result,'created_at':datetime.now(timezone.utc).isoformat()}
    atomic_json(output.with_suffix('.json'),report);return report

def init(project):
    if project.exists(): raise FilmError(f'Project already exists: {project}')
    project.mkdir(parents=True)
    for directory in ('media','renders','assets','sources'): (project/directory).mkdir()
    shutil.copyfile(ROOT/'assets'/'project.json',project/'project.json')
    shutil.copyfile(ROOT/'assets'/'editor.html',project/'editor.html')
    (project/'references.json').write_text('[]\n',encoding='utf-8')
    return project

def main():
    a=argparse.ArgumentParser(description='Film2Skill local pipeline')
    a.add_argument('command',choices=['init','validate','preview','approve','render','qa','serve','capabilities'])
    a.add_argument('project',type=pathlib.Path,nargs='?',default=pathlib.Path('.'))
    a.add_argument('--output',type=pathlib.Path)
    args=a.parse_args();p=args.project.resolve()
    try:
        if args.command=='init': print(init(p))
        elif args.command=='capabilities':
            import importlib.util
            print(json.dumps({'ffmpeg':bool(shutil.which('ffmpeg')),'ffprobe':bool(shutil.which('ffprobe')),'html_playwright':importlib.util.find_spec('playwright') is not None,'providers':'discovery only; no paid API configured automatically'},indent=2))
        elif args.command=='serve':
            from server import serve
            serve(p)
        elif args.command=='validate':
            d=load(p);print(json.dumps({'valid':True,'layers':len(d['layers']),'revision':digest(p,d)},indent=2))
        elif args.command=='preview':print(json.dumps(preview(p),indent=2))
        elif args.command=='approve':print(json.dumps(approve(p),indent=2))
        elif args.command=='render':print(json.dumps(render_final(p,args.output),indent=2))
        elif args.command=='qa':
            d=load(p); latest=read_json(p/'media'/'preview.json');print(json.dumps(qa(p,d,within(p,latest['file'])),indent=2))
    except (FilmError,OSError,ValueError,subprocess.CalledProcessError) as e:
        print(f'Film2Skill error: {e}',file=sys.stderr);sys.exit(2)
if __name__=='__main__':main()
