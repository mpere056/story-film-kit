"""One fresh context per film and task. No playlists, film labels, comparisons or combined grade.

python -B solo.py prepare PANEL CACHE SEED voluntary|ending VIEWERS_PER_FILM [words] [neutral]
python -B solo.py turn PANEL SEAT ["answer"]     one step for a viewer that reads pictures and heard words
python -B solo.py stills PANEL                   once, before using look
python -B solo.py look PANEL SEAT ["a1" "a2"..]  same steps for read-only agents: every answer so far, saves nothing
python -B solo.py collect PANEL FOLDER           reads look answers out of the agents' own session records (.jsonl)
python -B solo.py report PANEL
words: the viewer reads pictures and the words heard with them.
"""
import base64, hashlib, json, random, re, sys
from pathlib import Path
from collections import Counter
from followup import table
import gate

def read(path):return json.loads(path.read_text(encoding='utf8'))

VERSION = 'isolated-2'
# Our audience is 8 to 25; change AGES for yours. Only age, habit and place vary, never taste: a persona that likes sport or
# mystery would decide the vote for us. These are role prompts, not real children.
AGES = ((8,12),(13,17),(18,25))
PLACES = ('on the sofa','on the bus','in a queue','at the kitchen table','waiting for a friend','between other things')
ACTIONS = ('move_on','replay','send','follow','search','other')
OPEN = ('turn','feeling','change','cost','witness','expected','wanted','confusion','sound','motion')
RATES = ('keep12','keep24','halfway','finished','onemore','save','request8')
MODES = ('voluntary','ending')
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def design(films, seed, per_film, audience='target'):
    # Shuffled blocks spread every title across the run. Every six viewers of a film cover each age band with each
    # habit once. Two cuts of one story get identical viewers, so the cut is the only planned difference.
    if type(per_film)!=int or per_film<2 or per_film%2 or not films:
        raise ValueError('Give an even number of viewers per film, at least two')
    rng = random.Random(seed)
    crowd = {}
    for k in sorted(films):
        r = random.Random(f"{seed}|{films[k].get('pair') or k}")
        start = r.randrange(6)
        crowd[k] = [dict(film=k, habit=('occasional','frequent')[(start+j)%2],
                         **({} if audience=='neutral' else dict(age=r.randint(*AGES[(start+j)%3]), place=r.choice(PLACES))))
                    for j in range(per_film)]
    seats = []
    for j in range(per_film):
        block = [crowd[k][j] for k in sorted(films)]
        rng.shuffle(block)
        seats.extend(block)
    return {f'S{i:04d}':v for i,v in enumerate(seats,1)}

def prepare(root,cache,seed,mode,per_film,medium='sound',audience='target'):
    if mode not in MODES or medium not in ('sound','words') or audience not in ('target','neutral'):
        raise ValueError('voluntary or ending, then a count, then optionally words and neutral')
    from preflight import verify
    cache=cache.resolve()
    verify(cache)
    source=read(cache.parent/'media/private/manifest.json')
    films=source['films']
    seats=design(films,seed,per_film,audience)
    if len({v['normalized'] for v in films.values()})!=len(films):
        raise ValueError('Duplicate film')
    for k,v in films.items():
        if v['segments'][:2]!=[[0,4],[4,12]] or len(v['segments'])<4:
            raise ValueError('Expected the existing long episode packet format')
        if medium=='words' and len(v.get('words',()))!=len(v['segments']):
            raise ValueError('No heard words in this folder. Build it with pack.py')
        v['packets']=[digest(cache/k/f'{j:02d}.json') for j in range(len(v['segments']))]
    root.mkdir(exist_ok=False)
    (root/'answers').mkdir()
    (root/'.gitignore').write_text('screens/\n')
    config=dict(protocol=VERSION,mode=mode,medium=medium,audience=audience,primary=source.get('primary'),
                cache=str(cache),seed=seed,per_film=per_film,films=films,seats=seats)
    (root/'solo.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf8')
    # Coordinator record, never distributed as viewer input.
    table(root/'dispatch.csv',[dict(seat=s,task=root.name+'_'+s,viewer='',finished='',problem='') for s in seats])
    print(mode,medium,audience,len(seats),'separate new agents required')

def hello(info):
    if 'age' not in info:
        return f"You {'frequently' if info['habit']=='frequent' else 'occasionally'} watch short animated fiction. "
    return (f"You are {info['age']}, {info['place']}, flicking through short videos on a phone. You watch animated stories "
            f"{'most days' if info['habit']=='frequent' else 'now and then'}. Like what you like. ")

