"""PROTOCOL11.md, part B. Controlled Terraform changes with labels known by construction. Needs git and python-hcl2, no network.
Usage: python3 benchmark.py -> results/benchmark_cases.json, results/benchmark.json (deterministic). The detectors run unchanged, on a local repository with one commit per case."""
import json,os,random,shutil,subprocess,sys,tempfile
from collections import OrderedDict
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SRC)
import hcl2
R=random.Random(20261228); pick=R.choice
APP=['orders','billing','search','media','ledger','intake','catalog','reports','gateway','mailer','loyalty','tracking']; ENV=['prod','staging','qa','sandbox']
T3=['t3.micro','t3.large','m5.large','m6i.xlarge','c5.2xlarge','r5.large','t2.small','m5a.4xlarge','c6g.medium','r6i.xlarge']; DB=['db.t3.medium','db.m5.large','db.r5.xlarge','db.r6g.2xlarge','db.t4g.small']
def two(L): return R.sample(L,2)
nm=lambda:pick(APP)+pick(['','_api','_worker','_db','_main'])
def ec2(n,t='t3.micro',extra='',count='',vol=100,tag='core',sg='sg-1',note=''): return f'''{note}resource "aws_instance" "{n}" {{
{count}  ami           = "ami-0a1b2c3d4e5f60718"
  instance_type = "{t}"
  subnet_id     = "subnet-0aa11bb22"

  root_block_device {{
    volume_size = {vol}
    volume_type = "gp3"
  }}

  tags = {{
    Name = "{n}"
    Team = "{tag}"
  }}
{extra}}}
'''
def task(n,cpu=256,mem=512,extra=''): return f'''resource "aws_ecs_task_definition" "{n}" {{
  family                   = "{n}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = {cpu}
  memory                   = {mem}
{extra}  container_definitions    = file("task.json")
}}
'''
def asg(n,a=2,b=2,c=6): return f'''resource "aws_autoscaling_group" "{n}" {{
  name             = "{n}"
  min_size         = {a}
  desired_capacity = {b}
  max_size         = {c}
  health_check_type = "ELB"
  health_check_grace_period = 300
}}
'''
def var(n,v,d='Set by the team'): return f'''variable "{n}" {{
  description = "{d}"
  type        = {'string' if isinstance(v,str) else 'number'}
  default     = {json.dumps(v)}
}}
'''
# ---- operators: name -> (label, function that returns old and new text)
P=OrderedDict(); N=OrderedDict()
def pos(f): P[f.__name__]=f
def neg(f): N[f.__name__]=f
@pos
def instance_type(): n=nm(); a,b=two(T3); return ec2(n,a),ec2(n,b)
@pos
def database_class():
    n=nm(); a,b=two(DB); f=lambda c:f'resource "aws_db_instance" "{n}" {{\n  engine            = "postgres"\n  instance_class    = "{c}"\n  allocated_storage = 100\n}}\n'; return f(a),f(b)
@pos
def processor(): n=nm(); a,b=two([256,512,1024,2048,4096]); return task(n,a,4096),task(n,b,4096)
@pos
def memory(): n=nm(); a,b=two([512,1024,2048,4096,8192]); return task(n,256,a),task(n,256,b)
@pos
def bare_count(): n=nm(); a,b=two([2,3,4,5,6,8]); return ec2(n,count=f'  count         = {a}\n'),ec2(n,count=f'  count         = {b}\n')
@pos
def scaling_limits(): n=nm(); a,b=two([4,6,8,10,12]); k=pick([0,1]); return asg(n,2,2,a),(asg(n,2,2,b) if k else asg(n,3,3,b))
@pos
def disk_size(): n=nm(); a,b=two([20,50,100,200,500]); return ec2(n,vol=a),ec2(n,vol=b)
@pos
def default_of_variable():
    v=pick(['instance_count','worker_nodes','db_storage_gb','task_memory','node_max','web_instance_type','replica_count','vcpu_per_task','disk_gb','fleet_size'])
    a,b=two(T3) if 'type' in v else two([2,3,4,8,16,32,64]); x=var('region_name','us-east-1'); return x+var(v,a),x+var(v,b)
@pos
def map_by_environment():
    v=pick(['desired_tasks','node_count','memory_mb','max_instances','volume_gb']); a,b=two([2,3,4,6,8,10]); f=lambda q:'locals {\n  '+v+' = {\n    prod    = '+str(q)+'\n    staging = 1\n  }\n}\n'; return f(a),f(b)
@pos
def module_argument():
    v=pick(['node_type','instances','worker_count','storage_gb','ram_mb','cores','max_nodes','cluster_size']); a,b=two(T3) if v=='node_type' else two([2,4,8,16,32]); n=nm(); f=lambda q:f'module "{n}" {{\n  source  = "./modules/{n}"\n  {v} = {json.dumps(q)}\n  owner   = "platform"\n}}\n'; return f(a),f(b)
