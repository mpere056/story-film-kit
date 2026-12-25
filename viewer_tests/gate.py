"""Can this panel tell known hits from known ordinary films? Titles are the evidence, not seats.

Twenty agents agreeing about one film is still one film. So each title gets one rate, and the question is
whether hits outrank ordinary films more often than shuffled labels would. Fails closed. A pass covers these
titles only and never turns a score into an audience prediction. No target is taken from earlier AI rounds.
"""
from itertools import combinations
from statistics import mean

NEED = 4      # fewest titles on each side; with 3 v 3 even a perfect split has p = 0.05

def share(hits, plain):
    return mean((a>b)+.5*(a==b) for a in hits for b in plain)

def check(rows, films, outcome='onemore'):
    rate = {k:mean(int(r[outcome]) for r in rows if r['film']==k) for k in films if any(r['film']==k for r in rows)}
    side = {g:[rate[k] for k in rate if films[k]['group']==g] for g in ('reference','ordinary','control')}
    hits, plain, quiet = side.values()
    out = dict(outcome=outcome,hits=len(hits),ordinary=len(plain),ranking_allowed=False,rates={k:round(v,3) for k,v in rate.items()})
    if len(hits)<NEED or len(plain)<NEED:
        return dict(out,status='not calibrated',why=f'Needs {NEED}+ known hits and {NEED}+ known ordinary films. A quiet control cannot stand in for ordinary films.')
    seen = share(hits,plain); pool = hits+plain; index = range(len(pool)); splits = list(combinations(index,len(hits)))
    p = mean(share([pool[i] for i in s],[pool[i] for i in index if i not in s]) >= seen-1e-9 for s in splits)
    why = []
    if seen<.75: why.append('A hit beats an ordinary film less than 75% of the time')
    if p>.05: why.append('Shuffled labels do this well more than 5% of the time')
    if quiet and max(quiet)>=mean(hits): why.append('A quiet control does as well as the average hit')
    return dict(out,status='failed' if why else 'passed on these titles only',why='; '.join(why),hit_beats_ordinary=round(seen,3),p=round(p,4))
