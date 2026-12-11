"""Existing relevant regression checks; artifacts are recorded in this mission only."""
import json,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
commands=[['python','-B',p] for p in (
 'evals/aiws-orchestration/validate.py','tools/test_plugin_skill_parity.py','tools/verify_plugin_packages.py',
 'tools/test_opencode_distribution.py','tools/test_antigravity_distribution.py','deployment/setup/test_aiws_setup.py',
 'evals/archive/intelligent-routing/verify_final.py')]
commands += [['python','-B','evals/archive/intelligent-routing/verify.py','--historical'],['git','diff','--check']]
rows=[]
for cmd in commands:
    start=time.monotonic(); r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    rows.append({'command':cmd,'exit_code':r.returncode,'wall_seconds':round(time.monotonic()-start,3),'stdout':r.stdout,'stderr':r.stderr})
    (HERE/'check-results.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    print(r.returncode,' '.join(cmd),flush=True)
