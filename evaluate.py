"""Local command-line calculator. Only standard library and aggregate parameters.
Usage: python evaluate.py example.json
"""
import json,sys
from review_capacity import cross,concentrated,replay,rectangle
def require(ok,message):
    if not ok:raise ValueError(message)
def run(x):
    req={'m','N','lo','hi','r','c','gamma','beta','alpha','B'}
    require(set(x)==req,'Use exactly the fields in example.json. Do not include names or case data.')
    for f in req-{'m','lo','hi'}:
        if f=='alpha' and x[f] is None:continue
        require(type(x[f]) is int and x[f]>=0,'Expected nonnegative integer for '+f)
    m,N,lo,hi,r,c,g,b,a,B=(x[k] for k in ['m','N','lo','hi','r','c','gamma','beta','alpha','B'])
    require(c>0 and r>0,'Positive c and r required.')
    for v in (m,lo,hi):
        require(type(v) is list and len(v)>=2 and all(type(i) is int and i>=0 for i in v),'Pool vectors must be nonnegative integer lists.')
    require(len(lo)==len(hi)==len(m) and all(l<=u for l,u in zip(lo,hi)) and sum(lo)<=N<=sum(hi),'Inconsistent demand bounds.')
    L=max(0,sum(m)-max(m)-g)
    bound=(N==0 or max(0,sum(m)-g)-(r*N-1)//c>2*(r+b-1))
    unrestricted=not any(lo) and min(hi)>=N
    if unrestricted and (a is None or a>=N or bound):
        t,w=concentrated(N,L,r,c,b,a);method='complete eligible pool'
        if t is not None:rectangle(N,L,r,c,b,N if a is None else a)
        pattern=dict(selected_cases=w[0],outside_eligible=w[1]) if w else None
    else:
        t,w,_=cross(m,lo,hi,N,r,c,g,b);method='bounded composition'
        if t is not None:replay(m,r,c,g,b,t,w)
        pattern=dict(mix=w[2],selected=w[3],outside=w[0]) if w else None
        if a is not None and a<N and t is not None and t>0:
            return {'method':'conservative one-sided bound only','lower_bound':t,
                    'decision':'Faculty seats covered under declared assumptions' if B<t else
                    'Inconclusive. Use the general two-sided method or test actual pairs locally.'}
    return {'method':method,'first_failure':'infinite' if t is None else t,'witness':pattern,
            'decision':'Faculty seats covered under declared assumptions' if t is None or B<t else
            'A shortage is possible. Check the actual graph before acting.'}
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Usage: python evaluate.py example.json')
    with open(sys.argv[1]) as f:print(json.dumps(run(json.load(f)),indent=2))
