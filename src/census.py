"""PROTOCOL9.md. Needs git and network. Usage: python3 census.py workdir -> results/census.json, results/census_candidates.csv, workdir/candidates.json (hunks, not distributed)."""
import csv,json,os,re,shutil,subprocess,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SRC); import mine
SIZE=re.compile(r'instance_?(type|class)|\b(cpu|memory|ram)\b|_size|capacity|desired|storage|replicas|(node|instance|min|max)_?count|\.(nano|micro|small|medium|large|\d*xlarge|metal)\b',re.I)
INT=re.compile(r'^\d+$'); dig=lambda s:re.sub(r'\d+','#',s.strip())
def cand(minus,plus):
    a=[p for p in map(mine.parse,minus) if p and mine.literal(p[1])]; b=[p for p in map(mine.parse,plus) if p and mine.literal(p[1])]; out=[]
    for k,v in a:
        for k2,v2 in b:
            if v==v2: continue
            if k==k2 and (k=='count' or k.endswith('_count') or SIZE.search(k) or SIZE.search(v) or SIZE.search(v2)): out.append(('a',k,v,v2))
            elif INT.match(v) and INT.match(v2): out.append(('b',k if k==k2 else k+' / '+k2,v,v2))
    P={dig(l):l.strip() for l in plus}
    for l in minus:
        d=dig(l)
        if '#' in d and d in P and P[d]!=l.strip() and not l.lstrip().startswith(('#','//')):
            p=mine.parse(l); out.append(('c',p[0] if p else '?',l.strip()[:160],P[d][:160]))
    return out
def one(a):
    k,X,w=a; d=os.path.join(w,k.replace('/','__'))
    try:
        if subprocess.run(['git','clone','-q','--bare','--single-branch','https://github.com/'+k,d],env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GIT_LFS_SKIP_SMUDGE':'1'},capture_output=True,timeout=300).returncode: return k,None
        out={}; txt=mine.git(d,'log','--no-merges','--diff-filter=M','--format=%x01%H','-p','-U0','--no-color','--no-ext-diff','--','*.tf','*.tfvars')
        want={x['commit'] for x in X}
        for b in txt.split('\x01')[1:]:
            h,_,body=b.partition('\n')
            if h not in want: continue
            w_=any(SIZE.search(l) for l in body.split('\n') if l[:1] in '+-' and l[:3] not in ('+++','---')); c=[]; hk=[]
            for q in re.split(r'^@@.*$',body,flags=re.M)[1:]:
                L=q.split('\ndiff --git')[0].split('\n'); r=cand([l[1:] for l in L if l.startswith('-')],[l[1:] for l in L if l.startswith('+')])
                if r: c+=r; hk.append(q[:1500])
            out[h]=(w_,c,hk)
        return k,out
    except subprocess.TimeoutExpired: return k,None
    finally: shutil.rmtree(d,ignore_errors=True)
if __name__=='__main__':
    W=sys.argv[1]; os.makedirs(W,exist_ok=True); repo={}; seen=set()
    for x in csv.DictReader(open(H+'/results/iac_commits.csv')):
        if x['commit'] not in seen: seen.add(x['commit']); repo.setdefault(x['repository'],[]).append(x)
    repo={k:v for k,v in repo.items() if len(v)>=20}; n=Counter(); C=[]; gone=[]; attrs={'N':Counter(),'W':Counter()}
    with ThreadPoolExecutor(6) as ex:
        for i,(k,r) in enumerate(ex.map(one,[(k,v,W) for k,v in sorted(repo.items())]),1):
            if i%100==0: print(i,dict(n),flush=True)
            if r is None: gone.append(k); n['lost']+=len(repo[k]); continue
            for x in repo[k]:
                if x['commit'] not in r: n['lost']+=1; continue
                w,c,hk=r[x['commit']]; s='D' if x['sizing_change'] else 'W' if w else 'N'; n[s]+=1
                if s!='D' and c:
                    n['cand_'+s]+=1; attrs[s].update({q[1] for q in c}); C.append({'stratum':s,'repository':k,'commit':x['commit'],'changes':c,'hunks':hk})
    json.dump({'counts':n,'unavailable':gone,'attributes':{s:a.most_common() for s,a in attrs.items()}},open(H+'/results/census.json','w'),indent=1); json.dump(C,open(W+'/candidates.json','w'))
    with open(H+'/results/census_candidates.csv','w',newline='') as f:
        z=csv.writer(f); z.writerow(['stratum','repository','commit','rules','attributes'])
        for c in C: z.writerow([c['stratum'],c['repository'],c['commit'],''.join(sorted({q[0] for q in c['changes']})),' | '.join(sorted({q[1] for q in c['changes']}))[:300]])
    print(dict(n),len(gone))
