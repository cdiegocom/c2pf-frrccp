"""Analysis of PROTOCOL4.md. Usage: python3 analyze_human.py dir -> dir/human_results.json and, while there are open items, dir/divergencias.xlsx.
dir holds Parte-1-commits-publicos-avaliador-{1,2}.xlsx and, if done, Parte-2-caso-C-avaliador-{1,2}.xlsx, lista-caso-C.xlsx and divergencias.xlsx (settled)."""
import json, os, sys
import numpy as np
from openpyxl import Workbook, load_workbook
from scipy.stats import beta
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1]; out={}; opened=[]
def read(p,col=2):
    if not os.path.exists(p): return None
    ws=load_workbook(p,data_only=True)['Commits']; return {r[0]:(str(r[col-1]).strip() if r[col-1] else None) for r in ws.iter_rows(min_row=5,values_only=True) if r[0]}
def kappa(a,b):
    c=sorted(set(a)|set(b)); po=np.mean([x==y for x,y in zip(a,b)]); pe=sum(np.mean([x==k for x in a])*np.mean([y==k for y in b]) for k in c); return float('nan') if pe==1 else (po-pe)/(1-pe)
def agree(a,b):
    ids=[i for i in a if a[i] and b.get(i)]; x=np.array([a[i] for i in ids],object); y=np.array([b[i] for i in ids],object); g=np.random.default_rng(20261225)
    q=[]
    for _ in range(10000):
        k=g.integers(0,len(ids),len(ids)); q.append(kappa(x[k],y[k]))
    return {'n':len(ids),'missing':len(a)-len(ids),'agreement':float(np.mean(x==y)),'kappa':float(kappa(x,y)),'ci':[float(v) for v in np.nanquantile(q,[.025,.975])],'categories':{c:[int((x==c).sum()),int((y==c).sum())] for c in sorted(set(x)|set(y))}}
settled={}; f=D+'/divergencias.xlsx'
if os.path.exists(f): settled={r[0]:r[3] for r in load_workbook(f,data_only=True).active.iter_rows(min_row=2,values_only=True) if r[0] and r[3]}
def settle(a,b):
    o={}
    for i in a:
        if a[i] and a[i]==b.get(i): o[i]=a[i]
        elif i in settled: o[i]=settled[i]
        else: opened.append((i,a[i],b.get(i)))
    return o
cp=lambda k,n:[k/n,float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
a,b=(read(f'{D}/Parte-1-commits-publicos-avaliador-{k}.xlsx') for k in (1,2))
if a and b:
    K=json.load(open(H+'/results/human_strata.json')); N=K['strata']; st={x['id']:x['stratum'] for x in K['key']}; s=settle(a,b); w={}; tab={}
    for k in N:
        v=[s[i] for i in st if st[i]==k and s.get(i) in('sim','não')]; tab[k]={'coded':len(v),'yes':v.count('sim')}
    if all(t['coded'] for t in tab.values()):
        g=np.random.default_rng(20261225); T=sum(N.values())
        def est(p): y={k:p[k]*N[k] for k in N}; return [y['D']/N['D'],y['D']/max(sum(y.values()),1e-12),sum(y.values())/T]
        q=np.array([est({k:(0. if k=='N' and not tab[k]['yes'] else g.beta(tab[k]['yes']+.5,tab[k]['coded']-tab[k]['yes']+.5)) for k in N}) for _ in range(10000)]); e=est({k:tab[k]['yes']/tab[k]['coded'] for k in N})
        w={n:[float(e[j]),*[float(v) for v in np.quantile(q[:,j],[.025,.975])]] for j,n in enumerate(('precision','recall','rate'))}
    out['part1']={'between_coders':agree(a,b),'strata':tab,**w}
a,b=(read(f'{D}/Parte-2-caso-C-avaliador-{k}.xlsx') for k in (1,2))
if a and b and any(a.values()):
    s=settle(a,b); v=list(s.values()); n=len(v); out['part2']={'between_coders':agree(a,b),'settled':{c:[v.count(c),*cp(v.count(c),n)[1:]] for c in ('tamanho','outro parâmetro de arquitetura','nenhum dos dois','não dá para saber')},'n':n}
    p=D+'/lista-caso-C.xlsx'
    if os.path.exists(p):
        o={r[0]:r[5] for r in load_workbook(p,data_only=True)['Lista'].iter_rows(min_row=5,max_col=6,values_only=True) if r[0]}
        if any(o.values()): out['part2']['with_author']=agree(s,o)
if opened:
    wb=Workbook(); ws=wb.active; ws.append(['Código','Avaliador 1','Avaliador 2','Decisão conjunta','Motivo'])
    for r in opened: ws.append(list(r)+[None,None])
    wb.save(f if not settled else D+'/divergencias-abertas.xlsx')
out['open_items']=len(opened); json.dump(out,open(D+'/human_results.json','w'),indent=1,ensure_ascii=False); print(json.dumps(out,indent=1,ensure_ascii=False))
