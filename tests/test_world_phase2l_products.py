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
          const errors=[];let exactInputRefusals=0,regionalCosts=0,reserveRefusals=0;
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
              // Missing each exact input in turn must stop the real production path
              // even with funded stocks of another catalog resource.
              for(const [id,qty] of recipe.inputs){
                const trial=structuredClone(s),tf=company(f.id,trial),tp=tf.plants[0];
                const removed=tf.stock[id].v;
                if(removed)post(tf,{otherExpense:removed},{materials:removed},'検証用の不足条件','operating',trial);
                tf.stock[id]={q:0,v:0};
                const alternate=WORLD_PRODUCTS.find(x=>x.category==='resource'&&x.id!==recipe.id&&!recipe.inputs.some(([k])=>k===x.id)).id;
                put(trial,tf,alternate,qty,100*qty);
                const stockBefore=JSON.stringify(tf.stock),cashBefore=acc(tf,'cash'),seqBefore=trial.seq;
                produceWorldSupplemental(trial,[]);
                if(JSON.stringify(tf.stock)!==stockBefore||acc(tf,'cash')!==cashBefore||trial.seq!==seqBefore||tp.worldProductionMonth===ym(trial.year,trial.month))
                  throw Error('missing exact input was substituted: '+id);
                exactInputRefusals++;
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
              const amount=worldRegionalSupplyPrice(offer,s.year,f.country,s);
              const reserved=structuredClone(s),rf=company(f.id,reserved);
              reserved.worldExpansion.maReservations=[{buyerId:rf.id,amountLocal:acc(rf,'cash')-amount+1}];
              const reserveBefore=JSON.stringify(reserved);let denied=false;
              try{worldBuyRegionalSupply(reserved,rf.id,plant.id,id,1)}catch(e){denied=true}
              if(!denied||JSON.stringify(reserved)!==reserveBefore)throw Error('regional acquisition spent reserved cash');
              reserveRefusals++;
              const cash=acc(f,'cash'),entry=worldBuyRegionalSupply(s,f.id,plant.id,id,1);
              if(!offer.source.startsWith('https://')||f.stock[product.id]?.q!==1
               ||f.stock[product.id].v!==entry.amount||acc(f,'cash')!==cash-entry.amount)
                throw Error('quantity, evidence or cash mismatch');
              worldValidateRegionalSupplies(s);
              if(check(s).length)throw Error('books unbalanced');
              const closed=structuredClone(s),receiptMonth=entry.month;
              closed.year=Math.floor((receiptMonth+1)/12);closed.month=(receiptMonth+1)%12+1;closed.monthCommitted=receiptMonth;
              const before=JSON.stringify(closed),idx=worldCatalogLandedInputIndex(closed),row=idx.regional.get(idx.key(f.country,product.id));
              if(row?.quantity!==1||row.amount!==entry.amount||idx.rows.size||worldCatalogLandedInputIndex(closed,receiptMonth-1).regional.size||JSON.stringify(closed)!==before)
                throw Error('regional acquisition cost observation failed');
              regionalCosts++;
            }catch(error){errors.push(product.id+' '+error.message);}
          }
          return {recipes:WORLD_SUPPLEMENTAL_RECIPES.length,resources:resources.length,errors,exactInputRefusals,regionalCosts,reserveRefusals,expectedRefusals:WORLD_SUPPLEMENTAL_RECIPES.reduce((n,r)=>n+r.inputs.length,0),
            units:['PRD-M18','PRD-M26','PRD-M44','PRD-R01'].map(id=>worldProductUnitClass(id))};
        }""")
        assert report["recipes"] == 104 and report["resources"] == 30 and report["errors"] == [] and report["units"] == ["volume", "piece", "length", "mass"], report
        assert report["exactInputRefusals"] == report["expectedRefusals"] and report["expectedRefusals"] > 104 and report["regionalCosts"] == report["reserveRefusals"] == 30, report
        print("PASS all supplemental exact input refusal boundaries:", report["exactInputRefusals"], "and 30 regional acquisition costs / 30 reserve refusals", flush=True)
        auxiliary_cost=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',era:2020,name:'Exact auxiliary inputs'}),f=company(s.playerId,s),plant=f.plants[0];
 plant.siteId='JP-TOK';syncPlant(f);syncWorldIdentities(s);
 const entries=[],initial=acc(f,'cash'),auxIds=Object.keys(WORLD_AUXILIARY_INPUTS);
 for(const id of auxIds){
  const [offerId,offer]=Object.entries(WORLD_REGIONAL_SUPPLY).find(([,o])=>o.productId===id);
  entries.push(worldBuyRegionalSupply(s,f.id,plant.id,offerId,2));
 }
 const paid=entries.reduce((n,r)=>n+r.amount,0);
 const receipts=entries.length===4&&acc(f,'cash')===initial-paid&&entries.every(r=>f.stock[r.productId].q===2&&f.stock[r.productId].v===r.amount);
 const openExcluded=worldCatalogLandedInputIndex(s,ym(s.year,s.month)).regional.size===0;
 const month=ym(s.year,s.month);s.month=2;s.monthCommitted=month;applyWorldHistory(s);
 const ix=worldCatalogLandedInputIndex(s),dom=worldPhase3DomesticReceiptIndex(s);
 const exact=entries.every(r=>ix.regional.get(ix.key('JP',r.productId))?.amount===r.amount);
 const recipes=WORLD_SUPPLEMENTAL_RECIPES.filter(r=>r.inputs.some(([id])=>auxIds.includes(id)));
 const costs=recipes.every(r=>{
  const c=worldCatalogStandardCost(s,'JP',r.id,dom,ix);
  return r.inputs.filter(([id])=>auxIds.includes(id)).every(([id,q])=>c.parts.find(p=>p.key===id)?.cost===Math.ceil(entries.find(x=>x.productId===id).amount*q/2))
   &&r.inputs.filter(([id])=>auxIds.includes(id)).every(([id])=>c.parts.find(p=>p.key===id)?.source==='REGIONAL_ACQUISITION');
 });
 const otherCountry=recipes.every(r=>worldCatalogStandardCost(s,'US',r.id,dom,ix).missing.some(id=>auxIds.includes(id)));
 const noSubstitution=recipes.every(r=>r.inputs.filter(([id])=>auxIds.includes(id)).every(([id])=>{
  const modified={...ix,regional:new Map(ix.regional)};modified.regional.delete(ix.key('JP',id));
  const c=worldCatalogStandardCost(s,'JP',r.id,dom,modified);return c.total===null&&c.missing.includes(id)&&!c.parts.some(p=>p.key===id);
 }));
 const before=JSON.stringify(s),restored=parsePayload(savePayload(s)),ri=worldCatalogLandedInputIndex(restored);
 const replay=entries.every(r=>ri.regional.get(ri.key('JP',r.productId))?.amount===r.amount)&&before===JSON.stringify(s);
 const closedOnly=!worldCatalogLandedInputIndex(s,month-1).regional.size;
 const eraGate=WORLD_SUPPLEMENTAL_RECIPES.every(r=>{const year=Math.max(r.year,TECH_BY_ID[r.tech].year);return year<=1900||worldCatalogStandardCost({...s,year:year-1},'JP',r.id,dom,ix)===null;});
 return {receipts,openExcluded,exact,costs,otherCountry,noSubstitution,replay,closedOnly,eraGate,books:!check(s).length&&!consolidate(s).errors.length};
}""")
        assert len(auxiliary_cost)==10 and all(auxiliary_cost.values()),auxiliary_cost
        print("PASS four actual auxiliary inputs, exact standard cost, chronology and no substitution: 10/10",flush=True)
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
        replacement=page.evaluate("""()=>{const rows=[];
 for(const kind of ['normal','no-spare','zero-basis','unauthorized','corrupt']){
  const s=newWorldGame({era:2020,country:'JP',name:'Physical equipment replacement'}),f=company(s.playerId,s),p=f.plants[0],id=[...WORLD_MANUFACTURING_TOOL_IDS][0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get(id);
  if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
  const buy=v=>{if(v)post(f,{materials:v},{cash:v},'検証用予備設備','operating',s);const st=f.stock[id]??={q:0,v:0};st.q++;st.v+=v;};
  buy(1200);const old=worldInstallManufacturingTool(s,f.id,p.id,id);
  worldDepreciateAsset(s,old,f,ym(s.year,s.month),'検証用設備償却');old.condition=40;
  if(kind!=='no-spare')buy(kind==='zero-basis'?0:900);
  if(kind==='corrupt')old.accumulatedDepreciation=1201;
  const before=JSON.stringify(s),ppe=acc(f,'ppe'),dep=acc(f,'accdep'),mat=acc(f,'materials'),cash=acc(f,'cash'),priorDep=old.accumulatedDepreciation;
  try{
   const next=worldReplaceManufacturingTool(s,kind==='unauthorized'?'missing':f.id,old.id),loaded=company(f.id,s),retired=s.worldExpansion.manufacturingTools[old.id];
   rows.push({kind,ok:kind==='normal'&&retired.retiredAt===ym(s.year,s.month)&&next.condition===100&&next.assetValue===900&&next.accumulatedDepreciation===0
    &&loaded.stock[id].q===0&&acc(loaded,'ppe')===ppe-1200+900&&acc(loaded,'accdep')===dep+priorDep&&acc(loaded,'materials')===mat-900&&acc(loaded,'cash')===cash
    &&!check(parsePayload(savePayload(s))).length&&!consolidate(s).errors.length});
  }catch(e){rows.push({kind,ok:kind!=='normal'&&before===JSON.stringify(s),error:e.message});}
 }return rows;}""")
        assert len(replacement)==5 and all(row["ok"] for row in replacement),replacement
        print("PASS physical manufacturing equipment replacement: stock basis, wear recovery, atomic refusals and restore")
        servicing=page.evaluate("""()=>{
 S=newWorldGame({era:2020,country:'JP',name:'Equipment maintenance service'});VIEW_FIRM=S.playerId;
 const f=current(),p=f.plants[0],id=[...WORLD_MANUFACTURING_TOOL_IDS][0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get(id);
 if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
 const provider=initFirm(S,{name:'Equipment service provider',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const pp=provider.plants[0];pp.siteId=p.siteId;syncPlant(provider);syncWorldIdentities(S);
 ensureMAState(S);post(f,{cash:50000000000},{capital:50000000000},'検証用資本','financing',S);
 executeMADeal(S,f.id,provider.id,100,2.5);
 post(f,{materials:1200},{cash:1200},'検証用設備取得','operating',S);f.stock[id]={q:1,v:1200};
 const tool=worldInstallManufacturingTool(S,f.id,p.id,id),input=worldToolServiceInput(tool);
 worldDepreciateAsset(S,tool,f,ym(S.year,S.month),'検証用設備償却');
 const refuse=fn=>{const snapshot=JSON.stringify(S);try{fn();return false;}catch{return snapshot===JSON.stringify(S);}};
 const service=(fee=300)=>worldServiceManufacturingTool(S,f.id,tool.id,provider.id,pp.id,fee);
 const missing=refuse(service),originalStaff=provider.staff.production;
 post(provider,{materials:201},{cash:201},'検証用設備保守部材','operating',S);
 const stock=provider.stock[input]??={q:0,v:0};stock.q+=1;stock.v+=201;
 provider.staff.production=0;const staff=refuse(service);provider.staff.production=originalStaff;
 const invalid=refuse(()=>service(0))&&refuse(()=>service(acc(f,'cash')+1))
  &&refuse(()=>worldServiceManufacturingTool(S,f.id,tool.id,provider.id,'missing',300));
 const q=stock.q,v=stock.v,partCost=Math.round(v/q),before=tool.condition,
  cash=acc(f,'cash'),providerCash=acc(provider,'cash'),ppe=acc(f,'ppe'),dep=acc(f,'accdep'),maintenance=acc(f,'maintenance');
 const panel=document.createElement('div');panel.innerHTML=worldDomesticLogisticsPanel(f,true);document.body.append(panel);
 const form=panel.querySelector('form[data-world-domestic="tool-service"]');
 form.querySelector('input[name="fee"]').value='300';form.requestSubmit();panel.remove();
 const t=S.worldExpansion.toolServiceReceipts[0],pair=worldToolServiceCashPairs(S)[0],saved=parsePayload(savePayload(S));
 const built=tool.condition===100&&t.conditionBefore===before&&t.cost===partCost&&stock.q===q-1&&stock.v===v-partCost
  &&acc(f,'cash')===cash-300&&acc(provider,'cash')===providerCash+300&&acc(f,'maintenance')===maintenance+300
  &&acc(f,'ppe')===ppe&&acc(f,'accdep')===dep&&pair.fromJournal===t.journal+1&&pair.toJournal===t.journal;
 const duplicate=refuse(service),audit=!check(saved).length&&!consolidate(saved).errors.length
  &&consolidate(saved).adjustments.internalSales===baseFromLocal(300,'JP',saved);
 const corrupted=structuredClone(S);corrupted.worldExpansion.toolServiceReceipts[0].conditionBefore--;
 const orphan=structuredClone(S);delete orphan.worldExpansion.toolServiceReceipts;
 const rejected=state=>{try{parsePayload(savePayload(state));return false;}catch{return true;}};
 return {missing,staff,invalid,built,duplicate,audit,tamper:rejected(corrupted)&&rejected(orphan)};
}""")
        assert all(servicing.values()), servicing
        own_repair=page.evaluate("""()=>{
 S=newWorldGame({era:2020,country:'JP',name:'Shared physical maintenance'});VIEW_FIRM=S.playerId;
 const f=current(),p=f.plants[0],id=[...WORLD_MANUFACTURING_TOOL_IDS][0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get(id);
 f.auto=false;f.delegate.mode='manual';p.paused=false;p.lastProduced=0;p.componentLines=[];
 if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
 const provider=initFirm(S,{name:'Shared maintenance provider',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 provider.plants[0].siteId=p.siteId;syncPlant(provider);syncWorldIdentities(S);ensureMAState(S);
 post(f,{cash:50000000000},{capital:50000000000},'検証用資本','financing',S);executeMADeal(S,f.id,provider.id,100,2.5);
 const put=(o,k,q,v)=>{post(o,{materials:v},{cash:v},'修理部品の取得','operating',S);const x=o.stock[k]??={q:0,v:0};x.q+=q;x.v+=v;};
 put(f,id,1,1200);const tool=worldInstallManufacturingTool(S,f.id,p.id,id),tid=tool.id;
 worldDepreciateAsset(S,tool,f,ym(S.year,S.month),'検証用設備償却');tool.condition=50;
 const refused=fn=>{const before=JSON.stringify(S);try{fn();return false}catch{return before===JSON.stringify(S)}};
 const repair=()=>worldRepairManufacturingTool(S,f.id,tid);
 const service=()=>worldServiceManufacturingTool(S,f.id,tid,provider.id,provider.plants[0].id,300);
 const missing=refused(repair);put(f,'PRD-M32',3,900);put(provider,worldToolServiceInput(tool),2,400);
 const staff=f.staff.production;f.staff.production=0;const noLabor=refused(repair);f.staff.production=staff;
 const cash=acc(f,'cash'),material=acc(f,'materials'),maintenance=acc(f,'maintenance'),ppe=acc(f,'ppe'),dep=acc(f,'accdep');
 const rr=repair(),o=company(f.id,S),asset=S.worldExpansion.manufacturingTools[tid];
 const built=asset.condition===70&&rr.partsCost===300&&o.stock['PRD-M32'].q===2
  &&acc(o,'cash')===cash-rr.laborCost&&acc(o,'materials')===material-300&&acc(o,'maintenance')===maintenance+300+rr.laborCost&&acc(o,'ppe')===ppe&&acc(o,'accdep')===dep;
 const duplicate=refused(repair)&&refused(service);
 const restored=parsePayload(savePayload(S)),audit=!check(restored).length&&!consolidate(restored).errors.length;
 const rejected=state=>{try{parsePayload(savePayload(state));return false}catch{return true}};
 const bad=structuredClone(S);bad.worldExpansion.toolRepairReceipts[0].partsCost++;
 const orphan=structuredClone(S);delete orphan.worldExpansion.toolRepairReceipts;delete orphan.worldExpansion.manufacturingTools[tid].lastRepairId;
 const tamper=rejected(bad)&&rejected(orphan);
 S=parsePayload(savePayload(S));S.month++;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 const a=S.worldExpansion.manufacturingTools[tid];worldDepreciateAsset(S,a,company(f.id,S),ym(S.year,S.month),'修理後設備償却');
 const paid=service(),after=a.condition===100&&paid.conditionBefore===69&&refused(repair);
 const end=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return {missing,noLabor,built,duplicate,audit,tamper,after,end};
}""")
        assert all(own_repair.values()), own_repair
        print("PASS shared in-house repair and corporate maintenance audit, actual parts, labor, duplicate exclusion and tamper rejection")
        print("PASS paid manufacturing equipment maintenance: UI, real service input and expense, capacity, tamper and restore")
        registered=page.evaluate("""()=>{const rows=[];
 for(const explicit of [false,true]){
  const s=newWorldGame({era:2020,country:'JP',name:'Registered catalog electricity'}),f=company(s.playerId,s),p=f.plants[0];
  const recipe=WORLD_SUPPLEMENTAL_RECIPES.find(x=>!!x.powerKwh===explicit&&!x.equipment&&!x.inputs.some(([id])=>id===x.id||id==='PRD-R04'));
  p.kind=recipe.plantKind??'integrated';p.lastProduced=0;p.componentLines=[];p.wirePlan=0;f.staff.production=300;syncPlant(f);
  for(const key of [recipe.tech,'energy-1'])if(!f.research.tree.done.includes(key))f.research.tree.done.push(key);
  const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用実物仕入','operating',s);const st=f.stock[id]??={q:0,v:0};st.q+=q;st.v+=v;};
  for(const [id,q] of recipe.inputs)put(id,q*2,q*200);
  put('PRD-E04',1,300);worldInstallGenerator(s,f.id,p.id);worldPlanSave(f,p,recipe.id,1);
  const before=JSON.stringify(s);produceWorldSupplemental(s,[]);
  const stopped=before===JSON.stringify(s);
  put('PRD-R04',10,100);worldGeneratePower(s,f.id,p.id,10);
  const budget=s.worldExpansion.powerAllocations[p.id],used=budget.usedKwh,stock=f.stock[recipe.id]?.q??0,inputs=recipe.inputs.reduce((n,[id,q])=>n+worldStockBookPortion(f.stock[id],q),0);
  const conversion=Math.max(1,localFromBase(recipe.cost*eraCostFactor(s.year),f.country,s)),cost=f.stock[recipe.id]?.v??0;
  produceWorldSupplemental(s,[]);
  const q=f.stock[recipe.id]?.q??0,v=f.stock[recipe.id]?.v??0,energy=budget.capitalizedFuelCost??0,once=JSON.stringify(s);
  produceWorldSupplemental(s,[]);
  rows.push({explicit,stopped,produced:q===stock+1,energy:budget.usedKwh-used===(recipe.powerKwh||1)&&v-cost===inputs+conversion+energy,once:once===JSON.stringify(s),clean:!check(parsePayload(savePayload(s))).length});
 }return rows;}""")
        assert len(registered)==2 and all(all(v for k,v in row.items() if k!="explicit") for row in registered),registered
        print("PASS registered catalog production: real outage, recovery, exact energy cost, replay and restore")
        refinery=page.evaluate("""()=>{
 S=newWorldGame({era:2020,country:'JP',name:'Joint refinery production'});VIEW_FIRM=S.playerId;
 const f=current(),p=f.plants[0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-M15');
 p.kind='integrated';p.lastProduced=0;p.componentLines=[];f.staff.production=300;syncPlant(f);
 for(const key of [recipe.tech,'energy-1'])if(!f.research.tree.done.includes(key))f.research.tree.done.push(key);
 const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用の現物仕入','operating',S);f.stock[id]={q,v};};
 put('PRD-R05',6,601);put('PRD-E04',1,300);worldInstallGenerator(S,f.id,p.id);
 worldPlanSave(f,p,recipe.id,2,true);
 const before=JSON.stringify(S);produceWorldSupplemental(S,[]);
 const outage=before===JSON.stringify(S);
 put('PRD-R04',2,200);worldGeneratePower(S,f.id,p.id,2);
 const cash=acc(f,'cash'),budget=S.worldExpansion.powerAllocations[p.id];
 produceWorldSupplemental(S,[]);
 const gasoline=f.stock['PRD-M15'],fuel=f.stock['PRD-M17'],t=S.worldExpansion.refineryBatches[0];
 const exact=f.stock['PRD-R05'].q===0&&budget.usedKwh===6&&gasoline.q===2&&fuel.q===2
  &&gasoline.v+fuel.v===601+cash-acc(f,'cash')+budget.capitalizedFuelCost
  &&fuel.v===Math.floor((gasoline.v+fuel.v)/2)&&t.byproductCost===fuel.v;
 const valid=parsePayload(savePayload(S)),snapshot=JSON.stringify(S);produceWorldSupplemental(S,[]);
 const rejected=state=>{try{parsePayload(savePayload(state));return false;}catch{return true;}};
 const bad=structuredClone(S);bad.worldExpansion.refineryBatches[0].quantity++;
 const orphan=structuredClone(S);delete orphan.worldExpansion.refineryBatches;
 const tamper=rejected(bad)&&rejected(orphan);
 return {outage,exact,once:JSON.stringify(S)===snapshot,tamper,clean:!check(valid).length&&!consolidate(valid).errors.length};
}""")
        assert all(refinery.values()), refinery
        print("PASS optional refinery byproduct: actual feedstock and metered energy, exact joint cost, outage, replay and restore")
        joint=page.evaluate("""()=>{
 S=newWorldGame({era:2020,country:'JP',name:'Three-output refinery'});VIEW_FIRM=S.playerId;
 const f=current(),p=f.plants[0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-M15');
 p.kind='integrated';p.lastProduced=0;p.componentLines=[];f.staff.production=300;syncPlant(f);
 for(const key of [recipe.tech,'energy-1'])if(!f.research.tree.done.includes(key))f.research.tree.done.push(key);
 const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用の現物仕入','operating',S);f.stock[id]={q,v};};
 const refuse=fn=>{const before=JSON.stringify(S);try{fn();return false;}catch{return before===JSON.stringify(S);}};
 const invalid=refuse(()=>worldPlanSave(f,p,recipe.id,2,true,true))&&refuse(()=>worldPlanSave(f,p,'PRD-M16',2,false,true));
 put('PRD-R05',6,601);put('PRD-E04',1,300);worldInstallGenerator(S,f.id,p.id);
 worldPlanSave(f,p,recipe.id,2,false,true);
 const before=JSON.stringify(S);produceWorldSupplemental(S,[]);
 const outage=before===JSON.stringify(S);
 put('PRD-R04',2,200);worldGeneratePower(S,f.id,p.id,2);
 const cash=acc(f,'cash'),budget=S.worldExpansion.powerAllocations[p.id];
 produceWorldSupplemental(S,[]);
 const [gasoline,diesel,heavy]=['PRD-M15','PRD-M16','PRD-M17'].map(id=>f.stock[id]),t=S.worldExpansion.refineryBatches[0];
 const total=601+cash-acc(f,'cash')+budget.capitalizedFuelCost;
 const exact=f.stock['PRD-R05'].q===0&&budget.usedKwh===6&&[gasoline,diesel,heavy].every(x=>x.q===2)
  &&gasoline.v+diesel.v+heavy.v===total&&heavy.v===Math.floor(total/3)&&diesel.v===Math.floor((total-heavy.v)/2)
  &&t.byproductCost===heavy.v&&t.dieselCost===diesel.v;
 const valid=parsePayload(savePayload(S)),snapshot=JSON.stringify(S);produceWorldSupplemental(S,[]);
 const rejected=state=>{try{parsePayload(savePayload(state));return false;}catch{return true;}};
 const bad=structuredClone(S);bad.worldExpansion.refineryBatches[0].dieselCost++;
 const missing=structuredClone(S);delete missing.worldExpansion.refineryBatches[0].dieselCost;
 const duplicate=structuredClone(S);duplicate.worldExpansion.refineryBatches.push(structuredClone(t));
 const tamper=rejected(bad)&&rejected(missing)&&rejected(duplicate);
 return {invalid,outage,exact,once:JSON.stringify(S)===snapshot,tamper,clean:!check(valid).length&&!consolidate(valid).errors.length};
}""")
        assert all(joint.values()), joint
        print("PASS three-output refinery: one shared journal-backed batch, three physical outputs, exact cost, tamper, outage and restore")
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
