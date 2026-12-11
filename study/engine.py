"""Finite probability instrument. No neural inference or private oracle calls."""
import hashlib, math, random
from functools import lru_cache

LENGTH=8
GRAMMARS=['all','skew','parity','mod5','four_ones','matching_ends']
def accepted(word,grammar):
    return {'all':True,'skew':word=='0'*8 or word.startswith('1'),'parity':word.count('1')%2==0,'mod5':int(word,2)%5==0,'four_ones':word.count('1')==4,'matching_ends':word[:2]==word[-2:]}[grammar]
def words(grammar):return [f'{n:08b}' for n in range(256) if accepted(f'{n:08b}',grammar)]
def weight(model,prefix):return 1+int.from_bytes(hashlib.sha256(f'frontier-audit-v1:{model}:{prefix}'.encode()).digest()[:4],'big')%99

class Explorer:
    def __init__(self,grammar,model):
        self.grammar,self.model=grammar,model
        self.words=words(grammar)
        self.feasible={w[:i] for w in self.words for i in range(9)}
        self.known={}
        self.path_mass={'':1.}
        self.frontier={''}
        self.visits=0
    def expand(self,prefix):
        assert prefix in self.frontier and prefix not in self.known and len(prefix)<8
        p=weight(self.model,prefix)/100
        self.known[prefix]=(1-p,p)
        self.frontier.remove(prefix)
        for bit,prob in zip('01',(1-p,p)):
            child=prefix+bit
            if child in self.feasible:
                self.path_mass[child]=self.path_mass[prefix]*prob
                if len(child)<8:self.frontier.add(child)
    def estimates(self):
        @lru_cache(None)
        def bound(prefix):
            if prefix not in self.feasible:return 0.
            if prefix not in self.known:return 1.
            return sum(p*bound(prefix+b) for b,p in zip('01',self.known[prefix]))
        return bound
    def next_sample_expansion(self,rng,state):
        prefix=state
        while True:
            self.visits+=1
            if self.visits>100000:raise RuntimeError('Registered visited-node safety cap')
            if len(prefix)==8:prefix='';continue
            if prefix not in self.known:
                self.expand(prefix)
                return prefix
            bound=self.estimates()
            weights=[p*bound(prefix+b) for b,p in zip('01',self.known[prefix])]
            threshold=rng.random()*sum(weights)
            prefix+='0' if threshold<weights[0] else '1'
    def distribution(self):
        # Offline evaluation only: unqueried rows are read here, never added to exploration.
        bound=self.estimates()
        out=[]
        for w in self.words:
            q=1.
            for i,b in enumerate(w):
                prefix=w[:i]
                p=weight(self.model,prefix)/100
                terms=[(1-p)*bound(prefix+'0'),p*bound(prefix+'1')]
                q*=terms[int(b)]/sum(terms)
            out.append(q)
        return out

def target(grammar,model):
    probabilities=[]
    for w in words(grammar):
        p=1.
        for i,b in enumerate(w):
            one=weight(model,w[:i])/100;p*=one if b=='1' else 1-one
        probabilities.append(p)
    mass=sum(probabilities)
    return [p/mass for p in probabilities],mass

def evaluate(explorer,reference):
    q=explorer.distribution();upper=explorer.estimates()('')
    lower=sum(explorer.path_mass[w] for w in explorer.words if w in explorer.path_mass)
    return {'distribution':q,'tv':sum(abs(a-b) for a,b in zip(q,reference))/2,'kl':sum(a*math.log(a/b) for a,b in zip(q,reference) if a),'root_upper':upper,'root_lower':lower}

def execute(grammar,model,arm,seed):
    explorer=Explorer(grammar,model);reference,mass=target(grammar,model)
    total=sum(len(p)<8 for p in explorer.feasible)
    budgets=sorted({min(b,total) for b in [1,8,16,32,64,128,total]})
    rng=random.Random(seed);state='';checkpoints=[];failure=None
    baseline=evaluate(explorer,reference)
    for count in range(1,total+1):
        if arm=='sampled_path':
            try:state=explorer.next_sample_expansion(rng,state)
            except RuntimeError as error:
                failure=str(error);break
        else:
            if arm=='mass_frontier':prefix=min(explorer.frontier,key=lambda p:(-explorer.path_mass[p],p))
            elif arm=='breadth_frontier':prefix=min(explorer.frontier,key=lambda p:(len(p),p))
            elif arm=='uniform_frontier':prefix=rng.choice(sorted(explorer.frontier))
            else:raise ValueError(arm)
            explorer.expand(prefix)
        if count in budgets:
            checkpoints.append({'budget':count,'queries':list(explorer.known),'visited_nodes':explorer.visits,**evaluate(explorer,reference)})
    return {'state':'incomplete' if failure else 'complete','failure':failure,'visited_nodes':explorer.visits,'grammar':grammar,'model':model,'arm':arm,'seed':seed,'accepted_words':explorer.words,'target':reference,'target_mass':mass,'gcd':baseline,'checkpoints':checkpoints}
