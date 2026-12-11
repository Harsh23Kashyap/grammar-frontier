"""Verify original execution, every published primary snapshot and curve availability."""
import hashlib,json,math
from collections import defaultdict
from pathlib import Path
from evidence_io import execution_bytes
ROOT=Path(__file__).resolve().parents[1];S=ROOT/'website';P=ROOT/'results';rows=defaultdict(list)
for line in execution_bytes().splitlines():
 r=json.loads(line);rows[r['grammar'],r['model']].append(r)
index=json.loads((S/'study-index.json').read_text());assert len(index['tasks'])==len(rows)==96;analysis=json.loads((P/'analysis.json').read_text());assert index['analysis']=={k:v for k,v in analysis.items() if k!='tasks_detail'}
for ref in index['tasks']:
 body=(S/ref['file']).read_bytes();assert hashlib.sha256(body).hexdigest()==ref['sha256'];t=json.loads(body);raw=rows[t['grammar'],t['model']];first=raw[0];assert t['accepted_words']==first['accepted_words'] and t['target']==first['target'] and t['gcd']==first['gcd'];assert len(t['primary'])==34
 for prefix,weights in t['weights'].items():
  one=(int.from_bytes(hashlib.sha256(f'frontier-audit-v1:{t["model"]}:{prefix}'.encode()).digest()[:4],'big')%99+1)
  assert weights==[(100-one)/100,one/100]
 for item in t['primary']:
  r=next(r for r in raw if r['arm']==item['arm'] and r['seed']==item['seed']);assert item['checkpoint']==next(c for c in r['checkpoints'] if c['budget']==32)
  for key in ['state','visited_nodes','failure']:assert item[key]==r[key]
 for point in t['curves']:
  arm,b=point['arm'],point['budget'];expected=16 if arm in ['sampled_path','uniform_frontier'] else 1;cs=[r['gcd'] if b==0 else next((c for c in r['checkpoints'] if c['budget']==b),None) for r in raw if r['arm']==arm];cs=[c for c in cs if c is not None];assert point['available']==len(cs) and point['expected']==expected;expected_tv=math.fsum(c['tv'] for c in cs)/expected if len(cs)==expected else None
  if expected_tv is None:assert point['tv'] is None
  else:assert math.isclose(point['tv'],expected_tv,rel_tol=1e-12,abs_tol=2e-15)
assert json.loads((S/'checkpoint-probe.json').read_text())==json.loads((P/'checkpoint-probe.json').read_text())
print('All96 task projections and primary states/curves match original lossless execution; source fixtures unchanged.')
