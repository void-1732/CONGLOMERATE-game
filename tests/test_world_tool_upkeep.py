"""Physical equipment upgrades, non-utilization-based upkeep and on-site repair."""
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv('CHROMIUM_EXECUTABLE') or shutil.which('chromium'),
            args=['--no-sandbox'],
        )
        page = browser.new_page()
        page.set_content((Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf-8'))
        page.wait_for_function("STORAGE_READY")
        result = page.evaluate("""()=>{
 const s=newWorldGame({era:2020,country:'JP',name:'設備更新'}),month=ym(s.year,s.month),f=company(s.playerId,s);
 const add=(owner,id,v)=>{
  post(owner,{materials:v},{cash:v},'検証用現物設備','operating',s);
  const stock=owner.stock[id]??={q:0,v:0};stock.q++;stock.v+=v;
 };
 const research=(owner,id)=>{if(!owner.research.tree.done.includes(id))owner.research.tree.done.push(id)};
 const p=f.plants[0],id='PRD-E09',recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-M25');
 p.kind='integrated';p.componentLines=[];p.lastProduced=0;p.wirePlan=0;p.condition=100;p.capacity=100;
 f.staff.production=30;syncPlant(f);
 f.research.tree.done=f.research.tree.done.filter(x=>TECH_BY_ID[x]?.effect!=='manufacturing');
 research(f,WORLD_SUPPLEMENTAL_BY_ID.get(id).tech);research(f,recipe.tech);
 worldPlanSave(f,p,recipe.id,50);add(f,id,1200);add(f,id,900);
 const old=worldInstallManufacturingTool(s,f.id,p.id,id);
 const output=(state,available=400)=>{
  const trial=structuredClone(state),owner=company(f.id,trial);
  trial.worldExpansion.powerAllocations[p.id]={plantId:p.id,source:'TEST_FIXTURE',receiptId:'TEST-2L',
   month,capacityKwh:available,usedKwh:0};
  const q=owner.stock[recipe.id]?.q??0;
  produceWorldSupplemental(trial,[]);
  const n=(owner.stock[recipe.id]?.q??0)-q;
  if(check(trial).length||trial.worldExpansion.powerAllocations[p.id].usedKwh!==recipe.powerKwh*n)throw Error('power/ledger');
  return n;
 };
 const before=output(s);
 for(const node of TECH_NODES)if(node.effect==='manufacturing'&&node.year<=s.year)research(f,node.id);
 const unchanged=output(s);
 const next=worldReplaceManufacturingTool(s,f.id,old.id),improved=output(s);
 const buyer=company(f.id,s);
 const bad=structuredClone(s);bad.worldExpansion.manufacturingTools[next.id].productionTech.push('invalid');
 let rejected=false;try{validateWorldExpansion(bad)}catch{rejected=true}
 const vendor=initFirm(s,{name:'建設会社',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);ensureMAState(s);post(buyer,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,vendor.id,100,2.5);
 post(vendor,{cash:1000000000},{capital:1000000000},'検証用運転資金','financing',s);
 const site=vendor.plants[0];site.capacity=50;vendor.staff.production=15;syncPlant(vendor);research(vendor,'production-1');
 add(vendor,'PRD-E14',1200);
 const machine=worldInstallConstructionMachine(s,vendor.id,site.id);
 const charge=(asset,owner,expected)=>{
  const cash=acc(owner,'cash'),expense=acc(owner,'maintenance');
  worldDepreciateAsset(s,asset,owner,month,'検証用設備償却');
  worldDepreciateAsset(s,asset,owner,month,'検証用設備償却');
  return cash-acc(owner,'cash')===expected&&acc(owner,'maintenance')-expense===expected;
 };
 machine.condition=60;
 const retired=charge(s.worldExpansion.manufacturingTools[old.id],buyer,0);
 const fixed=charge(next,buyer,localFromBase(100,buyer.country,s))&&charge(machine,vendor,localFromBase(50,buyer.country,s));
 const repair=()=>worldRepairManufacturingTool(s,vendor.id,machine.id);
 const denied=()=>{const snap=JSON.stringify(s);try{repair();return false}catch{return JSON.stringify(s)===snap}};
 const missing=denied();add(vendor,'PRD-M32',225);
 const cash=acc(vendor,'cash'),expense=acc(vendor,'maintenance'),receipt=repair(),double=denied();
 const loaded=parsePayload(savePayload(s)),owner=company(vendor.id,loaded);
 const restored=loaded.worldExpansion.constructionMachines[site.id],q=output(loaded);
 const badRepair=structuredClone(loaded);badRepair.worldExpansion.toolRepairReceipts[0].laborCost++;
 let repairRejected=false;try{validateWorldExpansion(badRepair)}catch{repairRejected=true}
 return {before,unchanged,improved,powerLimit:output(s,40),q,rejected,retired,fixed,missing,double,
  repaired:restored.condition===79&&owner.stock['PRD-M32'].q===0&&cash-acc(owner,'cash')===receipt.laborCost
   &&acc(owner,'maintenance')-expense===225+receipt.laborCost,
  repairRejected,balanced:!check(loaded).length&&!consolidate(loaded).errors.length};
}""")
        investment = page.evaluate("""()=>{
 const s=newWorldGame({era:2020,country:'JP',name:'設備投資'});
 for(const f of s.firms)if(!f.player)f.auto=false;
 const make=(name,kind)=>{
  const f=initFirm(s,{name,country:'JP',industry:'manufacturing',seedBase:5000000}),p=f.plants[0];
  p.kind=kind;p.capacity=120;p.condition=100;p.lastProduced=0;p.componentLines=[];p.siteId='JP-TOK';
  f.staff.production=120;
  for(const tech of ['energy-1','electronics-4','electronics-5'])
   if(!f.research.tree.done.includes(tech))f.research.tree.done.push(tech);
  syncPlant(f);ensureCompetitionPolicy(f,s);return f;
 };
 const f=make('回路製造','integrated'),p=f.plants[0],buyer=make('サーバー組立','assembly');
 f.history.push({sales:85000,profit:9000});
 const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'設備・原料購入','operating',s);f.stock[id]={q,v}};
 const id='PRD-M28',machine='PRD-E26';
 put('PRD-E04',1,200);worldInstallGenerator(s,f.id,p.id);
 put('PRD-R04',120,1200);put(machine,1,3000);
 for(const [input,n] of WORLD_SUPPLEMENTAL_BY_ID.get(id).inputs)put(input,n*72,7200);
 worldPlanSave(buyer,buyer.plants[0],'PRD-E24',24);
 syncWorldIdentities(s);
 const blocked=modify=>{
  const t=structuredClone(s),m=company(f.id,t),b=company(buyer.id,t);
  modify(t,m,b);
  const before=acc(m,'ppe');
  worldPlanIndependentCatalogOutput(t,[]);
  return m.stock[machine].q===1&&acc(m,'ppe')===before&&!worldManufacturingTool(t,m.id,p.id,machine);
 };
 const outage=blocked(()=>{});
 worldGeneratePower(s,f.id,p.id,120);
 const noBudget=blocked((t,m)=>m.competitive.annualCapexBudgetBase=0);
 const noProfit=blocked((t,m)=>m.history.at(-1).profit=-1);
 const manual=blocked((t,m)=>worldPlanSave(m,m.plants[0],id,0));
 const cash=blocked((t,m,b)=>post(b,{labor:acc(b,'cash')},{cash:acc(b,'cash')},'資金不足','operating',t));
 const noReturn=blocked((t,m,b)=>worldPlanSave(b,b.plants[0],'PRD-E24',1));
 const before=acc(f,'ppe'),spent=f.competitive.spentThisYearBase;
 const plan=worldPlanIndependentCatalogOutput(s,[]).find(r=>r.firmId===f.id);
 const tool=worldManufacturingTool(s,f.id,p.id,machine);
 const posted=!!tool&&tool.assetValue===3000&&acc(f,'ppe')===before+3000&&f.stock[machine].q===0&&
    f.competitive.spentThisYearBase===spent+Math.ceil(baseFromLocal(3000,f.country,s)/100);
 produceWorldSupplemental(s,[]);
 const delivered=worldPlanSameSitePurchases(s,[]).find(r=>r.sellerId===f.id&&r.buyerId===buyer.id&&r.productId===id);
 const restored=parsePayload(savePayload(s));
 return {outage,noBudget,noProfit,manual,cash,noReturn,posted,planned:plan?.quantity??0,
  delivered:delivered?.quantity??0,restored:company(buyer.id,restored).stock[id]?.q??0,
  balanced:!check(restored).length&&!consolidate(restored).errors.length};
}""")
        assert all(investment.values()), investment
        assert investment['planned'] == investment['delivered'] == investment['restored'] == 72, investment
        print('PASS funded industrial bottleneck, installation, delivery, controls and restore', investment)
        browser.close()
        assert result['before'] == result['unchanged'] == 30, result
        assert result['improved'] == result['q'] == 34 and result['powerLimit'] == 5, result
        assert all(result.values()), result
        print('PASS installation, replacement, fixed upkeep, repair, restore and tamper checks', result)


if __name__ == '__main__':
    main()
