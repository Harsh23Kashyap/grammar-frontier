// Exact finite-model arithmetic in double precision; this is not neural inference.
export function evaluate(task,queries){
 const words=task.accepted_words,feasible=new Set(words.flatMap(w=>Array.from({length:9},(_,i)=>w.slice(0,i)))),known=new Set(queries),values=new Map([...feasible].map(p=>[p,1]));
 if(known.size!==queries.length)throw Error('Duplicate queried prefix');
 for(const p of known){if(p.length>=8||!feasible.has(p))throw Error('Query must be a feasible nonterminal prefix');if(p&& !known.has(p.slice(0,-1)))throw Error('Query ancestors must already be known');}
 for(const p of [...known].sort((a,b)=>b.length-a.length)){const weights=task.weights[p];values.set(p,weights.reduce((s,v,b)=>s+v*(values.get(p+b)||0),0));}
 const distribution=words.map(w=>{let result=1;for(let i=0;i<8;i++){const p=w.slice(0,i),weights=task.weights[p].map((v,b)=>v*(values.get(p+b)||0));result*=weights[Number(w[i])]/(weights[0]+weights[1]);}return result;});
 const tv=distribution.reduce((s,v,i)=>s+Math.abs(v-task.target[i]),0)/2;
 const frontier=[...feasible].filter(p=>p.length<8&&!known.has(p)&&(!p||known.has(p.slice(0,-1)))).sort();
 return {distribution,tv,root_upper:values.get(''),queries:[...queries],frontier};
}
