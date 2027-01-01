/* Conditional review capacity. Equivalent to evaluate.py and the R06 cut search.
   Null means no finite admissible first-failure budget. */
(function (root) {
"use strict";
const sum=a=>a.reduce((s,v)=>s+v,0);
const nonneg=x=>Number.isSafeInteger(x)&&x>=0;
function validate(x){
 const {m,N,lo,hi,r,c,gamma,beta,alpha,B}=x;
 if(![m,lo,hi].every(a=>Array.isArray(a)&&a.length>=2&&a.length<=8&&a.every(nonneg))||
 m.length!==lo.length||m.length!==hi.length||!lo.every((l,i)=>l<=hi[i])||
 ![N,r,c,gamma,beta,B].every(nonneg)||r===0||c===0||!(alpha===null||nonneg(alpha))||
 sum(lo)>N||sum(hi)<N) throw Error("Enter consistent nonnegative integer counts and positive quotas. Lower bounds must sum to at most demand; upper bounds must cover demand.");
 if(sum(m)>250||N>250||r>20||c>250||beta>250||gamma>250||B>62500||(alpha!==null&&alpha>250)||hi.some(v=>v>250))throw Error("Browser limits: 250 reviewers/cases, r ≤ 20, and 62,500 excluded pairs.");
}
function rectangle(N,L,r,c,b,a){
 let t=null,w=null; a=a===null?N:a;
 for(let z=1;z<=N;z++)for(let q=0;q<=L;q++){
  const y=Math.max(0,1+c*(L-q)+z*(q-r));
  if(y<=Math.min(z*q,z*b,q*a)&&(t===null||y<t)){t=y;w={selected_cases:z,outside_eligible:q};}
 }
 return {threshold:t,witness:w,cuts:N*(L+1)};
}
function prefix(q,lo,hi,N,r,b,C){
 const order=q.map((_,i)=>i).sort((i,j)=>q[i]-q[j]);
 const n=lo.slice(),z=q.map(()=>0);let left=N-sum(lo),A=0,H=0;const goal=C+1;
 for(const g of order){const inc=Math.min(hi[g]-lo[g],left);n[g]+=inc;left-=inc;}
 for(const g of order){const a=r-q[g],h=r-Math.max(0,q[g]-b);
 if(a>=0)z[g]=n[g];else if(H>=goal||h<=0)break;else z[g]=Math.min(n[g],Math.ceil((goal-H)/h));
 A+=a*z[g];H+=h*z[g];}
 return H>=goal?{threshold:Math.max(0,goal-A),mix:n,selected:z}:null;
}
function cross(m,lo,hi,N,r,c,g,b){
 const M=sum(m),P=m.length,p=r+b-1;let best=null,w=null,count=0;const v=m.map(()=>0);
 function visit(v){
  if(++count>500000)throw Error("Search exceeds 500,000 candidate cuts. Reduce the number of colleges or the local exclusion cap, or run the Python reference.");
  const s=sum(v),C=c*Math.max(0,M-s-g);if(C+1>N*r)return;
  const f=prefix(v.map(y=>s-y),lo,hi,N,r,b,C);
  if(f&&(best===null||f.threshold<best)){best=f.threshold;w={outside:v.slice(),mix:f.mix,selected:f.selected};}
 }
 function rec(i,left){
  if(i===P){visit(v);return;}
  for(let j=0;j<=Math.min(m[i],left);j++){v[i]=j;rec(i+1,left-j);}
 }
 rec(0,2*p);
 for(let i=0;i<P;i++)for(let q=0;q<=Math.min(p,M-m[i]);q++){
  if(m[i]+q<=2*p)continue;let rem=q;const v=m.map((v,j)=>j===i?v:0);
  for(let j=0;j<P;j++)if(j!==i){v[j]=Math.min(m[j],rem);rem-=v[j];}visit(v);
 }
 return {threshold:best,witness:w,cuts:count};
}
function solve(x){
 validate(x);
 const {m,N,lo,hi,r,c,gamma:g,beta:b,alpha:a,B}=x;
 const M=sum(m),L=Math.max(0,M-Math.max(...m)-g),bound=N===0||Math.max(0,M-g)-Math.floor((r*N-1)/c)>2*(r+b-1);
 const unrestricted=lo.every(v=>v===0)&&hi.every(v=>v>=N);
 const reduced=unrestricted&&(a===null||a>=N||bound);
 let result=reduced?rectangle(N,L,r,c,b,a):cross(m,lo,hi,N,r,c,g,b);
 const t=result.threshold,lowerBound=!reduced&&a!==null&&a<N&&t!==null&&t>0;
 return {...result,lowerBound,method:reduced?"Complete eligible pool":lowerBound?"Conservative one-sided bound":"Bounded college composition",spare:c*Math.max(0,M-g)-r*N,
 decision:t===null||B<t?"covered":lowerBound?"inconclusive":"possible",budget:B,eligible:L};
}
const api={solve};if(typeof module!=="undefined")module.exports=api;else root.ReviewCapacity=api;
})(typeof globalThis!=="undefined"?globalThis:this);
