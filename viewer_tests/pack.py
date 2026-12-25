"""Turn any list of cuts into the packets solo.py serves. Everything stays on this computer.

python -B pack.py LIST.json NEW_FOLDER      then      python -B solo.py prepare NEW_PANEL NEW_FOLDER/cache SEED MODE N

LIST.json (paths are relative to the list):
{"primary":"probe","films":[
 {"name":"Nine old","path":"a.mp4","group":"selected","pair":"nine","cut":"old","probe":"question","key":"right answer","probe_at":60},
 {"name":"Nine new","path":"b.mp4","group":"selected","pair":"nine","cut":"new","probe":"question","key":"right answer","probe_at":60}]}

group: selected (ours), reference (known hit), ordinary (known NOT to be a hit), control (quiet).
stop_frame: optional, cuts an app bumper off the end. probe_at: second by which the answer has been on screen.
Film ids are shuffled and opaque, so no path or packet tells a viewer what they are watching.
"""
import base64, io, json, os, random, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, imageio_ffmpeg, numpy as np
from prepare import digest, probe as length, windows

GROUPS = ('selected','reference','ordinary','control')
CELL = (162,288)       # 117x208 before: captions and small props were hard to read
LIMIT = 960_000        # preflight refuses packets of 1 MB, and more than 1 MB for the first two together
SHARE = (320_000,640_000)
LOCAL = Path(__file__).resolve().parents[1]/'local.sh'
FF = imageio_ffmpeg.get_ffmpeg_exe()
ASR = Path(os.getenv('ASR_PY') or next((l.split('=',1)[1].strip().strip('"') for l in (LOCAL.read_text().splitlines() if LOCAL.exists() else ()) if l.startswith('ASR_PY=')), sys.executable))
LISTEN = '''
import json,sys
import numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
s,_=m.transcribe(np.fromfile(sys.argv[1],np.int16).astype(np.float32)/32768,word_timestamps=True,beam_size=5)
print(json.dumps([[w.word.strip(),w.start] for x in s for w in (x.words or [])]))
'''
TOGETHER = max(1,min(3,(os.cpu_count() or 4)//4))     # films worked on at once, leaving room for other programs

def check(spec):
    films = spec['films']
    for f in films:
        if f.get('group') not in GROUPS: raise ValueError(f"{f.get('name')}: group must be one of {GROUPS}")
        if bool(f.get('pair')) != bool(f.get('cut')): raise ValueError(f"{f['name']}: pair and cut go together")
        if bool(f.get('probe')) != bool(f.get('key')): raise ValueError(f"{f['name']}: a probe needs its key, written before anyone watches")
    if len({f['name'] for f in films}) != len(films): raise ValueError('Two films share a name')
    for pair in {f['pair'] for f in films if f.get('pair')}:
        both = [f for f in films if f.get('pair')==pair]
        if len(both)!=2 or both[0]['cut']==both[1]['cut']: raise ValueError(f'{pair}: a pair is exactly two different cuts')
        if any(both[0].get(k)!=both[1].get(k) for k in ('probe','key','group')): raise ValueError(f'{pair}: both cuts need the same probe, key and group')
    if spec.get('primary') not in ('probe','save','onemore','finished','keep24'): raise ValueError('Register one primary: probe, save, onemore, finished or keep24')
    return films

def pictures(video, segments):
    cap = cv2.VideoCapture(str(video)); fps = cap.get(5); total = int(cap.get(7))
    want = {}                                  # frame number -> window, two a second
    for j,(a,b) in enumerate(segments):
        for i in range(max(1,round((b-a)*2))): want[min(total-1,round((a+(i+.5)/2)*fps))] = j
    out = [[] for _ in segments]; n = 0
    while cap.grab():
        if n in want: out[want[n]].append(cv2.resize(cap.retrieve()[1],CELL,interpolation=cv2.INTER_AREA))
        n += 1
    cap.release()
    if not all(out): raise ValueError(f'{video}: a window has no pictures')
    return out

def packet(path, frames, pcm, limit=LIMIT):
    across = min(6 if len(frames)>9 else 4, len(frames))
    frames = frames + [np.zeros_like(frames[0])]*(-len(frames)%across)
    grid = np.vstack([np.hstack(frames[i:i+across]) for i in range(0,len(frames),across)])
    b = io.BytesIO()
    with wave.open(b,'wb') as w: w.setparams((1,2,16000,0,'NONE','NONE')); w.writeframes(pcm)
    sound = base64.b64encode(b.getvalue()).decode()
    for quality in (85,78,70,60,50):
        text = json.dumps([base64.b64encode(cv2.imencode('.jpg',grid,[cv2.IMWRITE_JPEG_QUALITY,quality])[1]).decode(),sound])
        if len(text) < limit: break
    else: raise ValueError(f'{path} is too large')
    path.write_text(text)

def one(k, f, folder, out):
    """One film: normalised copy, packets, words heard."""
    media = out/'media/private'/k; media.mkdir(); (out/'cache'/k).mkdir()
    src = (folder/f['path']).resolve(); full = media/'full.mp4'
    t = length(src, f.get('stop_frame')); seg = [list(s) for s in windows(t)]
    if len(seg) < 4: raise ValueError(f"{f['name']}: needs at least 26 seconds")
    subprocess.run([FF,'-nostdin','-v','error','-i',str(src),'-t',str(t),'-map','0:v:0','-map','0:a:0','-map_metadata','-1',
        '-vf','scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1',
        '-af','loudnorm=I=-16:TP=-2:LRA=11','-ar','48000','-c:a','aac','-b:a','160k','-c:v','libx264','-crf','17',
        '-pix_fmt','yuv420p','-preset','veryfast',str(full)],check=True)
    pcm = subprocess.check_output([FF,'-nostdin','-v','error','-i',str(full),'-ac','1','-ar','16000','-f','s16le','-'])
    pcm += bytes(max(0,round(t*16000)*2-len(pcm)))
    for j,(frames,(a,b)) in enumerate(zip(pictures(full,seg),seg)):
        packet(out/'cache'/k/f'{j:02d}.json', frames, pcm[round(a*16000)*2:round(b*16000)*2], SHARE[j] if j<2 else LIMIT)
    made = dict({x:f[x] for x in ('name','group','pair','cut','probe','key','probe_at') if x in f},
                source=str(src),sha256=digest(src),normalized=digest(full),duration=t,segments=seg)
    if ASR.exists():                           # words heard, for viewers that cannot take audio
        raw = media/'sound.pcm'; raw.write_bytes(pcm)
        try: heard = json.loads(subprocess.run([str(ASR),'-I','-c',LISTEN,str(raw)],stdout=subprocess.PIPE,text=True,check=True).stdout)
        finally: raw.unlink()
        made['words'] = [' '.join(w for w,s in heard if a<=s<b or (j==len(seg)-1 and s>=b)) for j,(a,b) in enumerate(seg)]
    print(k,f['name'],f'{t:.1f}s',len(seg),'windows',flush=True)
    return made

def build(listing, out):
    spec = json.loads(listing.read_text(encoding='utf8')); films = check(spec)
    order = films[:]; random.Random(digest(listing)).shuffle(order)
    out.mkdir(parents=True, exist_ok=False)
    (out/'.gitignore').write_text('media/\ncache/\n')
    (out/'media/private').mkdir(parents=True); (out/'cache').mkdir()
    ids = [f'F{i:02d}' for i in range(1,len(order)+1)]
    with ThreadPoolExecutor(TOGETHER) as pool:
        made = dict(zip(ids,pool.map(lambda k,f:one(k,f,listing.parent,out),ids,order)))
    if len({v['normalized'] for v in made.values()}) != len(made): raise ValueError('Two entries are the same video')
    if not ASR.exists(): print('No speech-to-text found. Only viewers that can hear may use this folder.')
    (out/'media/private/manifest.json').write_text(json.dumps(dict(primary=spec['primary'],cell=CELL,films=made),indent=1,ensure_ascii=False),encoding='utf8')
    print('Ready. Read the words and look at one packet per film before preparing a panel.')

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit(__doc__)
    build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
