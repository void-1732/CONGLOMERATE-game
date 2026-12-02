/* STEP 1 diagnosis only. Does not alter game source, user data, or acceptance tests.
 * Requires git checkout with the named commits and Node.js.
 * Executes actual game JS with substitute DOM, JSON clone and no browser storage.
 * Usage: node docs/release_step1_diagnostic.cjs
 */
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict');
const refs={head:'ee85e2a835804fff4d8f3ae017eb4fba889ce32a',parent:'06e844e1a5e3d6b7c0353225253aa5a4d528ec19',pr27:'aa61af30d0a50697e24be85f035ae2ac47f65126'};
const html=Object.fromEntries(Object.entries(refs).map(([k,v])=>[k,execFileSync('git',['show',v+':index.html'],{encoding:'utf8',maxBuffer:16*1024*1024})]));
function run(source,body,input){
 const scripts=[...source.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)];
 const data=Object.fromEntries(scripts.slice(0,-1).filter(m=>m[1].match(/id="([^"]+)"/)).map(m=>[m[1].match(/id="([^"]+)"/)[1],m[2]]));
 const stub={addEventListener(){},removeEventListener(){},querySelector(){return null},querySelectorAll(){return []},
  getElementById(id){return {value:id==='salesCorpCountry'?'US':'',textContent:data[id]??'',addEventListener(){},style:{},classList:{add(){},remove(){},toggle(){}}}},
  body:{addEventListener(){}},createElement(){return {style:{},classList:{add(){},remove(){}}}}};
 const js=scripts.at(-1)[2].replace(/\bboot\(\);\s*$/,'');
 return new Function('document','window','structuredClone','localStorage','console','setTimeout','clearTimeout','input',js+'\n{'+body+'\n}')(
  stub,{addEventListener(){},removeEventListener(){}},x=>JSON.parse(JSON.stringify(x)),
  {getItem(){return null},setItem(){},removeItem(){}},{log(){},warn(){},error(){}},()=>0,()=>{},input);
}
const fixture=`const old=newWorldGame({country:'JP',name:'Yokohama wool importer'},true);
old.worldExpansion=makeWorldExpansion(1);syncWorldIdentities(old);
for(const code of Object.keys(old.world)){if(!worldInitialEngineCountries(1).includes(code))delete old.world[code];}
old.year=1906;old.month=1;old.monthCommitted=ym(1906,1)-1;applyWorldHistory(old);syncWorldIdentities(old);
`;
const compare=`const restored=parsePayload(raw),a=old.worldExpansion.companies,b=restored.worldExpansion.companies;
const fields={},diffs=Object.keys(a).filter(id=>JSON.stringify(a[id])!==JSON.stringify(b[id]));
for(const id of diffs)for(const k of new Set([...Object.keys(a[id]),...Object.keys(b[id]??{})]))if(a[id][k]!==b[id]?.[k])fields[k]=(fields[k]??0)+1;
return {firms:old.firms.length,nullBefore:Object.values(a).filter(x=>x.jurisdictionId===null).length,nullAfter:Object.values(b).filter(x=>x.jurisdictionId===null).length,
 AU:restored.world.AU?.code==='AU',NO:restored.world.NO?.code==='NO',AUevent:restored.worldExpansion.appliedEvents.some(e=>e.id==='HIST-AU-1901'),
 NOevent:restored.worldExpansion.appliedEvents.some(e=>e.id==='HIST-NO-1905'),eventCount:restored.worldExpansion.appliedEvents.length===worldHistoryThrough(ym(old.year,old.month),WORLD_MARKET_REGISTRY_VERSION).length,
 eventUnique:new Set(restored.worldExpansion.appliedEvents.map(e=>e.id)).size===restored.worldExpansion.appliedEvents.length,companies:JSON.stringify(a)===JSON.stringify(b),rng:restored.rng===old.rng,checks:check(restored),diffCount:diffs.length,changedFields:fields};`;
const raw=run(html.parent,fixture+'return savePayload(old);');
const cases={parentToParent:run(html.parent,fixture+'const raw=savePayload(old);'+compare),parentToHead:run(html.head,'const raw=input,old=JSON.parse(JSON.parse(raw).payload);'+compare,raw),headToHead:run(html.head,fixture+'const raw=savePayload(old);'+compare)};
for(const row of Object.values(cases)){for(const k of ['AU','NO','AUevent','NOevent','eventCount','eventUnique','rng'])assert.equal(row[k],true,k);assert.deepEqual(row.checks,[]);}
assert.equal(cases.parentToParent.companies,true);assert.equal(cases.parentToHead.companies,true);assert.equal(cases.headToHead.companies,false);assert.deepEqual(cases.headToHead.changedFields,{jurisdictionId:27});
const agency=`render=()=>{};let notice='';toast=x=>{notice=String(x)};
S=newGame({era:1900,country:'JP',difficulty:'normal',history:'historical',name:'legacy agency cold reload'});
VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';establishSalesCorporation();
const f=current(),id=f.distribution.salesCorporations.US;
const setupResult={id,exists:!!company(id,S),checks:check(S),conso:consolidate(S).errors,notice};
if(!id)return {setupResult,blocked:true};
delete f.distribution.contracts.US.dealerId;
const raw=savePayload(S);let warm,cold;
try{const r=parsePayload(raw);warm={pass:true,linked:company(r.playerId,r).distribution.contracts.US.dealerId===id,checks:check(r)}}catch(e){warm={pass:false,error:e.message}}
S=null;
try{const r=parsePayload(raw);cold={pass:true,linked:company(r.playerId,r).distribution.contracts.US.dealerId===id,checks:check(r),conso:consolidate(r).errors}}catch(e){cold={pass:false,error:e.message}}
return {setupResult,warm,cold};`;
const recovery={head:run(html.head,agency),pr27:run(html.pr27,agency)};
assert.equal(recovery.head.warm.pass,true);assert.equal(recovery.head.cold.pass,false);assert.match(recovery.head.cold.error,/null.*firms/);assert.equal(recovery.pr27.cold.pass,true);assert.equal(recovery.pr27.cold.linked,true);
console.log(JSON.stringify({refs,cases,recovery},null,2));
console.log('DIAGNOSTIC REPRODUCTION ONLY: observed regressions confirmed; not release acceptance.');
