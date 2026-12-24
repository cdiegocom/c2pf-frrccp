"""Draws the sample of PROTOCOL4.md, part 1. Needs git and network. Usage: python3 sample_human.py workdir -> results/human_strata.json, workdir/sample.json (with diffs; not for coders)."""
import csv, json, os, random, re, shutil, subprocess, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
import mine
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); W=sys.argv[1]; os.makedirs(W,exist_ok=True)
SIZE=re.compile(r'instance_?(type|class)|\b(cpu|memory|ram)\b|_size|capacity|desired|storage|replicas|(node|instance|min|max)_?count|\.(nano|micro|small|medium|large|\d*xlarge|metal)\b',re.I)
repo={}; seen=set()
for x in csv.DictReader(open(H+'/results/iac_commits.csv')):
    if x['commit'] not in seen: seen.add(x['commit']); repo.setdefault(x['repository'],[]).append(x)
repo={k:v for k,v in repo.items() if len(v)>=20}
def one(k):
    d=os.path.join(W,k.replace('/','__'))
    try:
        if subprocess.run(['git','clone','-q','--bare','--single-branch','https://github.com/'+k,d],env={**os.environ,'GIT_TERMINAL_PROMPT':'0'},capture_output=True,timeout=300).returncode: return k,None
        out={}; txt=mine.git(d,'log','--no-merges','--diff-filter=M','--format=%x01%H%x02%s','-p','-U0','--no-color','--no-ext-diff','--','*.tf','*.tfvars')
        for b in txt.split('\x01')[1:]:
            h,_,body=b.partition('\n'); out[h.split('\x02')[0]]=any(SIZE.search(l) for l in body.split('\n') if l[:1] in '+-' and l[:3] not in ('+++','---'))
        return k,[(x,out.get(x['commit'])) for x in repo[k]]
    except subprocess.TimeoutExpired: return k,None
    finally: shutil.rmtree(d,ignore_errors=True)
S={'D':[],'W':[],'N':[]}; lost=0
with ThreadPoolExecutor(6) as ex:
    for k,r in ex.map(one,sorted(repo)):
        if r is None: lost+=len(repo[k]); continue
        for x,w in r:
            if w is None: lost+=1; continue
            S['D' if x['sizing_change'] else 'W' if w else 'N'].append(x)
rg=random.Random(20261225); P=[]
for s,n in (('D',35),('W',55),('N',10)): P+=[(s,x) for x in rg.sample(S[s],n)]
rg.shuffle(P)
def show(a):
    s,x=a; d=os.path.join(W,'s_'+x['commit'][:10]); subprocess.run(['git','clone','-q','--bare','--single-branch','https://github.com/'+x['repository'],d],capture_output=True,timeout=300)
    t=mine.git(d,'show','--format=','--diff-filter=M','-U3','--no-color','--no-ext-diff',x['commit'],'--','*.tf','*.tfvars'); m=mine.git(d,'show','-s','--format=%s',x['commit']).strip(); shutil.rmtree(d,ignore_errors=True)
    return {'stratum':s,'repository':x['repository'],'commit':x['commit'],'script':x['sizing_change'],'message':m,'diff':t}
with ThreadPoolExecutor(6) as ex: R=list(ex.map(show,P))
for i,x in enumerate(R,1): x['id']=f'P{i:03d}'
assert all(x['diff'] for x in R) and len({x['commit'] for x in R})==100
json.dump({'strata':{k:len(v) for k,v in S.items()},'lost':lost,'key':[{k:x[k] for k in ('id','stratum','repository','commit','script')} for x in R]},open(H+'/results/human_strata.json','w'),indent=1)
json.dump(R,open(W+'/sample.json','w')); print({k:len(v) for k,v in S.items()},'lost',lost,'diff lines',sorted(x['diff'].count('\n') for x in R)[-8:])
