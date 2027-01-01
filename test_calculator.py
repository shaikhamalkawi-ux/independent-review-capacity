from evaluate import run
import json
x=json.load(open('example.json'))
for a,t in [(44,'infinite'),(45,223),(46,182),(47,47),(None,47)]:
    y=run(dict(x,alpha=a));assert y['first_failure']==t
x.update(N=63,hi=[32]*5,gamma=10,B=200,alpha=None)
for g,t in [(10,185),(9,217)]:
    y=run(dict(x,gamma=g));assert y['first_failure']==t
assert 'lower_bound' in run(dict(x,alpha=44))
for k,v in [('gamma',-1),('m',[1]),('hi',[0]*5),('extra','x')]:
    try:run(dict(x,**{k:v}));raise AssertionError('invalid input accepted')
    except ValueError:pass
print('Calculator regression and input validation passed.')
