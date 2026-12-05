"""Services prove delivery, paid custody, real agency sales, training and joint development."""

import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def verify_cross_border_training(page):
    result = page.evaluate("""() => {
      const s = newWorldGame({country:'JP',name:'越境技能教育'});
      const learner = company(s.playerId,s);
      const trainer = initFirm(s,{name:'Training provider',country:'US',industry:'service',seedBase:600000});
      trainer.auto = true;
      trainer.staff.research = 1;
      learner.staff.designEngineers = 4;
      const engineering = learner.partOperations.engineering;
      engineering.policy.trainingBase = 200000;
      engineering.policy.trainingProviderId = trainer.id;
      const payable = localFromBase(engineering.policy.trainingBase,learner.country,s);
      const received = Math.round(payable*s.world.JP.fx/s.world.US.fx);
      const learnerCash = acc(learner,'cash'), trainerCash = acc(trainer,'cash');
      if (!worldEngineeringTrainingProvider(s,learner,trainer) || received === payable)
        throw Error('Cross-border fixture is unavailable');

      const restricted = structuredClone(s);
      restricted.year = 1941;
      restricted.month = 8;
      const blockedLearner = company(learner.id,restricted), blockedTrainer = company(trainer.id,restricted);
      processEngineering(restricted,blockedLearner);
      const restrictions = acc(blockedLearner,'cash') === learnerCash && acc(blockedTrainer,'cash') === trainerCash
        && !restricted.worldExpansion.trainingServiceReceipts.length;

      const overCapacity = structuredClone(s);
      company(learner.id,overCapacity).staff.designEngineers = 5;
      processEngineering(overCapacity,company(learner.id,overCapacity));
      const capacity = !overCapacity.worldExpansion.trainingServiceReceipts.length;
      processEngineering(s,learner);
      processEngineering(s,learner);
      const receipts = s.worldExpansion.trainingServiceReceipts;
      const receipt = receipts[0];
      if (!receipt) throw Error('Actual training receipt absent');
      const activity = worldServiceActivity(s,'PRD-S09')[0];
      const macro = worldMacroInputs(s), base = Math.round(payable*s.world.JP.fx);
      const pair = worldTrainingCashPairs(s)[0];
      const restored = parsePayload(savePayload(s));
      const changed = structuredClone(restored);
      changed.worldExpansion.trainingServiceReceipts[0].payerFx *= 2;
      let tamper = false;
      try {worldValidateTrainingServices(changed);} catch (e) {tamper = e.message.includes('通貨換算');}
      return {restrictions,capacity,tamper,
        settlement: receipts.length === 1 && receipt.amount === payable && receipt.providerAmount === received
          && learnerCash-acc(learner,'cash') === payable && acc(trainer,'cash')-trainerCash === received
          && engineering.policy.skill > receipt.before,
        activity: activity.amount === received && activity.quantity === 4 && activity.journal === receipt.providerJournal,
        cashPair: pair.fromCash === received && pair.toCash === -payable,
        macro: macro.JP.serviceImports === base && macro.US.serviceExports === base,
        restored: !check(restored).length && !consolidate(restored).errors.length
          && restored.worldExpansion.trainingServiceReceipts[0].providerAmount === received};
    }""")
    assert all(result.values()), result
    print("PASS cross-border engineering training: 8 checks for capacity, historical restrictions, settlement, reporting, restoration and tamper rejection")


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
        verify_cross_border_training(page)
        reservation_cases = page.evaluate("""() => {
          const results=[];
          for(const available of [0,119,120,121]){
          S=newWorldGame({country:'JP',name:'Phase 2-L services'});
          const parent=company(S.playerId);
          function subsidiary(name,industry='auto'){
            const capital=60000000,payer=S.seq;
            post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',S);
            const f=initFirm(S,{name,country:'JP',industry,seedBase:600000,publicOwnership:false});
            f.owners=[{id:parent.id,econ:1,vote:1}];
            registerEquityLink(S,{parentId:parent.id,childId:f.id,ratio:1,kind:'foundation',
              considerationLocal:capital,buyerJournal:payer,
              childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'JP'),
              cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP')});
            return f;
          }
          const warehouseFirm=subsidiary('Warehouse'),agent=subsidiary('Agent','sales'),insurer=subsidiary('Insurer','service');
          const origin=parent.plants[0],destination=warehouseFirm.plants[0];
          destination.siteId='JP-YOK';
          const coLocated={...structuredClone(origin),id:'P-WORLD-SVC',siteId:'JP-YOK',name:'同拠点の荷主工場'};
          parent.plants.push(coLocated);syncPlant(parent);
          function date(month){
            S.year=1970;S.month=month;S.monthCommitted=ym(1970,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          }
          date(1);
          const put=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物仕入','operating',S);
            f.stock[id]={q,v};
          };
          for(const f of [parent,warehouseFirm]){
            if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
          }
          put(parent,'PRD-E16',1,1200);put(parent,'PRD-E17',1,300);
          put(parent,'PRD-R04',8,40);put(parent,'PRD-R19',10,100);
          put(warehouseFirm,'PRD-E20',1,120);
          const route=worldRegisterDomesticRoute(S,parent.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          const depot=worldInstallDomesticWarehouse(S,warehouseFirm.id,destination.id,'JP-YOKOHAMA-SHINKO');
          if(available===0){
            // Use a separate real game state: the full-lot basis must not
            // be recomputed via an unsafe multiplication, even when both
            // the quantity and book value are safe integers.
            for(const [qty,value,take] of [[3,4503599627370493,3],[5,4503599627370494,5],[3,4503599627370494,2],[5,4503599627370496,2],[3,100,3],[3,100,1]]){
              const trial=structuredClone(S),f=company(parent.id,trial),st=f.stock['PRD-R19'];
              const oldCost=consume(f,'PRD-R19',st.q);
              post(f,{cogs:oldCost},{materials:oldCost},'検証用の在庫払出','operating',trial);
              post(f,{cash:value},{capital:value},'検証用の境界資本','financing',trial);
              post(f,{materials:value},{cash:value},'検証用の境界現物仕入','operating',trial);
              f.stock['PRD-R19']={q:qty,v:value};
              const materials=acc(f,'materials'),stored=acc(f,'worldStoredStock');
              const expected=Number((2n*BigInt(value)*BigInt(take)+BigInt(qty))/(2n*BigInt(qty)));
              const r=worldStartStorageService(trial,f.id,coLocated.id,depot.id,'PRD-R19',take,2,12);
              const lot=f.stock['PRD-R19'];
              if(r.cost!==expected||lot.q!==qty-take||lot.v!==value-expected
                ||acc(f,'materials')!==materials-expected||acc(f,'worldStoredStock')!==stored+expected)
                throw Error('倉庫全量預託の原価・数量・帳簿不一致 '+JSON.stringify({qty,value,take,r,lot}));
              worldValidateStorageServices(trial,new Map());
            }
          }
          depot.condition=50;
          let blocksDamagedStorage=false;
          try{worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,12);}
          catch(e){blocksDamagedStorage=e.message.includes('余力');}
          depot.condition=100;
          // A separate decision fixture must not alter the real group contract.
          const independentTrial=structuredClone(S),independentWarehouse=company(warehouseFirm.id,independentTrial);
          independentWarehouse.owners=[{id:'PUBLIC',econ:1,vote:1}];
          independentWarehouse.auto=true;
          independentWarehouse.distress.stage=2;
          const beforeRefusal=JSON.stringify(independentTrial);
          let refusal=false;try{worldStartStorageService(independentTrial,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,10000000);}catch(e){refusal=true;}
          if(!refusal||JSON.stringify(independentTrial)!==beforeRefusal)throw Error('independent warehouse distress refusal must be atomic');
          independentWarehouse.distress.stage=0;
          independentWarehouse.staff.production=1;
          const acceptedStorage=worldStartStorageService(independentTrial,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,10000000);
          if(acceptedStorage.acceptance?.mode!=='AI'||acceptedStorage.acceptance.minimumFee>acceptedStorage.unitFee)
            throw Error('independent warehouse acceptance evidence missing');
          worldValidateStorageServices(independentTrial,new Map());
          const badAcceptance=structuredClone(independentTrial);badAcceptance.worldExpansion.storageServices.at(-1).acceptance.minimumFee++;
          let rejectedAcceptance=false;try{worldValidateStorageServices(badAcceptance,new Map());}catch(e){rejectedAcceptance=true;}
          if(!rejectedAcceptance)throw Error('independent warehouse acceptance tampering');
          const storage=worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,12);

            date(3);
            const target=S.firms.find(f=>f.id!==parent.id&&f.country===parent.country&&!f.owners.some(o=>o.id===parent.id));
            const q=maQuote(S,parent,target,1,1),reserved=localFromBase(q.total,parent.country,S);
            const spend=acc(parent,'cash')-reserved-available;
            if(spend<0)throw Error('fixture cash');
            if(spend)post(parent,{otherExpense:spend},{cash:spend},'検証用資金制限','operating',S);
            const reservation=phase7ProposeMA(S,parent.id,target.id,1,1);
            const before=JSON.stringify(S),cash=acc(parent,'cash'),providerCash=acc(warehouseFirm,'cash'),qty=parent.stock['PRD-R19'].q;
            let err=null;try{worldFinishStorageServices(S);}catch(e){err=e.message;}
            const checks=available<120?[!err,JSON.stringify(S)===before,storage.closedAt===null]:
              [!err,storage.closedAt===ym(1970,3),acc(parent,'cash')===cash-120,acc(warehouseFirm,'cash')===providerCash+120,
               parent.stock['PRD-R19'].q===qty+5,acc(parent,'worldStoredStock')===0,phase7ReservedCash(S,parent.id)===reservation.amountLocal];
            const after=JSON.stringify(S);
            worldFinishStorageServices(S);
            checks.push(JSON.stringify(S)===after,!check(S).length,!consolidate(S).errors.length);
            const restored=parsePayload(savePayload(S));
            checks.push(!check(restored).length,!consolidate(restored).errors.length,
              phase7ReservedCash(restored,parent.id)===reservation.amountLocal);
            results.push({available,checks});
          }
          return results;
        }""")
        assert len(reservation_cases) == 4 and all(all(c["checks"]) for c in reservation_cases), reservation_cases
        print("PASS storage full/partial-lot exact book value: 6 real-game full/partial boundaries, receipt and ledger validation")
        print("PASS storage service acquisition cash reservation: 4 boundaries, atomic refusal, settlement, idempotence and restore")
        reserved_cases = page.evaluate("""() => {const results=[];for(const kind of ['client','provider'])for(const boundary of [-1,0,1,2]){
          S=newWorldGame({country:'JP',name:'Phase 2-L services'});
          const parent=company(S.playerId);
          function subsidiary(name,industry='auto'){
            const capital=60000000,payer=S.seq;
            post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',S);
            const f=initFirm(S,{name,country:'JP',industry,seedBase:600000,publicOwnership:false});
            f.owners=[{id:parent.id,econ:1,vote:1}];
            registerEquityLink(S,{parentId:parent.id,childId:f.id,ratio:1,kind:'foundation',
              considerationLocal:capital,buyerJournal:payer,
              childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'JP'),
              cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP')});
            return f;
          }
          const warehouseFirm=subsidiary('Warehouse'),agent=subsidiary('Agent','sales'),insurer=subsidiary('Insurer','service');
          const origin=parent.plants[0],destination=warehouseFirm.plants[0];
          destination.siteId='JP-YOK';
          const coLocated={...structuredClone(origin),id:'P-WORLD-SVC',siteId:'JP-YOK',name:'同拠点の荷主工場'};
          parent.plants.push(coLocated);syncPlant(parent);
          function date(month){
            S.year=1970;S.month=month;S.monthCommitted=ym(1970,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          }
          date(1);
          const put=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物仕入','operating',S);
            f.stock[id]={q,v};
          };
          for(const f of [parent,warehouseFirm]){
            if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
          }
          put(parent,'PRD-E16',1,1200);put(parent,'PRD-E17',1,300);
          put(parent,'PRD-R04',8,40);put(parent,'PRD-R19',10,100);
          put(warehouseFirm,'PRD-E20',1,120);
          const route=worldRegisterDomesticRoute(S,parent.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          const depot=worldInstallDomesticWarehouse(S,warehouseFirm.id,destination.id,'JP-YOKOHAMA-SHINKO');
          depot.condition=50;
          let blocksDamagedStorage=false;
          try{worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,12);}
          catch(e){blocksDamagedStorage=e.message.includes('余力');}
          depot.condition=100;
          const storage=worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,12);
          const hasCustody=parent.stock['PRD-R19'].q===5&&acc(parent,'worldStoredStock')===50
            &&acc(warehouseFirm,'materials')===Object.values(warehouseFirm.stock).reduce((x,t)=>x+t.v,0)
            &&!acc(warehouseFirm,'serviceRevenue')&&worldServiceActivity(S,'PRD-S04').length===0;
          const ship=q=>worldDispatchDomesticShipment(S,route.id,parent.id,origin.id,
            warehouseFirm.id,destination.id,'PRD-R19',q,10);
          let blocksOverfill=false;
          try{ship(4);}catch(e){blocksOverfill=e.message.includes('容量');}
          let blocksHazard=false;
          try{worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R05',1,1,1);}
          catch(e){blocksHazard=e.message.includes('荷種');}

 const cargo=ship(3),actor=kind==='client'?parent:insurer,fee=kind==='client'?3:20;
 const target=S.firms.find(f=>f.id!==actor.id&&f.id!==parent.id&&f.id!==insurer.id&&f.country===actor.country&&f.owners.length===1&&f.owners[0].id==='PUBLIC'),q=maQuote(S,actor,target,1,1),reserved=localFromBase(q.total,actor.country,S),available=boundary===-1?0:boundary===0?fee-1:fee*boundary;
 const spend=acc(actor,'cash')-reserved-available;if(spend<0)throw Error('fixture cash');post(actor,{otherExpense:spend},{cash:spend},'検証用資金制限','operating',S);phase7ProposeMA(S,actor.id,target.id,1,1);
 const before=JSON.stringify(S),cCash=acc(parent,'cash'),pCash=acc(insurer,'cash'),reserve=JSON.stringify(S.worldExpansion.maReservations),expected=available>=fee;
 let error=null,policy;try{policy=worldBuyCargoInsurance(S,parent.id,insurer.id,cargo.id,20,3)}catch(e){error=e.message}
 const checks={refusal:expected?!error:!!error,unchanged:expected||before===JSON.stringify(S),cash:cCash-acc(parent,'cash')===(expected?3:0)&&acc(insurer,'cash')-pCash===(expected?-17:0),escrow:acc(insurer,'worldInsuranceReserve')===(expected?20:0),premium:acc(parent,'worldInsurancePrepaid')===(expected?3:0)&&acc(insurer,'worldInsuranceUnearned')===(expected?-3:0),policy:!!policy===expected,reserve:reserve===JSON.stringify(S.worldExpansion.maReservations),ledger:!check(S).length&&!consolidate(S).errors.length};
 try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length&&JSON.stringify(saved.worldExpansion.maReservations)===reserve}catch{checks.restored=false}
 results.push({kind,boundary,error,checks});
 }return results;}""")
        assert len(reserved_cases) == 8, reserved_cases
        for case in reserved_cases:
            assert all(case["checks"].values()), case
        print("PASS insurance reserved cash boundary: 8/8")
        result = page.evaluate("""() => {
          S=newWorldGame({country:'JP',name:'Phase 2-L services'});
          const parent=company(S.playerId);
          function subsidiary(name,industry='auto'){
            const capital=60000000,payer=S.seq;
            post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',S);
            const f=initFirm(S,{name,country:'JP',industry,seedBase:600000,publicOwnership:false});
            f.owners=[{id:parent.id,econ:1,vote:1}];
            registerEquityLink(S,{parentId:parent.id,childId:f.id,ratio:1,kind:'foundation',
              considerationLocal:capital,buyerJournal:payer,
              childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'JP'),
              cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP')});
            return f;
          }
          const warehouseFirm=subsidiary('Warehouse'),agent=subsidiary('Agent','sales'),insurer=subsidiary('Insurer','service');
          const origin=parent.plants[0],destination=warehouseFirm.plants[0];
          destination.siteId='JP-YOK';
          const coLocated={...structuredClone(origin),id:'P-WORLD-SVC',siteId:'JP-YOK',name:'同拠点の荷主工場'};
          parent.plants.push(coLocated);syncPlant(parent);
          function date(month){
            S.year=1970;S.month=month;S.monthCommitted=ym(1970,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          }
          date(1);
          const put=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物仕入','operating',S);
            f.stock[id]={q,v};
          };
          for(const f of [parent,warehouseFirm]){
            if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
          }
          put(parent,'PRD-E16',1,1200);put(parent,'PRD-E17',1,300);
          put(parent,'PRD-R04',8,40);put(parent,'PRD-R19',10,100);
          put(warehouseFirm,'PRD-E20',1,120);
          const route=worldRegisterDomesticRoute(S,parent.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          const depot=worldInstallDomesticWarehouse(S,warehouseFirm.id,destination.id,'JP-YOKOHAMA-SHINKO');
          depot.condition=50;
          let blocksDamagedStorage=false;
          try{worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,12);}
          catch(e){blocksDamagedStorage=e.message.includes('余力');}
          depot.condition=100;
          const storage=worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R19',5,2,12);
          const hasCustody=parent.stock['PRD-R19'].q===5&&acc(parent,'worldStoredStock')===50
            &&acc(warehouseFirm,'materials')===Object.values(warehouseFirm.stock).reduce((x,t)=>x+t.v,0)
            &&!acc(warehouseFirm,'serviceRevenue')&&worldServiceActivity(S,'PRD-S04').length===0;
          const ship=q=>worldDispatchDomesticShipment(S,route.id,parent.id,origin.id,
            warehouseFirm.id,destination.id,'PRD-R19',q,10);
          let blocksOverfill=false;
          try{ship(4);}catch(e){blocksOverfill=e.message.includes('容量');}
          let blocksHazard=false;
          try{worldStartStorageService(S,parent.id,coLocated.id,depot.id,'PRD-R05',1,1,1);}
          catch(e){blocksHazard=e.message.includes('荷種');}
          const cargo=ship(3),providerCash=acc(insurer,'cash');
          const policy=worldBuyCargoInsurance(S,parent.id,insurer.id,cargo.id,20,3);
          const noEarlyPremium=acc(insurer,'cash')===providerCash+3-20&&acc(insurer,'worldInsuranceReserve')===20
            &&-acc(insurer,'worldInsuranceUnearned')===3&&!acc(insurer,'serviceRevenue')
            &&worldServiceActivity(parsePayload(savePayload(S)),'PRD-S07').length===0;
          const capacity=blocksDamagedStorage&&blocksOverfill&&blocksHazard&&worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===8
            &&worldServiceActivity(S,'PRD-S03').length===0;
          let blockedRetire=false;
          try{worldRetireDomesticAsset(S,warehouseFirm.id,'warehouse',depot.id);}catch{blockedRetire=true;}
          date(2);
          worldReceiveDomesticShipments(S);
          worldFinishStorageServices(S);
          const freight=worldServiceActivity(S,'PRD-S03')[0];
          const noClaim=policy.payout===0&&worldServiceActivity(S,'PRD-S07')[0].amount===3
            &&-acc(insurer,'serviceRevenue')===3&&acc(insurer,'cash')===providerCash+3
            &&!acc(insurer,'worldInsuranceReserve')&&!acc(insurer,'worldInsuranceUnearned');
          const noEarly=blockedRetire&&storage.closedAt===null&&cargo.status==='DELIVERED'
            &&freight?.amount===cargo.freightCost&&!acc(warehouseFirm,'serviceRevenue');
          date(3);
          worldFinishStorageServices(S);
          worldFinishStorageServices(S);
          const paid=worldServiceActivity(S,'PRD-S04');
          const custodySettled=paid.length===1&&paid[0].amount===120&&paid[0].quantity===10
            &&-acc(warehouseFirm,'serviceRevenue')===120
            &&acc(parent,'worldStoredStock')===0&&parent.stock['PRD-R19'].q===7
            // SPEC-157: 3 kg × 29 km × 0.15 JPY × 100 minor units = 1305.
            &&cargo.freightCost===1305&&cargo.fuelBookCost===5
            &&worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===0
            &&consolidate(S).pl.intercompanySales===1458;

          ensureNetwork(parent,S);agent.staff.sales=5;
          parent.distribution.salesCorporations.JP=agent.id;
          parent.distribution.contracts.JP={...parent.distribution.contracts.JP,channel:'subsidiary',dealerId:agent.id};
          const model=parent.models[0];
          post(parent,{goods:100},{cash:100},'検証用完成品','operating',S);
          parent.goods[model.id]={q:2,v:100};
          parent.marketThisMonth={};parent._salesNow=0;parent._unitsNow=0;
          sellGoods(S,parent,model.id,2,5000,'JP',[]);
          settleRegionalSalesAgentsV035(S,[]);
          const retail=worldServiceActivity(S,'PRD-S13')[0];
          const actualSales=retail?.quantity===2&&retail.amount>0&&-acc(agent,'serviceRevenue')===retail.amount
            &&parent.goods[model.id].q===0;

          parent.staff.designEngineers=12;
          const engineering=parent.partOperations.engineering;
          engineering.policy.trainingBase=1000;
          date(4);
          submitPartProject(S,parent,{family:'engine',name:'共同研究設備',
            values:{...PART_FAMILIES.engine.defaults},parent:null,output:null});
          const project=engineering.projects.at(-1);
          project.budget=project.estimate;project.status='APPROVED';
          const approvalMonth=ym(S.year,S.month),agreement={agreementId:'DEV-'+S.partEconomy.nextSerial++,
            groupId:parent.id,proposedAt:approvalMonth,approvedAt:approvalMonth,termMonths:12,endedAt:null,endReason:null,
            projectId:project.id,rightOwnerFirmId:parent.id,shares:[{firmId:parent.id,basisPoints:6000},
              {firmId:warehouseFirm.id,basisPoints:4000}],maxCommittedLocal:project.estimate,
            approvals:[parent.id,warehouseFirm.id],settlements:[]};
          S.partEconomy.developmentAgreements.push(agreement);
          const noResearchBefore=worldServiceActivity(S,'PRD-S15').length===0;
          for(let i=4;i<=8&&project.status!=='COMPLETED';i++){
            date(i);processEngineering(S,parent);refreshPartContracts(S);
          }
          const training=worldServiceActivity(S,'PRD-S09')[0],research=worldServiceActivity(S,'PRD-S15');
          const realTraining=training?.amount>0&&training.quantity===12&&engineering.policy.skill>0;
          const contributions=agreement.settlements.flatMap(t=>t.payments);
          const realResearch=noResearchBefore&&research.length>0&&research.length===contributions.length
            &&research.every((r,i)=>r.contractId===agreement.agreementId&&r.customerId===warehouseFirm.id
              &&r.providerId===parent.id&&r.amount>0&&r.amount===contributions[i].amount
              &&r.payerJournal===contributions[i].payerJournal&&r.journal===contributions[i].ownerJournal)
            &&project.status==='COMPLETED'&&acc(warehouseFirm,'rndExpense')===research.reduce((n,r)=>n+r.amount,0);
          VIEW_FIRM=parent.id;PAGE='financeFunding';render();
          const beforeLoan=acc(parent,'cash'),salesBefore=acc(parent,'serviceRevenue');
          document.getElementById('borrowBase').value='5000000';
          borrow();
          const loan=worldServiceActivity(S,'PRD-S06')[0];
          const realLoan=loan?.principal>0&&loan.amount===0&&acc(parent,'serviceRevenue')===salesBefore
            &&acc(parent,'cash')===beforeLoan+loan.principal&&-acc(parent,'debt')===loan.principal;

          const spec=S.partEconomy.specs.find(x=>x.ownerFirmId===parent.id&&x.family==='engine');
          const line=proposeLineJob(S,parent,origin,'ADD_LINE',null,partKey(spec),2);
          approveLineJob(S,parent,line);
          const beforeConstruction=worldServiceActivity(S,'PRD-S11').length===0;
          date(S.month+line.duration);
          advanceComponentLines(S,[]);
          const construction=worldServiceActivity(S,'PRD-S11')[0];
          const realConstruction=beforeConstruction&&construction?.amount===line.cost
            &&origin.componentLines.some(x=>x.lineId===line.lineId)&&acc(parent,'constructionAssets')===0;

          const lost=ship(2);
          // Independent underwriting must be atomic on refusal and use actual
          // completed route history, not the player's control permissions.
          const trial=structuredClone(S),tc=company(parent.id,trial),tb=company(warehouseFirm.id,trial);
          const independent=initFirm(trial,{name:'Independent cargo insurer',country:'JP',industry:'service',seedBase:600000});
          syncWorldIdentities(trial);
          const risk=worldCargoInsuranceRisk(trial.worldExpansion,lost.routeId,ym(trial.year,trial.month),20);
          const sampleMonth=ym(trial.year,trial.month),mock={domesticShipments:[
            {routeId:lost.routeId,bookCost:100,status:'DELIVERED',receivedAt:sampleMonth-1},
            {routeId:lost.routeId,bookCost:100,status:'REFUNDED',refundedAt:sampleMonth-2},
            {routeId:lost.routeId,bookCost:999,status:'REFUNDED',refundedAt:sampleMonth},
            {routeId:lost.routeId,bookCost:999,status:'REFUNDED',refundedAt:sampleMonth-13}]};
          const observed=worldCargoInsuranceRisk(mock,lost.routeId,sampleMonth,100);
          let independentChecks=!controller(trial,independent.id)&&risk.minimumPremium>=1
            &&observed.shipments===2&&observed.lossBps===5000&&observed.minimumPremium===52;
          function refuses(premium){
            const before=JSON.stringify(trial);let rejected=false;
            try{worldBuyCargoInsurance(trial,tc.id,independent.id,lost.id,20,premium);}catch(e){rejected=true;}
            return rejected&&JSON.stringify(trial)===before;
          }
          independent.auto=false;independentChecks=independentChecks&&refuses(20);
          independent.auto=true;independent.distress.stage=2;
          independentChecks=independentChecks&&refuses(20);independent.distress.stage=0;
          independentChecks=independentChecks&&refuses(risk.minimumPremium-1);
          const cashAdjustment=acc(independent,'cash')-19;
          if(cashAdjustment>0)post(independent,{otherExpense:cashAdjustment},{cash:cashAdjustment},'検証用資金制限','operating',trial);
          if(cashAdjustment<0)post(independent,{cash:-cashAdjustment},{capital:-cashAdjustment},'検証用資金調整','financing',trial);
          const expenseAtBoundary=acc(independent,'otherExpense');
          independentChecks=independentChecks&&refuses(20);
          post(independent,{cash:1},{capital:1},'検証用資本追加','financing',trial);
          const premium=risk.minimumPremium,preCash=acc(tc,'cash');
          const independentPolicy=worldBuyCargoInsurance(trial,tc.id,independent.id,lost.id,20,premium);
          independentChecks=independentChecks&&independentPolicy.acceptance.minimumPremium===premium
            &&acc(independent,'cash')===premium&&acc(independent,'worldInsuranceReserve')===20
            &&acc(tc,'cash')===preCash-premium&&refuses(premium);
          worldValidateCargoInsurance(trial);
          const corrupted=structuredClone(trial);
          corrupted.worldExpansion.cargoInsurance.at(-1).acceptance.lossBps++;
          let badRisk=false;try{worldValidateCargoInsurance(corrupted);}catch(e){badRisk=true;}
          tb.plants.find(p=>p.id===destination.id).paused=true;syncPlant(tb);
          trial.month+=2;while(trial.month>12){trial.month-=12;trial.year++;}
          trial.monthCommitted=ym(trial.year,trial.month)-1;
          applyWorldHistory(trial);syncWorldIdentities(trial);
          worldRefundDomesticShipment(trial,lost.id);
          worldValidateCargoInsurance(trial);
          independentChecks=independentChecks&&badRisk&&independentPolicy.payout===20
            &&acc(independent,'worldInsuranceReserve')===0&&acc(independent,'worldInsuranceUnearned')===0
            &&-acc(independent,'serviceRevenue')===premium&&acc(independent,'otherExpense')===expenseAtBoundary+20;
          const independentRestored=parsePayload(savePayload(trial));
          independentChecks=independentChecks&&!check(independentRestored).length&&!consolidate(independentRestored).errors.length;
          const claim=worldBuyCargoInsurance(S,parent.id,insurer.id,lost.id,20,4);
          destination.paused=true;syncPlant(warehouseFirm);
          date(S.month+2);
          const shipCash=acc(parent,'cash');
          worldRefundDomesticShipment(S,lost.id);
          const lossClaim=claim.payout===20&&acc(parent,'cash')===shipCash-lost.prepaid+20
            &&!acc(parent,'worldInsurancePrepaid')&&!acc(insurer,'worldInsuranceReserve')
            &&-acc(insurer,'serviceRevenue')===7&&-acc(parent,'otherRevenue')===20;

          const stored=parsePayload(savePayload(S));
          const coverage=worldPhase2ExecutableCoverage();
          const coverageComplete=coverage.pending.length===0
            &&coverage.counts.SERVICE_PROTOTYPE===15&&allServicesNonphysical(stored);
          function allServicesNonphysical(s){
            return s.firms.every(f=>[...WORLD_PRODUCT_SERVICE_IDS].every(id=>!f.stock[id]&&!f.goods[id]));
          }
          const persisted=!check(stored).length&&!consolidate(stored).errors.length
            &&worldServiceActivity(stored,'PRD-S04')[0].amount===120
            &&worldServiceActivity(stored,'PRD-S13')[0].amount===retail.amount
            &&JSON.stringify(worldServiceActivity(stored,'PRD-S15'))===JSON.stringify(research)
            &&worldServiceActivity(stored,'PRD-S06')[0].principal===loan.principal
            &&worldServiceActivity(stored,'PRD-S11')[0].ref===line.planId;
          const bad=structuredClone(stored);
          bad.worldExpansion.storageServices[0].unitFee++;
          let rejectsSpoof=false;
          try{worldValidateDomesticLogistics(bad);}catch(e){rejectsSpoof=e.message.includes('精算仕訳');}
          return {hasCustody,capacity,noEarly,custodySettled,actualSales,realTraining,realResearch,realConstruction,realLoan,noEarlyPremium,noClaim,lossClaim,independentChecks,coverageComplete,persisted,rejectsSpoof};
        }""")
        assert all(result.values()), result
        assert not errors, errors
        browser.close()
    print("PASS Phase 2-L services: actual eight fulfillment pathways, cash/inventory proof, save, and coverage")


if __name__ == "__main__":
    main()
