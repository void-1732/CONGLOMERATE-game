import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync('index.html','utf8');
const code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
new vm.Script(code,{filename:'index.html'});
for(const id of ['world-market-catalog','world-product-catalog']){
 const start=html.indexOf('id="'+id+'">');assert.ok(start>=0);
 const data=html.slice(start+id.length+6,html.indexOf('</script>',start));
 JSON.parse(data);
}
function extract(name,next){
 const start=code.indexOf('function '+name+'('),end=code.indexOf('function '+next+'(',start+1);
 assert.ok(start>=0&&end>start);return code.slice(start,end);
}
const ctx=vm.createContext({worldNpcSpendableCash:(_s,b)=>b.cash});
vm.runInContext(extract('worldNpcFundedDemand','worldPlanNpcCatalog'),ctx);
const a={id:'A',cash:25},b={id:'B',cash:10};
assert.equal(ctx.worldNpcFundedDemand({},[{buyer:a,q:3},{buyer:a,q:4},{buyer:b,q:2}],10),3);
assert.equal(ctx.worldNpcFundedDemand({},[{buyer:a,q:4}],26),0);
assert.equal(ctx.worldNpcFundedDemand({},[],10),0);
assert.equal(ctx.worldNpcFundedDemand({},[{buyer:a,q:1},{buyer:b,q:1}],10),2);
const reservations={cash:new Map(),quantity:new Map()};
const order1={buyer:a,plant:{id:'P1'},id:'X',q:3};
const order2={buyer:a,plant:{id:'P2'},id:'Y',q:3};
assert.equal(ctx.worldNpcFundedDemand({},[order1],10,reservations,1,true),1);
assert.equal(ctx.worldNpcFundedDemand({},[order2],10,reservations),1);
assert.equal(ctx.worldNpcFundedDemand({},[order2],10,reservations,1,true),1);
assert.equal(ctx.worldNpcFundedDemand({},[order1],10,reservations),0);
assert.equal(ctx.worldNpcFundedDemand({},[order2],0,reservations),0);
const f={auto:true,player:false,id:'B',stock:{X:{q:90,worldSiteQuantities:{C:90}}},plants:[{siteId:'A',capacity:10,worldPlan:{productId:'Y',quantity:100}},{siteId:'B',capacity:10,worldPlan:{productId:'Y',quantity:100}},{siteId:'C',capacity:10}]};
Object.assign(ctx,{controller:()=>null,isActiveCorporateFirm:()=>true,activeFactories:f=>f.plants,WORLD_SUPPLEMENTAL_BY_ID:new Map([['X',{}],['Y',{inputs:[['X',1]]}]]),WORLD_PRODUCT_BY_ID:new Map([['X',{category:'consumer'}]]),worldRecipeUnlocked:()=>true,worldPhase3ConsumerProductionLimit:(_s,_f,_p,_r,q)=>q});
vm.runInContext(extract('worldNpcCatalogDemand','worldClearNpcCatalogPlans'),ctx);
const demand=ctx.worldNpcCatalogDemand({firms:[f],year:2020});
assert.equal([...demand.values()].flat().reduce((n,r)=>n+r.q,0),10);
f.plants[1].capacity=20;
assert.equal([...ctx.worldNpcCatalogDemand({firms:[f],year:2020}).values()].flat().reduce((n,r)=>n+r.q,0),30);
f.plants[1].capacity=10;
f.stock.X.q=100;assert.equal(ctx.worldNpcCatalogDemand({firms:[f],year:2020}).size,0);
console.log('PASS: full game JavaScript syntax, two JSON catalogs, funded demand, cross-pass cash reservations and shared receiving-capacity boundaries');
