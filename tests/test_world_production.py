"""Check the 150-candidate catalog and pilot input/output cost conservation."""
from collections import Counter
from pathlib import Path
import os
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        page.evaluate("""() => {
          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'試作生産試験'});
          VIEW_FIRM=S.playerId;
          const f=current();
          f.auto=false;
          f.delegate.mode='manual';
          for(const model of f.models)f.plans[model.id]=0;
          post(f,{materials:1500},{cash:1500},'試験用銅の購入','operating',S);
          f.stock.copper.q+=15;f.stock.copper.v+=1500;
          PAGE='facilityProduction';render();
        }""")
        inspection = page.evaluate("""()=>{
 const scenario=(policy,wire=false,spare=true)=>{
  const s=newWorldGame({country:'JP',name:'Inspection'}),f=company(s.playerId,s),p=f.plants[0];
  f.auto=false;f.staff.production=300;p.capacity=240;p.condition=34;syncPlant(f);
  p.defectPolicy=policy;
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  const put=(key,q)=>{
   const stock=f.stock[key]??={q:0,v:0};stock.q+=q;stock.v+=10*q;
   post(f,{materials:10*q},{cash:10*q},'試験用投入原料','operating',s);
  };
  const product=wire?WIRE_RECIPE.productId:'PRD-E08';
  put(product,2);
  if(wire){put('PRD-M05',42);setWireProductionPlan(f,p,36,'PRD-M05')}
  else {put('PRD-M32',spare?84:72);put('PRD-M03',126);worldPlanSave(f,p,product,36)}
  const produce=wire?produceWorldWire:produceWorldSupplemental;
  const before=acc(f,'materials'),cash=acc(f,'cash'),loss=acc(f,'otherExpense');
  produce(s,[]);produce(s,[]);
  const r=f.catalogInspections?.[0],out=f.stock[product],retry=spare&&policy!=='scrap'?6:0;
  if(!r||r.rejected!==6||r.quantity!==36||r.retry!==retry||r.failed!==(retry?1:0)||f.catalogInspections.length!==1)
   throw Error('Inspection '+policy+JSON.stringify(r));
  const inputs=wire?f.stock['PRD-M05'].q===0:
   f.stock['PRD-M32'].q===(spare?12:0)-(policy==='repair'?retry:retry*2)&&
   f.stock['PRD-M03'].q===18-(policy==='rework'?retry*3:0);
  const scrap=bomReworkScrap(r.initialCost,36,6,retry,r.inputCost+r.processing,r.failed);
  const restore=parsePayload(savePayload(s)),bad=structuredClone(s);
  company(f.id,bad).catalogInspections[0].scrap++;
  let rejected=false;try{parsePayload(savePayload(bad))}catch(e){rejected=e.message.includes('商品検査')}
  return {inputs,rejected,stock:out.q===2+30+retry-r.failed&&out.v===20+r.initialCost+r.processing+r.inputCost-scrap,
   charged:r.scrap===scrap&&scrap>0&&acc(f,'otherExpense')===loss+scrap&&acc(f,'materials')-before===cash-acc(f,'cash')-scrap,
   saved:!check(restore).length&&!consolidate(restore).errors.length&&company(f.id,restore).catalogInspections.length===1};
 };
 return [scenario('scrap'),scenario('repair'),scenario('rework'),scenario('repair',false,false),scenario('rework',true)];
}""")
        assert len(inspection) == 5 and all(all(row.values()) for row in inspection), inspection
        print("PASS catalog and wire inspection, repair, rework, second failure, scrap, prior stock, save and audit")
        waste=page.evaluate("""()=>{
 return [false,true].map(wire=>{
  const s=newWorldGame({country:'JP',name:'Waste limit'}),f=company(s.playerId,s),p=f.plants[0],id=wire?'PRD-M06':'PRD-E08';
  f.auto=false;f.staff.production=300;p.capacity=240;p.condition=35.5;syncPlant(f);
  p.scrapLimit=0;p.defectCarry={[id]:98};
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  const put=(k,q)=>{f.stock[k]={q,v:q*10};post(f,{materials:q*10},{cash:q*10},'試験用原料','operating',s)};
  if(wire){put('PRD-M05',42);setWireProductionPlan(f,p,36,'PRD-M05')}
  else{put('PRD-M32',84);put('PRD-M03',126);worldPlanSave(f,p,id,36)}
  const produce=wire?produceWorldWire:produceWorldSupplemental;
  const planned=()=>worldPhase3PlannedInputIndex(s)[wire?'wireByPlant':'byPlant'].get(p.id)??0;
  const before=JSON.stringify([f.stock,f.ledger]);
  produce(s,[]);
  const zero=!planned()&&JSON.stringify([f.stock,f.ledger])===before;
  p.scrapLimit=2;
  const cap=planned(),expected=Math.floor((299-98)/17);
  produce(s,[]);produce(s,[]);
  const r=f.catalogInspections[0],saved=parsePayload(savePayload(s));
  const rejected=(obj,key)=>{obj[key]++;try{parsePayload(savePayload(saved));return false}catch{return true}finally{obj[key]--}};
  const clean=company(f.id,saved),tamper=rejected(clean.catalogInspections[0],'scrapLimit');
  clean.plants[0].scrapLimit=100000;
  return {zero,planned:cap===expected,amount:r.quantity===expected&&r.rejected===2&&r.scrapLimit===2,
   quantity:f.stock[id].q===expected-2,balanced:!check(saved).length&&!consolidate(saved).errors.length,
   tamper,invalid:rejected(clean.plants[0],'scrapLimit')};
 });
}""")
        assert all(all(row.values()) for row in waste),waste
        print("PASS waste caps across planning, actual wire and catalog batches, accounting and restore",waste)
        items = page.evaluate("WORLD_PRODUCTS")
        assert len(items) == len({item["id"] for item in items}) == 150
        assert Counter(item["category"] for item in items) == {
            "resource": 30, "material": 45, "equipment": 30, "consumer": 30, "service": 15
        }
        assert {item["status"] for item in items} == {"DATA_CANDIDATE"}
        page.locator("#wire-plan-0-waste").fill("2")
        page.locator("#wire-plan-0").fill("12")
        page.get_by_role("button", name="目標を保存").first.click()
        assert page.evaluate("current().plants[0].scrapLimit === 2")
        result = page.evaluate("""async () => {
          const recipe=WIRE_RECIPE;
          const shadow=structuredClone(S), shadowFirm=company(shadow.playerId,shadow);
          shadowFirm.plants[0].paused=true;
          produceWorldWire(shadow,[]);
          const blocked=!shadowFirm.stock[recipe.productId];
          shadowFirm.plants[0].paused=false;
          const beforeCopper=shadowFirm.stock.copper.q;
          const beforeMaterials=acc(shadowFirm,'materials');
          const beforeCash=acc(shadowFirm,'cash');
          produceWorldWire(shadow,[]);
          produceWorldWire(shadow,[]);
          const shadowOutput=shadowFirm.stock[recipe.productId];
          const isolated=shadowOutput?.q===12 && shadowFirm.stock.copper.q===beforeCopper-12 &&
            acc(shadowFirm,'materials')-beforeMaterials===beforeCash-acc(shadowFirm,'cash') &&
            shadowOutput.v>=beforeCash-acc(shadowFirm,'cash') && check(shadow).length===0;
          const month=S.monthCommitted;
          await runMonth();
          const f=current();
          const output=f.stock[recipe.productId];
          return {
             blocked,isolated,advanced:S.monthCommitted===month+1,
             produced:output?.q===12,
             lowerCostMatches:f.journals.some(j=>j.text.startsWith('銅線の加工費')&&j.amount>0),
             clean:check(S).length===0&&consolidate(S).errors.length===0,
             restored:company(S.playerId,parsePayload(savePayload(S))).stock[recipe.productId]?.q===12
          };
        }""")
        assert all(result.values()), result
        chain = page.evaluate("""async()=>{
          S=newWorldGame({country:'JP',name:'Copper chain regression'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='reports';saveAuto=async()=>true;
          const f=current(),p=f.plants[0];p.lastProduced=0;p.componentLines=[];f.auto=false;f.delegate.mode='manual';for(const m of f.models)f.plans[m.id]=0;
          if(!f.research.tree.done.includes('materials-1'))f.research.tree.done.push('materials-1');
          const legacyBefore=JSON.stringify(f.stock.copper);
          for(const [id,q,v] of [['PRD-R02',9,900],['PRD-R04',3,150]]){post(f,{materials:v},{cash:v},'有償原料仕入','operating',S);f.stock[id]={q,v};}
          worldPlanSave(f,p,'PRD-M05',3);const start=acc(f,'cash');produceWorldSupplemental(S,[]);
          const copper=f.stock['PRD-M05'],smelted=copper?.q===3&&copper.v===1050+start-acc(f,'cash')&&f.stock['PRD-R02'].q===0&&f.stock['PRD-R04'].q===0;
          const before=JSON.stringify(S);let blocked=false;try{setWireProductionPlan(f,p,3,'PRD-R02')}catch{blocked=true};blocked=blocked&&JSON.stringify(S)===before;
          setWireProductionPlan(f,p,4,'PRD-M05');produceWorldWire(S,[]);const noDouble=!f.stock['PRD-M06'];
          worldPlanSave(f,p,'PRD-M05',0);S.month++;S.monthCommitted=ym(S.year,S.month)-1;p.lastProduced=0;
          const cash=acc(f,'cash'),cost=copper.v;produceWorldWire(S,[]);
          const output=f.stock['PRD-M06'],produced=output?.q===3&&copper.q===0&&output.v===cost+cash-acc(f,'cash')&&JSON.stringify(f.stock.copper)===legacyBefore;
          S.month++;S.monthCommitted=ym(S.year,S.month)-1;const unchanged=JSON.stringify(S);produceWorldWire(S,[]);const noFallback=JSON.stringify(S)===unchanged;
          const saved=parsePayload(savePayload(S)),loaded=company(f.id,saved),lp=loaded.plants[0];
          const restored=lp.wireInputStockKey==='PRD-M05'&&JSON.stringify(loaded.stock['PRD-M06'])===JSON.stringify(output)&&!check(saved).length&&!consolidate(saved).errors.length;
          const tampered=structuredClone(saved);company(f.id,tampered).plants[0].wireInputStockKey='PRD-R02';let rejects=false;try{parsePayload(savePayload(tampered))}catch(e){rejects=e.message.includes('原料台帳')}
          setWireProductionPlan(f,p,2,'copper');const legacy= !Object.hasOwn(p,'wireInputStockKey')&&p.wirePlan===2;
          const panel=worldProductionPanel(f,true).includes('wire-source-0')&&worldProductionPanel(f,true).includes('現物銅 PRD-M05');
          return {smelted,blocked,noDouble,produced,noFallback,restored,rejects,legacy,panel};
        }""")
        assert all(chain.values()), chain
        page.evaluate("PAGE='facilityProduction';render();")
        page.locator("#wire-source-0").select_option("PRD-M05")
        page.locator("#wire-plan-0").fill("3")
        page.get_by_role("button", name="目標を保存").first.click()
        assert page.evaluate("current().plants[0].wireInputStockKey==='PRD-M05' && current().plants[0].wirePlan===3")
        page.locator("#wire-source-0").select_option("copper")
        page.get_by_role("button", name="目標を保存").first.click()
        assert page.evaluate("!Object.hasOwn(current().plants[0],'wireInputStockKey')")
        reserved_cash = page.evaluate("""() => {
          const results=[];
          for(const kind of ['wire','physicalWire','supplemental']) for(const boundary of [-1,0,1,2,3]){
            S=newWorldGame({country:'JP',name:'Reservation production'});VIEW_FIRM=S.playerId;
            const f=current(),p=f.plants[0],target=S.firms.find(t=>t.id!==f.id&&t.country===f.country);
            f.auto=false;f.delegate.mode='manual';for(const m of f.models)f.plans[m.id]=0;p.lastProduced=0;p.componentLines=[];
            const wire=kind!=='supplemental',key=kind==='physicalWire'?'PRD-M05':wire?'copper':'steel',
              output=wire?'PRD-M06':'PRD-M03',recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-M03'),
              cost=Math.max(1,localFromBase((wire?WIRE_RECIPE.baseCostPerUnit:recipe.cost)*eraCostFactor(S.year),f.country,S));
            if(!f.research.tree.done.includes('materials-1'))f.research.tree.done.push('materials-1');
            const stock=f.stock[key]??={q:0,v:0};post(f,{materials:1000},{cash:1000},'試験原料購入','operating',S);stock.q+=10;stock.v+=1000;
            const quote=maQuote(S,f,target,1,1),reserved=localFromBase(quote.total,f.country,S),
              available=boundary===-1?0:boundary===0?cost-1:cost*boundary;
            const spend=acc(f,'cash')-reserved-available;post(f,{otherExpense:spend},{cash:spend},'試験支出','operating',S);
            phase7ProposeMA(S,f.id,target.id,1,1);phase7ValidateMAReservations(S);
            if(wire)setWireProductionPlan(f,p,3,key);else worldPlanSave(f,p,output,3);
            const before={q:stock.q,v:stock.v,cash:acc(f,'cash'),seq:S.seq,journals:f.journals.length,
              stock:JSON.stringify(f.stock),reserve:JSON.stringify(S.worldExpansion.maReservations)};
            const produce=()=>wire?produceWorldWire(S,[]):produceWorldSupplemental(S,[]);
            produce();
            const expected=Math.max(0,boundary),actual=f.stock[output]?.q??0,spent=before.cash-acc(f,'cash');
            phase7ValidateMAReservations(S);
            const after=JSON.stringify(S);produce();
            const saved=parsePayload(savePayload(S)),loaded=company(f.id,saved);
            const checks={qty:actual===expected,exactCash:spent===expected*cost,
              inputs:before.q-stock.q===expected*(wire?1:2),
              cost:(f.stock[output]?.v??0)===before.v-stock.v+spent,
              reservation:JSON.stringify(S.worldExpansion.maReservations)===before.reserve,
              zeroUnchanged:expected!==0||(JSON.stringify(f.stock)===before.stock&&S.seq===before.seq&&f.journals.length===before.journals),
              noDuplicate:after===JSON.stringify(S),accounting:check(S).length===0&&consolidate(S).errors.length===0,
              restored:JSON.stringify(loaded.stock)===JSON.stringify(f.stock)&&acc(loaded,'cash')===acc(f,'cash')&&
                JSON.stringify(saved.worldExpansion.maReservations)===before.reserve&&check(saved).length===0};
            results.push({kind,boundary,checks});
          }
          return results;
        }""")
        assert len(reserved_cash) == 15 and all(all(row["checks"].values()) for row in reserved_cash), reserved_cash
        print("PASS: 15 production cash-reservation boundaries, input and cost conservation, same-month idempotence, and JSON restore")
        production_months = page.evaluate("""()=>{const results=[];
for(const kind of ['wire','supplemental'])for(const variant of ['valid','previous','legacyMissing','future','fraction','string','before1900','bothSameMonth']){
 S=newWorldGame({country:'JP',name:'Production month validation'});VIEW_FIRM=S.playerId;
 const f=current(),p=f.plants[0];f.auto=false;f.delegate.mode='manual';for(const m of f.models)f.plans[m.id]=0;p.lastProduced=0;p.componentLines=[];
 S.month=2;S.monthCommitted=ym(S.year,S.month)-1;
 if(!f.research.tree.done.includes('materials-1'))f.research.tree.done.push('materials-1');
 const wire=kind==='wire',key=wire?'copper':'steel',out=wire?'PRD-M06':'PRD-M03',marker=wire?'wireProductionMonth':'worldProductionMonth',other=wire?'worldProductionMonth':'wireProductionMonth';
 const stock=f.stock[key]??={q:0,v:0};post(f,{materials:1000},{cash:1000},'試験原料購入','operating',S);stock.q+=10;stock.v+=1000;
 if(wire)setWireProductionPlan(f,p,2,key);else worldPlanSave(f,p,out,2);
 const produce=state=>wire?produceWorldWire(state,[]):produceWorldSupplemental(state,[]);
 produce(S);const month=ym(S.year,S.month);if(p[marker]!==month||f.stock[out]?.q!==2)throw Error('fixture production failed');
 if(variant==='previous'){S.month++;S.monthCommitted=ym(S.year,S.month)-1;}
 if(variant==='legacyMissing'){delete p[marker];S.month++;S.monthCommitted=ym(S.year,S.month)-1;}
 if(variant==='future')p[marker]=month+1;
 if(variant==='fraction')p[marker]=month-.5;
 if(variant==='string')p[marker]=String(month);
 if(variant==='before1900')p[marker]=ym(1899,12);
 if(variant==='bothSameMonth')p[other]=month;
 const valid=['valid','previous','legacyMissing'].includes(variant),before=JSON.stringify(S);
 let saved,error=null;try{saved=parsePayload(savePayload(S))}catch(e){error=e.message}
 const checks={restore:valid?!!saved&&!error:!saved&&!!error,sourceUnchanged:before===JSON.stringify(S)};
 if(saved&&valid){const sf=company(f.id,saved),sp=sf.plants[0],cash=acc(sf,'cash'),q=sf.stock[out].q,v=sf.stock[out].v,rawQ=sf.stock[key].q,rawV=sf.stock[key].v;
 const beforeReplay=JSON.stringify(saved);produce(saved);
 const expected=variant==='valid'?0:2;
 checks.replay=sf.stock[out].q===q+expected&&sf.stock[key].q===rawQ-expected*(wire?1:2);
 checks.cost=sf.stock[out].v-v===rawV-sf.stock[key].v+cash-acc(sf,'cash');
 checks.noDuplicate=variant!=='valid'||JSON.stringify(saved)===beforeReplay;
 checks.clean=!check(saved).length&&!consolidate(saved).errors.length;
 const once=JSON.stringify(saved);produce(saved);checks.secondReplay=once===JSON.stringify(saved);
 }
 results.push({kind,variant,error,checks});
}return results;}""")
        assert len(production_months)==16 and all(all(row["checks"].values()) for row in production_months),production_months
        print("PASS: 16 production month integrity, legacy restore, tamper rejection and same-month replay cases")
        legacy_parts = page.evaluate("""() => {
          const state=newWorldGame({country:'JP',name:'Legacy parts materials'});
          const firm=company(state.playerId,state),plant=firm.plants[0];
          plant.kind='components';firm.staff.production=50;firm.factoryOps.mode='simple';
          firm.interplant.partPlans[plant.id]=5;syncPlant(firm);
          const setStock=(key,quantity,cost)=>{
            const existing=firm.stock[key],oldCost=consume(firm,key,existing.q);
            if(oldCost)post(firm,{otherExpense:oldCost},{materials:oldCost},'試験用在庫調整','operating',state);
            post(firm,{materials:cost},{cash:cost},'試験用有償購入','operating',state);
            firm.stock[key]={q:quantity,v:cost};
          };
          setStock('steel',2.5,250);setStock('rubber',0.5,50);
          const inventory=JSON.stringify(firm.stock),ledger=JSON.stringify(firm.ledger),seq=state.seq;
          produceSupportParts(state,[]);
          const shortage=plant.lastProduced===0&&state.seq===seq&&JSON.stringify(firm.stock)===inventory
            &&JSON.stringify(firm.ledger)===ledger;
          setStock('rubber',2.5,250);
          const components={...firm.stock.components},material=acc(firm,'materials'),raw={...firm.stock.steel};
          produceSupportParts(state,[]);
          const earned=firm.stock.components.v-components.v;
          const finished=plant.lastProduced===2&&firm.stock.components.q===components.q+2
            &&firm.interplant.siteComponents[plant.id]===2&&firm.stock.steel.q===0.5&&firm.stock.rubber.q===0.5;
          const accounted=earned===2*(raw.v-firm.stock.steel.v)+acc(firm,'materials')-material;
          const saved=parsePayload(savePayload(state)),restored=company(firm.id,saved);
          return {shortage,finished,accounted,restored:JSON.stringify(restored.stock)===JSON.stringify(firm.stock)&&!check(saved).length};
        }""")
        assert all(legacy_parts.values()), legacy_parts
        print("PASS: legacy component production stops below one whole unit and conserves partial input costs")
        bom_cash = page.evaluate("""async () => {
          S=newWorldGame({country:'JP',name:'BOM reserved operating cash'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';render=()=>{};saveAuto=async()=>true;
          const f=current();f.auto=false;f.delegate.mode='manual';
          f.staff.production=f.staffTarget.production=172;f.staff.designEngineers=12;
          for(const m of f.models)f.plans[m.id]=0;
          submitPartProject(S,f,{family:'electronics',name:'電子部品',values:{...PART_FAMILIES.electronics.defaults},parent:null,output:null});
          const project=f.partOperations.engineering.projects.at(-1);
          project.status='APPROVED';project.budget=project.estimate;
          const close=async ()=>{
            const before=S.monthCommitted;await runMonth();
            if(S.monthCommitted!==before+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
          };
          await close();await close();
          const firm=current(),spec=S.partEconomy.specs.find(x=>x.family==='electronics'),base=firm.plants[0];
          const plant={...structuredClone(base),id:'P-RESERVED-BOM',name:'BOM部品工場',kind:'components',capacity:120,
            condition:100,construction:null,renovation:null,paused:false,componentLines:[],assetTracked:0};
          firm.plants.push(plant);syncPlant(firm);
          const job=proposeLineJob(S,firm,plant,'ADD_LINE','',partKey(spec),10);approveLineJob(S,firm,job);
          for(let i=0;i<4;i++)await close();
          const producer=current(),p=producer.plants.find(p=>p.id===plant.id),line=p.componentLines[0];
          producer.partOperations.productionPlans=[{plantId:p.id,lineId:line.lineId,quantity:3,destinationId:null,managedByLineAI:false}];
          for(const key of SUPPLY_TYPES){
            post(producer,{materials:30000},{cash:30000},'検証用実物購入','operating',S);
            producer.stock[key].q+=200;producer.stock[key].v+=30000;
          }
          const results=[];
          for(const boundary of [-1,0,1,2,3]){
            const s=parsePayload(savePayload(S)),f=company(s.playerId,s),plan=f.partOperations.productionPlans[0];
            const plant=f.plants.find(p=>p.id===plan.plantId);
            const info=lineOutputPlan(s,f,plant).find(x=>x.line.lineId===plan.lineId);
            const unit=bomOperationCost(s,f,partRecord(s,info.line.specKey),info.tech);
            const target=s.firms.find(t=>t.id!==f.id&&t.country===f.country&&t.owners.every(o=>o.id==='PUBLIC'));
            const reserved=localFromBase(maQuote(s,f,target,1,1).total,f.country,s);
            const available=boundary<0?unit-1:unit*boundary,expected=Math.max(0,boundary);
            const spend=acc(f,'cash')-reserved-available;
            if(spend<=0)throw Error('買収予約試験の開始現金が不足');
            post(f,{otherExpense:spend},{cash:spend},'試験用残高調整','operating',s);
            phase7ProposeMA(s,f.id,target.id,1,1);
            const stock=JSON.stringify(f.stock),cash=acc(f,'cash'),seq=s.seq;
            const beforeLots=f.partOperations.inventoryLots.length;
            produceBomParts(s);
            const loaded=parsePayload(savePayload(s)),saved=company(f.id,loaded);
            results.push({boundary,checks:{quantity:plan.last.attempted===expected,
              cash:cash-acc(f,'cash')===unit*expected,reserve:phase7ReservedCash(s,f.id)===reserved,
              clean:!check(s).length&&!check(loaded).length,
              noPhantom:expected!==0||(stock===JSON.stringify(f.stock)&&seq===s.seq&&beforeLots===f.partOperations.inventoryLots.length),
              restored:JSON.stringify(saved.partOperations.inventoryLots)===JSON.stringify(f.partOperations.inventoryLots)}});
          }
          const reworkCases=[];
          for(const kind of ['capacity','cash','stock']){
            const s=parsePayload(savePayload(S)),f=company(s.playerId,s),plan=f.partOperations.productionPlans[0],
              p=f.plants.find(p=>p.id===plan.plantId);
            p.condition=80;plan.quantity=1;plan.defectCarry=99;plan.reworkPolicy='once';
            f.factoryOps.staffAssignments[p.id]=kind==='capacity'?1:20;
            const info=lineOutputPlan(s,f,p)[0],spec=partRecord(s,info.line.specKey),unit=bomOperationCost(s,f,spec,info.tech);
            if(kind==='cash'){
              const spend=acc(f,'cash')-unit;
              post(f,{otherExpense:spend},{cash:spend},'試験用再加工資金制限','operating',s);
            }
            if(kind==='stock'){
              const [key,n]=Object.entries(bomPartRecipe(spec,info.tech))[0];
              const q=f.stock[key].q-n,cost=consume(f,key,q);
              if(cost)post(f,{otherExpense:cost},{materials:cost},'試験用再加工材料制限','operating',s);
              f.stock[key].q=n;
            }
            produceBomParts(s);
            const last=plan.last,loaded=parsePayload(savePayload(s));
            reworkCases.push({kind,attempted:last.attempted,rejected:last.rejected,reworked:last.rework?.reworked??0,
              valid:last.attempted===1&&last.rejected===1&&!last.rework&&!check(s).length&&!check(loaded).length&&consolidate(s).cf.reconciled});
          }
          const repairCases=[];
          for(const policy of ['once','repair']){
            const s=parsePayload(savePayload(S)),f=company(s.playerId,s),plan=f.partOperations.productionPlans[0];
            const p=f.plants.find(p=>p.id===plan.plantId);
            p.condition=80;plan.quantity=1;plan.defectCarry=99;plan.reworkPolicy=policy;f.factoryOps.staffAssignments[p.id]=20;
            const info=lineOutputPlan(s,f,p)[0],spec=partRecord(s,info.line.specKey);
            const recipe=bomPartRecipe(spec,info.tech),unit=bomOperationCost(s,f,spec,info.tech);
            const remaining=f.stock.chemicals.q-recipe.chemicals,cost=consume(f,'chemicals',remaining);
            post(f,{otherExpense:cost},{materials:cost},'試験用補助材の在庫制限','operating',s);
            const copper=f.stock.copper.q,cash=acc(f,'cash'),materials=acc(f,'materials');
            produceBomParts(s);
            const repaired=policy==='repair',last=plan.last,j=f.journals.at(-1),row=j.bomInspection;
            const saved=parsePayload(savePayload(s));
            const result=last.attempted===1&&last.good===Number(repaired)&&last.rejected===Number(!repaired)
              &&(last.rework?.repairInput??null)===(repaired?'copper':null)
              &&Math.abs(copper-f.stock.copper.q-recipe.copper*(repaired?2:1))<1e-6&&f.stock.chemicals.q===0
              &&cash-acc(f,'cash')===unit*(repaired?2:1)&&j.amount===materials-acc(f,'materials')+cash-acc(f,'cash')
              &&row.bookCost+(f.partOperations.inventoryLots.find(x=>x.lotId===row.goodLotId)?.initialCost??0)===j.amount
              &&!check(saved).length&&!consolidate(saved).errors.length;
            let rejectsTamper=true;
            if(repaired){
              const bad=structuredClone(s);company(f.id,bad).journals.at(-1).bomInspection.rework.repairInput='chemicals';
              try{parsePayload(savePayload(bad));rejectsTamper=false;}catch{}
            }
            repairCases.push({policy,result,rejectsTamper,last});
          }
          // The actual finite generation receipt is shared by initial BOM manufacture
          // and rework; a registered but unpowered factory cannot consume materials.
          const powered=[];
          // Use a fresh 2020 world and real month-end commissioning instead of
          // jumping fifty years over the prior fixture's accounting periods.
          S=newWorldGame({era:2020,country:'JP',name:'BOM real metering'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
          const powerFirm=current();
          powerFirm.auto=false;powerFirm.delegate.mode='manual';
          powerFirm.staff.production=powerFirm.staffTarget.production=172;powerFirm.staff.designEngineers=12;
          for(const m of powerFirm.models)powerFirm.plans[m.id]=0;
          submitPartProject(S,powerFirm,{family:'electronics',name:'電力検証部品',values:{...PART_FAMILIES.electronics.defaults},parent:null,output:null});
          const project2=powerFirm.partOperations.engineering.projects.at(-1);
          project2.status='APPROVED';project2.budget=project2.estimate;
          await close();await close();
          const pf=current(),ps=S.partEconomy.specs.find(x=>x.family==='electronics');
          const pp={...structuredClone(pf.plants[0]),id:'P-POWER-BOM',name:'実電力BOM工場',kind:'components',capacity:120,
            condition:100,construction:null,renovation:null,paused:false,componentLines:[],assetTracked:0};
          pf.plants.push(pp);syncPlant(pf);
          approveLineJob(S,pf,proposeLineJob(S,pf,pp,'ADD_LINE','',partKey(ps),10));
          for(let i=0;i<4;i++)await close();
          const ready=current(),rp=ready.plants.find(p=>p.id===pp.id);
          ready.partOperations.productionPlans=[{plantId:rp.id,lineId:rp.componentLines[0].lineId,quantity:10,destinationId:null,managedByLineAI:false}];
          for(const key of SUPPLY_TYPES){
            post(ready,{materials:30000},{cash:30000},'検証用実物購入','operating',S);
            ready.stock[key].q+=200;ready.stock[key].v+=30000;
          }
          const powerBase=savePayload(S);
          for(const fuel of [0,1]){
            const s=parsePayload(powerBase),f=company(s.playerId,s),plan=f.partOperations.productionPlans[0],
              p=f.plants.find(p=>p.id===plan.plantId);
            p.condition=100;f.factoryOps.staffAssignments[p.id]=20;plan.quantity=10;plan.defectCarry=99;plan.reworkPolicy='once';
            if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');
            const buy=(key,q,v)=>{post(f,{materials:v},{cash:v},'電力試験実物購入','operating',s);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=v};
            buy('PRD-E04',1,300);worldInstallGenerator(s,f.id,p.id);
            if(fuel){buy('PRD-R04',fuel,19);worldGeneratePower(s,f.id,p.id,fuel);}
            const before=JSON.stringify(f.stock),seq=s.seq;
            produceBomParts(s);
            const b=s.worldExpansion.powerAllocations?.[p.id],last=plan.last;
            const loaded=parsePayload(savePayload(s));
            let tamper=true;
            if(b){const bad=structuredClone(s);bad.worldExpansion.powerAllocations[p.id].manufacturingDraws[0].cost++;
              try{parsePayload(savePayload(bad));tamper=false}catch(e){tamper=e.message.includes('製造電力')}}
            const physical=fuel?last.attempted>0&&b.usedKwh===last.attempted+(last.rework?.reworked??0)&&b.usedKwh<=b.capacityKwh&&b.manufacturingDraws.length>0:
                last.attempted===0&&last.reason.includes('実電力')&&before===JSON.stringify(f.stock)&&seq===s.seq;
            const preErrors=check(loaded),preGroup=consolidate(loaded).errors;
            S=loaded;await close();
            const co=consolidate(S),postErrors=check(S);
            powered.push({fuel,attempted:last.attempted,used:b?.usedKwh??0,physical,tamper,preErrors,preGroup,postErrors,postGroup:co.errors,cf:co.cf.reconciled,
              valid:physical&&tamper&&!preErrors.length&&!preGroup.length&&!postErrors.length&&!co.errors.length&&co.cf.reconciled});
          }
          return {results,reworkCases,repairCases,powered};
        }""")
        assert len(bom_cash["reworkCases"])==3 and all(row["valid"] for row in bom_cash["reworkCases"]),bom_cash
        print("PASS: three real BOM rework refusal boundaries (capacity, cash, materials)")
        assert len(bom_cash["repairCases"])==2 and all(row["result"] and row["rejectsTamper"] for row in bom_cash["repairCases"]),bom_cash
        print("PASS: BOM single-material repair, repeat inspection, actual stock and cash, scrap and restored cost")
        assert len(bom_cash["powered"])==2 and all(row["valid"] for row in bom_cash["powered"]),bom_cash
        print("PASS: registered BOM factory real generation, zero-power stop, metering and restore")
        bom_cash=bom_cash["results"]
        assert len(bom_cash) == 5 and all(all(row["checks"].values()) for row in bom_cash), bom_cash
        print("PASS: five actual BOM manufacturing cash-reservation boundaries and inventory conservation")
        strikes = page.evaluate("""() => {
          const cases=[];
          for(const kind of ['legacyParts','specializedModules','wire','catalog']){
            for(const workers of [1,5]){
              const s=newWorldGame({country:'JP',name:'Production labor interruption'}),f=company(s.playerId,s),p=f.plants[0];
              const support=kind==='legacyParts'||kind==='specializedModules';
              f.staff.production=workers;f.factoryOps.staffAssignments[p.id]=workers;
              if(support){p.kind='components';syncPlant(f);}
              let produce,output;
              if(kind==='legacyParts'){
                f.factoryOps.mode='legacy';f.interplant.partPlans[p.id]=10;
                produce=produceSupportParts;output='components';
              }else if(kind==='specializedModules'){
                f.factoryOps.mode='detailed';f.factoryOps.plans[p.id]=10;
                produce=produceModulesV21;output='moduleElectronics';
              }else if(kind==='wire'){
                post(f,{materials:1000},{cash:1000},'検証用の銅購入','operating',s);
                f.stock.copper.q+=10;f.stock.copper.v+=1000;
                setWireProductionPlan(f,p,10);produce=produceWorldWire;output='PRD-M06';
              }else{
                if(!f.research.tree.done.includes('materials-1'))f.research.tree.done.push('materials-1');
                worldPlanSave(f,p,'PRD-M03',10);produce=produceWorldSupplemental;output='PRD-M03';
              }
              const quantity=()=>f.stock[output]?.q??0;
              const stock=JSON.stringify(f.stock),ledger=JSON.stringify(f.ledger),seq=s.seq,initial=quantity();
              const clean=state=>!check(state).length&&!consolidate(state).errors.length;
              const full=structuredClone(s),fullFirm=company(f.id,full);
              produce(full,[]);
              f.hr.strikeActive=true;produce(s,[]);
              const expected=workers*(support?2:1),blocked=Math.floor(expected*.4);
              const saved=company(f.id,parsePayload(savePayload(s)));
              cases.push({kind,workers,checks:{normal:(fullFirm.stock[output]?.q??0)-initial===expected,
                duringStrike:quantity()-initial===blocked,
                noPhantom:blocked!==0||seq===s.seq&&stock===JSON.stringify(f.stock)&&ledger===JSON.stringify(f.ledger),
                accounting:clean(full)&&clean(s),restored:(saved.stock[output]?.q??0)===quantity()}});
            }
          }
          return cases;
        }""")
        assert len(strikes) == 8 and all(all(row["checks"].values()) for row in strikes), strikes
        print("PASS: eight labor stoppage and reduced-capacity boundaries in legacy parts, modules, wire and catalog production")
        vehicle_power=page.evaluate("""async()=>{
          S=newWorldGame({era:2020,country:'JP',name:'実電力完成車試験'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;render=()=>{};
          const f=current(),p=f.plants[0],pid=p.id,model=f.models[0].id;
          f.auto=false;f.delegate.mode='manual';f.staff.production=f.staffTarget.production=100;
          f.factoryOps.mode='legacy';for(const m of f.models)f.plans[m.id]=m.id===model?3:0;
          if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');
          const buy=(firm,key,q,v)=>{post(firm,{materials:v},{cash:v},'完成車電力試験仕入','operating',S);const st=firm.stock[key]??={q:0,v:0};st.q+=q;st.v+=v;};
          for(const key of SUPPLY_TYPES)buy(f,key,100,1000);
          buy(f,'PRD-E04',1,300);worldInstallGenerator(S,f.id,pid);worldSetGridPlan(S,f.id,pid,'fuel',1);
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          await close();
          const stopped=current()._productionByModel[model]===0||!current()._productionByModel[model];
          buy(current(),'PRD-R04',1,19);
          await close();
          const b=S.worldExpansion.powerAllocations[pid],qty=current()._productionByModel[model]??0;
          const resumed=qty>0&&qty<=3&&b.manufacturingDraws.some(d=>d.kind==='LEGACY_VEHICLE')&&b.usedKwh===qty;
          const saved=parsePayload(savePayload(S)),co=consolidate(saved);
          const energy=b.manufacturingDraws.reduce((n,d)=>n+d.cost,0),journals=current().journals.filter(j=>j.when===b.month);
          const exactCost=energy>0&&b.capitalizedFuelCost===energy&&(b.expensedFuelCost??0)===0
            &&journals.filter(j=>j.text==='完成車電力払出 '+model).reduce((n,j)=>n+journalAccountFlow(j,'wip'),0)===energy
            &&journals.reduce((n,j)=>n+journalAccountFlow(j,'wip'),0)===0;
          return {stopped,resumed,exactCost,clean:!check(saved).length&&!co.errors.length&&co.cf.reconciled};
        }""")
        assert all(vehicle_power.values()),vehicle_power
        print("PASS: registered legacy vehicle factory automatic outage stop and real fuel recovery on monthly close")
        support_power=page.evaluate("""async()=>{
          const rows=[];
          for(const kind of ['LEGACY_COMPONENT','SPECIALIZED_MODULE']){
            S=newWorldGame({era:2020,country:'JP',name:'部品実電力試験'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
            saveAuto=async()=>true;render=()=>{};
            const f=current(),p=f.plants[0],pid=p.id,output=kind==='LEGACY_COMPONENT'?'components':'moduleElectronics';
            f.auto=false;f.delegate.mode='manual';f.staff.production=f.staffTarget.production=100;
            for(const m of f.models)f.plans[m.id]=0;
            p.kind='components';syncPlant(f);
            f.factoryOps.mode=kind==='LEGACY_COMPONENT'?'legacy':'detailed';
            f.factoryOps.staffAssignments[pid]=20;
            if(kind==='LEGACY_COMPONENT')f.interplant.partPlans[pid]=3;else f.factoryOps.plans[pid]=3;
            if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');
            const buy=(firm,key,q,v)=>{post(firm,{materials:v},{cash:v},'部品電力試験仕入','operating',S);const st=firm.stock[key]??={q:0,v:0};st.q+=q;st.v+=v};
            buy(f,'steel',100,1000);buy(f,'rubber',100,1000);
            buy(f,'PRD-E04',1,300);worldInstallGenerator(S,f.id,pid);
            const produce=kind==='LEGACY_COMPONENT'?produceSupportParts:produceModulesV21;
            const stock=JSON.stringify(f.stock),seq=S.seq,journal=f.journals.length;
            produce(S,[]);
            const stopped=p.lastProduced===0&&stock===JSON.stringify(f.stock)&&seq===S.seq&&journal===f.journals.length;
            buy(f,'PRD-R04',1,19);worldGeneratePower(S,f.id,pid,1);
            const before=f.stock[output].q,oldValue=f.stock[output].v,cash=acc(f,'cash'),b=S.worldExpansion.powerAllocations[pid],rawBefore=f.stock.steel.v+f.stock.rubber.v,expenses=acc(f,'otherExpense'),wagesDue=acc(f,'wagesDue');
            produce(S,[]);
            const qty=f.stock[output].q-before;
            const resumed=qty===3&&b.usedKwh===qty&&b.manufacturingDraws.length===1
              &&b.manufacturingDraws[0].kind===kind&&b.manufacturingDraws[0].kwh===qty&&acc(f,'cash')<=cash;
            const draw=b.manufacturingDraws[0],rawCost=rawBefore-f.stock.steel.v-f.stock.rubber.v,wages=cash-acc(f,'cash')+acc(f,'wagesDue')-wagesDue;
            const exactCost=draw.cost>0&&draw.capitalizationJournal>0&&b.capitalizedFuelCost===draw.cost&&(b.expensedFuelCost??0)===0
              &&expenses-acc(f,'otherExpense')===draw.cost&&f.stock[output].v-oldValue===rawCost+wages+draw.cost;
            const loaded=parsePayload(savePayload(S));
            const bad=structuredClone(S);bad.worldExpansion.powerAllocations[pid].manufacturingDraws[0].kwh++;
            let tamper=false;try{parsePayload(savePayload(bad))}catch(e){tamper=true}
            S=loaded;const m=S.monthCommitted;await runMonth();
            const co=consolidate(S);
            rows.push({kind,stopped,resumed,tamper,exactCost,closed:S.monthCommitted===m+1,clean:!check(S).length&&!co.errors.length&&co.cf.reconciled});
          }
          return rows;
        }""")
        assert len(support_power)==2 and all(all(v for k,v in row.items() if k!='kind') for row in support_power),support_power
        print("PASS: registered legacy components and specialized modules stop without power and resume with actual fuel; metering, tamper, save and month close")
        assembly_retry=page.evaluate("""async()=>{
          S=newWorldGame({era:2020,country:'JP',name:'BOM組立実電力'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;render=()=>{};
          const f=current(),pid=f.plants[0].id,model=f.models[0].id;f.auto=false;f.delegate.mode='manual';
          f.staff.production=f.staffTarget.production=172;f.staff.designEngineers=12;
          for(const m of f.models)f.plans[m.id]=0;
          for(const family of ['engine','transmission','chassis','body','electronics']){
            submitPartProject(S,f,{family,name:PART_FAMILIES[family].label,values:{...PART_FAMILIES[family].defaults},parent:null,output:null});
            const project=f.partOperations.engineering.projects.at(-1);project.status='APPROVED';project.budget=project.estimate;
          }
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
          await close();await close();
          const c=current(),p=c.plants.find(x=>x.id===pid),specs=S.partEconomy.specs.filter(x=>x.ownerFirmId===c.id);
          for(const spec of specs)approveLineJob(S,c,proposeLineJob(S,c,p,'ADD_LINE','',partKey(spec),spec.family==='electronics'?30:6));
          for(let i=0;i<4;i++)await close();
          const ready=current(),plant=ready.plants.find(x=>x.id===pid);
          const buy=(firm,key,q,v)=>{post(firm,{materials:v},{cash:v},'BOM組立試験仕入','operating',S);const st=firm.stock[key]??={q:0,v:0};st.q+=q;st.v+=v;};
          for(const key of SUPPLY_TYPES)buy(ready,key,200,30000);
          // Independent copy of the commissioned 30-unit electronics line. Find a
          // boundary with an actual second rejection under the existing defect model.
          const retryCase=(powered=false)=>{
            const s=parsePayload(savePayload(S)),f=company(s.playerId,s),p=f.plants.find(x=>x.id===pid);
            const spec=specs.find(x=>x.family==='electronics'),line=p.componentLines.find(l=>l.specKey===partKey(spec));
            const plan={plantId:pid,lineId:line.lineId,quantity:1,destinationId:null,managedByLineAI:false,reworkPolicy:'once'};
            f.partOperations.productionPlans=[plan];f.factoryOps.staffAssignments[pid]=100;
            let target=null;
            search:for(let condition=40;condition<=100;condition++)for(let q=1;q<=30;q++){
              p.condition=condition;plan.quantity=q;
              const info=lineOutputPlan(s,f,p).find(x=>x.line.lineId===line.lineId);
              const rate=Math.max(0,Math.min(18,Math.floor((200-p.condition-spec.values.durability)/9))-info.tech.defect);
              if(q>info.possible)continue;
              for(let carry=0;carry<100;carry++){
                const initialRejected=Math.floor((carry+q*rate)/100),reworked=Math.min(initialRejected,info.possible-q);
                const remainder=(carry+q*rate)%100,retry=Math.floor((remainder+reworked*rate)/100);
                if(reworked>0&&retry>0){target={condition,q,carry,rate,capacity:info.possible,initialRejected,reworked,retry};break search;}
              }
            }
            if(!target)return {target};
            if(powered){
              if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');
              for(const [key,q,v] of [['PRD-E04',1,300],['PRD-R04',2,38]]){post(f,{materials:v},{cash:v},'再加工発電試験仕入','operating',s);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=v;}
              worldInstallGenerator(s,f.id,pid);worldGeneratePower(s,f.id,pid,2);
            }
            plan.defectCarry=target.carry;const before=f.journals.length,cash=acc(f,'cash'),materials=acc(f,'materials');
            produceBomParts(s);
            const last=plan.last,entry=f.journals.slice(before).find(x=>x.bomInspection),lot=f.partOperations.inventoryLots.find(l=>l.lotId===entry?.bomInspection?.goodLotId);
            const row=entry.bomInspection,r=row.rework,saved=parsePayload(savePayload(s));
            const qty=last.attempted===target.q&&last.rejected===target.initialRejected-target.reworked+target.retry
              &&last.good+last.rejected===last.attempted&&r.reworkRejected===target.retry&&r.reworked===target.reworked;
            const portion=(value,n,d)=>Number(BigInt(value)*BigInt(n)/BigInt(d));
            const defective=portion(r.initialCost,r.initialRejected,last.attempted),recovered=portion(defective,r.reworked,r.initialRejected);
            const expectedScrap=defective-recovered+portion(recovered+r.reworkCost,r.reworkRejected,r.reworked);
            const budget=s.worldExpansion.powerAllocations?.[pid],draws=budget?.manufacturingDraws??[],energy=draws.reduce((n,d)=>n+d.cost,0);
            const exactPower=!powered||(draws.length===2&&draws[0].kind==='BOM_PART'&&draws[1].kind==='BOM_REWORK'
              &&draws.every(d=>d.cost>0&&d.capitalizationJournal>0)&&budget.capitalizedFuelCost===energy&&(budget.expensedFuelCost??0)===0);
            const cost=row.bookCost+(lot?.initialCost??0)===r.initialCost+r.reworkCost&&row.bookCost===expectedScrap
              &&r.initialCost+r.reworkCost===cash-acc(f,'cash')+materials-acc(f,'materials')+energy;
            let tamper=false;const bad=structuredClone(s);company(f.id,bad).journals.find(j=>j.id===entry.id).bomInspection.rework.reworkRejected++;
            try{parsePayload(savePayload(bad))}catch(e){tamper=true}
            const missing=structuredClone(s);delete company(f.id,missing).journals.find(j=>j.id===entry.id).bomInspection;
            let missingInspection=false;try{parsePayload(savePayload(missing))}catch(e){missingInspection=e.message.includes('不良検査')}
            const unmarked=structuredClone(s);delete company(f.id,unmarked).partOperations.bomInspectionFrom;
            let missingBoundary=false;try{parsePayload(savePayload(unmarked))}catch(e){missingBoundary=e.message.includes('不良検査')}
            const both=structuredClone(s),bf=company(f.id,both);delete bf.partOperations.bomInspectionFrom;delete bf.journals.find(j=>j.id===entry.id).bomInspection;
            let bothMissing=false;try{parsePayload(savePayload(both))}catch(e){bothMissing=e.message.includes('不良検査')}
            const badLink=structuredClone(s);company(f.id,badLink).partOperations.inventoryLots.find(l=>l.lotId===lot.lotId).origin.inspectionJournal++;
            let wrongLink=false;try{parsePayload(savePayload(badLink))}catch(e){wrongLink=e.message.includes('不良検査')}
            const exactInteger=bomCostPortion(Number.MAX_SAFE_INTEGER,2,3)===Number(BigInt(Number.MAX_SAFE_INTEGER)*2n/3n);
            let journalTamper=!powered;
            if(powered){const forged=structuredClone(s);forged.worldExpansion.powerAllocations[pid].manufacturingDraws[0].capitalizationJournal++;
              try{parsePayload(savePayload(forged))}catch(e){journalTamper=e.message.includes('製造電力')}}
            const once=JSON.stringify(s);produceBomParts(s);
            return {target,last,qty,cost,tamper,missingInspection,missingBoundary,bothMissing,wrongLink,exactInteger,exactPower,journalTamper,energy,idempotent:once===JSON.stringify(s),clean:!check(saved).length&&!consolidate(saved).errors.length};
          };
          const retry=retryCase(),retryPowered=retryCase(true);
          ready.partOperations.productionPlans=plant.componentLines.map(l=>({plantId:pid,lineId:l.lineId,quantity:5,destinationId:null,managedByLineAI:false}));
          ready.factoryOps.staffAssignments[pid]=100;
          produceBomParts(S);
          const lotCounts=Object.fromEntries(specs.map(spec=>[spec.family,bomPlantLots(ready,pid,partKey(spec)).reduce((n,l)=>n+l.quantity,0)]));
          if(Object.values(lotCounts).some(q=>q<3))return {retry,lotCounts};
          ready.partOperations.productionPlans=[];
          const lines=Object.fromEntries(specs.map(spec=>[spec.family,partKey(spec)]));
          const bom={id:'BOM-'+S.partEconomy.nextSerial++,name:'組立電力検証',lines,approvedAt:ym(S.year,S.month)};
          ready.partOperations.designBoms=[bom];ready.partOperations.approvedModels=[{modelId:model,bomId:bom.id,plantId:pid}];
          ready.models.find(m=>m.id===model).componentMode='detailed';ready.plans[model]=3;
          if(!ready.research.tree.done.includes('energy-1'))ready.research.tree.done.push('energy-1');
          buy(ready,'PRD-E04',1,300);worldInstallGenerator(S,ready.id,pid);worldSetGridPlan(S,ready.id,pid,'fuel',1);
          const lots=JSON.stringify(ready.partOperations.inventoryLots);
          await close();
          const m=current().models.find(x=>x.id===model),stopped=m.bomLast.built===0&&m.bomLast.reason.includes('実電力')&&lots===JSON.stringify(current().partOperations.inventoryLots);
          buy(current(),'PRD-R04',1,19);await close();
          const last=current().models.find(x=>x.id===model).bomLast,b=S.worldExpansion.powerAllocations[pid];
          const batch=current().partOperations.vehicleLots.find(x=>x.modelId===model);
          const resumed=last.built===3&&b.usedKwh===3&&b.manufacturingDraws.some(d=>d.kind==='BOM_VEHICLE'&&d.kwh===3)
            &&batch.initialQty===3&&batch.inputs.length>=5&&batch.initialCost>=bomUseCost(batch.inputs);
          const saved=parsePayload(savePayload(S)),co=consolidate(saved);
          const energy=b.manufacturingDraws.reduce((n,d)=>n+d.cost,0),journals=current().journals.filter(j=>j.when===b.month);
          const exactCost=energy>0&&b.capitalizedFuelCost===energy&&(b.expensedFuelCost??0)===0
            &&journals.filter(j=>j.text==='BOM組立電力払出 '+model).reduce((n,j)=>n+journalAccountFlow(j,'wip'),0)===energy
            &&batch.initialCost===journals.filter(j=>j.text==='完成品振替 '+last.built+'個').reduce((n,j)=>n+j.amount,0);
          return {retry,retryPowered,lotCounts,stopped,resumed,exactCost,reason:m.bomLast,qty:last.built,draw:b.manufacturingDraws,clean:!check(saved).length&&!co.errors.length&&co.cf.reconciled};
        }""")
        retry=assembly_retry["retry"]
        assert retry["target"]["retry"]>0 and all(retry[key] for key in ("qty","cost","tamper","missingInspection","missingBoundary","bothMissing","wrongLink","exactInteger","idempotent","clean")),assembly_retry
        print("PASS: actual commissioned BOM second-pass rejection, exact quantity/cost, tamper rejection and same-month idempotence")
        assert len(assembly_retry["lotCounts"])==5 and all(q>=3 for q in assembly_retry["lotCounts"].values()) and all(assembly_retry[key] for key in ("stopped","resumed","clean")),assembly_retry
        print("PASS: registered BOM finished vehicle assembly stops before lot consumption and recovers on actual monthly power generation")
        powered_retry=assembly_retry['retryPowered']
        assert powered_retry['target']['retry']>0 and powered_retry['energy']>0 and all(powered_retry[key] for key in ('qty','cost','tamper','missingInspection','missingBoundary','bothMissing','wrongLink','exactInteger','idempotent','clean','exactPower','journalTamper')),assembly_retry
        assert assembly_retry['exactCost'],assembly_retry
        print('PASS: six registered manufacturing paths capitalize self-generated unlayered power exactly, including failed rework and assembly, with journal tamper rejection')
        wire_power=page.evaluate("""async()=>{
          const cases=[];
          for(const key of ['copper','PRD-M05']){
            S=newWorldGame({era:2020,country:'JP',name:'銅線実電力'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
            saveAuto=async()=>true;render=()=>{};
            const f=current(),p=f.plants[0],pid=p.id;
            f.auto=false;f.delegate.mode='manual';f.staff.production=f.staffTarget.production=100;
            for(const m of f.models)f.plans[m.id]=0;
            if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');
            const buy=(id,q,v)=>{post(f,{materials:v},{cash:v},'実物購入・銅線試験','operating',S);const st=f.stock[id]??={q:0,v:0};st.q+=q;st.v+=v;};
            buy(key,10,1000);buy('PRD-E04',1,300);worldInstallGenerator(S,f.id,pid);
            setWireProductionPlan(f,p,3,key);
            const before=JSON.stringify(f.stock),cash0=acc(f,'cash'),seq0=S.seq,journal0=f.journals.length;
            produceWorldWire(S,[]);
            const stopped=before===JSON.stringify(f.stock)&&cash0===acc(f,'cash')&&seq0===S.seq&&journal0===f.journals.length;
            buy('PRD-R04',1,19000);worldGeneratePower(S,f.id,pid,1);
            const b=S.worldExpansion.powerAllocations[pid],raw=f.stock[key].v,q0=f.stock[key].q,
              cash=acc(f,'cash'),materials=acc(f,'materials'),expense=acc(f,'otherExpense');
            produceWorldWire(S,[]);
            const out=f.stock['PRD-M06'],energy=b.capitalizedFuelCost,qty=out?.q??0;
            const resumed=qty===3&&b.usedKwh===qty&&q0-f.stock[key].q===qty;
            const exactCost=energy>0&&expense-acc(f,'otherExpense')===energy&&
              out?.v===raw-f.stock[key].v+cash-acc(f,'cash')+energy&&
              acc(f,'materials')-materials===cash-acc(f,'cash')+energy;
            const once=JSON.stringify(S);produceWorldWire(S,[]);
            const loaded=parsePayload(savePayload(S)),mid=consolidate(loaded),idempotent=once===JSON.stringify(S);
            const restored=company(f.id,loaded).stock['PRD-M06']?.q===3;
            const midIssues=[...check(loaded),...mid.errors];
            S=loaded;const m=S.monthCommitted;await runMonth();const co=consolidate(S),issues=[...check(S),...co.errors];
            cases.push({key,stopped,resumed,exactCost,idempotent,restored,closed:S.monthCommitted===m+1,
              clean:!midIssues.length&&!issues.length&&co.cf.reconciled,diagnostic:{midIssues,issues,cf:co.cf.reconciled,month:LAST_MONTH_DIAGNOSTIC}});
          }
          return cases;
        }""")
        assert len(wire_power)==2 and all(all(v for k,v in row.items() if k not in ('key','diagnostic')) for row in wire_power),wire_power
        print("PASS: registered copper-wire factories stop without actual power, resume with metered fuel, conserve both input ledgers and cost")
        assert not errors, errors
        browser.close()
    print("PASS: 150 provisional products, copper-wire planning, monthly material/conversion accounting, and save")


if __name__ == "__main__":
    main()
