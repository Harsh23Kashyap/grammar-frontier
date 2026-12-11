from evidence_io import execution_bytes
"""Independent public finite oracle. Does not import the exploration implementation."""
import hashlib,json,math,random
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GRAMMARS=['all','skew','parity','mod5','four_ones','matching_ends']
def language(g):
    result=[]
    for n in range(256):
        w=format(n,'08b')
        match=(g=='all' or g=='skew' and (n==0 or n>=128) or g=='parity' and sum(map(int,w))%2==0 or g=='mod5' and n%5==0 or g=='four_ones' and sum(map(int,w))==4 or g=='matching_ends' and n//64==n%4)
        if match:result.append(w)
    return result

def model_row(m,p):
    h=hashlib.sha256(('frontier-audit-v1:'+str(m)+':'+p).encode()).digest()
    one=(int(h[:4].hex(),16)%99+1)
    return (F(100-one,100),F(one,100))

def fixture(g,m):
    ws=language(g);prefixes={w[:n] for w in ws for n in range(9)}
    probs={}
    def walk(p,prob):
        if len(p)==8:
            if p in prefixes:probs[p]=prob
            return
        for bit,weight in zip('01',model_row(m,p)):walk(p+bit,prob*weight)
    walk('',F(1));mass=sum(probs.values());return ws,prefixes,[probs[w]/mass for w in ws],mass

@lru_cache(maxsize=128)
def oracle(g,m,queries):
    ws,feasible,target,mass=fixture(g,m);known=set(queries)
    values={p:F(1) for p in feasible}
    for p in sorted(known,key=len,reverse=True):values[p]=sum(prob*values.get(p+b,F(0)) for b,prob in zip('01',model_row(m,p)))
    distribution=[]
    for w in ws:
        probability=F(1)
        for i,b in enumerate(w):
            p=w[:i];weights=[v*values.get(p+t,F(0)) for t,v in zip('01',model_row(m,p))]
            probability*=weights[int(b)]/sum(weights)
        distribution.append(probability)
    assert sum(distribution)==1
    tv=sum(abs(p-q) for p,q in zip(distribution,target))/2
    lower=sum((p for w,p in ((w,mass*t) for w,t in zip(ws,target)) if w[:-1] in known),F(0))
    assert lower<=mass<=values['']
    return ws,target,mass,distribution,tv,values[''],lower

def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=2e-12),(a,b)

def verify_order(row,queries):
    feasible={w[:i] for w in language(row['grammar']) for i in range(9)}
    frontier={''};known={};pathmass={'':1.};rng=random.Random(row['seed']);state='';visits=0
    @lru_cache(None)
    def bound(p):
        if p not in feasible:return 0.
        if p not in known:return 1.
        return sum(v*bound(p+b) for b,v in zip('01',known[p]))
    for observed in queries:
        arm=row['arm']
        if arm=='mass_frontier':expected=min(frontier,key=lambda p:(-pathmass[p],p))
        elif arm=='breadth_frontier':expected=sorted(frontier,key=lambda p:(len(p),p))[0]
        elif arm=='uniform_frontier':expected=rng.choice(sorted(frontier))
        elif arm=='sampled_path':
            while True:
                visits+=1
                assert visits<=100000
                if len(state)==8:state='';continue
                if state not in known:expected=state;break
                ps=[v*bound(state+b) for b,v in zip('01',known[state])]
                state+='0' if rng.random()*sum(ps)<ps[0] else '1'
        else:raise AssertionError(arm)
        assert expected==observed,(row['grammar'],row['model'],arm,observed,expected)
        assert observed in frontier
        frontier.remove(observed)
        one=float(model_row(row['model'],observed)[1]);known[observed]=(1-one,one)
        for b,v in zip('01',known[observed]):
            child=observed+b
            if child in feasible:
                pathmass[child]=pathmass[observed]*v
                if len(child)<8:frontier.add(child)
        bound.cache_clear()
    return visits

def main():
    manifest=json.loads((ROOT/'results/run-manifest-attempt2.json').read_text())
    body=execution_bytes();assert hashlib.sha256(body).hexdigest()==manifest['sha256']
    count=0;checkpoints=0;seen=set();incomplete=0;primary=Counter()
    for line in body.splitlines():
        r=json.loads(line);key=(r['grammar'],r['model'],r['arm'],r['seed']);assert key not in seen;seen.add(key)
        assert r['grammar'] in GRAMMARS and 0<=r['model']<16
        ws,feasible,target,mass=fixture(r['grammar'],r['model']);assert r['accepted_words']==ws
        assert len(r['target'])==len(target)
        for a,b in zip(r['target'],target):close(a,b)
        close(r['target_mass'],mass)
        assert r['state'] in ['complete','incomplete']
        if r['state']=='incomplete':
            incomplete+=1;assert r['arm']=='sampled_path' and r['visited_nodes']==100001 and r['failure']=='Registered visited-node safety cap'
        else:assert r['failure'] is None
        assert r['checkpoints']
        last_queries=r['checkpoints'][-1]['queries'];verify_order(r,last_queries)
        for c in [dict(budget=0,queries=[],**r['gcd']),*r['checkpoints']]:
            queries=c['queries'];assert len(queries)==len(set(queries))==c['budget']
            assert queries==last_queries[:len(queries)]
            assert all(p in feasible and len(p)<8 for p in queries)
            ordered=tuple(sorted(queries))
            _,_,_,q,tv,upper,lower=oracle(r['grammar'],r['model'],ordered)
            assert len(q)==len(c['distribution'])
            for a,b in zip(q,c['distribution']):close(a,b)
            close(sum(c['distribution']),1);close(c['tv'],tv);close(c['root_upper'],upper);close(c['root_lower'],lower)
            kl=sum(float(p)*math.log(float(p/t)) for p,t in zip(q,target) if p);close(c['kl'],kl)
            if c['budget']==32:primary[r['grammar'],r['model'],r['arm']]+=1
            checkpoints+=1
        if r['state']=='complete':
            assert len(last_queries)==sum(len(p)<8 for p in feasible);close(r['checkpoints'][-1]['tv'],0)
        count+=1
        if count%100==0:print('Validated',count,flush=True)
    expected={(g,m,a,s) for g in GRAMMARS for m in range(16) for a in ['mass_frontier','breadth_frontier','sampled_path','uniform_frontier'] for s in (range(16) if a in ['sampled_path','uniform_frontier'] else [0])}
    assert seen==expected and count==manifest['runs']==3264
    missing=[{'grammar':g,'model':m,'arm':a,'count':primary[g,m,a],'expected':n} for g in GRAMMARS for m in range(16) for a,n in [('mass_frontier',1),('breadth_frontier',1),('sampled_path',16),('uniform_frontier',16)] if primary[g,m,a]!=n]
    report={'state':'pass','runs':count,'checkpoints_including_baselines':checkpoints,'incomplete_registered_cap_runs':incomplete,'missing_primary_groups':missing,'runs_sha256':manifest['sha256'],'oracle':'Independent rational enumeration and bottom-up EFG; no engine import','query_order_replayed_through_each_last_saved_checkpoint':True,'all_complete_full_expansions_equal_target':True,'gap':'Unsaved tail after final checkpoint in capped runs is not independently replayed; cap metadata checked, checkpoint evidence only'}
    (ROOT/'results/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
