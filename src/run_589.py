"""PROTOCOL12.md, amendment 1. Sends the files made by prepare_589.py to the three models through OpenRouter. Standard library and curl.
Usage: python3 run_589.py folder   (folder has Modelo-*/parte-*.txt; answers go to folder/respostas). The key is asked for, kept in memory only and never written.
A part that already has its answer is not sent again."""
import getpass,glob,hashlib,json,os,re,subprocess,sys,tempfile,threading,time
from concurrent.futures import ThreadPoolExecutor
BASE=os.environ.get('C2PF_TEST_BASE','https://openrouter.ai/api/v1'); BUDGET=4.0; MAXTOK=32000; SEED=20261224
MODELS={'Modelo-1-GPT-6.2':{'model':'openai/gpt-6.2-sol','reasoning':{'effort':'medium'}},
 'Modelo-2-Gemini-3-Flash-Preview':{'model':'google/gemini-3-flash-preview','reasoning':{'effort':'medium'}},
 'Modelo-3-DeepSeek-V3.2':{'model':'deepseek/deepseek-v3.2','reasoning':{'enabled':True},'provider':{'quantizations':['fp8']}}}
LINE=re.compile(r'^[\s|*`]*(Q\d{3})[\s*`]*\|[\s*`]*(positive|negative|unclear)\b',re.I|re.M)
lock=threading.Lock(); spent=[0.0]; say=lambda s:(lock.acquire(),print(s,flush=True),lock.release())
def curl(key,path,body=None):
    """The key goes to curl by its standard input, so it is in no file and in no list of processes."""
    f=None
    try:
        a=['curl','-sS','-m','900','-w','\n%{http_code}','--config','-']
        if body is not None:
            f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False,encoding='utf-8'); json.dump(body,f); f.close(); a+=['-H','Content-Type: application/json','--data-binary','@'+f.name]
        p=subprocess.run(a+[BASE+path],input=f'header = "Authorization: Bearer {key}"\n',capture_output=True,text=True,encoding='utf-8')
        if p.returncode: return 0,{'error':{'message':'sem conexão: '+p.stderr.strip()[:200]}}
        t,_,c=p.stdout.rpartition('\n')
        try: return int(c),json.loads(t)
        except ValueError: return int(c),{'error':{'message':t.strip()[:200]}}
    finally:
        if f: os.unlink(f.name)
def ids(t): return [m.group(1) for m in LINE.finditer(t)]
def part(key,root,name,path):
    cfg=MODELS[name]; q=open(path,encoding='utf-8').read(); want=re.findall(r'^(Q\d{3})$',q,re.M); n=os.path.basename(path)[:-4]; tag=f'{name}, {n}'
    out=f'{root}/respostas/{name}'; os.makedirs(out,exist_ok=True); A=f'{out}/{n}.txt'
    if os.path.exists(A):   # an answer that was received is never replaced
        d=set(want)-set(ids(open(A,encoding='utf-8').read())); say(f'  já estava pronta: {tag}'+(f' (faltam {len(d)} linhas, e fica assim)' if d else '')); return True
    msg=[{'role':'user','content':q}]; text=''; log=[]; tries=0; follow=0; ok=False   # ok: the conversation reached its end
    while True:
        if spent[0]>=BUDGET: say(f'  PAREI em {tag}: o gasto chegou ao limite de US$ {BUDGET:.0f}'); break
        t0=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()); body={**cfg,'messages':msg,'max_tokens':MAXTOK,'seed':SEED,'usage':{'include':True}}
        c,r=curl(key,'/chat/completions',body); ch=(r.get('choices') or [{}])[0]; e=r.get('error') or ch.get('error'); s=(ch.get('message') or {}).get('content') or ''
        with lock: spent[0]+=float((r.get('usage') or {}).get('cost') or 0)
        log.append({'sent_at':t0,'http':c,'request':{k:v for k,v in body.items() if k!='messages'},'prompt_sha256':hashlib.sha256(q.encode()).hexdigest(),'turn':follow+1,'response':r})
        if c!=200 or e or (not s and ch.get('finish_reason')!='length'):
            tries+=1; m=str((e or {}).get('message') if isinstance(e,dict) else e or 'resposta vazia')[:160]
            if c in (400,401,402,403,404) or tries>=4: say(f'  FALHOU: {tag} ({c}: {m})'); break
            time.sleep(0 if 'C2PF_TEST_BASE' in os.environ else 15*tries); continue
        if not str(r.get('model','')).startswith(cfg['model']): say(f"  FALHOU: {tag} (respondeu outro modelo: {r.get('model')})"); break
        text+=('\n' if text else '')+s; miss=set(want)-set(ids(text))
        if not miss: ok=True; break
        if follow==2: ok=True; say(f'  INCOMPLETA: {tag}, faltam {len(miss)} linhas'); break
        follow+=1; msg+=[{'role':'assistant','content':s or '(no answer)'},{'role':'user','content':'continue'}]
    if ok: open(A,'w',encoding='utf-8').write(text+'\n')
    k=1
    while os.path.exists(f'{out}/registro-{n}-{k}.json'): k+=1
    json.dump(log,open(f'{out}/registro-{n}-{k}.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
    if ok: say(f'  pronta: {tag}')
    return ok
def main(root):
    P=[(m,p) for m in MODELS for p in sorted(glob.glob(f'{root}/{m}/parte-*.txt'))]
    if len(P)!=18: sys.exit(f'Encontrei {len(P)} arquivos de perguntas, e deveriam ser 18.')
    print('\nCole a chave do OpenRouter e tecle Enter. Ela não aparece na tela e não é gravada.\n'); key=getpass.getpass('Chave: ').strip()
    if not re.fullmatch(r'[\w.-]{10,}',key): sys.exit('Isso não parece uma chave. Rode de novo.')
    c,r=curl(key,'/key')
    if c!=200: sys.exit('O OpenRouter recusou a chave. Confira e rode de novo.' if c in (401,403) else f"Não consegui falar com o OpenRouter ({c}: {(r.get('error') or {}).get('message','')}).")
    print('\nChave aceita. São 18 envios. Pode deixar esta janela aberta e fazer outra coisa.\n')
    with ThreadPoolExecutor(6) as ex: R=list(ex.map(lambda a:part(key,root,*a),P))
    print(f"\nGasto informado pelo OpenRouter: US$ {spent[0]:.2f}"); print('TUDO PRONTO. Volte ao Claude e escreva: terminei' if all(R) else f'{sum(R)} de 18 prontas. Rode de novo para completar só as que faltam, ou avise o Claude.'); return 0 if all(R) else 1
if __name__=='__main__':
    try: sys.exit(main(os.path.abspath(sys.argv[1])))
    except KeyboardInterrupt: sys.exit('\nInterrompido. O que já ficou pronto está salvo.')
