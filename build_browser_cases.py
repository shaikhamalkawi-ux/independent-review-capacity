import json,random
from evaluate import run
base=json.load(open('example.json'))
r=random.Random(138907)
cases=[dict(base,alpha=a) for a in range(50)]
cases += [dict(base,N=n,hi=[cap]*5,gamma=g,alpha=a,B=200) for n in range(63,69) for cap in [n,(n+1)//2,(n+3)//4] for g in [9,10] for a in [None,44]]
for _ in range(160):
 m=[r.randrange(1,10) for _ in range(3)]; n=r.randrange(0,10)
 cases.append(dict(m=m,N=n,lo=[0]*3,hi=[n]*3,r=r.randrange(1,4),c=r.randrange(1,4),gamma=r.randrange(0,4),beta=r.randrange(0,5),alpha=r.choice([None,0,2,5]),B=r.randrange(0,20)))
out=[]
for x in cases:
 y=run(x);l='lower_bound' in y;t=y.get('lower_bound',y.get('first_failure'));t=None if t=='infinite' else t
 d='covered' if t is None or x['B']<t else 'inconclusive' if l else 'possible'
 out.append(dict(input=x,threshold=t,lowerBound=l,decision=d))
json.dump(out,open('browser_cases.json','w'),indent=1)
