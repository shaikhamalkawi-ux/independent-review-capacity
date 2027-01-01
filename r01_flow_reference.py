"""Standard-library exact seat assignment certificate; case group = (count, seats, eligible reviewer ids).
All scenarios are synthetic except the historical aggregate appeal count used as a scale.
Distinct per-case reviewer assignments, independent slots; no synchrony, no precedence."""
from itertools import product
from collections import deque, defaultdict
from fractions import Fraction
import json, random, csv
from pathlib import Path

def deficit(groups, capacity, corners=True):
    ranges = [(0,n) if corners else range(n+1) for n,r,E in groups]
    best = (0, tuple(0 for _ in groups))
    for z in product(*ranges):
        d = sum(a*r for a,(_,r,E) in zip(z,groups))
        d -= sum(min(c, sum(a for a,(_,r,E) in zip(z,groups) if j in E)) for j,c in enumerate(capacity))
        if d > best[0]: best = (d,z)
    return best

def maxflow_deficit(groups, capacity):
    g = defaultdict(dict)
    def edge(u,v,c):
        g[u][v] = c; g[v][u] = 0
    s,t = 's','t'; demand=0
    for j,c in enumerate(capacity): edge(('reviewer',j),t,c)
    idx=0
    for n,r,E in groups:
        for _ in range(n):
            u=('case',idx); idx+=1; demand+=r; edge(s,u,r)
            for j in E: edge(u,('reviewer',j),1)
    flow=0
    while True:
        p={s:None}; q=deque([s])
        while q and t not in p:
            u=q.popleft()
            for v,c in g[u].items():
                if c>0 and v not in p: p[v]=u; q.append(v)
        if t not in p: break
        v=t; delta=demand
        while v!=s: u=p[v]; delta=min(delta,g[u][v]); v=u
        v=t
        while v!=s: u=p[v]; g[u][v]-=delta; g[v][u]+=delta; v=u
        flow+=delta
    return demand-flow

def main():
    N=[n for n in range(1,10000) if Fraction(545,100)<=Fraction(6300,n)<Fraction(555,100)]
    assert N==list(range(1136,1156))
    scenarios=[]
    for p in (0,1,2,5):
        extra=(p*max(N)+99)//100
        cases=63+extra
        scenarios.append({'label':'constructed additive extra case stress','extra_rate_percent':p,'max_derived_historical_denominator':max(N),'extra_cases_ceiling':extra,'total_cases':cases,'required_seats_if_3_per_case':3*cases})
    c=[32]*6
    cases=[('all_eligible',[(63,3,set(range(6)))]),
           ('restricted_eligibility',[(40,3,{0,1,2}),(23,3,set(range(6)))])]
    examples=[]
    for name,groups in cases:
        d,z=deficit(groups,c)
        assert d==maxflow_deficit(groups,c)==deficit(groups,c,False)[0]
        examples.append({'scenario':name,'synthetic':True,'cases':63,'required_seats':189,'nominal_seats':192,'seat_deficit':d,'witness_case_counts':z,'max_assignable_seats':189-d})
    rng=random.Random(1389)
    checks=0
    for _ in range(1500):
        J=rng.randint(1,5); G=rng.randint(1,4)
        caps=[rng.randrange(0,6) for j in range(J)]
        groups=[(rng.randrange(0,5),rng.randint(1,3),{j for j in range(J) if rng.randrange(2)}) for _ in range(G)]
        a=deficit(groups,caps)[0]
        assert a==deficit(groups,caps,False)[0]==maxflow_deficit(groups,caps)
        checks+=1
    out={'historical_report':{'cases':63,'reported_rate_percent':5.5,'denominator_if_nearest_0_1_pct':N,'denominator_assumption':'round-to-nearest tenth of a percentage point; no exact denominator claimed'},'conditional_scenarios':scenarios,'synthetic_eligibility_examples':examples,'verification':{'random_seed':1389,'generated_small_instances':checks,'exact_methods':'group corners, exhaustive count vectors, and expanded max flow','all_agree':True}}
    Path('results.json').write_text(json.dumps(out,indent=2)+'\n')
    with open('scenario_results.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(scenarios[0]));w.writeheader();w.writerows(scenarios)
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
