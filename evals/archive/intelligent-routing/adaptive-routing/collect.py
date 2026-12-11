"""Preserve synthetic outputs and derive measured fields; no provider calls."""
import datetime,hashlib,json,re,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; WORK=ROOT/'scratch/jp092-opt'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(data): return hashlib.sha256(data).hexdigest()
frozen=read(HERE/'frozen.json')
rows=[]; artifacts=[]
for record in sorted(HERE.glob('*.json')):
    row=read(record)
    if not isinstance(row,dict) or not {'variant','case','agent','final_response'}<=row.keys(): continue
    arm=row['variant']; key=row['case']; restored=record.stem.endswith('-restored'); fallback=record.stem.endswith('-fallback')
    folder=WORK/(arm+'-claude-restored' if restored else arm)/key
    suffix='-restored' if restored else ('-fallback' if fallback else '')
    stream=folder/f'native-stream{suffix}.json'; raw=read(stream)
    events=[]
    for line in raw['stdout'].splitlines():
        try: events.append(json.loads(line))
        except json.JSONDecodeError: pass
    # Recover provider durations, not an invented substitute for lost process wall time.
    final=next((e for e in reversed(events) if e.get('type')=='result'),{})
    init=next((e for e in events if e.get('subtype')=='init'),{})
    agy_init=next((e.get('init',{}) for e in events if e.get('event')=='init'),{})
    row['effective_sources']={
      'model':'native system/init.model (configured model)' if init else ('native init.model (configured model)' if agy_init else 'UNKNOWN: exec stream does not expose resolved model'),
      'permissions':'native init permissionMode/permission_mode label only; enforcement UNKNOWN' if init or agy_init else 'UNKNOWN',
      'effort':'UNKNOWN: no independent native effective effort in captured stream',
      'usage':'provider final result.usage or Codex turn.completed.usage; counters retain provider scope'}
    if final:
        row['provider_duration_ms']=final.get('duration_ms','UNKNOWN')
        row['provider_duration_api_ms']=final.get('duration_api_ms','UNKNOWN')
        row['provider_terminal_reason']=final.get('terminal_reason','UNKNOWN')
        row['provider_is_error']=final.get('is_error','UNKNOWN')
    packet=folder/f'packet{suffix}.txt'
    row['packet_utf8_bytes']=len(packet.read_bytes())
    row['tool_calls_observed']=len(row.get('tools',[]))
    row['inference_observation']='failed before task inference' if row.get('provider_is_error') is True else 'provider response observed; quality assessed separately'
    row['inference_model']='UNKNOWN'
    if final and not final.get('is_error') and len(final.get('modelUsage',{}))==1:
        model_usage=next(iter(final['modelUsage'].values()))
        row['inference_model']=model_usage.get('canonicalModel','UNKNOWN')
        row['effective_sources']['inference_model']='Claude final modelUsage.canonicalModel; not inferred from request'
    if 'task_correction_attempts' in row:
        row['coordinator_code_correction_cycles']=row.pop('task_correction_attempts')
    write(record,row)
    target=HERE/'artifacts'/record.stem; target.mkdir(parents=True,exist_ok=True)
    for name in ('input.json','result.json','solution.py','card.html'):
        source=folder/name
        if source.exists():
            # Failed auth records do not own the later fallback's files in the same directory.
            if arm=='baseline' and key in ('A','R') and not fallback and not restored and name!='input.json': continue
            dest=target/name; dest.write_bytes(source.read_bytes())
            artifacts.append({'path':str(dest.relative_to(HERE)).replace('\\','/'),'sha256':sha(dest.read_bytes()),'native_record':record.name})
    if restored:
        match=re.search(r'```json\s*(.*?)\s*```',row['final_response'],re.S)
        if match:
            dest=target/'response-extract.json'
            write(dest,{'provenance':'Coordinator extraction from final response, not a file written by the native Worker. Denied writes were not retried by the coordinator.','result':json.loads(match.group(1))})
            artifacts.append({'path':str(dest.relative_to(HERE)).replace('\\','/'),'sha256':sha(dest.read_bytes()),'native_record':record.name})
    rows.append({k:row.get(k,'UNKNOWN') for k in ('variant','case','agent','requested','effective','usage','wall_seconds','provider_duration_ms','provider_duration_api_ms','provider_is_error','tool_calls_observed','packet_utf8_bytes','coordinator_code_correction_cycles') }|{'record':record.name})
write(HERE/'measurements.json',rows); write(HERE/'artifact-hashes.json',artifacts)
policy=HERE/'candidate-policy.md'
write(HERE/'candidate-freeze.json',{'policy_sha256':sha(policy.read_bytes()),'policy_file_mtime_utc':datetime.datetime.fromtimestamp(policy.stat().st_mtime,datetime.timezone.utc).isoformat(),
 'heldout':'X,V results were not inspected until after candidate snapshot; inputs were authored by the coordinator and not blind. No policy changes based on their outcomes.',
 'initial_timestamp_qualification':'frozen.json created_utc is a nominal design timestamp, not a precise instrumented launch timestamp; execution records/packet hashes supply provenance. No timing calculation uses it.',
 'comparison_changes':'Policy text plus explicit requested setup in candidate packets; tools, inputs and bounds unchanged. Same models per paired record. Claude restoration and Codex fallbacks are separate strata, not selected by score.'})
print('Preserved synthetic output artifacts and per-run source-separated measurements')
