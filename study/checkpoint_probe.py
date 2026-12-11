"""Targeted persistence probe of the unchanged pinned upstream module."""
import copy,hashlib,importlib.util,json
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'sources/upstream/transformers_gad/oracle/oracle_trie.py'
manifest=json.loads((ROOT/'SOURCE_MANIFEST.json').read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['source_sha256']['oracle/oracle_trie.py']
spec=importlib.util.spec_from_file_location('pinned_oracle',source);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

def repair(d):
    node=module.TrieNode(**{key:d[key] for key in ['token_id','raw_likelihood','raw_score','success_rate','is_start_of_sequence','is_end_of_sequence','eos_token_id']})
    node.children={child['token_id']:repair(child) for child in d['children']}
    for child in node.children.values():child.parent=node
    return node

def nodes(root):return 1+sum(nodes(c) for c in root.children.values())
def fixture(paths):
    t=module.Trie()
    for path in paths:
        current=t.root
        for token in path:
            if token not in current.children:current.insert(module.TrieNode(token_id=token,raw_likelihood=.25+token*.05,raw_score=-token,success_rate=1,eos_token_id=9))
            current=current.children[token]
        current.is_end_of_sequence=True
    return t

out=[]
for name,paths in [('empty',[]),('one_edge',[[1]]),('deep',[[1,3,9]]),('branch',[[1,3,9],[1,4,9],[2,5,9]]),('zero_token',[[0,0,9],[0,1,9]])]:
    original=fixture(paths);saved=original.json();restored=module.Trie.loads(saved);fixed=module.Trie();fixed.root=repair(json.loads(saved))
    assert fixed.root.to_dict()==original.root.to_dict()
    for path in paths:
        assert fixed.raw_likelihood(path)==original.raw_likelihood(path)
        node=fixed.root
        for token in path:assert node.children[token].parent is node;node=node.children[token]
    out.append({'fixture':name,'paths':paths,'original_nodes':nodes(original.root),'loaded_nodes':nodes(restored.root),'original_roundtrip_equal':restored.root.to_dict()==original.root.to_dict(),'repaired_nodes':nodes(fixed.root),'repaired_exact_roundtrip':True,'saved':json.loads(saved),'loaded':restored.root.to_dict()})
result={'state':'targeted_source_probe_complete','source_pin':manifest['pin'],'source_sha256':manifest['source_sha256']['oracle/oracle_trie.py'],'torch':torch.__version__,'scope':'Five authored persistence fixtures; source-inspection motivated; no neural generation or task prevalence estimate','original_failures':sum(not row['original_roundtrip_equal'] for row in out),'repaired_exact':len(out),'fixtures':out}
path=ROOT/'results/checkpoint-probe.json'
with path.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='fixtures'},indent=2))