def fields(text,n):
    z=[v.strip() for v in text.split('|')]
    if len(z)!=n or not all(z):
        raise ValueError(f'Supply {n} pipe-separated fields. Use none or ? when necessary.')
    return z

def stage(config,seat,history):
    info=config['seats'][seat]
    film=info['film']
    src=config['films'][film]
    arm=config['mode']
    voluntary=arm=='voluntary'
    row=dict(seat=seat,film=film,mode=arm,habit=info['habit'],age=info.get('age',''))
    row.update({k:'' for k in (*RATES,'desire','action','first_response','other_action','memory','ending_detail',
                                'exit_reason','probe','clarity','care',*OPEN,'playback')})
    i=0
    windows=src['segments'][1:]
    for j,(_,end) in enumerate(windows):
        last=j==len(windows)-1
        if i==len(history):
            prompt=''
            if j==0:
                prompt=hello(info)
                if not voluntary:prompt+='This is a full viewing. '
            if last:prompt+='After watching, enter end.'
            elif voluntary:prompt+='k keep watching or l leave'
            else:prompt+='Enter k for the next section.'
            return prompt,([0,1] if j==0 else [j+1]),None
        a=history[i];i+=1
        if last and a=='end':break
        if not last and voluntary and a=='l':break
        if last or a!='k':raise ValueError('Invalid viewing response')
    row.update(window=j+1,through_s=end)
    if voluntary:
        row.update(keep12=int(j>0),keep24=int(j>1),halfway=int(end>=src['duration']/2),
                   finished=int(last),onemore=0,save=0,request8=0)
    steps=[]
    if not last:
        steps.append(('exit','What made you leave? Give the moment or say unsure.'))
    elif voluntary:
        steps.append(('free','What would you do immediately after this, if anything? Give one natural action in your own words.'))
        options=list(ACTIONS)
        random.Random(str(config['seed'])+seat).shuffle(options)
        action_prompt='Which best matches your locked first response? Pick one of '+', '.join(options)+ \
                      '. Search means look for the next part now. Send means share. For other add a space and details.'
    else:
        steps.append(('memory','Without reviewing, what one image comes to mind first? none is fine.'))
        steps.append(('evidence','What happened right at the end? Use one concrete detail or unsure.'))
    if last:
        # Saving costs nothing: 160 of 162 finishers saved in one of our rounds. This one has a price.
        offer=['e the next episode of this','n a new video you know nothing about']
        random.Random(str(config['seed'])+seat+'offer').shuffle(offer)
        steps.append(('onemore','You have time for exactly one more video. '+' or '.join(offer)+'? One letter.'))
        steps.append(('rating','Would you save the next episode? s save or p pass, space, desire 0–10.'))
    if last and voluntary:steps.append(('action',action_prompt))
    # Registered question about the edit. Only for viewers who saw the answer, after every viewing decision.
    if src.get('probe') and end>=min(src.get('probe_at',src['duration']),src['duration']):
        steps.append(('probe',src['probe']+' Your own words, one or two sentences. Say unsure if you are.'))
    steps.extend([
        ('story','From what you saw, use 8 pipe-separated fields. Turning point | feeling | what changed | cost | who noticed | what you expect next | what you want next | confusion. Use none or ? freely.'),
        ('craft','Clarity 0–2 | care for a character 0–2 | standout sound or line | standout movement | playback problem. 0 absent, 1 partial, 2 strong, ? unknown. Use none freely, no nominations required.')])
    for kind,prompt in steps:
        if i==len(history):return prompt,[],None
        a=history[i].strip();i+=1
        if not a:raise ValueError('Empty answer')
        if kind=='exit':row['exit_reason']=a
        elif kind=='memory':row['memory']=a
        elif kind=='evidence':row['ending_detail']=a
        elif kind=='free':row['first_response']=a
        elif kind=='probe':row['probe']=a
        elif kind=='onemore':
            if a not in ('e','n'):raise ValueError('Answer e or n')
            row['onemore']=int(a=='e')
        elif kind=='action':
            key,_,extra=a.partition(' ')
            if key not in ACTIONS or bool(extra.strip())!=(key=='other'):
                raise ValueError('Choose one action. Explain only other.')
            row.update(action=key,other_action=extra.strip())
        elif kind=='rating':
            if not re.fullmatch(r'[sp] (10|[0-9])',a):raise ValueError('s or p then space and integer 0–10')
            row.update(save=int(a[0]=='s'),desire=int(a[2:]),request8=int(a[0]=='s' and int(a[2:])>=8))
        elif kind=='story':row.update(zip(OPEN[:8],fields(a,8)))
        else:
            c,b,s,m,p=fields(a,5)
            if any(v not in ('0','1','2','?') for v in (c,b)):raise ValueError('Use 0, 1, 2 or ?')
            row.update(clarity=c,care=b,sound=s,motion=m,playback=p)
    if i!=len(history):raise ValueError('Session is closed')
    return 'done',[],row

