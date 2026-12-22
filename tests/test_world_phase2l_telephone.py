"""A documented telephone corridor uses an owned exchange and paid fuel power."""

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
        page.evaluate("""async () => {
          S=newWorldGame({country:'JP',name:'Telephone corridor'});
          VIEW_FIRM=S.playerId;PAGE='facilityProduction';
          requestOperationSaveV037=()=>true;
          saveAuto=async()=>true;
          let parent=company(S.playerId),source=parent.plants[0];
          const capital=60000000,payer=S.seq;
          parent.plants.push({...structuredClone(source),id:'P-TEL-YOK',name:'横浜支店',siteId:'JP-YOK'});
          syncPlant(parent);
          post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',S);
          let provider=initFirm(S,{name:'有線電話テスト法人',country:'JP',industry:'service',
            seedBase:600000,publicOwnership:false});
          provider.owners=[{id:parent.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:parent.id,childId:provider.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:payer,childJournal:provider.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(provider,'cash'),'JP')});
          parent.staff.sales=Math.max(2,parent.staff.sales);
          provider.staff.sales=Math.max(2,provider.staff.sales);
          let plant=provider.plants[0];
          provider.research.tree.done=[...new Set([...provider.research.tree.done,'electronics-1','energy-1'])];
          function date(year,month){
            S.year=year;S.month=month;S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          }
          function rejects(action,part){
            try{action();return false;}catch(e){return e.message.includes(part);}
          }
          for(const [id,q,v] of [['PRD-E23',1,1400],['PRD-E04',1,600],['PRD-R04',2,180]]){
            post(provider,{materials:v},{cash:v},'通信検証の有償現物','operating',S);
            provider.stock[id]={q,v};
          }
          date(1985,3);
          const historical=rejects(()=>worldInstallTelephone(S,provider.id,plant.id),'取扱年代');
          await runMonth();
          if(S.month!==4)throw Error('fixture failed to close the prior month');
          parent=company(S.playerId);source=parent.plants[0];
          provider=company(provider.id);plant=provider.plants[0];
          PAGE='facilityProduction';
          const oldPpe=acc(provider,'ppe'),exchange=worldInstallTelephone(S,provider.id,plant.id);
          const realEquipment=!provider.stock['PRD-E23'].q&&acc(provider,'ppe')===oldPpe+1400;
          const prepare=()=>worldPlaceTelephoneCall(S,parent.id,exchange.id,source.id,'P-TEL-YOK');
          const needsPower=rejects(prepare,'実電力')&&!acc(provider,'serviceRevenue');
          worldInstallGenerator(S,provider.id,plant.id);
          const generation=worldGeneratePower(S,provider.id,plant.id,2);
          const balances={providerCash:acc(provider,'cash'),clientCash:acc(parent,'cash'),materials:acc(provider,'materials')};
          window.phoneFixture={providerId:provider.id,exchangeId:exchange.id,balances,historical,realEquipment,needsPower,
            powerId:generation.id,plantId:plant.id};
          render();
        }""")
        page.locator("#world-domestic > summary").click()
        page.locator('form[data-world-domestic="phone-call"]').get_by_role("button", name="業務電話をつなぐ").click()
        results = page.evaluate("""async () => {
          const f=window.phoneFixture,parent=company(S.playerId),provider=company(f.providerId);
          const w=S.worldExpansion,first=w.telephoneCalls[0],budget=w.powerAllocations[f.plantId];
          const fee=first.fee&&first.fee===worldTelephoneFee(S);
          const uiDelivered=first.powerReceiptId===f.powerId&&first.powerUseAt===0&&budget.usedKwh===1
            &&acc(parent,'cash')===f.balances.clientCash-first.fee
            &&acc(provider,'cash')===f.balances.providerCash+first.fee
            &&acc(provider,'materials')===f.balances.materials&&budget.expensedFuelCost===10;
          const buy=()=>worldPlaceTelephoneCall(S,parent.id,f.exchangeId,parent.plants[0].id,'P-TEL-YOK');
          for(let i=1;i<10;i++)buy();
          let capacity=false;
          try{buy();}catch(e){capacity=e.message.includes('通話枠');}
          const feeTotal=first.fee*10;
          const earned=acc(provider,'serviceRevenue')===-feeTotal&&worldServiceActivity(S,'PRD-S10').length===10
            &&budget.usedKwh===10&&budget.expensedFuelCost===100;
          const saved=parsePayload(savePayload(S));
          // Real service receipts above; shift a clone's observation date to
          // the next quarter to test the pure reporting boundary, not a close.
          const nextQuarter=structuredClone(saved),period=Math.floor(ym(saved.year,saved.month)/3)*3+3;
          nextQuarter.year=Math.floor(period/12);nextQuarter.month=period%12+1;nextQuarter.monthCommitted=period-1;
          const reportBefore=JSON.stringify(nextQuarter),prices=worldMeteredServiceQuarterPrices(nextQuarter);
          const priceRow=prices.providers.get(prices.key(provider.id,'PRD-S10'));
          const marketRow=prices.rows.get(prices.key('JP','PRD-S10'));
          const policyState=structuredClone(nextQuarter),policyProvider=company(provider.id,policyState);
          policyProvider.catalogMarkupHistory=[{fromQuarter:period,bps:2000}];
          const policyPrices=worldMeteredServiceQuarterPrices(policyState);
          const policyRow=policyPrices.providers.get(policyPrices.key(provider.id,'PRD-S10'));
          const policyNext=structuredClone(policyState);
          company(provider.id,policyNext).catalogMarkupHistory.push({fromQuarter:period+3,bps:5000});
          const frozen=worldMeteredServiceQuarterPrices(policyNext).providers.get(policyPrices.key(provider.id,'PRD-S10'));
          const policyOk=policyRow.policyQuarter===period&&policyRow.policyMarkupBps===2000&&policyRow.policyMeteredReference===12
            &&policyRow.meteredCostReference===11&&frozen.policyMeteredReference===12
            &&worldCatalogPricingPanel(policyState,policyProvider,true).includes('サービスの前四半期実電力原価');
          const servicePrice=policyOk&&!!priceRow&&priceRow.quantity===10&&priceRow.cost===100
            &&priceRow.feeUnitPrice===first.fee&&priceRow.meteredCostReference===11
            &&marketRow.fee===priceRow.fee&&marketRow.from===period-3&&marketRow.to===period-1
            &&!worldMeteredServiceQuarterPrices(saved).providers.has(prices.key(provider.id,'PRD-S10'))
            &&JSON.stringify(nextQuarter)===reportBefore;
          const bad=structuredClone(saved);bad.worldExpansion.telephoneCalls[1].powerUseAt=0;
          let rejectsReplay=false;
          try{worldValidateTelephoneCalls(bad);}catch(e){rejectsReplay=e.message.includes('実電力');}
          const group=consolidate(saved);
          const linked=!check(saved).length&&!group.errors.length&&group.adjustments.internalSales===feeTotal;
          await runMonth();
          const closed=consolidate(S),spot=accountingFxReview(S,S.playerId,closed);
          const monthly=S.month===5&&closed.cf.reconciled&&!closed.errors.length
            &&closed.cf.internalCashLegs>=10&&spot.periodPL.internalSalesEliminated>=feeTotal;
          const live=S.worldExpansion.telephoneExchanges[f.exchangeId];
          const depreciation=live.accumulatedDepreciation>0;
          worldRetireDomesticAsset(S,f.providerId,'telephone',f.exchangeId);
          const retirement=live.retiredAt===ym(S.year,S.month)&&!check(parsePayload(savePayload(S))).length;
          return {historical:f.historical,realEquipment:f.realEquipment,needsPower:f.needsPower,fee,uiDelivered,
            capacity,earned,linked,rejectsReplay,monthly,depreciation,retirement,servicePrice};
        }""")
        assert all(results.values()), results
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
 const result=[],kind='telephone';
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
  let restored=false;try{const saved=parsePayload(savePayload(S));restored=!check(saved).length&&JSON.stringify(saved.worldExpansion.maReservations)===reserve&&saved.worldExpansion.powerAllocations[plant.id].usedKwh===budget.usedKwh}catch{}checks.restored=restored;checks.market=expected?inspectService(S,'PRD-S10')&&worldPhase3ServiceMarketIndex(S,ym(S.year,S.month)).fees.get('JP|PRD-S10')?.quantity===units:!worldServiceActivity(S,'PRD-S10').length;
  result.push({kind,boundary,fee,error,checks});
 }
 return result;
}""")
        assert len(reserved_service)==4 and all(all(row["checks"].values()) for row in reserved_service),reserved_service
        print("PASS telephone: 4 reserved cash boundaries, power metering, atomic refusal and JSON restore")
        fixed_upkeep=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Fixed communications upkeep'}),parent=company(s.playerId,s);
 const capital=60000000,payer=s.seq;
 post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',s);
 const f=initFirm(s,{name:'Fixed telephone operator',country:'JP',industry:'service',seedBase:600000,publicOwnership:false});
 f.owners=[{id:parent.id,econ:1,vote:1}];
 registerEquityLink(s,{parentId:parent.id,childId:f.id,ratio:1,kind:'foundation',
  considerationLocal:capital,buyerJournal:payer,childJournal:f.journals.find(j=>j.text==='創業資本').id,
  bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP')});
 const a=f.plants[0];a.siteId='JP-TOK';a.condition=100;
 const b={...structuredClone(a),id:'P-TEL-UPKEEP',name:'Second exchange',siteId:'JP-TOK'};
 f.plants.push(b);syncPlant(f);
 f.research.tree.done=[...new Set([...f.research.tree.done,'electronics-1','energy-1'])];
 s.year=1985;s.month=4;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 post(f,{materials:2800},{cash:2800},'通信検証の有償現物','operating',s);f.stock['PRD-E23']={q:2,v:2800};
 const x=worldInstallTelephone(s,f.id,a.id),y=worldInstallTelephone(s,f.id,b.id);
 y.condition=25;
 const expected=localFromBase(WORLD_TELEPHONE_PROFILE.callsPerMonth,'JP',s);
 const charges=(asset,m)=>f.journals.filter(j=>j.when===m&&j.text==='通信インフラの固定維持費 '+asset.id);
 const m=ym(s.year,s.month),before=acc(f,'maintenance');worldDepreciateInfrastructure(s);
 const nominal=expected>0&&worldTelephoneInfrastructureMaintenance(s,x,f)===expected&&worldTelephoneInfrastructureMaintenance(s,y,f)===expected;
 const fixed=acc(f,'maintenance')-before===2*expected&&(s.worldExpansion.telephoneCalls?.length??0)===0;
 const booked=[x,y].every(t=>charges(t,m).length===1&&journalAccountFlow(charges(t,m)[0],'maintenance')===expected);
 const once=JSON.stringify(s);worldDepreciateInfrastructure(s);const idempotent=once===JSON.stringify(s);
 const restore=!check(parsePayload(savePayload(s))).length&&!consolidate(s).errors.length;
 worldRetireDomesticAsset(s,f.id,'telephone',y.id);
 s.month++;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);worldDepreciateInfrastructure(s);
 const next=ym(s.year,s.month),retired=charges(y,next).length===0&&charges(x,next).length===1;
 const finalClean=!check(s).length&&!consolidate(s).errors.length&&!check(parsePayload(savePayload(s))).length;
 return {nominal,fixed,booked,idempotent,restore,retired,finalClean};
}""")
        assert len(fixed_upkeep)==7 and all(fixed_upkeep.values()),fixed_upkeep
        print("PASS telephone fixed infrastructure upkeep: 7/7")
        assert not errors, errors
        browser.close()
    print("PASS Phase 2-L telephone exchange, real kWh/capacity, billed delivery, depreciation, consolidation and save")


if __name__ == "__main__":
    main()
