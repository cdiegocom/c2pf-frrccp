"""Study B of PROTOCOL2.md. Usage: python3 mine.py terrads.sqlite workdir -> results/iac_commits.csv, results/iac_flow.json. Needs git and network."""
import csv, json, os, random, re, shutil, sqlite3, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__))
SIZED=['aws_instance','aws_db_instance','aws_rds_cluster_instance','aws_launch_configuration','aws_launch_template','aws_autoscaling_group','aws_ecs_service','aws_ecs_task_definition','aws_eks_node_group']
RES=re.compile(r'resource\s+"?(%s)"?\s'%'|'.join(SIZED))
KEYS=['instance_type','instance_class','node_type','instance_types','cpu','memory','allocated_storage','max_allocated_storage','volume_size','min_size','max_size','desired_size','desired_capacity','desired_count','min_capacity','max_capacity']
KEY=re.compile(r'(?:^|_)(%s)$'%'|'.join(KEYS))
TYPE=re.compile(r'^(?:db\.|cache\.)?[a-z][a-z0-9\-]{1,8}\.(?:nano|micro|small|medium|large|\d*xlarge|metal)$')
ASG=re.compile(r'^\s*"?([A-Za-z0-9_\-]+)"?\s*[=:]\s*(.+?)\s*,?\s*$')
def parse(line):
    line=re.sub(r'\s(#|//).*$','',line)
    m=ASG.match(line)
    if not m or line.lstrip().startswith(('#','//')): return None
    return m[1].lower().replace('-','_'), re.sub(r'["\'\s\[\]]','',m[2])
literal=lambda v: bool(v) and not re.search(r'(var|local|module|data|each|count|aws_\w+)\.|\$\{|\(|\{',v)
def hunk_change(minus,plus):
    a=[p for p in map(parse,minus) if p]; b=[p for p in map(parse,plus) if p]; used=set()
    for k,v in a:
        for j,(k2,v2) in enumerate(b):
            if j in used or k2!=k: continue
            used.add(j)
            if v!=v2 and literal(v) and literal(v2) and (KEY.search(k) or (all(TYPE.match(x) for x in v.split(',')) and all(TYPE.match(x) for x in v2.split(',')))): return f'{k}: {v} -> {v2}'
            break
    return None
def git(d,*a): return subprocess.run(['git','-C',d,*a],capture_output=True,timeout=240).stdout.decode('utf8','replace')
def commit_rows(d,name):
    # first commit in which a sized resource appears
    log=git(d,'log','--no-merges','--reverse','--format=%H %ct','-G',r'resource[[:space:]]+"?(%s)"?'%'|'.join(SIZED),'--','*.tf')
    if not log.strip(): return 'no sized resource in history',[]
    t0=min(int(l.split()[1]) for l in log.strip().split('\n')); t1=t0+365*86400
    out=git(d,'log','--no-merges','--diff-filter=M','--format=%x01%H %ct','-p','-U0','--no-color','--no-ext-diff','--','*.tf','*.tfvars')
    rows=[]
    for block in out.split('\x01')[1:]:
        head,_,body=block.partition('\n'); sha,ct=head.split(); ct=int(ct)
        if not t0<=ct<t1: continue
        files=re.findall(r'^\+\+\+ b/(.+)$',body,re.M)
        if not files: continue
        hit=None
        for h in re.split(r'^@@.*$',body,flags=re.M)[1:]:
            L=h.split('\ndiff --git')[0].split('\n')
            hit=hunk_change([l[1:] for l in L if l.startswith('-')],[l[1:] for l in L if l.startswith('+')])
            if hit: break
        rows.append([name,sha,ct,files,hit or ''])
    if len(rows)<20: return 'fewer than 20 commits',[]
    for r in rows:
        r[3]=int(any(RES.search(git(d,'show',f'{r[1]}:{f}')) for f in r[3][:60]))
    return 'included',rows
def one(a):
    name,url,w=a; d=os.path.join(w,name.replace('/','__')); env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GIT_LFS_SKIP_SMUDGE':'1'}
    try:
        p=subprocess.run(['git','clone','-q','--bare','--single-branch',url,d],env=env,capture_output=True,timeout=180)
        if p.returncode: return name,'not available',[]
        return (name,)+commit_rows(d,name)
    except subprocess.TimeoutExpired: return name,'timeout',[]
    finally: shutil.rmtree(d,ignore_errors=True)
def frame(db):
    c=sqlite3.connect(db); q=','.join('?'*len(SIZED))
    R=c.execute(f"select distinct r.FullName,r.CloneUrl from Repositories r join Modules m on m.RepositoryId=r.Id join Resources s on s.ModuleId=m.Id where s.ResourceType='Managed' and s.Type in ({q}) and r.SizeInKb<=51200",SIZED).fetchall()
    R.sort(); random.Random(20261224).shuffle(R); return R
if __name__=='__main__':
    db,w=sys.argv[1:3]; n=int(sys.argv[3]) if len(sys.argv)>3 else 8000; os.makedirs(w,exist_ok=True); R=frame(db); flow={}; rows=[]
    with ThreadPoolExecutor(6) as ex:
        for i,(name,st,r) in enumerate(ex.map(one,[(a,b,w) for a,b in R[:n]]),1):
            flow[st]=flow.get(st,0)+1; rows+=r
            if i%100==0: print(i,flow,len(rows),flush=True)
    out=H+('/results/' if n==8000 else '/../../data/test_')
    json.dump({'frame':len(R),'cloned':n,**flow},open(out+'iac_flow.json','w'),indent=1)
    with open(out+'iac_commits.csv','w',newline='') as f:
        x=csv.writer(f); x.writerow(['repository','commit','time','sized_file','sizing_change']); x.writerows(rows)
    print(flow,len(rows))
