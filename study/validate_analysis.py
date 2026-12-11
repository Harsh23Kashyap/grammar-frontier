"""Reaggregate the already independently validated saved checkpoints."""
import json,math,random
from collections import defaultdict
from pathlib import Path
from evidence_io import execution_bytes
P=Path(__file__).resolve().parents[1]/'results';analysis=json.loads((P/'analysis.json').read_text());values=defaultdict(list)
for line in execution_bytes().splitlines():
 r=json.loads(line)
 for c in r['checkpoints']:
  if c['budget']==32:values[r['grammar'],r['model'],r['arm']].append(c['tv'])
deltas=[]
for task in analysis['tasks_detail']:
 for arm in task['tv']:
  v=values[task['grammar'],task['model'],arm];assert len(v)==(16 if arm in ['sampled_path','uniform_frontier'] else 1);assert abs(math.fsum(v)/len(v)-task['tv'][arm])<1e-12
 deltas.append(task['tv']['mass_frontier']-task['tv']['sampled_path'])
rng=random.Random(4401);bootstrap=sorted(math.fsum(rng.choices(deltas,k=96))/96 for _ in range(2000));assert all(abs(a-b)<1e-12 for a,b in zip([bootstrap[49],bootstrap[1949]],analysis['primary_task_bootstrap_95_percent_interval']))
assert abs(math.fsum(deltas)/96-analysis['comparisons']['sampled_path']['mean_tv_difference'])<1e-12
(P/'analysis-validation.json').write_text(json.dumps({'state':'pass','tasks':96,'all_four_primary_arm_means_reconstructed':True,'primary_bootstrap_reconstructed':True,'all_registered_primary_seeds_present':True,'scope':'Aggregates of independently rational-validated saved checkpoints; no neural benchmark claim'},indent=2)+'\n');print('All96 primary task means and registered resampling match.')
