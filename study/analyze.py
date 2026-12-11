"""Frozen aggregate plan. Run only after the terminal manifest exists."""
import hashlib,json,random,statistics
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'results/analysis.json'
if out.exists():raise SystemExit('Refusing to overwrite first analysis')
m=json.loads((ROOT/'results/run-manifest.json').read_text());raw=(ROOT/'results/runs.jsonl').read_bytes();assert hashlib.sha256(raw).hexdigest()==m['sha256'] and m['runs']==3264
values=defaultdict(list)
for line in raw.splitlines():
 r=json.loads(line)
 for c in r['checkpoints']:values[(r['grammar'],r['model'],r['arm'],c['budget'])].append(c['tv'])
tasks=[]
for grammar in ['all','skew','parity','mod5','four_ones','matching_ends']:
 for model in range(16):
  tv={arm:statistics.mean(values[grammar,model,arm,32]) for arm in ['mass_frontier','breadth_frontier','sampled_path','uniform_frontier']}
  tasks.append({'grammar':grammar,'model':model,'budget':32,'tv':tv})
rng=random.Random(4401);delta=[r['tv']['mass_frontier']-r['tv']['sampled_path'] for r in tasks]
boot=sorted(statistics.mean(rng.choices(delta,k=96)) for _ in range(2000))
comparisons={}
for control in ['sampled_path','breadth_frontier','uniform_frontier']:
 ds=[r['tv']['mass_frontier']-r['tv'][control] for r in tasks]
 comparisons[control]={'mean_tv_difference':statistics.mean(ds),'wins':sum(v<-1e-12 for v in ds),'ties':sum(abs(v)<=1e-12 for v in ds),'losses':sum(v>1e-12 for v in ds)}
strata={g:{a:statistics.mean(r['tv'][a] for r in tasks if r['grammar']==g) for a in tasks[0]['tv']} for g in sorted({r['grammar'] for r in tasks})}
result={'scope':'Authored finite autoregressive-model census; not observed neural language-model behavior','runs_sha256':m['sha256'],'tasks':96,'runs':3264,'primary_budget':32,'comparisons':comparisons,'primary_task_bootstrap_95_percent_interval':[boot[49],boot[1949]],'strata':strata,'tasks_detail':tasks,'bootstrap_scope':'Fixed authored task ensemble; not real-world generalization'}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='tasks_detail'},indent=2))
