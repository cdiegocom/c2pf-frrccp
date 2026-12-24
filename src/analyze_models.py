"""Analysis of PROTOCOL6.md from data/model_answers.csv -> results/model_check.json"""
import csv,json,os
import numpy as np
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); K=json.load(open(H+'/results/human_strata.json')); N=K['strata']; st={x['id']:x['stratum'] for x in K['key']}; ids=sorted(st); C=('yes','no','unclear'); T=sum(N.values())
A={}
for r in csv.DictReader(open(H+'/data/model_answers.csv')): A.setdefault(r['model'],{})[r['id']]=r
script={i:'yes' if st[i]=='D' else 'no' for i in ids}
def cohen(x,y):
    po=np.mean([a==b for a,b in zip(x,y)]); pe=sum(np.mean([a==k for a in x])*np.mean([b==k for b in y]) for k in C); return float((po-pe)/(1-pe))
def fleiss(M):
    n=M.sum(1)[0]; p=M.sum(0)/M.sum(); P=((M**2).sum(1)-n)/(n*(n-1)); e=(p**2).sum(); return float('nan') if e==1 else float((P.mean()-e)/(1-e))
out={'models':{}}
for m,a in A.items():
    y=[r for r in a.values() if r['answer1']=='yes']; f=lambda k:sum(r[k]=='0' for r in y); v=[i for i in ids if i in a and a[i]['answer1'] in C]; p=[r['path'] for r in a.values() if r['path']!='']
    out['models'][m]=dict(answers=len(v),yes=len(y),literal_fail=f('literal'),exchange_fail=f('exchange'),path_wrong=p.count('0'),paths=len(p),excluded=f('literal')>.1*len(y) or len(ids)-len(v)>10,agree_script=sum(a[i]['answer1']==script[i] for i in v),kappa_script=cohen([a[i]['answer1'] for i in v],[script[i] for i in v]))
U=[m for m in A if not out['models'][m]['excluded']]; assert len(U)==3
M=np.array([[sum(A[m][i]['answer1']==c for m in U) for c in C] for i in ids]); g=np.random.default_rng(20261226); b=[fleiss(M[g.integers(0,len(M),len(M))]) for _ in range(10000)]
out['used']=U; out['fleiss']=[fleiss(M),*map(float,np.nanquantile(b,[.025,.975]))]; out['all_equal']=int((M.max(1)==3).sum()); out['pairs']={f'{x} | {y}':[sum(A[x][i]['answer1']==A[y][i]['answer1'] for i in ids),cohen([A[x][i]['answer1'] for i in ids],[A[y][i]['answer1'] for i in ids])] for k,x in enumerate(U) for y in U[k+1:]}
maj={i:C[int(M[k].argmax())] for k,i in enumerate(ids) if M[k].max()>=2}; out['majority']={'n':len(maj),'yes':sum(v=='yes' for v in maj.values()),'agree_script':sum(maj[i]==script[i] for i in maj),'differ':[[i,st[i],script[i],maj[i]] for i in maj if maj[i]!=script[i]]}
out['disagreements']=[[i,st[i]]+[A[m][i]['answer1'] for m in U] for k,i in enumerate(ids) if M[k].max()<3]
tab={k:[sum(maj.get(i)=='yes' for i in ids if st[i]==k),sum(maj.get(i) in('yes','no') for i in ids if st[i]==k)] for k in N}; out['strata']=tab
def est(p): y={k:p[k]*N[k] for k in N}; return [p['D'],y['D']/sum(y.values()),sum(y.values())/T]
g=np.random.default_rng(20261225); q=np.array([est({k:(0. if k=='N' and not tab[k][0] else g.beta(tab[k][0]+.5,tab[k][1]-tab[k][0]+.5)) for k in N}) for _ in range(10000)]); e=est({k:tab[k][0]/tab[k][1] for k in N})
for j,n in enumerate(('precision','recall','rate')): out[n]=[e[j],*map(float,np.quantile(q[:,j],[.025,.975]))]
json.dump(out,open(H+'/results/model_check.json','w'),indent=1); print(json.dumps(out,indent=0))
