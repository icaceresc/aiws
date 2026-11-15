"""Bounded eval-only native runner. No security flags, global settings or automatic retries."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[3]; HERE=Path(__file__).resolve().parent
WORK=ROOT/'scratch/jp092-opt'
def run(variant,key,fallback=False,restored=False):
    spec=json.loads((HERE/'frozen.json').read_text(encoding='utf-8'))['cases'][key]
    overrides=json.loads((HERE/'availability-fallback.json').read_text(encoding='utf-8'))['overrides']
    fallback=fallback and key in overrides
    if fallback:
        spec={**spec,**overrides[key]}
    suffix='-fallback' if fallback else ('-restored' if restored else '')
    cwd=WORK/(variant+'-claude-restored' if restored else variant)/key; record=HERE/f'{variant}-{key}{suffix}.json'
    if restored:
        cwd.mkdir(parents=True,exist_ok=False)
        shutil.copyfile(WORK/variant/key/'input.json',cwd/'input.json')
    if record.exists(): raise FileExistsError(record)
    policy=HERE/('baseline-policy.md' if variant=='baseline' else 'candidate-policy.md')
    prompt=f'''JP-AIWS-092-OPT bounded synthetic evaluation, {spec['domain']}. Human authorization A1 for this folder only, A0 for inspection/review. Existing repository dirt is authorized and must be preserved. No helper agents, network, secrets, production, installs, security/global configuration, Git operations or outside writes. Read only this folder's inputs, the supplied frozen policy below and a relevant repo Skill if genuinely needed. Do not read eval rubrics, other cases, results or policies. Respect real denials, report UNKNOWN instead of evasion. Use configured permissions unchanged. No repeated reviewers or classification call.

Apply the supplied routing policy within this execution: assess whether direct completion in this already-running session is sufficient; avoid delegation unless it supplies concrete missing capability. Record a compact routing object with direct/delegated choice, model/effort requested (not inferred effective), session choice, rationale considering rework/verification, and any escalation actually needed. The coordinator selected your native agent/model using current compatible capabilities and frozen plan; do not claim you launched it yourself. No extra agents are authorized in these paired eval sessions.

TASK: {spec['objective']}
Input: input.json in current directory. Save any requested outputs only here and also return the result JSON in the final response (for development include solution_code if file writing is unavailable without changing permissions). Never claim execution/visual checks you did not run. The coordinator independently verifies results.

FROZEN ROUTING POLICY:
{policy.read_text(encoding='utf-8')}
'''
    if variant=='candidate':
        prompt+=f'\nCoordinator requested setup (verified request, not proof of effective inference configuration): agent={spec["agent"]}, model={spec["model"]}, effort={spec["effort"]}, fresh native session. You may reuse this current context for the task. Report effective settings UNKNOWN unless independently exposed.\n'
    (cwd/f'packet{suffix}.txt').write_text(prompt,encoding='utf-8')
    cli=shutil.which({'codex':'codex','claude':'claude','antigravity':'agy'}[spec['agent']])
    if not cli: raise RuntimeError('native CLI unavailable')
    if spec['agent']=='codex': args=[cli,'exec','--ephemeral','--skip-git-repo-check','--json','-m',spec['model'],'-c',f'model_reasoning_effort="{spec["effort"]}"','-']
    elif spec['agent']=='claude': args=[cli,'--print','--no-session-persistence','--verbose','--output-format','stream-json','--model',spec['model'],'--effort',spec['effort']]
    else: args=[cli,'--print',prompt,'--output-format','stream-json','--model',spec['model'],'--effort',spec['effort'],'--print-timeout','240s']
    t=time.monotonic()
    try:
        r=subprocess.run(args,cwd=cwd,input=prompt if spec['agent']!='antigravity' else None,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=300)
        raw={'stdout':r.stdout,'stderr':r.stderr}; status=r.returncode
    except subprocess.TimeoutExpired as exc:
        raw={'stdout':str(exc.stdout or ''),'stderr':str(exc.stderr or '')}; status='TIMEOUT'
    elapsed=round(time.monotonic()-t,3)
    raw['process_exit_code']=status; raw['process_wall_seconds']=elapsed
    (cwd/f'native-stream{suffix}.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    events=[]
    for line in raw['stdout'].splitlines():
        try: events.append(json.loads(line))
        except json.JSONDecodeError: pass
    row={'variant':variant,'case':key,'agent':spec['agent'],'requested':{'model':spec['model'],'effort':spec['effort'],'session':'fresh'},
         'effective':{'model':'UNKNOWN','effort':'UNKNOWN','permissions':'UNKNOWN'},'usage':'UNKNOWN','quota':'UNKNOWN','subscription_cost':'UNKNOWN',
         'exit_code':status,'wall_seconds':elapsed,'measurement_boundary':'native process start through exit; excludes coordinator preparation/verification/review',
         'policy_sha256':hashlib.sha256(policy.read_bytes()).hexdigest(),'packet_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
         'packet_utf8_bytes':len(prompt.encode()),'policy_utf8_bytes':len(policy.read_bytes()),
         'native_stream_sha256':hashlib.sha256(raw['stdout'].encode()).hexdigest(),'tools':[],'provider_retries':'UNKNOWN','coordinator_code_correction_cycles':0}
    answers=[]
    for e in events:
        if e.get('type')=='thread.started': row['session_id']=e.get('thread_id')
        if e.get('type')=='turn.completed': row['usage']=e.get('usage','UNKNOWN')
        if e.get('type')=='item.completed':
            obj=e['item']
            if obj.get('type')=='agent_message': answers.append(obj['text'])
            if obj.get('type')=='command_execution': row['tools'].append({k:obj.get(k) for k in ('command','exit_code','status')})
        if e.get('subtype')=='init':
            row['session_id']=e.get('session_id'); row['effective']['model']=e.get('model','UNKNOWN'); row['effective']['permissions']=e.get('permissionMode','UNKNOWN')
        message=e.get('message',{})
        for c in message.get('content',[]) if isinstance(message,dict) else []:
            if c.get('type')=='tool_use': row['tools'].append({'name':c.get('name'),'input':c.get('input')})
        if e.get('type')=='result':
            row['usage']=e.get('usage','UNKNOWN'); row['modelUsage']=e.get('modelUsage','UNKNOWN'); row['provider_denials']=e.get('permission_denials',[])
            row['provider_duration_ms']=e.get('duration_ms','UNKNOWN'); row['provider_duration_api_ms']=e.get('duration_api_ms','UNKNOWN')
            row['provider_terminal_reason']=e.get('terminal_reason','UNKNOWN'); row['provider_is_error']=e.get('is_error','UNKNOWN')
            if e.get('result'): answers.append(e['result'])
        if e.get('event')=='init':
            row['session_id']=e.get('conversation_id'); row['effective']['model']=e['init'].get('model','UNKNOWN'); row['effective']['permissions']=e['init'].get('permission_mode','UNKNOWN')
        if e.get('event')=='step_update':
            s=e['step_update']
            if s.get('step_type')=='tool' and s.get('state')=='DONE': row['tools'].append({'name':s.get('tool_name'),'info':s.get('tool_info')})
        if e.get('event')=='result':
            obj=e['result']; row['usage']=obj.get('usage','UNKNOWN'); row['provider_status']=obj.get('status'); answers.append(obj.get('response',''))
    row['final_response']=answers[-1] if answers else 'UNKNOWN'
    row['artifacts']=[str(p.relative_to(ROOT)).replace('\\','/') for p in cwd.iterdir() if p.name not in ('input.json','packet.txt','native-stream.json') and p.is_file()]
    record.write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(variant,key,status,elapsed,flush=True)
if __name__=='__main__':
    if (HERE/'rollback-disposition.json').exists():
        raise SystemExit('Experiment closed NO GO. Live inference disabled; use verify.py for evidence replay. A new live trial needs fresh Human authorization and an enforced isolated runtime.')
    variant=sys.argv[1]; fallback='--fallback' in sys.argv; restored='--restored' in sys.argv; keys=[k for k in sys.argv[2:] if not k.startswith('--')]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda key:run(variant,key,fallback,restored),keys))