def step(root,seat,answer=None):
    config=read(root/'solo.json')
    if config['protocol']!=VERSION or seat not in config['seats']:raise ValueError('Unknown session')
    path=root/'answers'/(seat+'.json')
    history=read(path) if path.exists() else []
    if answer is not None:history.append(answer)
    prompt,indices,_=stage(config,seat,history)
    film=config['seats'][seat]['film']
    packets=[]
    for j in indices:
        f=Path(config['cache'])/film/f'{j:02d}.json'
        if digest(f)!=config['films'][film]['packets'][j]:raise ValueError('Packet changed')
        packets.append(read(f))
    if answer is not None:
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(history),encoding='utf8')
        tmp.replace(path)
    return [prompt,*packets]

def turn(root,seat,answer=None):
    '''Text and picture files instead of a media stream, for agents that cannot take audio.'''
    config=read(root/'solo.json')
    if config['medium']!='words':raise ValueError('This panel needs a viewer that can hear')
    prompt,*packets=step(root,seat,answer)
    if packets:
        history=read(root/'answers'/(seat+'.json')) if (root/'answers'/(seat+'.json')).exists() else []
        indices=stage(config,seat,history)[1]
        words=config['films'][config['seats'][seat]['film']]['words']
        folder=root/'screens'/seat;folder.mkdir(parents=True,exist_ok=True)
        for j,(picture,_) in zip(indices,packets):
            f=folder/f'{j:02d}.jpg';f.write_bytes(base64.b64decode(picture))
            print('LOOK (left to right, then down, two pictures a second):',f.resolve().as_posix())
            print('HEARD:',words[j] or '(no words)')
    print('THEN:' if packets else 'NEXT:',prompt)

def still(config,film,j):
    return hashlib.sha256(f"{config['seed']}|{film}|{j}|{config['films'][film]['packets'][j]}".encode()).hexdigest()[:20]+'.jpg'

def stills(root):
    config=read(root/'solo.json');folder=root/'stills';folder.mkdir()
    (root/'.gitignore').write_text('screens/\nstills/\n')
    for film,v in config['films'].items():
        for j in range(len(v['segments'])):
            f=Path(config['cache'])/film/f'{j:02d}.json'
            if digest(f)!=v['packets'][j]:raise ValueError('Packet changed')
            (folder/still(config,film,j)).write_bytes(base64.b64decode(read(f)[0]))

def look(root,seat,answers):
    config=read(root/'solo.json')
    if config['medium']!='words' or seat not in config['seats']:raise ValueError('Unknown seat')
    prompt,indices,_=stage(config,seat,answers);film=config['seats'][seat]['film']
    for j in indices:
        print('LOOK (left to right, then down, two pictures a second):',(root/'stills'/still(config,film,j)).resolve().as_posix())
        print('HEARD:',config['films'][film]['words'][j] or '(no words)')
    print('THEN:' if indices else 'NEXT:',prompt)

def collect(root,folder):
    '''Each viewer's longest valid chain of look commands. Refuses a viewer that changed an earlier answer.'''
    import shlex
    config=read(root/'solo.json');found={}
    for f in sorted(folder.rglob('*.jsonl')):
        chain={}
        for line in f.open(encoding='utf8'):
            if 'solo.py look' not in line:continue
            for block in (json.loads(line).get('message') or {}).get('content') or []:
                if not isinstance(block,dict) or block.get('type')!='tool_use':continue
                try:words=shlex.split(block['input'].get('command',''))
                except ValueError:continue
                if 'look' not in words:continue
                seat,*answers=words[words.index('look')+2:]
                try:stage(config,seat,answers)
                except (ValueError,KeyError):continue
                chain.setdefault(seat,[]).append(answers)
        for seat,steps in chain.items():
            best=max(steps,key=len)
            if any(x!=best[:len(x)] for x in steps):print(seat,'changed an earlier answer:',f.name)
            if stage(config,seat,best)[2] is None:print(seat,'not finished:',f.name);continue
            if seat in found:raise ValueError(f'{seat} was watched twice')
            found[seat]=best
    for seat,best in found.items():
        path=root/'answers'/(seat+'.json')
        if path.exists() and read(path)!=best:raise ValueError(f'{seat} already has other answers')
        path.write_text(json.dumps(best),encoding='utf8')
    print(len(found),'viewers collected')

