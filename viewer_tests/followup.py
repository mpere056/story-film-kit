"""Additional observations, collected only after the exclusive continuation is locked."""
from collections import Counter
import csv,re,statistics
BITS=('replay','share','follow','search_now')
OPEN=('turning_point','feeling','gain','expected','wanted','confusion')
MEASURES=('keep12','keep24','halfway','finished','save','request8','exclusive','recalled','first_memory',*BITS,'clear','attached','sound_pick','motion_pick')
def memory(text,labels):
 if text=='none':return []
 parts=[x.strip() for x in text.split('|')]
 if len(parts)>2:raise ValueError('Two memories maximum')
 out=[]
 for part in parts:
  tag,sep,detail=part.partition(' ')
  if tag not in [*labels,'?'] or not detail.strip():raise ValueError('Use letter, space, image. ? for unsure')
  out.append((tag,detail.strip()))
 return out
def follow(answers,seat,post):
 labels=seat['labels']
 if not post:return 'Next choice locked. Without a list, name up to two remembered images. Use letter space image, separated by | or none. Use ? for uncertain letter.'
 memories=memory(post[0],labels)
 for i,row in enumerate(answers):
  row['letter']=labels[i]
  row['recalled']=int(any(tag==labels[i] for tag,_ in memories))
  row['first_memory']=int(bool(memories) and memories[0][0]==labels[i])
  row['memory']=' / '.join(t for l,t in memories if l==labels[i])
 if len(post)==1:
  return 'For '+', '.join(labels)+' in order, submit four lines in ONE multiline string. Per line use letter|bits(replay,share,follow,search now)|clear0-2|care0-2|turning point or why left|emotion|gain or change|expect next|want to see|confusion. 0=no, 1=partial, 2=strong. Brief. Use none for absent, ? for unknown, no guesses about unseen footage.'
 lines=post[1].strip().splitlines()
 if len(lines)!=4:raise ValueError('Supply four lines in order '+' '.join(labels))
 for i,line in enumerate(lines):
  fields=list(map(str.strip,line.split('|')))
  if len(fields)!=10 or not all(fields):raise ValueError('Need 10 fields for '+labels[i])
  l,b,c,a=fields[:4]
  if l!=labels[i] or not re.fullmatch('[01]{4}',b) or c not in ('0','1','2','?') or a not in ('0','1','2','?'):raise ValueError('Check order, bits, clarity and care on '+labels[i])
  row=answers[i];row.update(zip(BITS,map(int,b)));row.update(zip(OPEN,fields[4:]))
  for name,rating in [('clear',c),('attached',a)]:
   row[name]='' if rating=='?' else int(rating=='2')
   row[name+'_rating']='' if rating=='?' else int(rating)
 if len(post)==2:
  return 'Final, from '+' '.join(labels)+'. Use sound letter|sound or line|motion letter|movement|why your next pick or none|playback issue. Use none freely including instead of letters.'
 if len(post)!=3:raise ValueError('Seat closed')
 v=list(map(str.strip,post[2].split('|')))
 if len(v)!=6 or not all(v) or v[0] not in [*labels,'none'] or v[2] not in [*labels,'none']:raise ValueError('Need 6 fields, use letter or none for sound and motion')
 for key in (0,2):
  if (v[key]=='none')!=(v[key+1]=='none'):raise ValueError('Use none|none if no selection')
 for i,row in enumerate(answers):
  row.update(sound_pick=int(labels[i]==v[0]),motion_pick=int(labels[i]==v[2]),sound=v[1] if labels[i]==v[0] else '',motion=v[3] if labels[i]==v[2] else '',playback=v[5])
  if i==0:row.update(raw_memory=post[0],choice_reason=v[4])
  else:row.update(raw_memory='',choice_reason='')
 return 'done'
def table(path,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def emit(root,rows,m):
 summary=[];metrics=[];times=[]
 for film in sorted({x['film'] for x in rows}):
  group=[x for x in rows if x['film']==film]
  summary.append(dict(film=film,n=len(group),**{k:sum(x[k] for x in group if x[k]!='') for k in MEASURES},clarity_n=sum(x['clear']!='' for x in group),care_n=sum(x['attached']!='' for x in group)))
  for name,subset in [('all',group),('finished',[x for x in group if x['finished']]),('left',[x for x in group if not x['finished']]),*[(h,[x for x in group if x['habit']==h]) for h in ('frequent','occasional')],*[(f'position{j}',[x for x in group if x['slot']==j]) for j in range(1,5)]]:
   for key in MEASURES:
    a=[r[key] for r in subset if r[key]!='']
    metrics.append(dict(film=film,subset=name,measure=key,count=sum(a),answered=len(a),eligible=len(subset),rate=round(sum(a)/len(a),4) if a else ''))
  for j,seg in enumerate(m['sources'][film]['segments'][1:],1):
   here=[x for x in group if x['window']>=j]
   exits=sum(r['window']==j and not r['finished'] for r in here)
   times.append(dict(film=film,window=j,from_s=0 if j==1 else seg[0],through_s=seg[1],reached=len(here),left=exits,finished=sum(x['window']==j and x['finished'] for x in here),at_risk_exit_rate=round(exits/len(here),4) if here else ''))
 table(root/'summary.csv',summary);table(root/'metrics.csv',metrics);table(root/'windows.csv',times)
