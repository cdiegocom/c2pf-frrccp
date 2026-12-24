"""Fifth protocol: classes for cases D to G from the anonymized objectives. -> results/cases_dg.json"""
import csv,json,os
from collections import Counter
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__))
A={'small':.99,'medium':.999,'large':.9999}
def cls(o,k):
    for c,a in A.items():
        if 100*a**k>=o-1e-9: return c
    return 'none'
R=list(csv.DictReader(open(H+'/data/objectives_DG.csv'))); D=json.load(open(H+'/data/design_DG.json'))
f=lambda v:float(v) if v else None
out={'units':len(R),'cases':{}}
for c in 'DEFG':
    r=[x for x in R if x['case']==c]; q=[f(x['request']) for x in r if x['request']]; a=q+[f(x['asynchronous']) for x in r if x['asynchronous']]
    out['cases'][c]=dict(units=len(r),request=len(q),latency=sum(int(x['n_latency'])>0 for x in r),recovery=sum(int(x['n_recovery'])>0 for x in r),
      strictest=max(q),by_target=dict(Counter(map(str,q))),product={k:cls(max(q),k) for k in range(1,6)},product_async={k:cls(max(a),k) for k in (1,5)},
      services={k:dict(Counter(cls(o,k) for o in q)) for k in range(1,6)},design=D[c])
C=out['cases'].values()
out['request']=sum(c['request'] for c in C); out['latency']=sum(c['latency'] for c in C); out['recovery']=sum(c['recovery'] for c in C)
out['services']={k:dict(sum((Counter(c['services'][k]) for c in C),Counter())) for k in range(1,6)}
json.dump(out,open(H+'/results/cases_dg.json','w'),indent=1); print(json.dumps({**out,'cases':{c:{k:v for k,v in x.items() if k!='design'} for c,x in out['cases'].items()}},indent=0))