def flagged(text):
    return text.strip().lower().rstrip('.!') not in ('none','no','no problem','no problems','no issues','0','n/a')

def repeats(rows):
    '''How far the panel behaves like one viewer copied many times.'''
    groups=[[r for r in rows if r['film']==k] for k in sorted({r['film'] for r in rows})]
    done=[r for r in rows if r['finished']]
    return dict(films=len(groups),films_where_everyone_agreed_on_finishing=sum(len({r['finished'] for r in g})==1 for g in groups),
                finishers=len(done),finishers_who_saved=sum(r['save'] for r in done),
                desire_scores_used=dict(sorted(Counter(r['desire'] for r in done).items())))

def report(root):
    c=read(root/'solo.json')
    if c['protocol']!=VERSION or c['mode'] not in MODES or c['seats']!=design(c['films'],c['seed'],c['per_film'],c['audience']):
        raise ValueError('Wrong panel or changed design')
    if {p.stem for p in (root/'answers').glob('*.json')}!=set(c['seats']):
        raise ValueError('Incomplete or unexpected sessions')
    rows=[]
    for seat in c['seats']:
        _,_,row=stage(c,seat,read(root/'answers'/(seat+'.json')))
        if row is None:raise ValueError('Unfinished '+seat)
        rows.append(row)
    voluntary=c['mode']=='voluntary'
    summary=[];windows=[]
    for k,v in c['films'].items():
        a=[r for r in rows if r['film']==k]
        summary.append(dict(film=k,name=v.get('name',k),group=v['group'],cut=v.get('cut',''),mode=c['mode'],n=len(a),
            **{name:sum(r[name] for r in a) for name in (RATES if voluntary else ('onemore','save','request8'))},
            **({'action_n':sum(r['finished'] for r in a),**{key:sum(r['action']==key for r in a) for key in ACTIONS}} if voluntary else {}),
            **{name+suffix:sum(r[name]=='2' if suffix=='_strong' else r[name]!='?' for r in a)
               for name in ('care','clarity') for suffix in ('_strong','_n')},
            playback_flags=sum(flagged(r['playback']) for r in a)))
        if voluntary:
            for j,(start,end) in enumerate(v['segments'][1:],1):
                windows.append(dict(film=k,window=j,start=0 if j==1 else start,end=end,
                                    reached=sum(r['window']>=j for r in a),
                                    left=sum(r['window']==j and not r['finished'] for r in a)))
    table(root/'observations.csv',rows)
    table(root/'summary.csv',summary)
    if voluntary:table(root/'windows.csv',windows)
    result=dict(protocol=VERSION,mode=c['mode'],medium=c['medium'],audience=c['audience'],primary=c['primary'],sessions=len(rows),ranking_allowed=False,
                playback_flags=[r['seat'] for r in rows if flagged(r['playback'])])
    if voluntary:
        result['repeats']=repeats(rows)
        result['action_counts']=dict(Counter(r['action'] for r in rows if r['finished']))
    result['gate']=gate.check(rows,c['films'])
    (root/'checks.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(c['mode'],len(rows),'complete. Gate:',result['gate']['status']+'.','Review playback flags before interpretation.')

if __name__=='__main__':
    op,root,*args=sys.argv[1:];root=Path(root)
    if op=='prepare':
        cache,seed,mode,n,*extra=args
        if set(extra)-{'words','neutral'}:raise SystemExit(__doc__)
        prepare(root,Path(cache),int(seed),mode,int(n),'words' if 'words' in extra else 'sound','neutral' if 'neutral' in extra else 'target')
    elif op=='report':report(root)
    elif op=='stills':stills(root)
    elif op=='collect':collect(root,Path(args[0]))
    elif op=='look':
        sys.stdout.reconfigure(encoding='utf8')
        try:look(root,args[0],args[1:])
        except ValueError as e:print(str(e)+'. Give the same answers again with the last one corrected.')
    elif op=='turn':
        sys.stdout.reconfigure(encoding='utf8')
        seat,*ans=args
        try:turn(root,seat,' '.join(ans) if ans else None)
        except ValueError as e:print(str(e)+'. Nothing was recorded. Run turn with no answer to see the question again.')
    elif op=='encoded':
        seat,*ans=args
        try:print(json.dumps(step(root,seat,bytes.fromhex(ans[0]).decode() if ans else None)))
        except ValueError as e:print(json.dumps([str(e)+' Resume with no argument.']))
        except Exception:print(json.dumps(['Delivery error. Notify coordinator.']))
    else:raise SystemExit(__doc__)
