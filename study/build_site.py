"""Project validated finite evidence without altering execution bytes."""
import hashlib,json
from collections import defaultdict
from pathlib import Path
from evidence_io import execution_bytes
from validate import model_row
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'results';S=ROOT/'website';(S/'tasks').mkdir(exist_ok=True)
assert json.loads((P/'validation.json').read_text())['state']=='pass';assert json.loads((P/'analysis-validation.json').read_text())['state']=='pass'
rows=defaultdict(list)
for line in execution_bytes().splitlines():
 r=json.loads(line);rows[r['grammar'],r['model']].append(r)
analysis=json.loads((P/'analysis.json').read_text());index={'analysis':{k:v for k,v in analysis.items() if k!='tasks_detail'},'tasks':[]}
for (grammar,model),runs in rows.items():
 first=runs[0];words=first['accepted_words'];feasible={w[:i] for w in words for i in range(9)};primary=[];curves=[]
 for r in runs:
  c=next(c for c in r['checkpoints'] if c['budget']==32);primary.append({k:r[k] for k in ['arm','seed','state','visited_nodes','failure']}|{'checkpoint':c})
 for arm in ['mass_frontier','breadth_frontier','sampled_path','uniform_frontier']:
  expected=16 if arm in ['sampled_path','uniform_frontier'] else 1
  for budget in [0,1,8,16,32,64,128]:
   points=[r['gcd'] if budget==0 else next((c for c in r['checkpoints'] if c['budget']==budget),None) for r in runs if r['arm']==arm];points=[v for v in points if v is not None];curves.append({'arm':arm,'budget':budget,'available':len(points),'expected':expected,'tv':sum(c['tv'] for c in points)/expected if len(points)==expected else None})
 data={'grammar':grammar,'model':model,'accepted_words':words,'target':first['target'],'target_mass':first['target_mass'],'gcd':first['gcd'],'weights':{p:[float(v) for v in model_row(model,p)] for p in sorted(feasible) if len(p)<8},'primary':primary,'curves':curves,'primary_means':next(t['tv'] for t in analysis['tasks_detail'] if t['grammar']==grammar and t['model']==model)}
 body=(json.dumps(data,separators=(',',':'))+'\n').encode();name=f'tasks/{grammar}-{model}.json';(S/name).write_bytes(body);index['tasks'].append({'grammar':grammar,'model':model,'file':name,'sha256':hashlib.sha256(body).hexdigest()})
(S/'study-index.json').write_text(json.dumps(index,separators=(',',':'))+'\n');print('Projected',len(rows),'validated tasks; no partial-availability curve averages')
