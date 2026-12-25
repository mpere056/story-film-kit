"""Did the new cut do its job? Compares two cuts seen by different viewers.

python -B edit_test.py size                       how many viewers a given improvement needs
python -B edit_test.py sheet PANEL                blind sheet of answers for two separate coders
python -B edit_test.py score PANEL A.csv B.csv    marks the answers, then compares the cuts
python -B edit_test.py compare PANEL OUTCOME      onemore, finished, keep24 ... from the viewing decisions
"""
import csv, json, math, random, sys
from collections import Counter
from pathlib import Path
from followup import table

def load(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def fisher(a,n,b,m):
    """Two-sided exact test for a/n against b/m."""
    t=a+b; whole=math.comb(n+m,t); ways=[math.comb(n,i)*math.comb(m,t-i) for i in range(max(0,t-m),min(n,t)+1)]
    here=math.comb(n,a)*math.comb(m,b)
    return sum(w for w in ways if w<=here)/whole
def wilson(a,n,z=1.96):
    p=a/n; d=1+z*z/n; c=p+z*z/(2*n); w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return (c-w)/d,(c+w)/d
def gap(a,n,b,m):
    """Newcombe 95% range for b/m minus a/n."""
    p,q=a/n,b/m; (l1,u1),(l2,u2)=wilson(a,n),wilson(b,m); d=q-p
    return d,d-math.hypot(q-l2,u1-p),d+math.hypot(u2-q,p-l1)
def power(n,p,q):
    f=lambda k,r:math.comb(n,k)*r**k*(1-r)**(n-k)
    return sum(f(a,p)*f(b,q) for a in range(n+1) for b in range(n+1) if b>a and fisher(a,n,b,n)<=.05)
def verdict(a,n,b,m,names):
    d,lo,hi=gap(a,n,b,m); p=fisher(a,n,b,m)
    say='no clear difference' if p>.05 else f'{names[d>0]} is better'
    return dict(zip(('first','second'),(f'{names[0]} {a}/{n}',f'{names[1]} {b}/{m}')),change=round(d,3),low=round(lo,3),high=round(hi,3),p=round(p,4),reading=say)
def panel(root):
    c=json.loads((root/'solo.json').read_text(encoding='utf8')); return c,load(root/'observations.csv')
def pairs(c):
    got={}
    for k,v in c['films'].items():
        if v.get('pair'): got.setdefault(v['pair'],{})[v['cut']]=k
    if not got: raise SystemExit('No pairs in this panel')
    # The order cuts were listed in is not kept, so sort: "new" / "old", "v1" / "v2". Read the names, not the side.
    return {p:sorted(x.items()) for p,x in got.items()}
def note(c,outcome):
    return 'registered outcome' if c.get('primary')==outcome else f"EXPLORATORY: the registered outcome was {c.get('primary')}"

def size():
    print('Viewers per cut -> new-cut rate needed for an 80% chance of noticing (old cut at 25% / 50%)')
    for n in (6,8,12,16,24,40):
        print(f'{n:3d} per cut',*['%5s'%next((f'{q}%' for q in range(int(p*100)+1,101) if power(n,p,q/100)>=.8),'never') for p in (.25,.5)])
    print('Agents of one model agree with each other more than people do, so treat these as the best case.')
def sheet(root):
    c,rows=panel(root); got=[r for r in rows if r['probe']]
    if not got: raise SystemExit('No probe answers in this panel')
    random.Random(f"{c['seed']}sheet").shuffle(got)
    for name in ('coding.csv','coding_private.csv'):
        if (root/name).exists(): raise SystemExit(f'{name} already exists')
    table(root/'coding.csv',[dict(id=f'Q{i:03d}',question=c['films'][r['film']]['probe'],right_answer=c['films'][r['film']]['key'],answer=r['probe'],code='') for i,r in enumerate(got,1)])
    table(root/'coding_private.csv',[dict(id=f'Q{i:03d}',seat=r['seat'],film=r['film']) for i,r in enumerate(got,1)])
    print(len(got),'answers. Give coding.csv alone to two coders. Never coding_private.csv.')
def score(root,first,second):
    c,_=panel(root); key=load(root/'coding_private.csv'); marks=[]
    for f in (first,second):
        m={r['id']:r['code'].strip() for r in load(f)}
        if set(m)!={r['id'] for r in key} or len(load(f))!=len(key) or set(m.values())-{'0','1','?'}: raise SystemExit(f'{f.name}: every id once, coded 1, 0 or ?')
        marks.append(m)
    n=len(key); same=sum(marks[0][r['id']]==marks[1][r['id']] for r in key)/n
    chance=sum(Counter(marks[0].values())[v]*Counter(marks[1].values())[v] for v in '01?')/n/n
    rows=[dict(r,a=marks[0][r['id']],b=marks[1][r['id']]) for r in key]
    print(f'{note(c,"probe")}. Coders agree on {same:.0%}'+('' if chance==1 else f', kappa {(same-chance)/(1-chance):.2f}'))
    out=[];count=lambda g,ok:sum(map(ok,g))
    each=[dict(film=k,name=c['films'][k].get('name',k),cut=c['films'][k].get('cut',''),answered=len(g),
               both_coders_right=count(g,lambda r:r['a']==r['b']=='1'),either_coder_right=count(g,lambda r:'1' in (r['a'],r['b'])))
          for k in sorted({r['film'] for r in rows}) for g in [[r for r in rows if r['film']==k]]]
    table(root/'probe_by_film.csv',each)
    for e in each:print(f"{e['name']}: {e['both_coders_right']} to {e['either_coder_right']} of {e['answered']} right")
    if not any(v.get('pair') for v in c['films'].values()):return
    for pair,cuts in pairs(c).items():
        groups=[[r for r in rows if r['film']==k] for _,k in cuts]
        if not all(groups): continue
        for rule,ok in (('both coders say right',lambda r:r['a']==r['b']=='1'),('either coder says right',lambda r:'1' in (r['a'],r['b']))):
            v=[x for g in groups for x in (sum(map(ok,g)),len(g))]
            out.append(dict(pair=pair,outcome='probe: '+rule,**verdict(*v,[name for name,_ in cuts])))
    show(root,'edit_probe.csv',out)
def compare(root,outcome):
    c,rows=panel(root); print(note(c,outcome)); out=[]
    for pair,cuts in pairs(c).items():
        g=[[r[outcome] for r in rows if r['film']==k] for _,k in cuts]
        if any(x=='' for z in g for x in z): raise SystemExit('Not measured for every viewer in this panel')
        v=[x for z in g for x in (sum(map(int,z)),len(z))]
        out.append(dict(pair=pair,outcome=outcome,**verdict(*v,[name for name,_ in cuts])))
    show(root,f'edit_{outcome}.csv',out)
def show(root,name,out):
    table(root/name,out)
    for r in out: print(f"{r['pair']} · {r['outcome']} · {r['first']}, {r['second']} · change {r['change']:+.0%} (could be {r['low']:+.0%} to {r['high']:+.0%}) · p={r['p']} · {r['reading']}")

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    op,*a=sys.argv[1:] or ['']
    if op=='size' and not a: size()
    elif op=='sheet' and len(a)==1: sheet(Path(a[0]))
    elif op=='score' and len(a)==3: score(*map(Path,a))
    elif op=='compare' and len(a)==2: compare(Path(a[0]),a[1])
    else: raise SystemExit(__doc__)
