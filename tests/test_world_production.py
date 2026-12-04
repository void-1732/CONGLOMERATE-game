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
        items = page.evaluate("WORLD_PRODUCTS")
        assert len(items) == len({item["id"] for item in items}) == 150
        assert Counter(item["category"] for item in items) == {
            "resource": 30, "material": 45, "equipment": 30, "consumer": 30, "service": 15
        }
        assert {item["status"] for item in items} == {"DATA_CANDIDATE"}
        page.locator("#wire-plan-0").fill("12")
        page.get_by_role("button", name="目標を保存").first.click()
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
        assert not errors, errors
        browser.close()
    print("PASS: 150 provisional products, copper-wire planning, monthly material/conversion accounting, and save")


if __name__ == "__main__":
    main()
