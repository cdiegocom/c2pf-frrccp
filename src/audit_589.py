"""One record for each of the 589 commits that were read (PROTOCOL9), with the rule that decided. Usage: python3 audit_589.py -> results/audit_589.csv, results/audit_589_changes.csv."""
import csv,os,re,sys
from collections import Counter,OrderedDict
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SRC)
from census_reading import NOT_SIZE,UNCLEAR
from census_result_head import CUT
KIND=[('instance type',r'(instance|node|vm|machine|worker|controller|bastion|ec2)_?(type|class|flavor|size)s?\b|_vm_size'),('memory',r'mem(ory)?|\bram\b|_mem_|max_acu'),('processor',r'cpu|core'),('storage',r'stor|disk|volume|ebs|_size_gb|size_gb|asm_|fsx|\bsize$|root_device|rds_size|backup_size'),('number of instances, nodes, tasks or replicas',r'count|num|instances|nodes?|replica|asg|desired|capacity|min|max|scale|tasks?|quantity|servers?|agents?|workers?|cluster|masters?|size')]
def why(block,attr,old,new,reading):
    if CUT.search(block): return 'the name of the variable plainly means something else'
    if reading=='no':
        for v in (old,new):
            if v in ('null','n','') or 'random_id' in v or v.startswith(('azurerm_','aws_','http')): return 'one of the values is not a literal size'
        for b,a,w in NOT_SIZE:
            if re.search(b,block) and re.search(a,attr): return w
        return 'switches a whole resource on or off'
    if reading=='unclear': return next(w for b,a,w in UNCLEAR if re.search(b,block) and re.search(a,attr))
    s=(attr if attr not in ('default','value') else block)+' '+(block if attr in ('default','value') or re.fullmatch(r'\w+',attr) else '')
    if re.search(r'\.(nano|micro|small|medium|large|\d*xlarge|metal)|^standard_',old+' '+new,re.I): return 'instance type'
    for t in (attr,block):
        for k,r in KIND:
            if t not in ('default','value') and re.search(r,t,re.I): return k
    return 'read as a size from the block'
KK=list(csv.DictReader(open(H+'/data/census_corrections.csv'))); C=OrderedDict(); X=[]
for x in csv.DictReader(open(H+'/results/census_reading.csv')):
    x['first_reading']=x['reading']; k=next((k for k in KK if k['block']==x['block'] and k['attribute']==x['attribute'] and k['old'] in('*',x['old']) and k['new'] in('*',x['new'])),None)
    if k: x['reading']=k['reading']
    x['reason']='second reading, '+k['why'] if k else why(x['block'],x['attribute'],x['old'],x['new'],x['reading']); X.append(x); C.setdefault((x['stratum'],x['repository'],x['commit']),[]).append(x)
rows=[]
for i,(k,v) in enumerate(C.items(),1):
    d='size' if any(x['reading']=='size' for x in v) else 'unclear' if any(x['reading']=='unclear' for x in v) else 'no'; f=next(x for x in v if x['reading']==d)
    for x in v: x['id']=f'Q{i:03d}'
    rows.append([f'Q{i:03d}',*k,f'https://github.com/{k[1]}/commit/{k[2]}',len(v),d,f['block'],f['attribute'],f['old'],f['new'],f['reason']])
if __name__=='__main__':
    with open(H+'/results/audit_589.csv','w',newline='') as f: w=csv.writer(f); w.writerow('id stratum repository commit url changes decision block attribute old new reason'.split()); w.writerows(rows)
    with open(H+'/results/audit_589_changes.csv','w',newline='') as f:
        w=csv.DictWriter(f,'id stratum repository commit block attribute old new first_reading reading reason'.split()); w.writeheader(); w.writerows(X)
    print(len(rows),Counter(r[6] for r in rows),len(X),Counter(r[5] for r in rows).most_common()[-6:]); print(Counter(r[-1] for r in rows)); print([ (r[7],r[8],r[9]) for r in rows if r[-1]=='read as a size from the block'][:40]); print(max(r[5] for r in rows))
