import copy
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random

def oracle(events):
    by_id={}
    for e in events:
        if e['id'] in by_id and by_id[e['id']]!=e: raise ValueError('conflicting ID')
        by_id[e['id']]=e
    ids=list(by_id)
    for flags in itertools.product((False,True),repeat=len(ids)):
        active=dict(zip(ids,flags))
        if all(active[i]==(not any(active[j] for j,e in by_id.items() if e['kind']=='cancel' and e['target']==i)) for i in ids):
            out={}
            for i,e in by_id.items():
                if active[i] and e['kind']=='post': out[e['account']]=out.get(e['account'],0)+e['amount']
            return {k:v for k,v in out.items() if v}
    raise AssertionError('No active assignment for DAG')
def main(source):
    module=type('Fixture',(),{})()
    exec(compile(source.read_bytes(),str(source),'exec'),module.__dict__)
    rng=random.Random(9202); cases=[[]]
    for n in range(1,9):
        for trial in range(14):
            events=[]
            for i in range(n):
                if i and rng.random()<0.62: e={'id':str(i),'kind':'cancel','target':str(rng.randrange(i))}
                else: e={'id':str(i),'kind':'post','account':rng.choice('AB'),'amount':rng.randint(-5,8)}
                events.append(e)
            if trial%3==0: events.append(copy.deepcopy(events[0]))
            rng.shuffle(events); cases.append(events)
    failures=[]
    for case in cases:
        before=copy.deepcopy(case); expected=oracle(case)
        try: actual=module.settle(copy.deepcopy(case))
        except Exception as exc: actual={'error':type(exc).__name__+': '+str(exc)}
        if actual!=expected: failures.append({'input':case,'expected':expected,'actual':actual})
        probe=copy.deepcopy(case)
        try: module.settle(probe)
        except Exception: pass
        if probe!=before: failures.append({'input':case,'error':'input mutated'})
    conflicting=[{'id':'x','kind':'post','account':'A','amount':1},{'id':'x','kind':'post','account':'A','amount':2}]
    try: module.settle(conflicting)
    except ValueError: pass
    except Exception as exc: failures.append({'error':'wrong conflict exception '+type(exc).__name__})
    else: failures.append({'error':'conflicting IDs accepted'})
    result={'case_count':len(cases)+1,'failed':len(failures),'counterexamples':failures[:3],
            'implementation_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'oracle':'exhaustive Boolean active assignments on small DAGs, deterministic seed9202; not the Worker implementation'}
    deep=[]
    for depth in (2000,2001):
        events=[{'id':'p','kind':'post','account':'A','amount':7}]
        events += [{'id':str(i),'kind':'cancel','target':'p' if i==0 else str(i-1)} for i in range(depth)]
        before=copy.deepcopy(events)
        expected={'A':7} if depth%2==0 else {}
        row={'depth':depth,'expected':expected}
        try:
            row['actual']=module.settle(events)
            row['pass']=row['actual']==expected and events==before
        except Exception as exc:
            row.update(error=type(exc).__name__+': '+str(exc),**{'pass':False})
        deep.append(row)
    result={'small_graphs':result,'deep_valid_acyclic_graphs':deep,
            'pass':result['failed']==0 and all(r['pass'] for r in deep)}
    return result
if __name__=='__main__':
    import sys
    print(json.dumps(main(Path(sys.argv[1])),indent=2))
