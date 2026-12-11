const fields=['token_id','raw_likelihood','raw_score','success_rate','eos_token_id','is_start_of_sequence','is_end_of_sequence','children'];
export function inspectCheckpoint(text){
 if(typeof text!=='string'||text.length>150000)throw new Error('Use a JSON checkpoint smaller than 150,000 characters.');
 let root;try{root=JSON.parse(text);}catch{throw new Error('This is not valid JSON.');}
 const rows=[];
 function visit(node,path,depth){
  if(depth>32||rows.length>=512)throw new Error('This local inspector accepts at most 512 nodes and 32 levels.');
  if(!node||typeof node!=='object'||Array.isArray(node))throw new Error('Each node must be a JSON object.');
  if(fields.some(f=>!Object.hasOwn(node,f)))throw new Error('A node is missing a required upstream checkpoint field.');
  if(!(node.token_id===null&&depth===0)&&(!Number.isSafeInteger(node.token_id)||node.token_id<0))throw new Error('Token IDs must be nonnegative safe integers; only the root may be null.');
  if(!Number.isSafeInteger(node.eos_token_id)||node.eos_token_id<0)throw new Error('End-token IDs must be nonnegative safe integers.');
  if(typeof node.is_start_of_sequence!=='boolean'||typeof node.is_end_of_sequence!=='boolean')throw new Error('Start/end markers must be boolean.');
  if(!Number.isFinite(node.success_rate)||node.success_rate<0||node.success_rate>1+1e-12)throw new Error('Expected-future bounds must be finite values between zero and one.');
  if(!(node.raw_likelihood===null&&depth===0)&&(!Number.isFinite(node.raw_likelihood)||node.raw_likelihood<0||node.raw_likelihood>1))throw new Error('Raw likelihoods must be probabilities; only the root may be null.');
  if(!(node.raw_score===null&&depth===0)&&!Number.isFinite(node.raw_score))throw new Error('Raw scores must be finite; only the root may be null.');
  if(!Array.isArray(node.children))throw new Error('Node children must be an array.');
  const ids=new Set();for(const child of node.children){if(!child||ids.has(child.token_id))throw new Error('Sibling token IDs must be unique.');ids.add(child.token_id);}
  const index=rows.length;rows.push({index,path:[...path],token:node.token_id,depth,raw_likelihood:node.raw_likelihood,success_rate:node.success_rate,end:node.is_end_of_sequence,child_count:node.children.length});
  for(const child of node.children)visit(child,[...path,child.token_id],depth+1);
 }
 visit(root,[],0);
 return {root,rows,node_count:rows.length,nonroot_nodes:rows.length-1,max_depth:Math.max(...rows.map(r=>r.depth)),scope:'Structural inspection only; does not establish correctness of learned probabilities or compatibility with every upstream version.'};
}
export function repairedSchema(text){return inspectCheckpoint(text).root;}