@pos
def several_resources(): n=nm(); a,b=two(T3); c,d=two([2,3,4,6]); return ec2(n,a)+asg(n+'_fleet',c,c,9),ec2(n,b)+asg(n+'_fleet',d,d,9)
@pos
def mixed_with_configuration(): n=nm(); a,b=two(T3); return ec2(n,a,tag='core'),ec2(n,b,tag='growth',vol=100).replace('ami-0a1b2c3d4e5f60718','ami-0ffeeddccbbaa0099')
@pos
def renamed_variable(): a,b=two([2,3,4,8,16]); v=pick(['nodes','workers','instances','replicas']); return var(v,a),var(v+'_total',b)
@pos
def conditional_expression(): n=nm(); a,b=two([2,3,4,6,8]); f=lambda q:ec2(n,count=f'  count         = var.environment == "prod" ? {q} : 1\n'); return f(a),f(b)
@pos
def one_line_object(): a,b=two([256,512,1024,2048]); n=nm(); f=lambda q:f'locals {{\n  services = {{\n    {n} = {{ cpu = {q}, memory = 2048, port = 8080 }}\n  }}\n}}\n'; return f(a),f(b)
@pos
def value_inside_json():
    a,b=two([256,512,1024,2048]); n=nm(); f=lambda q:f'resource "aws_ecs_task_definition" "{n}" {{\n  family                = "{n}"\n  container_definitions = <<EOF\n[\n  {{\n    "name": "{n}",\n    "image": "{n}:latest",\n    "memory": {q},\n    "essential": true\n  }}\n]\nEOF\n}}\n'; return f(a),f(b)
@neg
def tag(): n=nm(); a,b=two(APP); return ec2(n,tag=a),ec2(n,tag=b)
@neg
def description(): v=nm()+'_name'; a,b=two(['Name of the service','Service shown on the bill','Name used in the logs','Name without spaces']); return var(v,'x',a),var(v,'x',b)
@neg
def provider_version(): a,b=two(['4.10','4.67','5.0','5.31','5.80']); f=lambda q:f'terraform {{\n  required_providers {{\n    aws = {{\n      source  = "hashicorp/aws"\n      version = "~> {q}"\n    }}\n  }}\n}}\n'; return f(a),f(b)
@neg
def network_port(): n=nm(); a,b=two([80,443,3000,5432,8080,8443]); f=lambda q:f'resource "aws_security_group_rule" "{n}" {{\n  type              = "ingress"\n  from_port         = {q}\n  to_port           = {q}\n  protocol          = "tcp"\n  cidr_blocks       = ["10.0.0.0/16"]\n  security_group_id = "sg-1"\n}}\n'; return f(a),f(b)
@neg
def comment(): n=nm(); a,b=two(['# 2 instances until March\n','# instance_type = "m5.large"\n','# 512 MB are enough\n','# reviewed by the platform team\n','# count = 4\n']); return ec2(n,note=a),ec2(n,note=b)
@neg
def reformatting(): n=nm(); t=pick(T3); s=ec2(n,t); return s.replace('           = ',' = ').replace('     = ',' = '),s
@neg
def rename_keeping_value(): a=pick([2,3,4,8]); v=pick(['nodes','workers','instances','replicas']); return var(v,a),var(v+'_total',a)
@neg
def value_moved_to_a_variable(): n=nm(); t=pick(T3); s=ec2(n,t); return s,s.replace(f'"{t}"','var.machine_type')+var('machine_type',t)
@neg
def reordered_blocks(): a,b=two(APP); x,y=two(T3); return ec2(a,x)+ec2(b,y),ec2(b,y)+ec2(a,x)
@neg
def number_of_subnets(): n=nm(); a,b=two([2,3,4,6]); f=lambda q:f'resource "aws_subnet" "{n}" {{\n  count      = {q}\n  vpc_id     = "vpc-1"\n  cidr_block = "10.0.${{count.index}}.0/24"\n}}\n'; return f(a),f(b)
@neg
def retention(): n=nm(); a,b=two([7,14,30,60,90]); f=lambda q:f'resource "aws_cloudwatch_log_group" "{n}" {{\n  name              = "/app/{n}"\n  retention_in_days = {q}\n}}\n'; return f(a),f(b)
@neg
def health_check(): n=nm(); a,b=two([2,3,5,10]); f=lambda q:f'resource "aws_lb_target_group" "{n}" {{\n  port     = 80\n  protocol = "HTTP"\n\n  health_check {{\n    healthy_threshold   = {q}\n    unhealthy_threshold = 2\n    interval            = 30\n  }}\n}}\n'; return f(a),f(b)
@neg
def alarm_threshold(): n=nm(); a,b=two([60,70,75,80,90]); f=lambda q:f'resource "aws_cloudwatch_metric_alarm" "{n}" {{\n  alarm_name          = "{n}"\n  metric_name         = "CPUUtilization"\n  threshold           = {q}\n  evaluation_periods  = 2\n}}\n'; return f(a),f(b)
@neg
def image_or_release(): n=nm(); a,b=two(['1.4.2','1.5.0','2.0.1','2.3.7']); f=lambda q:f'module "{n}" {{\n  source    = "./modules/{n}"\n  image_tag = "{q}"\n}}\n'; return f(a),f(b)
@neg
def on_or_off(): n=nm(); a,b=two([0,1]); return ec2(n,count=f'  count         = {a}\n'),ec2(n,count=f'  count         = {b}\n')
@neg
def application_setting():
    v=pick(['max_retries','batch_records','session_limit','log_level','pool_connections','page_length','queue_visibility','rate_per_second','cache_entries','upload_parts']); a,b=two([2,5,10,20,50,100]); return var(v,a),var(v,b)
