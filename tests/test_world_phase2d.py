"""Phase 2-D physical mining, site delivery, fuel-to-energy metering and constraints."""
from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,args=["--no-sandbox"])
        page=browser.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        active_power_line=page.evaluate("""()=>{
          const results=[];
          for(const operation of ['install','transfer'])for(const status of ['operating','withdrawn','integrated','lifecycle-withdrawn']){
            S=newWorldGame({country:'JP',name:'Power line authority'});
            const f=company(S.playerId,S),p=f.plants.find(x=>x.kind==='integrated');
            const target={...structuredClone(p),id:'P-POWER-STATUS',name:'受電先工場',lastProduced:0,componentLines:[],worldPlan:null,worldProductionMonth:null,wireProductionMonth:null};
            f.plants.push(target);syncPlant(f);syncWorldIdentities(S);
            S.year=1950;S.month=3;applyWorldHistory(S);syncWorldIdentities(S);
            for(const name of ['energy-1','materials-1','production-1'])if(!f.research.tree.done.includes(name))f.research.tree.done.push(name);
            post(f,{materials:1140},{cash:1140},'検証用現物仕入','operating',S);
            f.stock['PRD-E04']={q:1,v:900};f.stock['PRD-M06']={q:2,v:120};f.stock['PRD-R04']={q:2,v:120};
            worldInstallGenerator(S,f.id,p.id);
            if(operation==='transfer'){worldInstallPowerLine(S,f.id,p.id,target.id);worldGeneratePower(S,f.id,p.id,2);}
            const original=f.reorgStatus,originalPhase=f.lifecycle.phase;
            if(status==='lifecycle-withdrawn')f.lifecycle.phase='withdrawn';else f.reorgStatus=status;
            const before=JSON.stringify(S);let error=null;
            try{if(operation==='install')worldInstallPowerLine(S,f.id,p.id,target.id);else worldTransferPower(S,f.id,p.id,target.id,12);}catch(e){error=e.message;}
            const unchanged=JSON.stringify(S)===before;
            const checks=status==='operating'?[!error,!unchanged,operation==='install'?f.stock['PRD-M06'].q===0:worldPowerAvailable(S,target.id)===11]:[!!error,unchanged];
            // Return the synthetic fixture to its original lifecycle only to validate its books/save.
            f.reorgStatus=original;f.lifecycle.phase=originalPhase;
            checks.push(!check(S).length,!consolidate(S).errors.length);
            const restored=parsePayload(savePayload(S));
            checks.push(!check(restored).length,!consolidate(restored).errors.length);
            results.push({operation,status,error,unchanged,checks});
          }
          return results;
        }""")
        assert len(active_power_line)==8 and all(all(c["checks"]) for c in active_power_line),active_power_line
        print("PASS power line active owner: 8 installation/transfer cases, atomic refusal, inventory, power, accounting and restore")
        equipment_dates=page.evaluate("""()=>{
          const results=[];
          for(const kind of ['generator','line'])for(const legacy of [false,true])for(const offset of [0,1]){
            S=newWorldGame({country:'JP',name:'Equipment installation date boundary'});
            const f=company(S.playerId,S),p=f.plants.find(x=>x.kind==='integrated');
            const target={...structuredClone(p),id:'P-ASSET-DATE',name:'Target',lastProduced:0,componentLines:[],worldPlan:null,wireProductionMonth:null,worldProductionMonth:null};
            f.plants.push(target);syncPlant(f);S.year=1950;S.month=3;applyWorldHistory(S);syncWorldIdentities(S);
            for(const n of ['energy-1','materials-1','production-1'])if(!f.research.tree.done.includes(n))f.research.tree.done.push(n);
            post(f,{materials:1140},{cash:1140},'検証用現物仕入','operating',S);
            f.stock['PRD-E04']={q:1,v:900};f.stock['PRD-M06']={q:2,v:120};f.stock['PRD-R04']={q:2,v:120};
            const g=worldInstallGenerator(S,f.id,p.id),l=worldInstallPowerLine(S,f.id,p.id,target.id);
            const a=kind==='generator'?g:l;
            if(legacy)delete a.acquisitionJournal;
            a.installedAt+=offset;
            const before=JSON.stringify(S);let error=null,restored=null;
            try{restored=parsePayload(savePayload(S));}catch(e){error=e.message;}
            const unchanged=before===JSON.stringify(S);
            const pass=offset===0?!error&&!!restored&&!check(restored).length&&!consolidate(restored).errors.length:
              !!error&&(error.includes('取得仕訳')||error.includes('取得原価'));
            results.push({kind,legacy,offset,error,pass:pass&&unchanged});
          }
          return results;
        }""")
        assert len(equipment_dates)==8 and all(row["pass"] for row in equipment_dates),equipment_dates
        print("PASS equipment installation date: 8 current/future modern and legacy asset save cases")
        result=page.evaluate("""async()=>{
          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'Phase2-D 有限資源・発電・検収'});
          const firm=company(S.playerId,S),plant=firm.plants.find(canPlanWireProduction);
          const mine=S.firms.find(f=>f.industry==='resource'&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0));
          const mp=mine.plants.find(p=>factoryLaborPlanV026(mine).byId[p.id]?.assigned>0);
          if(!plant||!mp)return {error:'plant missing'};
          firm.auto=false;firm.delegate.mode='manual';
          for(const model of firm.models)firm.plans[model.id]=0;
          plant.componentLines=[];plant.wirePlan=0;plant.lastProduced=0;
          const id='DEP-2D-FIXTURE';
          S.worldExpansion.resourceDeposits[id]={
            id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:mine.id,plantId:mp.id,
            locationId:'LOC-'+mp.siteId,initialReserve:12,remaining:12,extracted:0,
            availableFromYear:1900,requiredTech:null,lastExtractedAt:null
          };
          worldSetMiningPlan(S,mine.id,mp.id,id,5,19);
          const beforeLegacy=mine.reserveUnits;
          const beforeMonth=S.monthCommitted;
          await runMonth();
          const mf=company(mine.id,S),pf=company(firm.id,S),pm=mf.plants.find(p=>p.id===mp.id);
          const monthlyMined=S.monthCommitted===beforeMonth+1
            &&S.worldExpansion.resourceDeposits[id].extracted>0
            &&S.worldExpansion.resourceDeposits[id].remaining<12
            &&mf.reserveUnits===beforeLegacy;
          // Validate a same-location physical handoff; no international shipment is claimed.
          pf.plants.find(p=>p.id===plant.id).siteId=pm.siteId;
          syncWorldIdentities(S);
          const currentStock=mf.stock['PRD-R04']?.q||0;
          const take=Math.min(2,currentStock);
          const sellerValue=mf.stock['PRD-R04'].v,materialsBefore=acc(mf,'materials');
          const cashBefore=acc(pf,'cash');
          const receipt=worldLocalPhysicalDelivery(S,mf.id,pm.id,pf.id,plant.id,'PRD-R04',take,31);
          const accepted=receipt.quantity===take&&take>0&&receipt.siteId===pm.siteId
            &&acc(pf,'cash')===cashBefore-take*31
            &&acc(mf,'materials')<materialsBefore&&mf.stock['PRD-R04'].v<sellerValue
            &&pf.stock['PRD-R04']?.q===take;
          let rejectsPhantom=false,rejectsService=false,rejectsWrongSite=false;
          try{worldLocalPhysicalDelivery(S,mf.id,pm.id,pf.id,plant.id,'PRD-R04',100,31)}catch{rejectsPhantom=true}
          try{worldLocalPhysicalDelivery(S,mf.id,pm.id,pf.id,plant.id,'PRD-S01',1,31)}catch{rejectsService=true}
          const buyerPlant=pf.plants.find(p=>p.id===plant.id);
          const location=buyerPlant.siteId;
          buyerPlant.siteId='NO-SITE';
          try{worldLocalPhysicalDelivery(S,mf.id,pm.id,pf.id,plant.id,'PRD-R04',1,31)}catch{rejectsWrongSite=true}
          buyerPlant.siteId=location;syncWorldIdentities(S);
          const noExtraReserves=Object.keys(S.worldExpansion.resourceDeposits).length===1;
          const coalPlanSaved=parsePayload(savePayload(S)).worldExpansion.resourceDeposits[id].remaining
            ===S.worldExpansion.resourceDeposits[id].remaining;
          // Generator must be a physical, paid piece of company equipment.
          S.year=1925;S.month=4;applyWorldHistory(S);syncWorldIdentities(S);
          if(!pf.research.tree.done.includes('energy-1'))pf.research.tree.done.push('energy-1');
          if(!pf.research.tree.done.includes('materials-1'))pf.research.tree.done.push('materials-1');
          if(!pf.research.tree.done.includes('production-1'))pf.research.tree.done.push('production-1');
          const generatingBefore=worldPowerAvailable(S,buyerPlant.id)===0;
          let rejectsNoGenerator=false;try{worldGeneratePower(S,pf.id,buyerPlant.id,1)}catch{rejectsNoGenerator=true}
          post(pf,{materials:900},{cash:900},'TEST_FIXTURE 実機入庫','operating',S);
          pf.stock['PRD-E04']={q:1,v:900};
          const ppe=acc(pf,'ppe');
          const generator=worldInstallGenerator(S,pf.id,buyerPlant.id);
          const installed=generator.assetValue===900&&acc(pf,'ppe')===ppe+900
            &&pf.stock['PRD-E04'].q===0;
          let rejectsEmptyFuel=false;try{worldGeneratePower(S,pf.id,buyerPlant.id,3)}catch{rejectsEmptyFuel=true}
          const power=worldGeneratePower(S,pf.id,buyerPlant.id,1);
          const fuelConserved=power.fuelQty===1&&power.deliveredKwh===9
             &&power.lossKwh===1&&pf.stock['PRD-R04'].q===take-1;
          let rejectsRepeat=false;
          try{worldGeneratePower(S,pf.id,buyerPlant.id,1)}catch{rejectsRepeat=true}
          // Real kWh enables an otherwise locked powered material recipe.
          post(pf,{materials:210},{cash:210},'TEST_FIXTURE bauxite inventory','operating',S);
          pf.stock['PRD-R03']={q:6,v:210};
          worldPlanSave(pf,buyerPlant.id===plant.id?buyerPlant:pf.plants[0],'PRD-M07',2);
          const events=[];
          produceWorldSupplemental(S,events);
          const consumedKwh=S.worldExpansion.powerAllocations[buyerPlant.id].usedKwh;
          const powered=pf.stock['PRD-M07']?.q===1&&consumedKwh===5
            &&worldPowerAvailable(S,buyerPlant.id)===4;
          const snapshot=parsePayload(savePayload(S));
          const saved=snapshot.worldExpansion.energyReceipts.length===1
           &&snapshot.worldExpansion.powerGenerators[buyerPlant.id].assetValue===900
           &&snapshot.worldExpansion.physicalDeliveries.length===1
           &&snapshot.worldExpansion.powerAllocations[buyerPlant.id].usedKwh===5;
          const bad=structuredClone(S);
          bad.worldExpansion.energyReceipts[0].grossKwh+=10;
          let rejectTamper=false;try{validateWorldExpansion(bad)}catch{rejectTamper=true}
          const rejectsFuelReceipt=(change,message)=>{
            const forged=structuredClone(S);
            change(forged.worldExpansion.energyReceipts[0],forged);
            try{parsePayload(savePayload(forged));return false}catch(error){return error.message.includes(message)}
          };
          const costRejected=rejectsFuelReceipt(r=>r.fuelBookCost++,'原価仕訳');
          const zeroCostRejected=rejectsFuelReceipt(r=>r.fuelBookCost=0,'原価仕訳');
          const futureRejected=rejectsFuelReceipt(r=>r.month++,'保存則');
          const duplicateRejected=rejectsFuelReceipt((r,state)=>{
            state.worldExpansion.energyReceipts.push({...r,id:'PWR-'+state.seq++,fuelBookCost:0});
          },'保存則');
          const clean=check(S).length===0&&consolidate(S).errors.length===0;
          const count=WORLD_SUPPLEMENTAL_RECIPES.length===104
            &&worldPhase2ExecutableCoverage().pending.length===0;
          const noServiceRevenue=WORLD_PRODUCTS.filter(p=>p.category==='service')
             .every(p=>!worldServiceTerms(p.id).physicalInventory&&!pf.stock[p.id]);
          return {monthlyMined,accepted,rejectsPhantom,rejectsService,rejectsWrongSite,
            noExtraReserves,coalPlanSaved,generatingBefore,rejectsNoGenerator,
            installed,rejectsEmptyFuel,fuelConserved,rejectsRepeat,powered,saved,
            rejectTamper,costRejected,zeroCostRejected,futureRejected,duplicateRejected,clean,count,noServiceRevenue};
        }""")
        assert all(result.values()),result
        reserved_supply=page.evaluate("""()=>{
          const results=[];
          for(const mode of ['direct','planned']) for(const available of [0,30,31,62,93]){
            S=newWorldGame({country:'JP',name:'Reservation local delivery'});VIEW_FIRM=S.playerId;const buyer=current(),bp=buyer.plants[0];
            const seller=S.firms.find(f=>f.industry==='resource'&&f.country===buyer.country&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0)),sp=seller?.plants.find(p=>factoryLaborPlanV026(seller).byId[p.id]?.assigned>0);
            if(!sp)throw Error('missing JP mine');bp.siteId=sp.siteId;syncWorldIdentities(S);
            const id='DEP-RESERVED-LOCAL';
            S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:seller.id,plantId:sp.id,locationId:'LOC-'+sp.siteId,initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,requiredTech:null,lastExtractedAt:null};
            if(worldExtractFromDeposit(S,seller.id,sp.id,id,5,19,[])!==5)throw Error('fixture extraction failed');
            const target=S.firms.find(t=>t.id!==buyer.id&&t.country===buyer.country),quote=maQuote(S,buyer,target,1,1),reserved=localFromBase(quote.total,buyer.country,S);
            const spend=acc(buyer,'cash')-reserved-available;post(buyer,{otherExpense:spend},{cash:spend},'試験支出','operating',S);phase7ProposeMA(S,buyer.id,target.id,1,1);
            if(mode==='planned')worldSetLocalSupplyPlan(S,id,buyer.id,bp.id,3,31);
            const before=JSON.stringify(S),sellerQ=seller.stock['PRD-R04'].q,sellerV=seller.stock['PRD-R04'].v,
              buyerQ=buyer.stock['PRD-R04']?.q??0,buyerV=buyer.stock['PRD-R04']?.v??0,
              sellerCash=acc(seller,'cash'),buyerCash=acc(buyer,'cash'),reserve=JSON.stringify(S.worldExpansion.maReservations);
            let error=null;try{if(mode==='direct')worldLocalPhysicalDelivery(S,seller.id,sp.id,buyer.id,bp.id,'PRD-R04',3,31);else worldFulfillLocalSupplyPlans(S,[])}catch(e){error=e.message}
            const expected=mode==='direct'?(available>=93?3:0):Math.floor(available/31),
              actual=(buyer.stock['PRD-R04']?.q??0)-buyerQ,receipt=S.worldExpansion.physicalDeliveries?.at(-1);
            const checks={errorExpected:mode==='direct'&&expected===0?!!error:!error,
              qty:actual===expected&&seller.stock['PRD-R04'].q===sellerQ-expected,
              cash:buyerCash-acc(buyer,'cash')===expected*31&&acc(seller,'cash')-sellerCash===expected*31,
              stockCost:(buyer.stock['PRD-R04']?.v??0)-buyerV===expected*31,
              receipt:expected===0?!receipt:receipt?.quantity===expected&&receipt.bookCost===sellerV-seller.stock['PRD-R04'].v,
              zero:expected!==0||before===JSON.stringify(S),reserve:reserve===JSON.stringify(S.worldExpansion.maReservations),
              valid:check(S).length===0&&consolidate(S).errors.length===0};
            if(mode==='planned'&&!error){const after=JSON.stringify(S);worldFulfillLocalSupplyPlans(S,[]);checks.noDuplicate=after===JSON.stringify(S)}else checks.noDuplicate=true;
            try{const saved=parsePayload(savePayload(S)),loaded=company(buyer.id,saved),loadedSeller=company(seller.id,saved);
              checks.restored=JSON.stringify(loaded.stock)===JSON.stringify(buyer.stock)&&JSON.stringify(loadedSeller.stock)===JSON.stringify(seller.stock)&&
                acc(loaded,'cash')===acc(buyer,'cash')&&JSON.stringify(saved.worldExpansion.maReservations)===reserve&&check(saved).length===0
            }catch{checks.restored=false}
            results.push({mode,available,error,checks});
          }
          return results;
        }""")
        assert len(reserved_supply)==10 and all(all(row["checks"].values()) for row in reserved_supply),reserved_supply
        print("PASS: 10 local supply reserved cash boundaries, atomic refusal, partial receipt, accounting and JSON restore")
        receipt_atomic=page.evaluate("""()=>{
          S=newWorldGame({country:'JP',name:'Physical delivery posting month'});
          S.month=3;S.monthCommitted=ym(S.year,S.month)-1;
          const buyer=company(S.playerId,S),bp=buyer.plants[0];
          const seller=S.firms.find(f=>f.country===buyer.country&&f.industry==='resource'&&
            f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0));
          const sp=seller.plants.find(p=>factoryLaborPlanV026(seller).byId[p.id]?.assigned>0);
          bp.siteId=sp.siteId;syncWorldIdentities(S);
          const id='DEP-DELIVERY-DATES';
          S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',
            ownerCompanyId:seller.id,plantId:sp.id,locationId:'LOC-'+sp.siteId,
            initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,
            requiredTech:null,lastExtractedAt:null};
          if(worldExtractFromDeposit(S,seller.id,sp.id,id,5,19,[])!==5)throw Error('fixture extraction failed');

 const original=structuredClone(S),limit=Number.MAX_SAFE_INTEGER,rows=[];
 for(const mode of ['normal','zero-cost','destination-value-limit','destination-value-overflow','seller-cash-limit','seller-cash-overflow','seller-sales-overflow','seller-cogs-overflow','buyer-materials-overflow','seller-materials-short','fractional-source','negative-source-value','fractional-destination']){
  const s=structuredClone(original),f=company(seller.id,s),b=company(buyer.id,s),product='PRD-R04',q=2,price=31,total=q*price;
  const stock=f.stock[product],dest=b.stock[product]??={q:0,v:0},cost=worldStockBookPortion(stock,q);
  // Direct ledger adjustments intentionally model boundary or corrupt in-memory states.
  // Normal and zero-cost receipts also verify the actual restored state and consolidation.
  if(mode==='zero-cost'){post(f,{cogs:stock.v},{materials:stock.v},'検証用全額評価減','operating',s);stock.v=0;}
  if(mode==='destination-value-limit'||mode==='destination-value-overflow'){dest.q=1;dest.v=limit-total+(mode.endsWith('overflow')?1:0);}
  if(mode==='seller-cash-limit'||mode==='seller-cash-overflow')f.ledger.cash=limit-total+(mode.endsWith('overflow')?1:0);
  if(mode==='seller-sales-overflow')f.ledger.sales=-limit+total-1;
  if(mode==='seller-cogs-overflow')f.ledger.cogs=limit-cost+1;
  if(mode==='buyer-materials-overflow')b.ledger.materials=limit-total+1;
  if(mode==='seller-materials-short')f.ledger.materials=cost-1;
  if(mode==='fractional-source')stock.q+=0.5;
  if(mode==='negative-source-value')stock.v=-stock.q;
  if(mode==='fractional-destination')dest.q=0.5;
  const before=JSON.stringify(s),expected=['normal','zero-cost','destination-value-limit','seller-cash-limit'].includes(mode);
  let receipt,error=null;try{receipt=worldLocalPhysicalDelivery(s,f.id,sp.id,b.id,bp.id,product,q,price)}catch(e){error=e.message}
  const noMutation=before===JSON.stringify(s);
  let ok=expected?!!receipt&&!error&&Number.isSafeInteger(b.stock[product].v)&&Number.isSafeInteger(acc(f,'cash'))&&receipt.bookCost===(mode==='zero-cost'?0:cost):!!error&&noMutation;
  if(expected&&['normal','zero-cost'].includes(mode)){try{const restored=parsePayload(savePayload(s));ok=ok&&!check(restored).length&&!consolidate(restored).errors.length&&restored.worldExpansion.physicalDeliveries.length===1}catch(e){ok=false;error=String(e)}}
  rows.push({mode,ok,error,mutated:!noMutation});
 }
 return rows;
}""")
        assert len(receipt_atomic)==13 and all(row["ok"] for row in receipt_atomic),receipt_atomic
        print("PASS local receipt atomic preflight: 13 normal, zero cost, integer limit and corrupt balance cases")
        delivery_dates=page.evaluate("""()=>{
          S=newWorldGame({country:'JP',name:'Physical delivery posting month'});
          S.month=3;S.monthCommitted=ym(S.year,S.month)-1;
          const buyer=company(S.playerId,S),bp=buyer.plants[0];
          const seller=S.firms.find(f=>f.country===buyer.country&&f.industry==='resource'&&
            f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0));
          const sp=seller.plants.find(p=>factoryLaborPlanV026(seller).byId[p.id]?.assigned>0);
          bp.siteId=sp.siteId;syncWorldIdentities(S);
          const id='DEP-DELIVERY-DATES';
          S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',
            ownerCompanyId:seller.id,plantId:sp.id,locationId:'LOC-'+sp.siteId,
            initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,
            requiredTech:null,lastExtractedAt:null};
          if(worldExtractFromDeposit(S,seller.id,sp.id,id,5,19,[])!==5)throw Error('fixture extraction failed');
          const receipt=worldLocalPhysicalDelivery(S,seller.id,sp.id,buyer.id,bp.id,'PRD-R04',2,31);
          const original=structuredClone(S);
          return ['current','historical','historical-legacy','earlier-than-posting',
              'future','future-legacy','seller-posting','cost-posting','buyer-posting','archived',
              'next-id-legacy','zero-id-legacy','leading-zero-id-legacy','unsafe-id-legacy',
              'unsafe-amount-legacy','duplicate-id-legacy'].map(kind=>{
            const s=structuredClone(original),row=s.worldExpansion.physicalDeliveries[0];
            if(kind.startsWith('historical')||kind==='archived'){s.month++;s.monthCommitted++;}
            if(kind==='archived'){
              for(const [firmId,journal] of [[seller.id,row.costReceipt.sellerJournal],[buyer.id,row.costReceipt.buyerJournal]]){
                const firm=company(firmId,s);
                for(let i=0;i<10000;i++)post(firm,{cash:1},{otherRevenue:1},'検証用後続取引','operating',s);
                if(firm.journals.length!==10000||firm.journals[0].id<=journal)
                  throw Error('fixture did not age out the receipt journals');
              }
            }
            if(kind.endsWith('legacy')){
              delete row.costReceipt;
              delete company(buyer.id,s).stock[row.productId].domesticCostLayers;
            }
            if(kind==='next-id-legacy')row.id='WD-'+s.seq;
            if(kind==='zero-id-legacy')row.id='WD-0';
            if(kind==='leading-zero-id-legacy')row.id='WD-0'+row.id.slice(3);
            if(kind==='unsafe-id-legacy')row.id='WD-9007199254740992';
            if(kind==='unsafe-amount-legacy'){
              row.quantity=Number.MAX_SAFE_INTEGER;row.unitPrice=2;row.amount=row.quantity*row.unitPrice;
            }
            if(kind==='duplicate-id-legacy')s.worldExpansion.physicalDeliveries.push(structuredClone(row));
            if(kind==='earlier-than-posting')row.month--;
            if(kind.startsWith('future'))row.month++;
            if(kind.endsWith('-posting')&&!kind.startsWith('earlier')){
              const party=kind==='buyer-posting'?'buyer':'seller';
              const journal=row.costReceipt[party+'Journal']+(kind==='cost-posting'?1:0);
              company(row[party+'Id'],s).journals.find(j=>j.id===journal).when--;
            }
            const before=JSON.stringify(s),expected=['current','historical','historical-legacy','archived'].includes(kind);
            let direct=false,restored=false;
            try{direct=validateWorldPhysicalDeliveries(s)}catch{}
            try{
              const saved=parsePayload(savePayload(s));
              restored=!check(saved).length&&!consolidate(saved).errors.length&&
                saved.worldExpansion.physicalDeliveries[0].id===row.id;
            }catch{}
            return {kind,direct,restored,atomic:JSON.stringify(s)===before,expected};
          });
        }""")
        assert len(delivery_dates)==16 and all(
            row["direct"] == row["restored"] == row["expected"] and row["atomic"]
            for row in delivery_dates
        ),delivery_dates
        print("PASS: 16 actual local delivery receipt date, sequence and safe amount boundaries, current/archived journals and legacy JSON restore")
        site_status=page.evaluate("""()=>{
          const results=[];
          for(const mode of ['direct','planned','create'])for(const side of ['seller','buyer'])for(const flag of ['paused','construction','renovation']){
            S=newWorldGame({country:'JP',name:'Local supply operational status'});VIEW_FIRM=S.playerId;
            const buyer=current(),bp=buyer.plants[0],seller=S.firms.find(f=>f.industry==='resource'&&f.country===buyer.country&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0)),sp=seller?.plants.find(p=>factoryLaborPlanV026(seller).byId[p.id]?.assigned>0);
            if(!sp)throw Error('fixture mine missing');
            bp.siteId=sp.siteId;syncWorldIdentities(S);
            const id='DEP-LOCAL-STATUS';
            S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:seller.id,plantId:sp.id,locationId:'LOC-'+sp.siteId,initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,requiredTech:null,lastExtractedAt:null};
            if(worldExtractFromDeposit(S,seller.id,sp.id,id,5,19,[])!==5)throw Error('fixture extraction failed');
            const plan=()=>worldSetLocalSupplyPlan(S,id,buyer.id,bp.id,3,31);
            if(mode==='planned')plan();
            const plant=side==='seller'?sp:bp,old=plant[flag];plant[flag]=flag==='paused'?true:{monthsLeft:1};
            const before=JSON.stringify(S),sellerQ=seller.stock['PRD-R04'].q,buyerQ=buyer.stock['PRD-R04']?.q??0,cash=acc(buyer,'cash'),sellerCash=acc(seller,'cash');
            const deliver=()=>worldLocalPhysicalDelivery(S,seller.id,sp.id,buyer.id,bp.id,'PRD-R04',3,31);
            let error=null;try{if(mode==='direct')deliver();else if(mode==='create')plan();else worldFulfillLocalSupplyPlans(S,[])}catch(e){error=e.message}
            const checks={blocked:before===JSON.stringify(S),noException:mode==='planned'?!error:!!error};
            plant[flag]=old;
            try{
              if(mode==='create')plan();
              if(mode==='direct')deliver();else worldFulfillLocalSupplyPlans(S,[]);
              checks.resumed=seller.stock['PRD-R04'].q===sellerQ-3&&(buyer.stock['PRD-R04']?.q??0)===buyerQ+3&&cash-acc(buyer,'cash')===93&&acc(seller,'cash')-sellerCash===93;
              if(mode!=='direct'){const after=JSON.stringify(S);worldFulfillLocalSupplyPlans(S,[]);checks.noDuplicate=after===JSON.stringify(S)}else checks.noDuplicate=true;
              const saved=parsePayload(savePayload(S));checks.restored=check(saved).length===0&&consolidate(saved).errors.length===0&&saved.worldExpansion.physicalDeliveries.length===1&&saved.worldExpansion.physicalDeliveries[0].quantity===3;
            }catch(e){checks.resumed=false;checks.restored=false}
            results.push({mode,side,flag,error,checks});
          }
          return results;
        }""")
        assert len(site_status)==18 and all(all(row["checks"].values()) for row in site_status),site_status
        print("PASS: 18 local supply operational status cases, atomic refusal, deferred receipt, resume and JSON restore")
        inactive_supply=page.evaluate("""()=>{
          const results=[];
          for(const mode of ['direct','planned','create'])for(const side of ['seller','buyer'])for(const status of ['withdrawn','integrated']){
            S=newWorldGame({country:'JP',name:'Local supply inactive company'});VIEW_FIRM=S.playerId;
            const buyer=current(),bp=buyer.plants[0],seller=S.firms.find(f=>f.industry==='resource'&&f.country===buyer.country&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0)),sp=seller?.plants.find(p=>factoryLaborPlanV026(seller).byId[p.id]?.assigned>0);
            if(!sp)throw Error('fixture mine missing');
            bp.siteId=sp.siteId;syncWorldIdentities(S);
            const id='DEP-LOCAL-INACTIVE';
            S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:seller.id,plantId:sp.id,locationId:'LOC-'+sp.siteId,initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,requiredTech:null,lastExtractedAt:null};
            if(worldExtractFromDeposit(S,seller.id,sp.id,id,5,19,[])!==5)throw Error('fixture extraction failed');
            const plan=()=>worldSetLocalSupplyPlan(S,id,buyer.id,bp.id,3,31);
            if(mode==='planned')plan();
            const f=side==='seller'?seller:buyer,oldPhase=f.lifecycle.phase,oldReorg=f.reorgStatus;
            if(status==='withdrawn')f.lifecycle.phase='withdrawn';else f.reorgStatus='integrated';
            const before=JSON.stringify(S),sellerQ=seller.stock['PRD-R04'].q,buyerQ=buyer.stock['PRD-R04']?.q??0,cash=acc(buyer,'cash'),sellerCash=acc(seller,'cash');
            const deliver=()=>worldLocalPhysicalDelivery(S,seller.id,sp.id,buyer.id,bp.id,'PRD-R04',3,31);
            let error=null;try{if(mode==='direct')deliver();else if(mode==='create')plan();else worldFulfillLocalSupplyPlans(S,[])}catch(e){error=e.message}
            const checks={blocked:before===JSON.stringify(S),expectedError:mode==='planned'?!error:!!error};
            // Restore the synthetic status flag to test valid counterparties, not to model revival after integration.
            f.lifecycle.phase=oldPhase;if(oldReorg===undefined)delete f.reorgStatus;else f.reorgStatus=oldReorg;
            try{
              if(mode==='create')plan();
              if(mode==='direct')deliver();else worldFulfillLocalSupplyPlans(S,[]);
              checks.validTrade=seller.stock['PRD-R04'].q===sellerQ-3&&(buyer.stock['PRD-R04']?.q??0)===buyerQ+3&&cash-acc(buyer,'cash')===93&&acc(seller,'cash')-sellerCash===93;
              if(mode!=='direct'){const after=JSON.stringify(S);worldFulfillLocalSupplyPlans(S,[]);checks.noDuplicate=after===JSON.stringify(S)}else checks.noDuplicate=true;
              const saved=parsePayload(savePayload(S));checks.restored=check(saved).length===0&&consolidate(saved).errors.length===0&&saved.worldExpansion.physicalDeliveries.length===1&&saved.worldExpansion.physicalDeliveries[0].quantity===3;
            }catch(e){checks.validTrade=false;checks.restored=false}
            results.push({mode,side,status,error,checks});
          }
          return results;
        }""")
        assert len(inactive_supply)==12 and all(all(row["checks"].values()) for row in inactive_supply),inactive_supply
        print("PASS: 12 local supply inactive company cases, atomic refusal, deferred delivery, valid receipt and JSON restore")
        scheduled_mining=page.evaluate("""()=>{
          const results=[];
          for(const flag of ['paused','construction','renovation','withdrawn','integrated']){
            S=newWorldGame({country:'JP',name:'Scheduled mining operational state'});VIEW_FIRM=S.playerId;
            const f=S.firms.find(f=>f.industry==='resource'&&f.country==='JP'&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0)),p=f?.plants.find(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0);
            if(!p)throw Error('fixture mine missing');
            const id='DEP-SCHEDULE-STATUS',d={id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:f.id,plantId:p.id,locationId:'LOC-'+p.siteId,initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,requiredTech:null,lastExtractedAt:null};
            S.worldExpansion.resourceDeposits[id]=d;worldSetMiningPlan(S,f.id,p.id,id,5,19);
            const oldPhase=f.lifecycle.phase,oldReorg=f.reorgStatus,old=p[flag];
            if(flag==='withdrawn')f.lifecycle.phase='withdrawn';else if(flag==='integrated')f.reorgStatus='integrated';else p[flag]=flag==='paused'?true:{monthsLeft:1};
            const before=JSON.stringify(S),events=[],cash=acc(f,'cash'),qty=f.stock['PRD-R04']?.q??0,value=f.stock['PRD-R04']?.v??0;
            let error=null;try{produceWorldDeposits(S,events)}catch(e){error=e.message}
            const checks={noException:!error,unchanged:before===JSON.stringify(S),noEvent:events.length===0};
            // Restore fixture flags only; this does not simulate corporate revival.
            f.lifecycle.phase=oldPhase;if(oldReorg===undefined)delete f.reorgStatus;else f.reorgStatus=oldReorg;
            if(!['withdrawn','integrated'].includes(flag)){if(old===undefined)delete p[flag];else p[flag]=old;}
            try{
              produceWorldDeposits(S,events);
              checks.actualMining=d.remaining===7&&d.extracted===5&&acc(f,'cash')===cash-95&&(f.stock['PRD-R04']?.q??0)===qty+5&&(f.stock['PRD-R04']?.v??0)===value+95&&events.length===1;
              const after=JSON.stringify(S);produceWorldDeposits(S,events);checks.noDuplicate=after===JSON.stringify(S)&&events.length===1;
              const saved=parsePayload(savePayload(S));checks.restored=saved.worldExpansion.resourceDeposits[id].remaining===7&&check(saved).length===0&&consolidate(saved).errors.length===0;
            }catch(e){checks.actualMining=false;checks.restored=false}
            results.push({flag,error,checks});
          }
          return results;
        }""")
        assert len(scheduled_mining)==5 and all(all(row["checks"].values()) for row in scheduled_mining),scheduled_mining
        print("PASS: 5 scheduled mining inactive status cases, no mutation, reserve and cost conservation, idempotence and JSON restore")
        supply_replay=page.evaluate("""()=>{
          const results=[];
          for(const mode of ['edit','cancel','legacy-edit','legacy-cancel']){
            S=newWorldGame({country:'JP',name:'Local supply plan replay'});VIEW_FIRM=S.playerId;
            let buyer=current(),bp=buyer.plants[0],seller=S.firms.find(f=>f.industry==='resource'&&f.country===buyer.country&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0)),sp=seller?.plants.find(p=>factoryLaborPlanV026(seller).byId[p.id]?.assigned>0);
            if(!sp)throw Error('fixture mine missing');
            bp.siteId=sp.siteId;syncWorldIdentities(S);
            const id='DEP-PLAN-REPLAY',buyerId=buyer.id,sellerId=seller.id,plantId=bp.id,mineId=sp.id;
            S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:sellerId,plantId:mineId,locationId:'LOC-'+sp.siteId,initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,requiredTech:null,lastExtractedAt:null};
            if(worldExtractFromDeposit(S,sellerId,mineId,id,5,19,[])!==5)throw Error('fixture extraction failed');
            const set=q=>worldSetLocalSupplyPlan(S,id,buyerId,plantId,q,31);
            set(2);worldFulfillLocalSupplyPlans(S,[]);
            if(mode.startsWith('legacy'))delete S.worldExpansion.physicalDeliveries[0].supplyDepositId;
            S=parsePayload(savePayload(S));buyer=company(buyerId,S);seller=company(sellerId,S);
            const cash=acc(buyer,'cash'),sellerCash=acc(seller,'cash'),sellerQ=seller.stock['PRD-R04'].q,buyerQ=buyer.stock['PRD-R04'].q;
            if(mode.endsWith('cancel'))set(0);
            set(2);
            S=parsePayload(savePayload(S));buyer=company(buyerId,S);seller=company(sellerId,S);
            const before=JSON.stringify(S);worldFulfillLocalSupplyPlans(S,[]);
            const checks={noDuplicate:before===JSON.stringify(S),oneReceipt:S.worldExpansion.physicalDeliveries.length===1,stock:seller.stock['PRD-R04'].q===sellerQ&&buyer.stock['PRD-R04'].q===buyerQ,cash:acc(buyer,'cash')===cash&&acc(seller,'cash')===sellerCash};
            const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);
            const mined=worldExtractFromDeposit(S,sellerId,mineId,id,5,19,[]);
            worldFulfillLocalSupplyPlans(S,[]);
            checks.nextMonth=mined===5&&S.worldExpansion.physicalDeliveries.length===2&&buyer.stock['PRD-R04'].q===buyerQ+2&&acc(buyer,'cash')===cash-62;
            const saved=parsePayload(savePayload(S));checks.restored=check(saved).length===0&&consolidate(saved).errors.length===0&&saved.worldExpansion.physicalDeliveries.length===2;
            const forged=structuredClone(saved);forged.worldExpansion.physicalDeliveries[1].supplyDepositId='DEP-UNKNOWN';
            try{parsePayload(savePayload(forged));checks.tamper=false}catch(e){checks.tamper=true}
            results.push({mode,checks});
          }
          return results;
        }""")
        assert len(supply_replay)==4 and all(all(row["checks"].values()) for row in supply_replay),supply_replay
        print("PASS: 4 supply plan edit/cancel replay cases, legacy receipt compatibility, stock, cash, next month and tamper rejection")
        supply_metadata=page.evaluate("""()=>{
          S=newWorldGame({country:'JP',name:'Local supply saved metadata'});VIEW_FIRM=S.playerId;
          const buyer=current(),bp=buyer.plants[0],seller=S.firms.find(f=>f.industry==='resource'&&f.country===buyer.country&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0)),sp=seller.plants.find(p=>factoryLaborPlanV026(seller).byId[p.id]?.assigned>0);
          bp.siteId=sp.siteId;syncWorldIdentities(S);
          const id='DEP-PLAN-METADATA';S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:seller.id,plantId:sp.id,locationId:'LOC-'+sp.siteId,initialReserve:12,remaining:12,extracted:0,availableFromYear:1900,requiredTech:null,lastExtractedAt:null};
          if(worldExtractFromDeposit(S,seller.id,sp.id,id,2,19,[])!==2)throw Error('fixture extraction failed');
          worldSetLocalSupplyPlan(S,id,buyer.id,bp.id,3,31);
          const pending=structuredClone(S);
          worldFulfillLocalSupplyPlans(S,[]);
          const delivered=structuredClone(S),now=ym(S.year,S.month);
          const test=(name,state,mutate,expected)=>{const copy=structuredClone(state);mutate(copy.worldExpansion.localSupplyPlans[id],copy);let accepted=false;try{const restored=parsePayload(savePayload(copy));accepted=check(restored).length===0&&consolidate(restored).errors.length===0}catch{}return {name,accepted,expected,pass:accepted===expected}};
          return [
            test('pending valid',pending,p=>{},true),
            test('partial fulfillment valid',delivered,p=>{},true),
            test('untagged legacy receipt valid',delivered,(p,s)=>delete s.worldExpansion.physicalDeliveries[0].supplyDepositId,true),
            test('future pending creation',pending,p=>p.createdAt=now+1,false),
            test('future fulfilled creation',delivered,p=>p.createdAt=now+1,false),
            test('before creation delivery',delivered,(p,s)=>{p.createdAt=now;p.lastDeliveredAt=now-1;s.worldExpansion.physicalDeliveries[0].month=now-1;delete s.worldExpansion.physicalDeliveries[0].supplyDepositId},false),
            test('missing receipt date',delivered,p=>p.lastDeliveredAt=null,false),
            test('pending phantom receipt',pending,p=>p.receiptId='WD-99999999',false),
            test('quantity below delivered',delivered,p=>p.quantity=1,false),
            test('different receipt unit price',delivered,p=>p.unitPrice=32,false),
            test('non-integer delivery date',delivered,p=>p.lastDeliveredAt=now+0.5,false),
            test('future delivery date',delivered,p=>p.lastDeliveredAt=now+1,false)
          ];
        }""")
        assert len(supply_metadata)==12 and all(row["pass"] for row in supply_metadata),supply_metadata
        print("PASS: 12 local supply plan metadata cases, valid partial and legacy receipt, date and contract tamper rejection")
        generation_status=page.evaluate("""()=>{const rows=[];for(const status of ['active','withdrawn','integrated']){S=newWorldGame({country:'JP',name:'Power and production boundary'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
const f=current(),p=f.plants[0];S.year=1925;S.month=4;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
f.auto=false;f.delegate.mode='manual';for(const m of f.models)f.plans[m.id]=0;p.lastProduced=0;p.componentLines=[];p.wirePlan=0;
for(const tech of ['energy-1','materials-1','production-1'])if(!f.research.tree.done.includes(tech))f.research.tree.done.push(tech);
const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物仕入','operating',S);const stock=f.stock[id]??={q:0,v:0};stock.q+=q;stock.v+=v;};
put('PRD-E04',1,900);put('PRD-R04',5,100);const g=worldInstallGenerator(S,f.id,p.id);
const oldLifecycle=f.lifecycle,oldReorg=f.reorgStatus;
if(status==='withdrawn')f.lifecycle={...oldLifecycle,phase:'withdrawn'};if(status==='integrated')f.reorgStatus='integrated';
const before=JSON.stringify(S),stock=structuredClone(f.stock['PRD-R04']),materials=acc(f,'materials'),expense=acc(f,'otherExpense'),cash=acc(f,'cash');
let receipt,error=null;try{receipt=worldGeneratePower(S,f.id,p.id,1)}catch(e){error=e.message}
const valid=status==='active',cost=valid?Math.round(stock.v/stock.q):0;
const checks={result:valid?!!receipt&&!error:!receipt&&!!error,unchanged:valid||before===JSON.stringify(S),fuel:f.stock['PRD-R04'].q===stock.q-(valid?1:0)&&f.stock['PRD-R04'].v===stock.v-cost,materials:acc(f,'materials')===materials-cost,expense:acc(f,'otherExpense')===expense+cost,cash:acc(f,'cash')===cash,power:worldPowerAvailable(S,p.id)===(valid?9:0)};
if(oldLifecycle===undefined)delete f.lifecycle;else f.lifecycle=oldLifecycle;if(oldReorg===undefined)delete f.reorgStatus;else f.reorgStatus=oldReorg;
try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length}catch(e){checks.restored=false}
rows.push({status,error,checks});}return rows;}""")
        assert len(generation_status)==3 and all(all(row["checks"].values()) for row in generation_status),generation_status
        print("PASS: active/inactive power generation, fuel and accounting boundaries")
        production_limits=page.evaluate("""()=>{const rows=[];for(const scenario of ['noMaterial','noPower','noLabor','oneUnit','materialLimited','laborLimited','powerLimited','twoUnits']){S=newWorldGame({country:'JP',name:'Power and production boundary'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
const f=current(),p=f.plants[0];S.year=1925;S.month=4;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
f.auto=false;f.delegate.mode='manual';for(const m of f.models)f.plans[m.id]=0;p.lastProduced=0;p.componentLines=[];p.wirePlan=0;
for(const tech of ['energy-1','materials-1','production-1'])if(!f.research.tree.done.includes(tech))f.research.tree.done.push(tech);
const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物仕入','operating',S);const stock=f.stock[id]??={q:0,v:0};stock.q+=q;stock.v+=v;};
put('PRD-E04',1,900);put('PRD-R04',5,100);const g=worldInstallGenerator(S,f.id,p.id);
const material=['noMaterial'].includes(scenario)?0:scenario==='materialLimited'?3:6;
if(material)put('PRD-R03',material,material*35);
f.staff.production=scenario==='noLabor'?0:scenario==='laborLimited'?1:300;
const fuel=scenario==='noPower'?0:scenario==='powerLimited'||scenario==='oneUnit'?1:2;
if(fuel)worldGeneratePower(S,f.id,p.id,fuel);
worldPlanSave(f,p,'PRD-M07',scenario==='oneUnit'?1:2);
const before=JSON.stringify(S),rawQ=f.stock['PRD-R03']?.q??0,rawV=f.stock['PRD-R03']?.v??0,cash=acc(f,'cash'),kwh=worldPowerAvailable(S,p.id),materialLedger=acc(f,'materials'),expense=acc(f,'otherExpense');
produceWorldSupplemental(S,[]);
const expected=scenario.startsWith('no')?0:scenario==='twoUnits'?2:1,q=f.stock['PRD-M07']?.q??0,v=f.stock['PRD-M07']?.v??0,spent=cash-acc(f,'cash'),capitalized=expense-acc(f,'otherExpense');
const checks={qty:q===expected,raw:rawQ-(f.stock['PRD-R03']?.q??0)===3*expected,power:kwh-worldPowerAvailable(S,p.id)===5*expected,
cost:v===rawV-(f.stock['PRD-R03']?.v??0)+spent+capitalized,ledger:acc(f,'materials')-materialLedger===spent+capitalized,atomic:expected!==0||before===JSON.stringify(S),clean:!check(S).length&&!consolidate(S).errors.length};
const once=JSON.stringify(S);produceWorldSupplemental(S,[]);checks.noDuplicate=once===JSON.stringify(S);
try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length&&(company(f.id,saved).stock['PRD-M07']?.q??0)===expected}catch(e){checks.restored=false}
rows.push({scenario,expected,checks});}return rows;}""")
        assert len(production_limits)==8 and all(all(row["checks"].values()) for row in production_limits),production_limits
        print("PASS SPEC-094 candidate: eight material, real power and labor production boundaries with no duplicate or phantom costs")
        extraction_dates=page.evaluate("""()=>{const rows=[];for(const kind of ['unchanged','past','before-opening','future','fractional','null-legacy']){
 S=newWorldGame({country:'JP',name:'Deposit date audit'});VIEW_FIRM=S.playerId;S.year=1925;S.month=4;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 const f=S.firms.find(f=>f.industry==='resource'&&f.country==='JP'&&f.plants.some(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0)),p=f?.plants.find(p=>factoryLaborPlanV026(f).byId[p.id]?.assigned>0);
 if(!p)throw Error('missing mine');const id='DEP-EXTRACTION-DATE';
 S.worldExpansion.resourceDeposits[id]={id,productId:'PRD-R04',status:'TEST_FIXTURE',ownerCompanyId:f.id,plantId:p.id,locationId:'LOC-'+p.siteId,initialReserve:12,remaining:12,extracted:0,availableFromYear:1925,requiredTech:null,lastExtractedAt:null};
 if(worldExtractFromDeposit(S,f.id,p.id,id,1,19,[])!==1)throw Error('extraction fixture');
 const d=S.worldExpansion.resourceDeposits[id],now=ym(S.year,S.month);
 if(kind==='past')d.lastExtractedAt=now-1;else if(kind==='before-opening')d.lastExtractedAt=ym(1925,1)-1;else if(kind==='future')d.lastExtractedAt=now+1;else if(kind==='fractional')d.lastExtractedAt=now+.5;else if(kind==='null-legacy'){d.lastExtractedAt=null;delete d.lastExtractedQuantity;}
 const before=JSON.stringify(S),expected=['unchanged','past','null-legacy'].includes(kind);let direct=true,restored=true,clean=true;
 try{validateWorldResourceDeposits(S)}catch(e){direct=false}
 try{const saved=parsePayload(savePayload(S));clean=!check(saved).length&&!consolidate(saved).errors.length&&saved.worldExpansion.resourceDeposits[id].lastExtractedAt===d.lastExtractedAt}catch(e){restored=false}
 rows.push({kind,checks:{direct:direct===expected,restored:restored===expected,clean,atomic:before===JSON.stringify(S)}});
 }return rows;}""")
        assert len(extraction_dates)==6 and all(all(row["checks"].values()) for row in extraction_dates),extraction_dates
        print("PASS finite deposit extraction dates: six normal, legacy and rejected restore boundaries")
        assert not errors,errors
        browser.close()
    print("PASS Phase 2-D: auto finite mining, local physical receipt, generator asset, fuel, loss, kWh, save")
if __name__=="__main__":
    main()
