"""Exact conditional review capacity calculations. Python 3, standard library.
All demand, capacity and conflict settings in the examples are hypothetical.
None denotes infinite first-failure budget. Counts use a common college order.
"""
from itertools import product
from math import prod
import csv
from pathlib import Path
COLLEGES=['arts','business','engineering','information','medical']

def directory():
    rows=list(csv.DictReader(Path('directory_flags.csv').open()))
    old=list(csv.DictReader(Path('directory_snapshot_R04.csv').open()))
    assert len(rows)==len(old)==193
    screens={'base':[], 'no_lecturers':[], 'no_title':[]}
    for i,(row,prev) in enumerate(zip(rows,old),1):
        assert int(row['row'])==i==int(prev['directory_row'])
        keep=(row['rank'] in ['professor','associate','assistant','lecturer']
              and row['college'] in COLLEGES and row['student_affairs']=='0')
        assert keep==(prev['classification']=='retained')
        if keep:
            assert row['rank']==prev['rank'] and COLLEGES.index(row['college'])+1==int(prev['college_id'])
            screens['base'].append(row)
            if row['rank']!='lecturer':screens['no_lecturers'].append(row)
            if row['leadership_title']=='0':screens['no_title'].append(row)
    return {k:tuple(sum(x['college']==g for x in v) for g in COLLEGES) for k,v in screens.items()}

def endpoint(N,L,r,b):
    """Unrestricted mix after reduction to L available eligible reviewers, c=r."""
    if not N:return None
    if L<max(r,N):return 0
    if L-b<r:return L-r+1
    if L-b>=N:return None
    z=L-b+1
    return min(z*b,N*(L-N+1))+1-r

def concentrated(N,L,r,c,b,alpha=None,target=1):
    """Single complete eligible pool. Return threshold and rectangle sizes."""
    alpha=N if alpha is None else alpha
    best=None;arg=None
    for z in range(1,N+1):
        for q in range(L+1):
            y=max(0,target+c*(L-q)+z*(q-r))
            if y<=min(z*q,z*b,q*alpha) and (best is None or y<best):
                best=y;arg=(z,q)
    return best,arg

def rectangle(N,L,r,c,b,alpha,target=1):
    """Construct balanced deletions, then replay through an expanded network."""
    from r01_flow_reference import maxflow_deficit
    B,w=concentrated(N,L,r,c,b,alpha,target)
    if B is None:return None
    z,q=w;ptr=0;cols=[0]*L;groups=[]
    for i in range(N):
        size=B//z+int(i<B%z) if i<z else 0
        assert size<=b and size<=q
        banned={(ptr+h)%q for h in range(size)}
        ptr+=size
        for j in banned:cols[j]+=1
        groups.append((1,r,set(range(L))-banned))
    assert ptr==B and max(cols,default=0)<=alpha
    d=maxflow_deficit(groups,[c]*L)
    assert d>=target
    return d

def prefix(q,lo,hi,N,r,b,C,target=1):
    """Minimum budget at this reviewer cut. Works for any common r and b."""
    order=sorted(range(len(q)),key=q.__getitem__)
    n=list(lo); left=N-sum(lo)
    for g in order:
        inc=min(hi[g]-lo[g],left);n[g]+=inc;left-=inc
    assert left==0
    z=[0]*len(q);A=H=0;goal=C+target
    for g in order:
        a=r-q[g];h=r-max(0,q[g]-b)
        if a>=0:z[g]=n[g]
        elif H>=goal or h<=0:break
        else:z[g]=min(n[g],(goal-H+h-1)//h)
        A+=a*z[g];H+=h*z[g]
    if H<goal:return None,None
    return max(0,goal-A),(tuple(n),tuple(z),A,H)

def outside(m,bound):
    """All outside-count vectors with sum at most bound, using pruned recursion."""
    v=[0]*len(m)
    def rec(i,left):
        if i==len(m):
            yield tuple(v);return
        for x in range(min(m[i],left)+1):
            v[i]=x
            yield from rec(i+1,left-x)
    yield from rec(0,bound)

def cross(m,lo,hi,N,r,c,gamma,b,target=1,prune=True):
    """Uniform cross-college mix, full absences. Returns B*, witness and cut count."""
    assert len(m)==len(lo)==len(hi)>1 and N>=0 and r>=1 and c>=0 and gamma>=0 and b>=0 and target>0
    assert min(m)>=0 and all(0<=a<=d for a,d in zip(lo,hi)) and sum(lo)<=N<=sum(hi)
    M=sum(m);P=len(m);p=r+b-1
    def cuts():
        if not prune:
            yield from product(*(range(x+1) for x in m));return
        yield from outside(m,2*p)
        for g in range(P):
            for q in range(min(p,M-m[g])+1):
                if m[g]+q<=2*p:continue
                v=[0]*P;v[g]=m[g];rem=q
                for j in range(P):
                    if j!=g:
                        v[j]=min(m[j],rem);rem-=v[j]
                yield tuple(v)
    best=None;w=None;count=0
    for v in cuts():
        count+=1;s=sum(v);C=c*max(0,M-s-gamma)
        if C+target>N*r:continue
        q=tuple(s-x for x in v)
        y,path=prefix(q,lo,hi,N,r,b,C,target)
        if y is not None and (best is None or y<best):
            best=y;w=(v,C)+path
    return best,w,count

def replay(m,r,c,gamma,b,B,w,target=1):
    """Construct a conflict set and verify the target by independent expanded flow."""
    from r01_flow_reference import maxflow_deficit
    v,C,n,z,A,H=w;allids=set(range(sum(m)));start=0;out=set();pools=[]
    for x,y in zip(m,v):
        pools.append(set(range(start,start+x)));out.update(range(start,start+y));start+=x
    shocks=set(sorted(allids-out)[:gamma]);caps=[0 if j in shocks else c for j in sorted(allids)]
    left=B;groups=[];loads=[0]*sum(m)
    for g,num in enumerate(n):
        E=allids-pools[g];crossings=sorted(out & E)
        for i in range(num):
            size=min(left,b,len(crossings)) if i<z[g] else 0
            rem=set(crossings[:size]);left-=size
            for j in rem:loads[j]+=1
            groups.append((1,r,E-rem))
    assert left==0 and sum(loads)==B and sum(caps[j] for j in allids-out)==C
    check=maxflow_deficit(groups,caps)
    assert check>=target and (B==0 or check==target)
    return check,max(loads,default=0)
