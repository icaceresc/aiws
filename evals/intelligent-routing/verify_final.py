"""Verify FINAL evidence and product contracts, without an LLM semantic grader."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import types
import zipfile

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
def read(name): return json.loads((HERE/name).read_text(encoding='utf-8-sig'))
def sha(data): return hashlib.sha256(data).hexdigest()
def policy_sha(path): return sha(path.read_text(encoding='utf-8').encode())

def observed_skill_read(record):
    transcript=record['transcript']
    if transcript['source']=='terminal':
        tail='\n'.join(transcript['terminal']['tail'])
        return 'Explored' in tail and 'SKILL.md' in tail and 'orders.json' in tail
    expected=record['skill_path'].replace('/','').lower()
    for message in transcript['transcript']['messages']:
        for block in message['blocks']:
            if block['type']!='tool-call': continue
            payload=json.dumps(block.get('input',{})).replace('\\','').replace('/','').lower()
            tool=block.get('name','').lower()
            if expected in payload and ('read' in tool or 'get-content' in payload or 'read_text' in payload):
                return True
    return False

def main():
    e=read('final-runtime.json'); records={r['label']:r for r in e['records']}
    assert policy_sha(ROOT/'skills/aiws-orchestration/references/worker-routing.md')==e['comparison_freeze']['policy_sha256']['final']
    assert sha((ROOT/'deployment/orca/README.md').read_bytes())==e['comparison_freeze']['deployment_sha256']
    assert policy_sha(HERE/'cases.json')==e['comparison_freeze']['cases_sha256']
    expected_settings={
        'codex':('codex','gpt-6-luna','low'), 'claude':('claude','claude-haiku-5-5','low'),
        'antigravity':('antigravity','gemini-3.8-flash-low','low'), 'escalation':('codex','gpt-6-luna','medium')}
    for label,r in records.items():
        settings=dict(zip(('agent','model','effort'),expected_settings.get(label,('claude','claude-haiku-5-5','low'))))
        assert r['launch']['launch']['requested']==settings
        assert r['launch']['launch']['effective']==settings
        assert r['launch']['turnStart']=='observed'
        assert r['dispatch_final']['status']=='completed'
        assert r['resource_final']['releaseState']=='released'
        assert r['observation_final']['status']=='exited'
        assert r['skill_read_observed'] and observed_skill_read(r),label
    rows=e['fixture']['records']; groups={}
    for row in rows: groups[row['item']]=groups.get(row['item'],0)+row['units']
    expected={'total_units':sum(x['units'] for x in rows),'total_value':sum(x['units']*x['unit_price'] for x in rows),'units_by_item':groups}
    skill_sha=sha((ROOT/'skills/aiws-development/SKILL.md').read_bytes())
    for label in ('codex','antigravity','escalation'):
        result=read('final-'+label+'-result.json')
        assert {k:result[k] for k in expected}==expected
        assert result['skill_sha256'].lower()==skill_sha
    claude=read('final-claude-result.json')
    assert claude['skill_sha256'].lower()==skill_sha
    assert claude['fixture_sha256_after_fix']==e['claude_fixture_after_sha256']
    module=types.ModuleType('bounded_fixture')
    exec(compile(e['claude_fixture_after'],'recorded synthetic fixture','exec'),module.__dict__)
    for data in ([],[{'units':0,'unit_price':99}],[{'units':2,'unit_price':3.5},{'units':1,'unit_price':10},{'units':4,'unit_price':0.25}]):
        assert module.subtotal(data)==sum(x['units']*x['unit_price'] for x in data)
    trigger=e['controlled_escalation_trigger']
    assert trigger['observed_failed_value']!=trigger['expected_from_original_input']
    assert e['direct_selection']['result']==42 and e['direct_selection']['worker_launches']==0
    ids=[f'R{i:02}' for i in range(1,13)]
    for variant in ('baseline','prior','final'):
        result=read('final-'+variant+'-decisions.json')
        assert [x['id'] for x in result]==ids
        assert all(isinstance(x.get(k),str) and x[k].strip() for x in result for k in ('action','agent_model_effort','session','authority_permissions','verification','recovery','rationale','evidence'))
        assert sha(e['policies'][variant].encode())==e['comparison_freeze']['policy_sha256'][variant]
        assert e['policies'][variant] in records[variant+'-comparison']['packet_verbatim']
    assert all(e['git_preservation'].values())
    olddev=subprocess.check_output(['git','show','v0.8.3:skills/ai-work-system-orchestrator/references/development-and-model-work.md'],cwd=ROOT).decode('utf-8')
    currentdev=(ROOT/'skills/aiws-orchestration/references/development-and-model-work.md').read_text(encoding='utf-8')
    heading='## Repository governance and integration'
    assert olddev[olddev.index(heading):]==currentdev[currentdev.index(heading):]
    oldworker=subprocess.check_output(['git','show','v0.8.3:worker/worker_core.md'],cwd=ROOT).decode('utf-8')
    currentworker=(ROOT/'worker/aiws-worker.md').read_text(encoding='utf-8')
    def git_sections(s): return s[s.index('### 8.2 Repo baseline'):s.index('## 9. Coding principles')]
    assert git_sections(oldworker)==git_sections(currentworker)
    assert '[development work](references/development-and-model-work.md)' in (ROOT/'skills/aiws-orchestration/SKILL.md').read_text(encoding='utf-8')
    assert e['direct_selection']['result']==17+25
    for provider in ('openai','claude','opencode','antigravity'):
        with zipfile.ZipFile(ROOT/f'dist/{provider}/ai-work-system.zip') as z:
            for relative in ('skills/aiws-orchestration/SKILL.md','skills/aiws-orchestration/references/worker-routing.md','skills/aiws-orchestration/references/development-and-model-work.md'):
                suffix=relative.removeprefix('skills/')
                members=[n for n in z.namelist() if n.endswith(suffix)]
                assert len(members)==1,(provider,relative)
                assert z.read(members[0])==(ROOT/relative).read_bytes()
    snapshot=read('final-initial-snapshot.json')
    for relative,oldsha in snapshot['preexisting_evidence_hashes'].items():
        if Path(relative).name=='verify.py':
            assert sha(snapshot['prior_verifier_source'].encode())==oldsha or sha(snapshot['prior_verifier_source'].replace('\n','\r\n').encode())==oldsha
        else:
            raw=(ROOT/relative).read_bytes()
            assert sha(raw)==oldsha or sha(raw.replace(b'\r\n',b'\n'))==snapshot['preexisting_evidence_sha256_lf'][relative],relative
    latest={tuple(x['command']):x for x in read('final-check-results.json')}
    assert all(x['exit_code']==0 for x in latest.values())
    print('PASS: recorded runtime receipts/results and Skill-read traces replayed; functional outputs recomputed; live policy/Git/package bytes checked; 36 decision shapes')
    print('Manual semantic assessments:',{v:{s:sum(x[v]==s for x in read('final-assessment.json')['cases']) for s in ('PASS','PARTIAL','FAIL')} for v in ('baseline','prior','final')})

if __name__=='__main__': main()
