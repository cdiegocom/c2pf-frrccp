"""PROTOCOL9.md, amendment 1. Needs git and network. Usage: python3 census_context.py workdir -> workdir/context.json: enclosing block of each same-attribute change in the candidates."""
import json,os,re,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SRC); import mine
from census import SIZE,INT
NOT=re.compile(r'version|port\b|ports|image|cidr|timeout|interval|threshold|ttl|period|description|^source$|^tag$|region|priority|runtime|retention|^ami|_ami|arn|subnet|zone|schedule|message|name$|protocol|url|uri|command|token|password|key$|condition|matcher|^role|rule_no|rule_number|datapoints|volume_type|family|host$|domain|^ip|_ip|address|delay|duration|days|hour|minute|second|cooldown|grace|weight|^sid$|date|chart|error_code|response|status|availability|channel|release|sha|hash|commit|_id$|_ids$|security_group|bucket|path|policy|email|expir|age$|statistic|^type$|length|identity|git_|permission|owners|throughput|iops|percent|recurrence|depth|netnum|users|rate_limit|backoff|_at$|algorithm|engine$|provider|parameter_group|prefix|suffix|title|label|environment$|comment|content|user_data|^id$|target_groups_count|cpu_credits|storage_type|storage_class|storage_encrypted',re.I)
def chain(lines,i):
    ind=lambda s:len(s)-len(s.lstrip()); cur=ind(lines[i]); out=[]
    for j in range(i-1,-1,-1):
        s=lines[j]
        if not s.strip() or s.lstrip().startswith(('#','//','}',']')): continue
        if ind(s)<cur and re.search(r'[\{\[\(]\s*(#.*)?$',s): out.append(re.sub(r'\s+',' ',s.strip())[:90]); cur=ind(s)
        if cur==0: break
    return out[::-1]
def one(a):
    k,X,w=a; d=os.path.join(w,'x_'+k.replace('/','__')); R=[]
    try:
        if subprocess.run(['git','clone','-q','--bare','--single-branch','https://github.com/'+k,d],env={**os.environ,'GIT_TERMINAL_PROMPT':'0'},capture_output=True,timeout=300).returncode: return k,None
        for x in X:
            t=mine.git(d,'show','--format=','--diff-filter=M','-U0','--no-renames','--no-color','--no-ext-diff',x['commit'],'--','*.tf','*.tfvars'); found=[]
            for part in re.split(r'^diff --git ',t,flags=re.M)[1:]:
                m=re.search(r'^\+\+\+ b/(.+)$',part,re.M)
                if not m: continue
                f=m[1]; o,n=(mine.git(d,'show',f"{x['commit']}{r}:{f}").split('\n') for r in ('^','')); side=({},{})
                for h in re.finditer(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',part,re.M):
                    for src,a,k_,S in ((o,h[1],h[2],side[0]),(n,h[3],h[4],side[1])):
                        for q in range(int(a)-1,int(a)-1+int(k_ if k_ is not None else 1)):
                            if q>=len(src): continue
                            v=mine.parse(src[q])
                            if v and mine.literal(v[1]) and not NOT.search(v[0]): S.setdefault((tuple(chain(src,q)),v[0]),[]).append(v[1])
                for key in side[0].keys()&side[1].keys():
                    for v,w_ in zip(side[0][key],side[1][key]):
                        if v!=w_ and (INT.match(v) and INT.match(w_) or SIZE.search(key[1]) or SIZE.search(v) and SIZE.search(w_) or re.fullmatch(r'\d+(\.\d+)?(m|mi|gi|mb|gb|g|k)?',v,re.I)): found.append([key[1],v[:60],w_[:60],list(key[0]),f])
            if found: R.append({'stratum':x['stratum'],'repository':k,'commit':x['commit'],'changes':found})
        return k,R
    except subprocess.TimeoutExpired: return k,None
    finally: shutil.rmtree(d,ignore_errors=True)
if __name__=='__main__':
    W=sys.argv[1]; by={}
    for c in json.load(open(W+'/candidates.json')): by.setdefault(c['repository'],[]).append(c)
    out=[]; bad=[]
    with ThreadPoolExecutor(6) as ex:
        for k,r in ex.map(one,[(k,v,W) for k,v in sorted(by.items())]):
            if r is None: bad.append(k)
            else: out+=r
    json.dump(out,open(W+'/context.json','w')); print(len(out),'commits to read',{s:sum(x['stratum']==s for x in out) for s in 'NW'},'failed',bad)
