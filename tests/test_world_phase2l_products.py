"""Every catalogued resource can be received and every recipe can produce a physical unit."""

import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        report = page.evaluate("""() => {
          const base=newWorldGame({country:'JP',name:'Phase 2 product audit'});
          const errors=[];
          function put(s,f,id,q,v){
            post(f,{materials:v},{cash:v},'検証用の現物仕入','operating',s);
            const item=f.stock[id]??={q:0,v:0};
            item.q+=q;item.v+=v;
          }
          for(const recipe of WORLD_SUPPLEMENTAL_RECIPES){
            const s=structuredClone(base),f=company(s.playerId,s),plant=f.plants[0];
            try{
              s.year=Math.max(recipe.year,TECH_BY_ID[recipe.tech].year);
              if(recipe.equipment){
                const build=WORLD_SUPPLEMENTAL_BY_ID.get(recipe.equipment);
                s.year=Math.max(s.year,build.year,TECH_BY_ID[build.tech].year);
              }
              s.month=1;
              plant.kind=recipe.plantKind??'integrated';
              plant.lastProduced=0;plant.componentLines=[];plant.wirePlan=0;f.staff.production=300;
              syncPlant(f);
              if(worldRecipeUnlocked(f,recipe,s.year)&&!f.research.tree.done.includes(recipe.tech))
                throw Error('research locked product is available');
              if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
              if(!worldRecipeUnlocked(f,recipe,s.year)||worldRecipeUnlocked(f,recipe,recipe.year-1))
                throw Error('release year or research failed');
              for(const [id,qty] of recipe.inputs)put(s,f,id,qty,100*qty);
              worldPlanSave(f,plant,recipe.id,1);
              const noProduction=()=>produceWorldSupplemental(s,[]);
              if(recipe.powerKwh){
                noProduction();
                if(f.stock[recipe.id]?.q)throw Error('production without power');
                s.worldExpansion.powerAllocations[plant.id]={plantId:plant.id,source:'TEST_FIXTURE',
                  receiptId:'TEST-2L',month:ym(s.year,s.month),capacityKwh:recipe.powerKwh,usedKwh:0};
              }
              if(recipe.equipment){
                noProduction();
                if(f.stock[recipe.id]?.q)throw Error('production without installed equipment');
                const tool=WORLD_SUPPLEMENTAL_BY_ID.get(recipe.equipment);
                if(!f.research.tree.done.includes(tool.tech))f.research.tree.done.push(tool.tech);
                put(s,f,tool.id,1,900);
                const ppe=acc(f,'ppe');
                const a=worldInstallManufacturingTool(s,f.id,plant.id,tool.id);
                if(a.assetValue!==900||acc(f,'ppe')!==ppe+900||f.stock[tool.id].q!==0)
                  throw Error('equipment basis did not move');
                worldValidateManufacturingTools(s);
              }
              const before=recipe.inputs.map(([id,qty])=>[id,qty,f.stock[id].q,f.stock[id].v]);
              const expectedCost=recipe.inputs.reduce((sum,[id,qty])=>sum+Math.round(f.stock[id].v*qty/f.stock[id].q),0);
              const conversion=localFromBase(recipe.cost*eraCostFactor(s.year),f.country);
              const cash=acc(f,'cash');
              produceWorldSupplemental(s,[]);
              const result=f.stock[recipe.id];
              if(result?.q!==1||result.v!==expectedCost+conversion||acc(f,'cash')!==cash-conversion)
                throw Error('quantity, cash or cost mismatch');
              if(before.some(([id,qty,q])=>f.stock[id].q!==q-qty))throw Error('inputs not consumed once');
              if(recipe.powerKwh&&s.worldExpansion.powerAllocations[plant.id].usedKwh!==recipe.powerKwh)
                throw Error('power not consumed exactly');
              produceWorldSupplemental(s,[]);
              if(result.q!==1||check(s).length)throw Error('duplicate production or book imbalance');
            }catch(error){errors.push(recipe.id+' '+error.message);}
          }
          const resources=WORLD_PRODUCTS.filter(p=>p.category==='resource');
          for(const product of resources){
            try{
              const pair=Object.entries(WORLD_REGIONAL_SUPPLY).find(([,offer])=>offer.productId===product.id);
              if(!pair)throw Error('missing regional source');
              const [id,offer]=pair,site=findSite(offer.siteId);
              const s=newWorldGame({country:site.country,name:'Physical resource receipt'});
              const f=company(s.playerId,s),plant=f.plants[0];
              s.year=Math.floor(offer.opensAt/12);s.month=offer.opensAt%12+1;
              plant.siteId=site.id;
              applyWorldHistory(s);syncWorldIdentities(s);
              const cash=acc(f,'cash'),entry=worldBuyRegionalSupply(s,f.id,plant.id,id,1);
              if(!offer.source.startsWith('https://')||f.stock[product.id]?.q!==1
               ||f.stock[product.id].v!==entry.amount||acc(f,'cash')!==cash-entry.amount)
                throw Error('quantity, evidence or cash mismatch');
              worldValidateRegionalSupplies(s);
              if(check(s).length)throw Error('books unbalanced');
            }catch(error){errors.push(product.id+' '+error.message);}
          }
          return {recipes:WORLD_SUPPLEMENTAL_RECIPES.length,resources:resources.length,errors,
            units:['PRD-M18','PRD-M26','PRD-M44','PRD-R01'].map(id=>worldProductUnitClass(id))};
        }""")
        assert report == {
            "recipes": 104,
            "resources": 30,
            "errors": [],
            "units": ["volume", "piece", "length", "mass"],
        }, report
        retirement_dates=page.evaluate("""()=>{const rows=[];for(const kind of ['valid','same-month','after-retirement','future','before-install','no-depreciation']){
 S=newWorldGame({country:'JP',name:'Equipment retirement date audit'});VIEW_FIRM=S.playerId;const f=current(),p=f.plants[0],id=[...WORLD_MANUFACTURING_TOOL_IDS][0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get(id);
 S.year=Math.max(1950,recipe.year,TECH_BY_ID[recipe.tech].year);S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
 post(f,{materials:1200},{cash:1200},'検証用現物設備','operating',S);f.stock[id]={q:1,v:1200};const beforePpe=acc(f,'ppe'),beforeDep=acc(f,'accdep');const tool=worldInstallManufacturingTool(S,f.id,p.id,id);
 S.month=2;S.monthCommitted=ym(S.year,S.month)-1;if(kind!=='no-depreciation')worldDepreciateAsset(S,tool,f,ym(S.year,S.month),'試験設備償却');
 if(kind!=='same-month'){S.month=3;S.monthCommitted=ym(S.year,S.month)-1;}
 worldRetireManufacturingTool(S,f.id,tool.id);
 S.month=5;S.monthCommitted=ym(S.year,S.month)-1;
 if(kind==='after-retirement')tool.lastDepreciatedAt=tool.retiredAt+1;else if(kind==='future')tool.lastDepreciatedAt=ym(S.year,S.month)+1;else if(kind==='before-install')tool.lastDepreciatedAt=tool.installedAt-1;
 const expected=['valid','same-month','no-depreciation'].includes(kind),before=JSON.stringify(S);let direct=true,restored=true,clean=true;
 try{worldValidateEnergyAsset(tool,S)}catch(e){direct=false}
 try{const saved=parsePayload(savePayload(S));clean=!check(saved).length&&!consolidate(saved).errors.length&&saved.worldExpansion.manufacturingTools[tool.id].lastDepreciatedAt===tool.lastDepreciatedAt}catch(e){restored=false}
 rows.push({kind,checks:{direct:direct===expected,restored:restored===expected,clean,atomic:before===JSON.stringify(S),books:acc(f,'ppe')===beforePpe&&acc(f,'accdep')===beforeDep,retired:!worldManufacturingTool(S,f.id,p.id,id)}});}return rows;}""")
        assert len(retirement_dates)==6 and all(all(row["checks"].values()) for row in retirement_dates),retirement_dates
        print("PASS equipment retirement chronology: six actual asset accounting and restore boundaries")
        refusal=page.evaluate("""()=>{const rows=[];for(const kind of [\'over-depreciation\',\'future-depreciation\',\'future-install\',\'missing-book-asset\',\'missing-book-depreciation\']){
 S=newWorldGame({country:\'JP\',name:\'Equipment retirement refusal\'});VIEW_FIRM=S.playerId;const f=current(),p=f.plants[0],id=[...WORLD_MANUFACTURING_TOOL_IDS][0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get(id);
 S.year=Math.max(1950,recipe.year,TECH_BY_ID[recipe.tech].year);S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
 post(f,{materials:1200},{cash:1200},\'検証用設備\',\'operating\',S);f.stock[id]={q:1,v:1200};const tool=worldInstallManufacturingTool(S,f.id,p.id,id);
 S.month=2;S.monthCommitted=ym(S.year,S.month)-1;worldDepreciateAsset(S,tool,f,ym(S.year,S.month),\'試験設備償却\');
 if(kind===\'over-depreciation\')tool.accumulatedDepreciation=tool.assetValue+1;
 if(kind===\'future-depreciation\')tool.lastDepreciatedAt=ym(S.year,S.month)+1;
 if(kind===\'future-install\')tool.installedAt=ym(S.year,S.month)+1;
 if(kind===\'missing-book-asset\')post(f,{otherExpense:acc(f,\'ppe\')},{ppe:acc(f,\'ppe\')},\'異常固定資産\',\'investing\',S);
 if(kind===\'missing-book-depreciation\')post(f,{accdep:-acc(f,\'accdep\')},{otherExpense:-acc(f,\'accdep\')},\'異常償却残高\',\'operating\',S);
 const before=JSON.stringify(S);let rejected=false;try{worldRetireManufacturingTool(S,f.id,tool.id)}catch(e){rejected=true}
 rows.push({kind,rejected,atomic:before===JSON.stringify(S),active:tool.retiredAt===null});}return rows;}""")
        assert len(refusal)==5 and all(x["rejected"] and x["atomic"] and x["active"] for x in refusal),refusal
        print("PASS equipment retirement rejects five corrupted asset and book balance cases before mutation")
        cost_oracle=page.evaluate("""()=>{const expected=(v,q,t)=>Number((2n*BigInt(v)*BigInt(t)+BigInt(q))/(2n*BigInt(q)));let n=0,failures=[];
 for(const q of [1,2,3,5,6,7,8,9,10,17,19,101,1000,9007199254740991])
 for(const v of [0,1,2,10,100,1000000,4503599627370493,4503599627370494,4503599627370496,9007199254740990,9007199254740991])
 for(const take of [...new Set([0,1,Math.floor(q/2),q-1,q])].filter(t=>t<=q)){
  const st={q,v,domesticCostLayers:{pos:v,neg:-v},internationalCostLayers:{pos:v,neg:-v}},f={stock:{test:st}},p={};
  const e=expected(v,q,take),a=consume(f,'test',take,p);
  n++;
  if(a!==e||st.q!==q-take||st.v!==v-e||['domesticCostLayers','internationalCostLayers'].some(k=>(p[k]?.pos??0)!==e||(p[k]?.neg??0)!==-e||(st[k]?.pos??0)!==v-e||(st[k]?.neg??0)!==-(v-e)))failures.push({q,v,take,a,e});
 }
 return {n,failures};}""")
        assert cost_oracle == {"n":704,"failures":[]}, cost_oracle
        print("PASS exact lot-cost oracle: 704 quantity/value boundaries including signed domestic and international provenance")
        power_basis=page.evaluate("""()=>{const rows=[];
 for(const [qty,value,take,regional,tqty,tvalue] of [[6,4503599627370473,6,true,1,100],[6,4503599627370477,6,true,1,100],[6,4503599627370493,6,true,1,100],[8,800,6,true,2,200],[3,4503599627370494,2,false,0,0],[5,4503599627370496,2,false,0,0],[2,200,2,false,0,0],[6,0,6,true,1,100]]){
  const s=newWorldGame({country:'JP',name:'Power line exact lot cost'}),f=company(s.playerId,s);
  const fund=(id,q,v)=>{
   const old=f.stock[id];if(old?.q){const cost=consume(f,id,old.q);if(cost)post(f,{cogs:cost},{materials:cost},'検証用旧在庫払出','operating',s);}
   if(v){post(f,{cash:v},{capital:v},'検証用境界資本','financing',s);post(f,{materials:v},{cash:v},'検証用現物仕入','operating',s);}
   f.stock[id]={q,v};
  };
  fund('PRD-M06',qty,value);fund('PRD-E29',tqty,tvalue);
  const before=JSON.stringify(s),mat=acc(f,'materials'),ppe=acc(f,'ppe');
  if(value===0){let rejected=false;try{worldCapitalizePowerLine(s,f,{quantity:take,regional},'検証用送電線')}catch(e){rejected=true}rows.push(rejected&&before===JSON.stringify(s));continue;}
  const wire=Number((2n*BigInt(value)*BigInt(take)+BigInt(qty))/(2n*BigInt(qty))),transform=regional?Math.round(tvalue/tqty):0;
  const result=worldCapitalizePowerLine(s,f,{quantity:take,regional},'検証用送電線'),lot=f.stock['PRD-M06'],tr=f.stock['PRD-E29'];
  rows.push(result.assetValue===wire+transform&&result.wireValue===wire&&result.transformValue===transform&&lot.q===qty-take&&lot.v===value-wire&&tr.q===tqty-(regional?1:0)&&tr.v===tvalue-transform&&acc(f,'materials')===mat-wire-transform&&acc(f,'ppe')===ppe+wire+transform);
 }return rows;}""")
        assert power_basis == [True] * 8, power_basis
        print("PASS power-line exact physical lot capitalization: eight cost and atomic refusal boundaries")
        broad_stop=page.evaluate("""()=>{
 const base=newWorldGame({country:'JP',name:'SPEC094 broad stop audit'});
 const totals={},failures=[];
 function put(s,f,id,q,v){
  if(!q)return;
  post(f,{materials:v},{cash:v},'検証用現物仕入','operating',s);
  const item=f.stock[id]??={q:0,v:0};item.q+=q;item.v+=v;
 }
 function fixture(recipe,mode,inputId){
  const s=structuredClone(base),f=company(s.playerId,s),p=f.plants[0];
  s.year=Math.max(recipe.year,TECH_BY_ID[recipe.tech].year);
  if(recipe.equipment){const tool=WORLD_SUPPLEMENTAL_BY_ID.get(recipe.equipment);s.year=Math.max(s.year,tool.year,TECH_BY_ID[tool.tech].year);}
  s.month=1;p.kind=recipe.plantKind??'integrated';p.lastProduced=0;p.componentLines=[];p.wirePlan=0;
  f.staff.production=mode==='labor'?0:300;syncPlant(f);
  if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
  // Steel and rubber may already be present in the initial game inventory.
  if(mode==='material'&&f.stock[inputId]?.q){
   const cost=consume(f,inputId,f.stock[inputId].q);
   if(cost)post(f,{otherExpense:cost},{materials:cost},'検証用初期在庫除去','operating',s);
  }
  for(const [id,qty] of recipe.inputs){
   const q=mode==='material'&&id===inputId?qty-1:qty;put(s,f,id,q,100*q);
  }
  if(recipe.equipment&&mode!=='equipment'){
   const tool=WORLD_SUPPLEMENTAL_BY_ID.get(recipe.equipment);
   if(!f.research.tree.done.includes(tool.tech))f.research.tree.done.push(tool.tech);
   put(s,f,tool.id,1,900);worldInstallManufacturingTool(s,f.id,p.id,tool.id);
  }
  // Synthetic metering boundary; separate Phase 2-D tests prove actual electricity delivery.
  if(recipe.powerKwh)s.worldExpansion.powerAllocations[p.id]={plantId:p.id,source:'TEST_FIXTURE',receiptId:'TEST-094',
   month:ym(s.year,s.month),capacityKwh:mode==='power'?recipe.powerKwh-1:recipe.powerKwh,usedKwh:0};
  worldPlanSave(f,p,recipe.id,1);return {s,f,p};
 }
 for(const recipe of WORLD_SUPPLEMENTAL_RECIPES){
  for(const [mode,inputId] of [['normal',null],['labor',null],...recipe.inputs.map(([id])=>['material',id]),
   ...(recipe.powerKwh?[['power',null]]:[]),...(recipe.equipment?[['equipment',null]]:[])]){
   const stats=totals[mode]??={n:0,ok:0};stats.n++;
   try{
    const {s,f,p}=fixture(recipe,mode,inputId),before=JSON.stringify(s),cash=acc(f,'cash'),events=[];
    if(mode==='material'&&(f.stock[inputId]?.q??0)!==recipe.inputs.find(([id])=>id===inputId)[1]-1)throw Error('invalid shortage fixture');
    if(mode==='labor'&&(factoryLaborPlanV026(f).byId[p.id]?.assigned??0)!==0)throw Error('invalid labor fixture');
    if(check(s).length)throw Error('invalid initial state');
    produceWorldSupplemental(s,events);
    const qty=f.stock[recipe.id]?.q??0;
    const ok=mode==='normal'?qty===1&&acc(f,'cash')<cash&&events.length===1&&!check(s).length:
     qty===0&&before===JSON.stringify(s)&&events.length===0&&!check(s).length;
    if(ok)stats.ok++;else failures.push({id:recipe.id,mode,inputId,qty});
   }catch(e){failures.push({id:recipe.id,mode,inputId,error:e.message});}
  }
 }
 return {recipeCount:WORLD_SUPPLEMENTAL_RECIPES.length,totals,failures};
}""")
        assert broad_stop == {"recipeCount":104,"totals":{
            "normal":{"n":104,"ok":104},"labor":{"n":104,"ok":104},"material":{"n":210,"ok":210},
            "power":{"n":32,"ok":32},"equipment":{"n":6,"ok":6}},"failures":[]}, broad_stop
        print("PASS SPEC-094 broad production: 104 normal and 352 isolated constraint boundaries, no mutation on refusal")
        assert not errors, errors
        browser.close()
    print("PASS Phase 2-L catalog: 104 production/cost/constraint cases, 30 finite resource receipts")


if __name__ == "__main__":
    main()
