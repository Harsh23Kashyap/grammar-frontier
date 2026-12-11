import hashlib,json,subprocess,sys,time
from pathlib import Path
from engine import GRAMMARS,execute
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'results/runs-attempt2.jsonl'
if out.exists() or out.with_suffix(out.suffix+'.gz').exists() or (ROOT/'results/run-manifest-attempt2.json').exists():raise SystemExit('First output exists; refusing overwrite')
started=time.time();count=0
with out.open('x') as f:
    for grammar in GRAMMARS:
        for model in range(16):
            for arm in ['mass_frontier','breadth_frontier','sampled_path','uniform_frontier']:
                for seed in (range(16) if arm in ['sampled_path','uniform_frontier'] else [0]):
                    row=execute(grammar,model,arm,seed);f.write(json.dumps(row,separators=(',',':'))+'\n');count+=1
        print(grammar,count,flush=True)
(ROOT/'results/run-manifest-attempt2.json').write_text(json.dumps({'state':'terminal','runs':count,'tasks':96,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'elapsed_seconds':time.time()-started,'python':sys.version,'execution_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()},indent=2)+'\n')
