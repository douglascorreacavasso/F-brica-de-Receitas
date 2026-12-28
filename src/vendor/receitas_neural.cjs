"use strict";
const {ReceiverNeural,digest}=require('./cain-r24/receiver-neural-v2.cjs');
const lab=require('./cain-r24/R17/motores/laboratory.js');
const G=require('./cain-r24/R17/motores/grafo_aprendizado.js');
const fs=require('fs'),x=JSON.parse(fs.readFileSync(0,'utf8'));
const features=['goal','preconditions','bounded_cost','bounded_steps','no_repeat','native_confirmed','valid_effects','simulation_only'];
const ledger=new Map(),verify=e=>ledger.get(e.receipt)===digest({receiver:e.receiver,project:e.project,schema:e.schema,cycle:e.cycle,x:e.x,y:e.y});
const options={receiver:'receitas',project:x.project,features,verify};
const seed=new ReceiverNeural(lab,options);
const rows=x.evidence.map(e=>{const v={receiver:seed.receiver,project:seed.project,schema:seed.schema,cycle:e.cycle,x:e.x,y:e.y};v.receipt=digest(v);ledger.set(v.receipt,v.receipt);return v});
const a=new ReceiverNeural(lab,{...options,saved:x.saved||null});
for(const e of rows)a.observe(e);
const g=new G('receitas-r24-'+x.project,{tarefa:'software-plan-verified',armazenamento:null});
for(const e of x.evidence)for(const [i,step] of e.path.entries())g.registrar('step-'+i,step,'step-'+(i+1),e.y===1,1,null,e.key+'-'+i);
console.log(JSON.stringify({snapshot:a.export(),status:'cold-start-only',samples:a.receipts.length,initial:a.initial_sha,score:a.score(Array(8).fill(0)),graph:g.estatisticas()}))
