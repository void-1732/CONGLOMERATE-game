"""Phase 2-M: S08 needs installed E27, reserved paid workers and delivered care."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"])
        page=browser.new_page()
        errors=[]
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        first=page.evaluate("""async () => {
          S=newWorldGame({country:'JP',name:'Medical service acceptance'});
          requestOperationSaveV037=()=>true;saveAuto=async()=>true;
          let parent=company(S.playerId);const capital=60000000,payer=S.seq;
          post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',S);
          let clinicFirm=initFirm(S,{name:'東京医療試作法人',country:'JP',industry:'service',
            seedBase:600000,publicOwnership:false});
          clinicFirm.owners=[{id:parent.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:parent.id,childId:clinicFirm.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:payer,
            childJournal:clinicFirm.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),
            cashAcquiredBase:baseFromLocal(acc(clinicFirm,'cash'),'JP')});
          clinicFirm.research.tree.done=[...new Set([...clinicFirm.research.tree.done,'production-1'])];
          // Seed the immediately preceding committed month. Period CF needs a
          // genuine December closing cash snapshot, not a fabricated balance.
          S.year=1949;S.month=12;S.monthCommitted=ym(1949,12)-1;
          applyWorldHistory(S);syncWorldIdentities(S);
          await runMonth();
          if(S.year!==1950||S.month!==1||S.monthCommitted!==ym(1949,12))
            throw Error('Expected the 1949-12 cash-flow baseline');
          parent=company(parent.id);clinicFirm=company(clinicFirm.id);
          const rejects=(fn,term)=>{try{fn();return false;}catch(e){return e.message.includes(term);}};
          const pre=rejects(()=>worldInstallMedicalClinic(S,clinicFirm.id,clinicFirm.plants[0].id,2),'現物医療機器');
          const noPhantom=worldServiceActivity(S,'PRD-S08').length===0
            &&acc(clinicFirm,'serviceRevenue')===0;
          post(clinicFirm,{materials:1500},{cash:1500},'現物医療機器の有償取得','operating',S);
          clinicFirm.stock['PRD-E27']={q:1,v:1500};
          const overstaff=rejects(()=>worldInstallMedicalClinic(S,clinicFirm.id,clinicFirm.plants[0].id,
            clinicFirm.staff.sales+1),'医療従事者');
          clinicFirm.plants[0].paused=true;
          const paused=rejects(()=>worldInstallMedicalClinic(S,clinicFirm.id,clinicFirm.plants[0].id,2),'稼働中');
          clinicFirm.plants[0].paused=false;
          if(!clinicFirm.research.tree.done.includes('energy-1'))clinicFirm.research.tree.done.push('energy-1');
          post(clinicFirm,{materials:390},{cash:390},'検証用発電機・燃料の有償取得','operating',S);
          clinicFirm.stock['PRD-E04']={q:1,v:300};clinicFirm.stock['PRD-R04']={q:1,v:90};
          worldInstallGenerator(S,clinicFirm.id,clinicFirm.plants[0].id);
          window.medicalFixture={providerId:clinicFirm.id,providerCash:acc(clinicFirm,'cash'),
            clientCash:acc(parent,'cash'),ppe:acc(clinicFirm,'ppe'),rejected:[pre,overstaff,paused,noPhantom]};
          VIEW_FIRM=clinicFirm.id;PAGE='facilityProduction';render();
          return window.medicalFixture.rejected.every(Boolean);
        }""")
        assert first, "equipment, staffing, inactive facility and no-phantom preconditions"
        page.locator("#world-domestic > summary").click()
        install=page.locator('form[data-world-domestic="medical-install"]')
        install.locator('[name="workers"]').fill("2")
        install.get_by_role("button",name="医療機器E27を設置").click()
        installed=page.evaluate("""() => {
          const f=window.medicalFixture,provider=company(f.providerId),parent=company(S.playerId);
          const clinic=Object.values(S.worldExpansion.medicalClinics)[0];
          if(!clinic)return false;
          window.medicalFixture.clinicId=clinic.id;
          const blackout=clinic.powerRequired===true&&worldMedicalOpenSlots(S,clinic)===0
            &&(()=>{try{worldRequestMedicalService(S,parent.id,clinic.id,parent.plants[0].id,1);return false;}catch(e){return e.message.includes('診療枠');}})();
          const generation=worldGeneratePower(S,provider.id,clinic.plantId,1);
          const actual=blackout&&generation.deliveredKwh===9&&clinic.workers===2&&provider.stock['PRD-E27'].q===0
            &&acc(provider,'ppe')===f.ppe+1500
            &&acc(provider,'serviceRevenue')===0&&worldMedicalOpenSlots(S,clinic)===8;
          VIEW_FIRM=parent.id;PAGE='facilityProduction';render();
          return actual;
        }""")
        assert installed, "medical equipment capitalized without services"
        page.locator("#world-domestic > summary").click()
        request=page.locator('form[data-world-domestic="medical-request"]')
        request.locator('[name="quantity"]').fill("3")
        request.get_by_role("button",name="診療を依頼（未実施は請求なし）").click()
        pending=page.evaluate("""() => {
          const f=window.medicalFixture,provider=company(f.providerId),client=company(S.playerId),
            [r]=S.worldExpansion.medicalRequests;
          const unpaid=r.status==='OPEN'&&r.performedQuantity===0
            &&S.worldExpansion.medicalTreatments.length===0
            &&acc(provider,'cash')===f.providerCash
            &&acc(client,'cash')===f.clientCash
            &&acc(provider,'serviceRevenue')===0;
          const over=(()=>{try{worldRequestMedicalService(S,client.id,f.clinicId,client.plants[0].id,6);return false;}
            catch(e){return e.message.includes('診療枠');}})();
          window.medicalFixture.requestId=r.id;
          VIEW_FIRM=provider.id;PAGE='facilityProduction';render();
          return unpaid&&over&&worldDomesticBlocksReorganization(S,provider.id);
        }""")
        assert pending, "unperformed requests must have no revenue or cash"
        page.locator("#world-domestic > summary").click()
        perform=page.locator('form[data-world-domestic="medical-perform"]')
        perform.locator('[name="quantity"]').fill("2")
        perform.get_by_role("button",name="医療を実施して精算").click()
        partial=page.evaluate("""() => {
          const f=window.medicalFixture,provider=company(f.providerId),client=company(S.playerId);
          const req=S.worldExpansion.medicalRequests[0],t=S.worldExpansion.medicalTreatments[0];
          const fee=2*worldMedicalFee(S);
          const ok=req.status==='PARTIAL'&&req.performedQuantity===2
            &&t.quantity===2&&t.fee===fee&&acc(provider,'serviceRevenue')===-fee
            &&acc(provider,'cash')===f.providerCash+fee&&acc(client,'cash')===f.clientCash-fee
            &&worldServiceActivity(S,'PRD-S08')[0].quantity===2;
          worldCancelMedicalRequest(S,client.id,req.id);
          const noExtra=acc(provider,'serviceRevenue')===-fee&&req.status==='CANCELLED';
          const again=(()=>{try{worldPerformMedicalService(S,provider.id,req.id,1);return false;}
            catch(e){return e.message.includes('医療依頼');}})();
          const second=worldRequestMedicalService(S,client.id,f.clinicId,client.plants[0].id,6);
          const final=worldPerformMedicalService(S,provider.id,second.id,6);
          const full=final.quantity===6&&worldMedicalOpenSlots(S,S.worldExpansion.medicalClinics[f.clinicId])===0;
          const over=(()=>{try{worldRequestMedicalService(S,client.id,f.clinicId,client.plants[0].id,1);return false;}
            catch(e){return e.message.includes('診療枠');}})();
          const report=consolidate(S),total=8*worldMedicalFee(S);
          const ledger=!check(S).length&&report.errors.length===0
            &&report.adjustments.internalSales===total;
          const saved=parsePayload(savePayload(S));
          // Real service receipts above; shift a clone's observation date to
          // the next quarter to test the pure reporting boundary, not a close.
          const nextQuarter=structuredClone(saved),period=Math.floor(ym(saved.year,saved.month)/3)*3+3;
          nextQuarter.year=Math.floor(period/12);nextQuarter.month=period%12+1;nextQuarter.monthCommitted=period-1;
          const reportBefore=JSON.stringify(nextQuarter),prices=worldMeteredServiceQuarterPrices(nextQuarter);
          const priceRow=prices.providers.get(prices.key(provider.id,'PRD-S08'));
          const marketRow=prices.rows.get(prices.key('JP','PRD-S08'));
          const policyState=structuredClone(nextQuarter),policyProvider=company(provider.id,policyState);
          policyProvider.catalogMarkupHistory=[{fromQuarter:period,bps:2000}];
          const policyPrices=worldMeteredServiceQuarterPrices(policyState);
          const policyRow=policyPrices.providers.get(policyPrices.key(provider.id,'PRD-S08'));
          const policyNext=structuredClone(policyState);
          company(provider.id,policyNext).catalogMarkupHistory.push({fromQuarter:period+3,bps:5000});
          const frozen=worldMeteredServiceQuarterPrices(policyNext).providers.get(policyPrices.key(provider.id,'PRD-S08'));
          const policyOk=policyRow.policyQuarter===period&&policyRow.policyMarkupBps===2000&&policyRow.policyMeteredReference===12
            &&policyRow.meteredCostReference===11&&frozen.policyMeteredReference===12
            &&worldCatalogPricingPanel(policyState,policyProvider,true).includes('サービスの前四半期実電力原価');
          const servicePrice=policyOk&&!!priceRow&&priceRow.quantity===8&&priceRow.cost===80
            &&priceRow.feeUnitPrice===worldMedicalFee(S)&&priceRow.meteredCostReference===11
            &&marketRow.fee===priceRow.fee&&marketRow.from===period-3&&marketRow.to===period-1
            &&!worldMeteredServiceQuarterPrices(saved).providers.has(prices.key(provider.id,'PRD-S08'))
            &&JSON.stringify(nextQuarter)===reportBefore;
          const power=saved.worldExpansion.powerAllocations[saved.worldExpansion.medicalClinics[f.clinicId].plantId];
          const receipts=saved.worldExpansion.medicalTreatments;
          const metered=power.usedKwh===8&&power.expensedFuelCost===80&&receipts[0].powerKwh===2
            &&receipts[1].powerUseAt===2&&receipts[1].powerCost===60;
          const doubleUse=structuredClone(saved);doubleUse.worldExpansion.medicalTreatments[1].powerUseAt=1;
          const powerTamper=(()=>{try{parsePayload(savePayload(doubleUse));return false;}catch(e){return e.message.includes('電力');}})();
          const tampered=structuredClone(saved);
          tampered.worldExpansion.medicalRequests[0].performedQuantity++;
          const rejects=(fn,term)=>{try{fn();return false;}catch(e){return e.message.includes(term);}};
          const tamper=rejects(()=>worldValidateMedicalServices(tampered),'未実施件数');
          const damaged=structuredClone(saved);
          damaged.worldExpansion.medicalTreatments[0].quantity++;
          const rejectsInflation=rejects(()=>worldValidateMedicalServices(damaged),'実施件数');
          window.medicalFixture.total=total;
          return {ok,noExtra,again,full,over,ledger,tamper,rejectsInflation,metered,powerTamper,servicePrice,
            restored:!check(saved).length&&worldServiceActivity(saved,'PRD-S08').length===2
              &&worldServiceActivity(saved,'PRD-S08').reduce((n,t)=>n+t.quantity,0)===8};
        }""")
        assert all(partial.values()), partial
        independent_metered=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',era:2020,name:'Independent metered services'}),client=company(s.playerId,s);
 const p=initFirm(s,{name:'Independent clinic and telephone',country:'JP',industry:'service',seedBase:600000});
 p.auto=true;p.staff.sales=4;client.staff.sales=6;
 const plant=p.plants[0],source=client.plants[0];plant.siteId=source.siteId='JP-TOK';
 client.plants.push({...structuredClone(source),id:'P-INDEPENDENT-YOK',name:'横浜支店',siteId:'JP-YOK'});syncPlant(client);syncPlant(p);syncWorldIdentities(s);
 p.research.tree.done=[...new Set([...p.research.tree.done,'electronics-1','energy-1','production-1'])];
 for(const [id,q,v] of [['PRD-E23',1,1400],['PRD-E27',1,1400],['PRD-E04',1,600],['PRD-R04',2,180]]){post(p,{materials:v},{cash:v},'検証用有償現物','operating',s);p.stock[id]={q,v};}
 // Independently owned firm installs its own equipment through normal API;
 // switch the test operator, not the legal ownership or journal history.
 const root=s.playerId;s.playerId=p.id;
 const g=worldInstallGenerator(s,p.id,plant.id),clinic=worldInstallMedicalClinic(s,p.id,plant.id,2),exchange=worldInstallTelephone(s,p.id,plant.id);
 s.playerId=root;worldGeneratePower(s,p.id,plant.id,2);
 const independent=!controller(s,p.id)&&worldAutonomousServiceProvider(s,p);
 const power=s.worldExpansion.powerAllocations[plant.id],used=power.usedKwh,before=acc(client,'cash'),seller=acc(p,'cash');
 const preview=JSON.stringify(s),estimate=worldMeteredPriceReference(s,p,'PRD-S08');
 const cleanPreview=worldCatalogPricingPanel(s,p,false).includes('初期見積（試算）')&&JSON.stringify(s)===preview;
 const forecast=estimate.capacity===8&&estimate.costQuantity===12&&estimate.price===worldCatalogDesiredPrice(
   3*(estimate.payroll+estimate.depreciation+estimate.research),12,500)&&estimate.depreciation>0&&estimate.payroll>0&&estimate.research>0;
 const noSupply=structuredClone(s);noSupply.worldExpansion.powerAllocations[plant.id].usedKwh=18;
 const noQuote=worldMeteredPriceReference(noSupply,company(p.id,noSupply),'PRD-S08')===null;
 const a=worldRequestMedicalService(s,client.id,clinic.id,source.id,3),b=worldRequestMedicalService(s,client.id,clinic.id,source.id,2);
 const noCharge=acc(client,'cash')===before&&acc(p,'cash')===seller&&power.usedKwh===used;
 let denied=false;try{worldPerformMedicalService(s,p.id,a.id,1)}catch(e){denied=true;}
 const call=worldPlaceTelephoneCall(s,client.id,exchange.id,source.id,'P-INDEPENDENT-YOK');
 worldFinishIndependentMedicalServices(s,[]);
 const fee=5*worldMedicalFee(s)+worldTelephoneFee(s),receipts=s.worldExpansion.medicalTreatments;
 const actual=a.status==='COMPLETE'&&b.status==='COMPLETE'&&receipts.length===2&&receipts[0].requestId===a.id&&receipts[1].requestId===b.id;
 const cash=acc(client,'cash')===before-fee&&acc(p,'cash')===seller+fee&&-acc(p,'serviceRevenue')===fee;
 const metered=power.usedKwh===used+6&&call.powerUseAt===used&&receipts[0].powerUseAt===used+1&&receipts[1].powerUseAt===used+4;
 const snap=JSON.stringify(s);worldFinishIndependentMedicalServices(s,[]);const replay=snap===JSON.stringify(s);
 const restored=parsePayload(savePayload(s)),save=!check(restored).length&&!consolidate(restored).errors.length;
 const market=worldServiceActivity(s,'PRD-S08').reduce((n,x)=>n+x.quantity,0)===5&&worldServiceActivity(s,'PRD-S10').length===1;
 const locked=JSON.stringify(p.meteredLaunchPrices['PRD-S08'])===JSON.stringify(estimate)&&p.meteredLaunchPrices['PRD-S10'].costQuantity===15;
 const frozenCopy=structuredClone(restored),fp=company(p.id,frozenCopy);fp.rnd.budgetBase*=2;
 const launchFrozen=worldMeteredPriceReference(frozenCopy,fp,'PRD-S08').price===estimate.price&&worldMeteredTariffPanel(frozenCopy,fp).includes('初期見積（固定）');
 fp.meteredLaunchPrices['PRD-S10'].costQuantity++;
 let launchTamper=false;try{worldValidateCatalogDesiredPrices(frozenCopy)}catch(e){launchTamper=true;}
 delete fp.meteredLaunchPrices;worldValidateCatalogDesiredPrices(frozenCopy);
 const oldCompatible=worldMeteredPriceReference(frozenCopy,fp,'PRD-S08').price>estimate.price;
 const pcopy=company(p.id,restored);pcopy.auto=false;const noManual=worldIndependentMeteredFeeAllowed(restored,pcopy,'PRD-S10',worldTelephoneFee(restored),restored.worldExpansion.powerAllocations[plant.id],1)===false;
 const expensive=structuredClone(s),ep=company(p.id,expensive),budget=expensive.worldExpansion.powerAllocations[plant.id],receipt=expensive.worldExpansion.energyReceipts.find(t=>t.id===budget.receiptId);receipt.fuelBookCost=1000000;
 const costGate=!worldIndependentMeteredFeeAllowed(expensive,ep,'PRD-S10',worldTelephoneFee(expensive),budget,1);
 const fake={...power,source:'TEST_FIXTURE'},noFake=!worldIndependentMeteredFeeAllowed(s,p,'PRD-S10',worldTelephoneFee(s),fake,1);
 // Close the price observation period with different unit usage and tariff weights.
 post(p,{labor:9000},{cash:9000},'営業人件費','operating',s);
 s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);
 const history=JSON.stringify(p.journals),startCash=acc(p,'cash');
 worldRefreshCatalogDesiredPrices(s);
 const record=p.catalogOperatingPrices,med=record.rows['PRD-S08'],tel=record.rows['PRD-S10'];
 const shares=phase7LiquidationApportion(9120,[5*worldMedicalFee(s),worldTelephoneFee(s)]);
 const replaced=worldMeteredPriceReference(s,p,'PRD-S08').price===med.price&&worldMeteredTariffPanel(s,p).includes('前四半期の営業原価');
 window.qaLaunch={cleanPreview,forecast,noQuote,locked,launchFrozen,launchTamper,oldCompatible,replaced};
 const unitCosts=med.directOperatingCost===50&&tel.directOperatingCost===10;
 const conserved=record.overhead===9180&&record.directOperatingCost===60&&med.cost===50+shares[0]&&tel.cost===10+shares[1]&&med.cost+tel.cost===9180;
 const prices=[['PRD-S08',med],['PRD-S10',tel]].every(([id,r])=>worldCurrentServiceDesiredPrice(s,p,id).costValue===r.cost
  &&worldCatalogAutonomousDesiredPrice(s,p,id)===Math.ceil(r.cost*1.05/r.quantity));
 const readOnly=JSON.stringify(p.journals)===history&&startCash===acc(p,'cash')&&call.fee===worldTelephoneFee(s)&&a.unitFee===worldMedicalFee(s);
 const roundTrip=parsePayload(savePayload(s)),copy=company(p.id,roundTrip);
 const persisted=!check(roundTrip).length&&JSON.stringify(copy.catalogOperatingPrices)===JSON.stringify(record);
 // Swap the measured costs and repair the arithmetic. Receipt matching must still reject the forgery.
 const forged=copy.catalogOperatingPrices;
 for(const [id,delta] of [['PRD-S08',-1],['PRD-S10',1]]){
  const row=forged.rows[id];row.directOperatingCost+=delta;row.cost+=delta;
  row.price=worldCatalogDesiredPrice(row.cost,row.quantity,forged.marginBps);
 }
 let rejected=false;try{worldValidateCatalogDesiredPrices(roundTrip)}catch(e){rejected=true;}
 const legacy=structuredClone(s);delete legacy.worldExpansion.medicalTreatments[0].powerCost;
 const legacyPooled=worldQuarterCatalogOperatingCosts(legacy).get(p.id).rows['PRD-S08'].directOperatingCost===0;
 const original=JSON.stringify(record);s.month=5;s.monthCommitted++;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const frozen=original===JSON.stringify(p.catalogOperatingPrices);
 window.qaMetered={unitCosts,conserved,prices,readOnly,persisted,rejected,legacyPooled,frozen};
 return {independent,noCharge,denied,actual,cash,metered,replay,save,market,noManual,costGate,noFake};
}""")
        assert len(independent_metered)==12 and all(independent_metered.values()),independent_metered
        launch=page.evaluate("window.qaLaunch")
        assert len(launch)==8 and all(launch.values()),launch
        print("PASS metered launch forecast, tariff comparison, freeze and transition: 8/8",flush=True)
        metered_costs=page.evaluate("window.qaMetered")
        assert len(metered_costs)==8 and all(metered_costs.values()),metered_costs
        print("PASS direct service power, residual allocation, price freeze, save, tamper and legacy: 8/8",flush=True)
        print("PASS independent medical and telephone actual meter, FIFO, cash and cost gate: 12/12",flush=True)
        final=page.evaluate("""async () => {
          const id=window.medicalFixture.clinicId,providerId=window.medicalFixture.providerId;
          await runMonth();
          const clinic=S.worldExpansion.medicalClinics[id],report=consolidate(S);
          const spot=accountingFxReview(S,S.playerId,report);
          const depreciated=clinic.accumulatedDepreciation>0&&!report.errors.length
            &&report.cf.reconciled&&spot.periodPL.internalSalesEliminated>=window.medicalFixture.total;
          worldRetireDomesticAsset(S,providerId,'medical',id);
          const closed=clinic.retiredAt===ym(S.year,S.month)
            &&!check(parsePayload(savePayload(S))).length;
          return {depreciated,closed,diagnostics:{
            monthCommitted:S.monthCommitted,month:ym(S.year,S.month),
            depreciation:clinic.accumulatedDepreciation,
            lastDepreciatedAt:clinic.lastDepreciatedAt,
            errors:report.errors,cfReconciled:report.cf.reconciled,
            cf:report.cf,periodPL:spot.periodPL,
            expectedInternalSales:window.medicalFixture.total
          }};
        }""")
        assert final["depreciated"] and final["closed"], final
        reserved_service=page.evaluate("""() => {
 function inspectService(s,id){
 const records=worldServiceActivity(s,id),dates=records.map(r=>r.month);
 if(!records.length)return false;
 const min=Math.min(...dates),max=Math.max(...dates),before=JSON.stringify(s);
 const a=worldPhase3ServiceMarketIndex(s,max,min),all=[...a.rows.entries()].filter(([k])=>k.endsWith('|'+id)),users=[...a.usage.entries()].filter(([k])=>k.endsWith('|'+id)),external=[...a.external.entries()].filter(([k])=>k.endsWith('|'+id)),fees=[...a.fees.entries()].filter(([k])=>k.endsWith('|'+id));
 const sum=xs=>xs.reduce((n,[,r])=>n+r.quantity,0),known=x=>s.firms.some(f=>f.id===x);
 const expectedProvider=records.filter(r=>known(r.providerId)).reduce((n,r)=>n+r.quantity,0),expectedUsers=records.filter(r=>known(r.customerId)).reduce((n,r)=>n+r.quantity,0),expectedExternal=records.filter(r=>r.providerId===null&&known(r.customerId)).reduce((n,r)=>n+r.quantity,0);
 const priceExcluded=['PRD-S01','PRD-S02','PRD-S03','PRD-S05','PRD-S06','PRD-S09','PRD-S15'].includes(id);
 return sum(all)===expectedProvider&&sum(users)===expectedUsers&&sum(external)===expectedExternal
  &&(priceExcluded?fees.length===0:fees.every(([,r])=>r.feeUnitPrice===Math.round(r.amount/r.quantity)&&r.amount>0))
  &&JSON.stringify(s)===before&&[...worldPhase3ServiceMarketIndex(s,min-1,min-1).rows.keys()].every(k=>!k.endsWith('|'+id));
}
 const result=[],kind='medical';
 for(const boundary of [-1,0,1,2]){
  S=newWorldGame({country:'JP',name:'Reserved service cash'});VIEW_FIRM=S.playerId;const parent=current(),source=parent.plants[0];
  const capital=60000000,payer=S.seq;
  if(kind==='telephone'){parent.plants.push({...structuredClone(source),id:'P-TEL-YOK',name:'横浜支店',siteId:'JP-YOK'});syncPlant(parent);}
  post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',S);
  const provider=initFirm(S,{name:'検証法人',country:'JP',industry:'service',seedBase:600000,publicOwnership:false});
  provider.owners=[{id:parent.id,econ:1,vote:1}];registerEquityLink(S,{parentId:parent.id,childId:provider.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:payer,childJournal:provider.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(provider,'cash'),'JP')});
  parent.staff.sales=Math.max(2,parent.staff.sales);provider.staff.sales=Math.max(2,provider.staff.sales);
  provider.research.tree.done=[...new Set([...provider.research.tree.done,'electronics-1','energy-1','production-1'])];
  const plant=provider.plants[0];S.year=kind==='telephone'?1985:1950;S.month=kind==='telephone'?4:1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
  for(const [id,q,v] of [[kind==='telephone'?'PRD-E23':'PRD-E27',1,1400],['PRD-E04',1,600],['PRD-R04',2,180]]){post(provider,{materials:v},{cash:v},'検証用有償現物','operating',S);provider.stock[id]={q,v};}
  worldInstallGenerator(S,provider.id,plant.id);worldGeneratePower(S,provider.id,plant.id,2);
  let service,req,fee,execute;
  if(kind==='telephone'){service=worldInstallTelephone(S,provider.id,plant.id);fee=worldTelephoneFee(S);execute=()=>worldPlaceTelephoneCall(S,parent.id,service.id,source.id,'P-TEL-YOK');}
  else{service=worldInstallMedicalClinic(S,provider.id,plant.id,2);req=worldRequestMedicalService(S,parent.id,service.id,source.id,3);fee=2*worldMedicalFee(S);execute=()=>worldPerformMedicalService(S,provider.id,req.id,2);}
  const target=S.firms.find(t=>t.id!==parent.id&&t.id!==provider.id&&t.country===parent.country),q=maQuote(S,parent,target,1,1),reserved=localFromBase(q.total,parent.country,S),available=boundary===-1?0:boundary===0?fee-1:fee*boundary;
  const spend=acc(parent,'cash')-reserved-available;if(spend<0)throw Error('fixture cash');post(parent,{otherExpense:spend},{cash:spend},'検証用資金制限','operating',S);phase7ProposeMA(S,parent.id,target.id,1,1);
  const before=JSON.stringify(S),cash=acc(parent,'cash'),pCash=acc(provider,'cash'),budget=S.worldExpansion.powerAllocations[plant.id],used=budget.usedKwh,reserve=JSON.stringify(S.worldExpansion.maReservations);
  let error=null;try{execute()}catch(e){error=e.message}
  const expected=available>=fee,units=kind==='telephone'?1:2,receipts=kind==='telephone'?S.worldExpansion.telephoneCalls:S.worldExpansion.medicalTreatments;
  const checks={refusal:expected?!error:!!error,unchanged:expected||before===JSON.stringify(S),power:budget.usedKwh===used+(expected?units:0),cash:cash-acc(parent,'cash')===(expected?fee:0)&&acc(provider,'cash')-pCash===(expected?fee:0),receipt:(receipts?.length??0)===(expected?1:0),reserve:reserve===JSON.stringify(S.worldExpansion.maReservations),request:kind==='telephone'||req.performedQuantity===(expected?2:0),accounting:!check(S).length&&!consolidate(S).errors.length};
  let restored=false;try{const saved=parsePayload(savePayload(S));restored=!check(saved).length&&JSON.stringify(saved.worldExpansion.maReservations)===reserve&&saved.worldExpansion.powerAllocations[plant.id].usedKwh===budget.usedKwh}catch{}checks.restored=restored;checks.market=expected?inspectService(S,'PRD-S08')&&worldPhase3ServiceMarketIndex(S,ym(S.year,S.month)).fees.get('JP|PRD-S08')?.quantity===units:!worldServiceActivity(S,'PRD-S08').length;
  result.push({kind,boundary,fee,error,checks});
 }
 return result;
}""")
        assert len(reserved_service)==4 and all(all(row["checks"].values()) for row in reserved_service),reserved_service
        print("PASS medical: 4 reserved cash boundaries, power metering, atomic refusal and JSON restore")
        fixed_medical=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Fixed medical upkeep'}),parent=company(s.playerId,s);
 const capital=60000000,payer=s.seq;
 post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',s);
 const f=initFirm(s,{name:'Medical operator',country:'JP',industry:'service',seedBase:600000,publicOwnership:false});
 f.owners=[{id:parent.id,econ:1,vote:1}];
 registerEquityLink(s,{parentId:parent.id,childId:f.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:payer,childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP')});
 const a=f.plants[0];a.siteId='JP-TOK';a.condition=100;
 const b={...structuredClone(a),id:'P-MED-UPKEEP',name:'Second clinic',siteId:'JP-TOK'};
 f.plants.push(b);syncPlant(f);f.staff.sales=Math.max(4,f.staff.sales);
 f.research.tree.done=[...new Set([...f.research.tree.done,'production-1','electronics-1'])];
 s.year=1950;s.month=1;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 post(f,{materials:2800},{cash:2800},'医療検証の有償現物','operating',s);f.stock['PRD-E27']={q:2,v:2800};
 const x=worldInstallMedicalClinic(s,f.id,a.id,1),y=worldInstallMedicalClinic(s,f.id,b.id,2);y.condition=25;
 const expected=localFromBase(WORLD_MEDICAL_PROFILE.patientsPerDevice,'JP',s);
 const charges=(asset,m)=>f.journals.filter(j=>j.when===m&&j.text==='医療インフラの固定維持費 '+asset.id);
 const m=ym(s.year,s.month),before=acc(f,'maintenance'),cash=acc(f,'cash');
 worldDepreciateInfrastructure(s);
 const fixed=expected>0&&acc(f,'maintenance')-before===2*expected&&cash-acc(f,'cash')===2*expected;
 const booked=[x,y].every(t=>charges(t,m).length===1&&journalAccountFlow(charges(t,m)[0],'maintenance')===expected);
 const idle=worldMedicalOpenSlots(s,x)===0&&worldMedicalOpenSlots(s,y)===0&&(s.worldExpansion.medicalTreatments?.length??0)===0&&acc(f,'serviceRevenue')===0;
 const once=JSON.stringify(s);worldDepreciateInfrastructure(s);const idempotent=once===JSON.stringify(s);
 const restore=!check(parsePayload(savePayload(s))).length&&!consolidate(s).errors.length;
 worldRetireDomesticAsset(s,f.id,'medical',y.id);
 s.month++;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);worldDepreciateInfrastructure(s);
 const next=ym(s.year,s.month),retired=charges(y,next).length===0&&charges(x,next).length===1;
 const finalClean=!check(s).length&&!consolidate(s).errors.length&&!check(parsePayload(savePayload(s))).length;
 return {fixed,booked,idle,idempotent,restore,retired,finalClean};
}""")
        assert len(fixed_medical)==7 and all(fixed_medical.values()),fixed_medical
        print("PASS medical fixed infrastructure upkeep: 7/7")
        assert not errors,errors
        browser.close()
    print("PASS Phase 2-M S08 E27, real worker allocation, delivery-only revenue, capacity, "
          "journals, consolidation, tamper rejection, save and retirement")

if __name__=="__main__":
    main()