def cases():
    C=[]
    for lab,G in (('size',P),('not size',N)):
        for k,f in G.items():
            for i in range(10):
                o,n=f(); assert o!=n; [hcl2.loads(t) for t in (o,n)]; C.append({'id':f'{k}-{i}','operator':k,'label':lab,'old':o,'new':n})
    return C
def run(C):
    import mine,census,census_context; from census_reading import read
    from census_result_head import head,CUT
    W=tempfile.mkdtemp(); S=W+'/bench/cases'; os.makedirs(S); g=lambda *a:subprocess.run(['git','-C',S,*a],check=True,capture_output=True,text=True,env={**os.environ,'GIT_AUTHOR_DATE':D[0],'GIT_COMMITTER_DATE':D[0]}).stdout
    D=['2024-01-01T00:00:00Z']; g('init','-q','-b','main'); g('config','user.email','x@x'); g('config','user.name','x'); g('config','commit.gpgsign','false')
    for c in C: open(f'{S}/{c["id"]}.tf','w').write(c['old'])
    g('add','-A'); g('commit','-qm','base'); D[0]='2024-01-02T00:00:00Z'
    for c in C: open(f'{S}/{c["id"]}.tf','w').write(c['new']); g('commit','-qam',c['id']); c['sha']=g('rev-parse','HEAD').strip()
    os.environ.update({'GIT_CONFIG_COUNT':'1','GIT_CONFIG_KEY_0':f'url.file://{W}/bench/.insteadOf','GIT_CONFIG_VALUE_0':'https://github.com/bench/'})
    try:
        _,st,rows=mine.one(('bench/cases','https://github.com/bench/cases',W)); assert st=='included' and len(rows)==len(C); first={r[1]:bool(r[4]) for r in rows}
        X=[{'commit':c['sha']} for c in C]; _,cand=census.one(('bench/cases',X,W)); K=[{'stratum':'x','commit':h} for h,v in cand.items() if v[1]]
        _,ctx=census_context.one(('bench/cases',K,W)); second={}
        for r in ctx:
            v=[ 'no' if CUT.search(head(b)) else read(head(b),a,o,n) for a,o,n,b,_ in r['changes']]; second[r['commit']]='size' if 'size' in v else 'unclear' if 'unclear' in v else 'no'
    finally: shutil.rmtree(W); [os.environ.pop(k) for k in ('GIT_CONFIG_COUNT','GIT_CONFIG_KEY_0','GIT_CONFIG_VALUE_0')]
    for c in C: s=c.pop('sha'); c['first']=first[s]; c['complementary']='not a candidate' if s not in {k['commit'] for k in K} else second.get(s,'candidate without a pair to read'); c['combined']=c['first'] or c['complementary']=='size'
    return C
def score(C,key):
    y=[c['label']=='size' for c in C]; p=[c[key] for c in C]; tp=sum(a and b for a,b in zip(y,p)); fp=sum(b and not a for a,b in zip(y,p)); fn=sum(a and not b for a,b in zip(y,p)); q=tp/(tp+fp); r=tp/(tp+fn)
    return {'tp':tp,'fp':fp,'fn':fn,'tn':len(C)-tp-fp-fn,'precision':q,'recall':r,'f1':2*q*r/(q+r)}
if __name__=='__main__':
    C=run(cases()); O=OrderedDict()
    for c in C: o=O.setdefault(c['operator'],{'label':c['label'],'cases':0,'first':0,'combined':0}); o['cases']+=1; o['first']+=c['first']; o['combined']+=c['combined']
    out={'cases':len(C),'first':score(C,'first'),'combined':score(C,'combined'),'operators':O}
    json.dump(C,open(H+'/results/benchmark_cases.json','w'),indent=1); json.dump(out,open(H+'/results/benchmark.json','w'),indent=1)
    print({k:v for k,v in out.items() if k!='operators'}); [print(k,v) for k,v in O.items()]
