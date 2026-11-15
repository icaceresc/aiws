"""Read-only model/rate-limit probe for this eval; no login or credential access."""
import datetime,json,queue,shutil,subprocess,sys,threading
from pathlib import Path
HERE=Path(__file__).resolve().parent
label=sys.argv[1]
q=queue.Queue(); p=subprocess.Popen([shutil.which('codex'),'app-server','--stdio'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf-8')
def reader():
    for line in p.stdout:
        try: q.put(json.loads(line))
        except json.JSONDecodeError: pass
threading.Thread(target=reader,daemon=True).start()
def request(i,method,params):
    p.stdin.write(json.dumps({'id':i,'method':method,'params':params})+'\n'); p.stdin.flush()
    while True:
        row=q.get(timeout=35)
        if row.get('id')==i: return row
result={'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
try:
    request(1,'initialize',{'clientInfo':{'name':'aiws-opt-telemetry','version':'0.9.2'}})
    p.stdin.write(json.dumps({'method':'initialized'})+'\n');p.stdin.flush()
    models=request(2,'model/list',{'includeHidden':False})
    result['model_discovery_error']=models.get('error')
    result['models']=[{k:m.get(k) for k in ('id','model','description','supportedReasoningEfforts','defaultReasoningEffort')} for m in models.get('result',{}).get('data',[]) if m.get('model') in ('gpt-6-luna','gpt-6.1-sol')]
    quota=request(3,'account/rateLimits/read',{})
    result['rate_limits']=quota.get('result',{'UNKNOWN':quota.get('error')})
    result['rate_limits'].pop('accountId',None)
    run=json.loads((HERE/'baseline-D.json').read_text(encoding='utf-8'))
    thread=request(4,'thread/read',{'threadId':run['session_id'],'includeTurns':False})
    t=thread.get('result',{}).get('thread',{})
    result['own_ephemeral_thread_observation']={'threadId':run['session_id'],'error':thread.get('error'),'keys':list(t),
        'configured_model':t.get('model','UNKNOWN'),'configured_effort':t.get('reasoningEffort','UNKNOWN')}
except Exception as exc: result['error']=type(exc).__name__+': '+str(exc)
finally:
    p.stdin.close()
    try:p.wait(timeout=10)
    except subprocess.TimeoutExpired:p.terminate();p.wait(timeout=10)
result['owned_process_exit']=p.returncode
(HERE/f'codex-observation-{label}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('Captured read-only native model, quota and own-thread observations')
