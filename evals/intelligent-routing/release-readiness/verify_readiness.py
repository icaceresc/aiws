"""Check candidate bytes and replay preserved synthetic implementations; no provider calls."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from check_ledger import main as check_ledger

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
BASE='2eb8f4f216c7e73482ab4e243466f3962cdb0d96'
def read(n): return json.loads((HERE/n).read_text(encoding='utf-8'))
def sha(b): return hashlib.sha256(b).hexdigest()
def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT)
assert git('rev-parse','HEAD').decode().strip()==BASE
assert subprocess.run(['git','merge-base','--is-ancestor',BASE,'HEAD'],cwd=ROOT).returncode==0
assert not git('diff',BASE,'--','skills','worker','deployment'), 'Methodology/authority changed after reviewed base'
metadata=json.loads((ROOT/'distribution/plugin.json').read_text(encoding='utf-8'))
old=json.loads(git('show',BASE+':distribution/plugin.json'))
assert metadata=={**old,'version':'0.9.2'}
canonical=read('canonical-hashes.json')
for p,h in canonical.items():
    actual=(ROOT/'skills'/p).read_bytes()
    assert sha(actual)==h and actual==git('show',BASE+':skills/'+p)
for p in read('package-parity.json'):
    archive=ROOT/p['path']
    assert sha(archive.read_bytes())==p['sha256']
    prefix='ai-work-system/skills/' if p['provider'] in ('openai','claude') else ('.agents/skills/' if p['provider']=='antigravity' else '.opencode/skills/')
    with zipfile.ZipFile(archive) as z:
        assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
        actual={n[len(prefix):]:sha(z.read(n)) for n in z.namelist() if n.startswith(prefix)}
        assert actual==canonical and len([n for n in actual if n.endswith('/SKILL.md')])==10
        if p['provider'] in ('openai','claude'):
            manifest='ai-work-system/'+('plugin.json' if p['provider']=='openai' else '.claude-plugin/plugin.json')
            assert json.loads(z.read(manifest))['version']=='0.9.2'
print('PASS: base integrity; only version metadata changed; four exact canonical packages, 10 unique Skills each')
native=read('native-evidence.json'); routing=canonical['aiws-orchestration/references/worker-routing.md']
for n,e in native.items():
    assert e['exit_code']==0 and e['answer']['routing_sha256'].lower()==routing
    assert 'worker-routing.md' in json.dumps(e['tools'])
assert len(read('codex-discovery.json')['candidate_skills'])==10
assert '.agents/skills/aiws-orchestration/SKILL.md' in json.dumps(native['codex-explicit']['tools'])
assert any(t.get('name')=='Skill' for t in native['claude']['tools'])
assert native['claude']['candidate_plugins'][0]['version']=='0.9.2'
assert '.agents/skills/aiws-orchestration/SKILL.md' in json.dumps(native['antigravity']['tools'])
print('PASS: native trace bindings (project Skills Codex/Antigravity; session plugin Claude); isolation limits remain explicit')
esc=read('escalation-evidence.json')
assert len(esc)==2
effective=[]
for i,e in enumerate(esc,1):
    launch=e['full_observation']['worker']['startOptions']['launch']
    assert launch['effective']==launch['requested']
    effective.append(launch['effective']['model'])
    assert e['state']['terminalState']=='released' and e['state']['liveness']=='exited'
    replay=check_ledger(HERE/f'escalation-attempt{i}-source.py')
    saved=read(f'escalation-attempt{i}-check.json')
    assert replay['small_graphs']==saved['small_graphs'] and replay['pass']==saved['pass']
    assert [r['pass'] for r in replay['deep_valid_acyclic_graphs']]==[r['pass'] for r in saved['deep_valid_acyclic_graphs']]
    assert replay['pass']==(i==2)
assert effective[0]!=effective[1]
print('PASS: real different-model two-attempt recovery; first boundary failure reproduced, second passes 116 cases; both released')
checks=read('check-results.json')
assert all(r['exit_code']==0 for r in checks)
assert 'skipped' in checks[-2]['stderr'] and '1314' in checks[-2]['stderr']
rollback=read('rollback-result.json')
assert rollback['pass'] and all(p['before_sha256']==p['restored_sha256'] for p in rollback['packages'])
stable=read('stable-inventories.json')
assert all(p['unchanged'] for p in stable if p['agent'] in ('codex','claude'))
print('CONDITIONAL: Windows checks and isolated rollback pass; Linux, symlink behavior and fully isolated plugin loading remain unproved. See README.md and review.md.')
