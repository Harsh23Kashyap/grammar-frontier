import {inspectCheckpoint,repairedSchema} from './checkpoint.mjs';
const $=id=>document.getElementById(id);
const names={empty:'Empty control',one_edge:'One edge',deep:'Deep path',branch:'Branched tree',zero_token:'Zero-token paths'};
let data,fixtureIndex=3,view='saved',local=null;
const pretty=n=>n===null?'—':Number(n).toLocaleString(undefined,{maximumSignificantDigits:7});
function draw(id,result){
 const svg=$(id),rows=result.rows.slice(0,48);
 const depth=Math.max(1,...rows.map(row=>row.depth));
 const frame=svg.parentElement;
 const padding=getComputedStyle(frame);
 const available=frame.clientWidth-parseFloat(padding.paddingLeft)-parseFloat(padding.paddingRight);
 const compact=matchMedia('(max-width: 760px)').matches;
 const labelFor=row=>`${row.depth?row.token:'root'} · ${pretty(row.success_rate)}`;
 const labelSpace=Math.max(80,...rows.map(row=>labelFor(row).length*9+20));
 const indent=compact?Math.min(27,85/depth):90;
 const left=compact?13:30;
 const width=Math.max(200,available,left+depth*indent+labelSpace);
 const height=Math.max(120,rows.length*37+55);
 svg.setAttribute('viewBox',`0 0 ${width} ${height}`);
 svg.style.width=width+'px';
 svg.setAttribute('height',height);
 const pos=new Map(rows.map((row,i)=>[row.path.join('/'),{x:left+row.depth*indent,y:40+i*37}]));
 let html=`<title id="${id}-title">Checkpoint tree: ${result.node_count} ${result.node_count===1?'node':'nodes'}. Diagram previews ${rows.length} nodes.</title>`;
 for(const row of rows){const p=pos.get(row.path.join('/'));if(row.depth){const parent=pos.get(row.path.slice(0,-1).join('/'));if(parent)html+=`<path d="M${parent.x},${parent.y} H${(parent.x+p.x)/2} V${p.y} H${p.x}" fill="none" stroke="#8b9180"/>`;}html+=`<circle cx="${p.x}" cy="${p.y}" r="6" fill="${row.end?'#9b4626':'#284bb7'}"/><text x="${p.x+12}" y="${p.y+4}">${labelFor(row)}</text>`;}
 svg.innerHTML=html;
}
function selected(){const fixture=data.fixtures[fixtureIndex];return view==='loaded'?fixture.loaded:fixture.saved;}
function render(){const f=data.fixtures[fixtureIndex],result=inspectCheckpoint(JSON.stringify(selected()));$('source-status').textContent=`${names[f.fixture]} · ${view==='saved'?'Saved checkpoint':view==='loaded'?'Unchanged original loader':'Separately repaired loader'} · ${result.node_count} ${result.node_count===1?'node':'nodes'}. ${view==='loaded'&&!f.original_roundtrip_equal?`${f.original_nodes-1} ${f.original_nodes===2?'child node was':'child nodes were'} lost.`:view==='repaired'?'Exact metadata and path-likelihood round trip verified in the Python probe.':'This is the source-test fixture, not a neural generation trace.'}`;draw('source-tree',result);$('node-rows').replaceChildren();for(const row of result.rows){const tr=document.createElement('tr');for(const value of [row.path.join(' → ')||'root',pretty(row.raw_likelihood),pretty(row.success_rate),row.child_count,row.end?'Yes':'No']){const td=document.createElement('td');td.textContent=value;tr.append(td);}$('node-rows').append(tr);}document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===view)));$('fixture-export-status').textContent='';}
function save(value,name){const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000);}
function resetLocal(){local=null;$('local-result').hidden=true;}
async function load(){ $('loading').hidden=false;$('load-error').hidden=true;$('desk').hidden=true;try{const response=await fetch('checkpoint-probe.json',{cache:'no-cache'});if(!response.ok)throw new Error('Fixture request failed');const parsed=await response.json();if(parsed.fixtures?.length!==5||parsed.source_pin!=='bc062c68e0d7b34e543898c9de300d62ee8d99a8')throw new Error('Fixture identity mismatch');for(const f of parsed.fixtures){if(inspectCheckpoint(JSON.stringify(f.saved)).node_count!==f.original_nodes||inspectCheckpoint(JSON.stringify(f.loaded)).node_count!==f.loaded_nodes)throw new Error('Fixture shape mismatch');}data=parsed;$('fixture').replaceChildren();data.fixtures.forEach((f,i)=>{const option=document.createElement('option');option.value=i;option.textContent=names[f.fixture];$('fixture').append(option);});$('fixture').value=fixtureIndex;render();$('desk').hidden=false;}catch(error){$('load-error').hidden=false;console.error(error.message);}finally{$('loading').hidden=true;}}
$('fixture').onchange=()=>{fixtureIndex=Number($('fixture').value);render();};document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view=b.dataset.view;render();});
$('fixture-export').onclick=()=>{if(!data)return;save({scope:'Targeted authored source-persistence fixture; not neural inference',source_pin:data.source_pin,source_sha256:data.source_sha256,fixture:data.fixtures[fixtureIndex].fixture,view,checkpoint:selected()},`checkpoint-${data.fixtures[fixtureIndex].fixture}-${view}.json`);$('fixture-export-status').textContent='Selected checkpoint and source metadata exported.';};
$('example').onclick=()=>{if(!data){$('local-status').textContent='Load the saved fixtures first.';return;}resetLocal();$('checkpoint-input').value=JSON.stringify(data.fixtures[3].saved,null,2);$('local-status').textContent='Branched authored fixture inserted. Choose Inspect JSON.';};
$('clear').onclick=()=>{resetLocal();$('checkpoint-input').value='';$('local-status').textContent='Local input cleared.';};
$('checkpoint-input').oninput=()=>{resetLocal();$('local-status').textContent='Input changed. Inspect it again before export.';};
$('local-form').onsubmit=event=>{event.preventDefault();resetLocal();try{local=inspectCheckpoint($('checkpoint-input').value);$('local-status').textContent=`Structure checked: ${local.node_count} nodes, ${local.max_depth} levels. Model probabilities are not certified.`;$('local-result').hidden=false;draw('local-tree',local);$('local-detail').textContent=`Diagram shows the first ${Math.min(local.node_count,48)} nodes; the export retains all ${local.node_count}. Parent links must be restored by the Python loader. This browser inspector does not run that loader.`;}catch(error){$('local-status').textContent=error.message;}};
$('local-export').onclick=()=>{if(!local)return;save({scope:'Visitor-provided local checkpoint; structure checked only',checkpoint:local.root},'local-checked-checkpoint.json');$('local-status').textContent='Local schema exported. No study result was changed.';};
$('retry').onclick=load;window.addEventListener('resize',()=>{if(data)render();if(local)draw('local-tree',local);});load();
