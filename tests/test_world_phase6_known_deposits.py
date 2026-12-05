"""Known finite deposits: placement, acquisition, depletion, price and persistence."""
from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,args=["--no-sandbox"])
        page=browser.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        ids=page.evaluate("""async()=>{
          saveAuto=async()=>true;S=newWorldGame({country:'JP',name:'Mining group'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
          document.querySelector('#subName').value='Mine';document.querySelector('#subCountry').value='JP';
          document.querySelector('#subIndustry').value='resource';document.querySelector('#subCapital').value='1100000';
          createSub();syncWorldIdentities(S);
          const f=S.firms.find(x=>x.name==='Mine'),id=f.id;VIEW_FIRM=id;PAGE='facilityExpansion';render();
          document.querySelector('#factoryScale').value='small';document.querySelector('#factoryKind').value='assembly';
          document.querySelector('#factoryName').value='Ashio';document.querySelector('#factorySite').value='JP-ASHIO';
          factoryBuild();
          const p=f.plants.find(x=>x.name==='Ashio'),pid=p.id,start=S.monthCommitted;
          const beforeLand=acc(f,'cash'),title=worldPurchaseMiningLand(S,id,'JP-ASHIO');
          const titleBeforeOperating=!!p.construction&&acc(f,'worldMiningLand')===title.amount&&acc(f,'cash')===beforeLand-title.amount;
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          const reject=fn=>{try{fn();return false}catch{return true}};
          const unavailable=reject(()=>worldClaimKnownDeposit(S,id,pid,'JP-ASHIO'))&&!worldExplorationFieldOpen(S,worldExplorationField('US-MOUNTAINPASS'));
          await close();await close();
          const mf=company(id,S),cash=acc(mf,'cash'),stock=mf.stock['PRD-R02']?.q??0;
          VIEW_FIRM=id;PAGE='facilityProduction';render();
          return {id,pid,start,cash,stock,unavailable,titleBeforeOperating};
        }""")
        page.locator('[data-world-known-plant="'+ids["pid"]+'"][data-world-known-field="JP-ASHIO"]').click()
        result=page.evaluate("""async({id,pid,start,cash,stock,unavailable,titleBeforeOperating})=>{
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          const reject=fn=>{try{fn();return false}catch{return true}};
          const known=Object.keys(WORLD_EXPLORATION_FIELDS).map(worldKnownDeposit);
          const catalog=known.every(x=>x?.initialReserve>0&&!!x.field.source&&x.id.endsWith('-KNOWN'));
          const minerals=new Set(known.map(x=>x.field.productId));
          const regions=new Set(known.map(x=>x.field.country));
          const coverage=minerals.size===18&&regions.size===10&&new Set(known.map(x=>x.id)).size===known.length;
          const oil=worldExplorationField('US-SPINDLETOP'),gas=worldExplorationField('US-PANHANDLE');
          const historicalOpening=!worldExplorationFieldOpen({...S,year:1900},oil)
            &&worldExplorationFieldOpen({...S,year:1901},oil)
            &&!worldExplorationFieldOpen({...S,year:1917},gas)
            &&worldExplorationFieldOpen({...S,year:1918},gas);
          const brokenHill=worldExplorationFieldsAt('AU-BROKENHILL').map(worldKnownDeposit);
          const colocated=brokenHill.length===3&&new Set(brokenHill.map(x=>x.field.productId)).size===3;
          const mf=company(id,S),did=worldKnownDeposit('JP-ASHIO').id,d=S.worldExpansion.resourceDeposits[did];
          const claim=d.status==='MODEL_KNOWN'&&d.remaining===180&&(mf.stock['PRD-R02']?.q??0)===stock&&acc(mf,'cash')===cash;
          const title=S.worldExpansion.miningLandTitles['JP-ASHIO'];
          const claimTitle=S.worldExpansion.knownDepositClaims[0].landTitleId===title.id;
          const beforeInvalid=JSON.stringify(S);
          const duplicateTitle=reject(()=>worldPurchaseMiningLand(S,id,'JP-ASHIO'));
          const foreignTitle=reject(()=>worldPurchaseMiningLand(S,id,'DE-RUH'))&&JSON.stringify(S)===beforeInvalid;
          const legacy=structuredClone(S),legacyMine=company(id,legacy),legacyClaim=legacy.worldExpansion.knownDepositClaims[0];
          delete legacy.worldExpansion.miningLandTitles;delete legacy.worldExpansion.miningLandFromSeq;
          delete legacyClaim.landTitleId;delete legacyMine.ledger.worldMiningLand;
          legacyMine.ledger.cash+=title.amount;legacyMine.journals=legacyMine.journals.filter(j=>j.id!==title.journal);
          const migrated=parsePayload(savePayload(legacy));
          const legacyRestore=migrated.worldExpansion.miningLandFromSeq===legacy.seq&&migrated.worldExpansion.resourceDeposits[did].remaining===180;
          const missingTitle=structuredClone(S);delete missingTitle.worldExpansion.knownDepositClaims[0].landTitleId;
          const forgedTitle=structuredClone(S);forgedTitle.worldExpansion.miningLandTitles['JP-ASHIO'].amount++;
          const titleAudit=reject(()=>parsePayload(savePayload(missingTitle)))&&reject(()=>parsePayload(savePayload(forgedTitle)));
          const duplicate=reject(()=>worldClaimKnownDeposit(S,id,pid,'JP-ASHIO'))&&reject(()=>worldExploreDeposit(S,id,pid,20000,'JP-ASHIO'));
          const forged=structuredClone(S);forged.worldExpansion.resourceDeposits[did].initialReserve++;forged.worldExpansion.resourceDeposits[did].remaining++;
          const tamper=reject(()=>parsePayload(savePayload(forged)));
          worldSetMiningPlan(S,id,pid,did,10,190);await close();
          const a=S.worldExpansion.resourceDeposits[did],n=company(id,S),q=n.stock['PRD-R02'];
          const extraction=a.extracted>0&&a.remaining===180-a.extracted&&q.q===stock+a.extracted;
          const price=worldResourceScarcityBps(S,'JP','PRD-R02')>0&&worldDepositUnitCost(a,190)>190;
          const saved=parsePayload(savePayload(S)),restore=saved.worldExpansion.knownDepositClaims.length===1&&saved.worldExpansion.resourceDeposits[did].remaining===a.remaining
            &&saved.worldExpansion.miningLandTitles['JP-ASHIO'].id===title.id&&acc(company(id,saved),'worldMiningLand')===title.amount;
          const clean=check(S).length===0&&consolidate(S).errors.length===0;
          return {catalog,coverage,historicalOpening,colocated,unavailable,claim,duplicate,tamper,extraction,price,restore,clean,months:S.monthCommitted===start+3,
            titleBeforeOperating,claimTitle,duplicateTitle,foreignTitle,legacyRestore,titleAudit};
        }""",ids)
        assert len(result)==19 and all(result.values()),result
        land=page.evaluate("""({id})=>{
          const parent=company(S.playerId,S);
          // The first mine and three monthly closes already consumed founding capital.
          // Fund the second real UI incorporation explicitly rather than assuming cash.
          post(parent,{cash:500000000},{capital:500000000},'検証用資本','financing',S);
          VIEW_FIRM=S.playerId;PAGE='corporateSubsidiaries';render();
          document.querySelector('#subName').value='Second mining company';
          document.querySelector('#subCountry').value='JP';
          document.querySelector('#subIndustry').value='resource';
          document.querySelector('#subCapital').value='1100000';
          createSub();syncWorldIdentities(S);
          const a=company(id,S),b=S.firms.find(x=>x.name==='Second mining company');
          if(!a||!b)throw Error('Mining transfer fixture: both subsidiaries must be established before transfer');
          const title=worldPurchaseMiningLand(S,id,'JP-SADO'),amount=title.amount,ac=acc(a,'cash'),bc=acc(b,'cash'),before=acc(a,'worldMiningLand');
          const reject=fn=>{try{fn();return false}catch{return true}};
          const encumbered=reject(()=>worldTransferMiningLand(S,id,b.id,'JP-ASHIO'));
          const tx=worldTransferMiningLand(S,id,b.id,'JP-SADO');
          const accounting=acc(a,'cash')===ac+amount&&acc(b,'cash')===bc-amount&&acc(a,'worldMiningLand')===before-amount&&acc(b,'worldMiningLand')===amount;
          const ownership=title.firmId===b.id&&title.originFirmId===id&&worldMiningLandOwnerAt(title,Number(tx.id.slice(4)))===id&&worldMiningLandOwnerAt(title,S.seq)===b.id;
          const oldOwner=reject(()=>worldTransferMiningLand(S,id,b.id,'JP-SADO'));
          const saved=parsePayload(savePayload(S)),record=saved.worldExpansion.miningLandTitles['JP-SADO'];
          const restore=record.firmId===b.id&&record.transfers[0].id===tx.id&&acc(company(b.id,saved),'worldMiningLand')===amount;
          const fake=structuredClone(saved);fake.worldExpansion.miningLandTitles['JP-SADO'].transfers[0].amount++;
          const tamper=reject(()=>parsePayload(savePayload(fake)));
          const paired=worldMiningLandCashPairs(S).some(x=>x.fromJournal===tx.sellerJournal&&x.toJournal===tx.buyerJournal);
          const clean=!check(saved).length&&!consolidate(saved).errors.length;
          return {encumbered,accounting,ownership,oldOwner,restore,tamper,paired,clean};
        }""",ids)
        assert len(land)==8 and all(land.values()),land
        print("PASS Phase 6 unencumbered mining land: book-value transfer, legal history, cash pairs, save and tamper")
        succession=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Land succession'});S=s;const root=company(s.playerId,s);
 function mk(name,owned=true,site='JP-ASHIO'){
  const amount=110000000;let j;
  if(owned){post(root,{cash:amount},{capital:amount},'試験出資','financing',s);j=s.seq;post(root,{investment:amount},{cash:amount},'子会社への資本払込','investing',s)}
  const f=initFirm(s,{name,country:'JP',industry:'resource',seedBase:1100000,publicOwnership:!owned});
  if(owned){f.owners=[{id:root.id,econ:1,vote:1}];registerEquityLink(s,{parentId:root.id,childId:f.id,ratio:1,kind:'foundation',considerationLocal:amount,buyerJournal:j,childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(amount,'JP',s),cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP',s)})}
  f.plants[0].siteId=site;f.plants[0].siteCountry='JP';syncWorldIdentities(s);ensureV20(s);return f;
 }
 const a=mk('Mine A'),b=mk('Mine B'),c=mk('Independent mine',false),z=mk('Wrong site',true,'JP-TOK');
 const t=worldPurchaseMiningLand(s,a.id,'JP-ASHIO'),d=worldClaimKnownDeposit(s,a.id,a.plants[0].id,'JP-ASHIO');
 worldSetMiningPlan(s,a.id,a.plants[0].id,d.id,2,100);
 // Autonomous plan on a clone of the actual titled mine and signed supply
 // fixture. No player-controlled plan is replaced.
 const npc=structuredClone(s),mine=company(a.id,npc),client=company(b.id,npc),np=mine.plants[0],nd=npc.worldExpansion.resourceDeposits[d.id];
 mine.owners=[{id:'PUBLIC',econ:1,vote:1}];mine.auto=true;np.worldMiningPlan=null;
 mine.staff.production=20;mine.staffTarget.production=20;syncPlant(mine);
 const wage=worldNpcWage(npc,mine),price=Math.min(10000000,Math.ceil(wage*2));
 worldSetLocalSupplyPlan(npc,nd.id,client.id,client.plants[0].id,2,price);
 const noContract=structuredClone(npc);delete noContract.worldExpansion.localSupplyPlans[nd.id];
 if(worldNpcMineOfftakePlan(noContract,company(mine.id,noContract),company(mine.id,noContract).plants[0])!==null)throw Error('uncontracted extraction');
 const lowPrice=structuredClone(npc);lowPrice.worldExpansion.localSupplyPlans[nd.id].unitPrice=1;
 if(worldNpcMineOfftakePlan(lowPrice,company(mine.id,lowPrice),company(mine.id,lowPrice).plants[0])!==null)throw Error('unprofitable extraction');
 const beforeReserve=nd.remaining,plan=worldNpcMineOfftakePlan(npc,mine,np);
 if(!plan||plan.quantity!==2||plan.depositId!==nd.id)throw Error('funded autonomous mine quote');
 produceWorldDeposits(npc,[]);worldFulfillLocalSupplyPlans(npc,[]);
 if(nd.remaining!==beforeReserve-2||npc.worldExpansion.physicalDeliveries.at(-1)?.quantity!==2
    ||npc.worldExpansion.physicalDeliveries.at(-1)?.supplyDepositId!==nd.id)throw Error('autonomous physical offtake');
 const after=JSON.stringify(npc);produceWorldDeposits(npc,[]);worldFulfillLocalSupplyPlans(npc,[]);
 if(JSON.stringify(npc)!==after)throw Error('duplicate autonomous extraction');
 validateWorldResourceDeposits(npc);worldValidateLocalSupply(npc);validateWorldPhysicalDeliveries(npc);
 worldValidateMineralOrigins(npc);
 const provenance=npc.worldExpansion.mineralExtractionReceipts.at(-1);
 if(!provenance||provenance.depositId!==nd.id||provenance.quantity!==2||provenance.country!=='JP'
    ||mine.stock[nd.productId].mineralOrigin!==undefined)throw Error('extraction receipt and local withdrawal origin invalidation');
 const corrupted=structuredClone(npc);corrupted.worldExpansion.mineralExtractionReceipts.at(-1).country='UK';
 let badOrigin=false;try{worldValidateMineralOrigins(corrupted);}catch(e){badOrigin=true;}
 if(!badOrigin)throw Error('mineral extraction evidence tamper');
 const before=JSON.stringify(s),reject=fn=>{try{fn();return false}catch(e){return true}};
 const wrongSite=reject(()=>worldTransferMiningLand(s,a.id,z.id,'JP-ASHIO'))&&before===JSON.stringify(s);
 // Real game fixtures: a title transfer must not leave the old seller in a live supply plan.
 const supplyChecks=[];
 for(const mode of ['voluntary-pending','voluntary-fulfilled','liquidation-pending','liquidation-fulfilled','liquidation-legacy','liquidation-no-cash']){
  const trial=structuredClone(s),ma=company(a.id,trial),mb=company(b.id,trial),mc=company(c.id,trial),w=trial.worldExpansion,dep=w.resourceDeposits[d.id];
  worldSetLocalSupplyPlan(trial,dep.id,mb.id,mb.plants[0].id,2,100);
  const fulfilled=mode.includes('fulfilled')||mode==='liquidation-legacy'||mode==='liquidation-no-cash';
  if(fulfilled){
   ma.staff.production=Math.max(20,ma.staff.production);ma.staffTarget.production=ma.staff.production;
   const mined=worldExtractFromDeposit(trial,ma.id,ma.plants[0].id,dep.id,2,100);
   if(mined<1)throw Error('supply fixture cannot extract');
   worldFulfillLocalSupplyPlans(trial);
   if(w.physicalDeliveries.length!==1)throw Error('supply fixture missing real receipt');
   if(mode==='liquidation-legacy')delete w.physicalDeliveries[0].supplyDepositId;
  }
  if(mode==='liquidation-legacy'){
   window.supplyCancellationFixture=structuredClone(trial);
   window.supplyCancellationIds={seller:ma.id,buyer:mb.id,deposit:dep.id};
  }
  const ordinary=mode.startsWith('voluntary');
  if(!ordinary)ma.lifecycle={phase:'withdrawn',founded:ym(trial.year,trial.month),exited:ym(trial.year,trial.month),history:[]};
  if(mode==='liquidation-no-cash'){
   const excess=acc(mc,'cash')-(t.amount-1);
   if(excess>0)post(mc,{otherExpense:excess},{cash:excess},'検証用現金境界','operating',trial);
  }
  const snapshot=JSON.stringify(trial);
  if(ordinary||mode==='liquidation-no-cash'){
   const denied=reject(()=>worldTransferMiningLand(trial,ma.id,ordinary?mb.id:mc.id,'JP-ASHIO',!ordinary));
   supplyChecks.push(denied&&snapshot===JSON.stringify(trial));continue;
  }
  const receipts=structuredClone(w.physicalDeliveries);
  const x=worldTransferMiningLand(trial,ma.id,mc.id,'JP-ASHIO',true);
  worldValidateLocalSupply(trial);validateWorldPhysicalDeliveries(trial);
  if(mode==='liquidation-legacy')receipts[0].supplyDepositId=dep.id;
  const saved=parsePayload(savePayload(trial));
  supplyChecks.push(x.kind==='liquidation'&&dep.ownerCompanyId===mc.id&&!w.localSupplyPlans[dep.id]
   &&JSON.stringify(w.physicalDeliveries)===JSON.stringify(receipts)&&!saved.worldExpansion.localSupplyPlans[dep.id]
   &&!check(saved).length&&!consolidate(saved).errors.length);
 }
 if(supplyChecks.length!==6||!supplyChecks.every(Boolean))throw Error('land/supply transfer boundaries '+JSON.stringify(supplyChecks));
 const ac=acc(a,'cash'),bc=acc(b,'cash'),reserve=d.remaining,origin=JSON.stringify(s.worldExpansion.knownDepositClaims);
 const x=worldTransferMiningLand(s,a.id,b.id,'JP-ASHIO');
 worldValidateMiningLand(s);worldValidateExploration(s);validateWorldResourceDeposits(s);
 const transferred=d.ownerCompanyId===b.id&&d.plantId===b.plants[0].id&&!a.plants[0].worldMiningPlan;
 const accounting=acc(a,'cash')===ac+t.amount&&acc(b,'cash')===bc-t.amount&&acc(a,'worldMiningLand')===0&&acc(b,'worldMiningLand')===t.amount;
 const immutable=d.remaining===reserve&&JSON.stringify(s.worldExpansion.knownDepositClaims)===origin;
 const fake=structuredClone(s);fake.worldExpansion.miningLandTitles['JP-ASHIO'].transfers[0].deposits[0].extracted++;
 const tamper=reject(()=>parsePayload(savePayload(fake)));
 b.lifecycle={phase:'withdrawn',founded:ym(s.year,s.month),exited:ym(s.year,s.month),history:[]};
 const ev=[];processBankruptcyLiquidations(s,ev);
 const liquidated=t.firmId===c.id&&d.ownerCompanyId===c.id&&d.plantId===c.plants[0].id&&t.transfers[1].kind==='liquidation';
 const estate=s.bankruptcyLiquidations.find(e=>e.firmId===b.id);
 const clearance=estate.remainingLand===0&&estate.proceedsLocal===t.amount&&ev.some(e=>e.includes('倒産採掘用地清算'));
 const saved=parsePayload(savePayload(s));
 const restore=saved.worldExpansion.miningLandTitles['JP-ASHIO'].firmId===c.id&&saved.worldExpansion.resourceDeposits[d.id].remaining===reserve;
 const clean=!check(saved).length&&!consolidate(saved).errors.length;
 return {wrongSite,transferred,accounting,immutable,tamper,liquidated,clearance,restore,clean};
}""")
        assert len(succession)==9 and all(succession.values()),succession
        print("PASS Phase 6 mining land/deposit succession: 9 checks, bankruptcy and conservation")
        plan_history=page.evaluate("""()=>{
 const fixture=window.supplyCancellationFixture,ids=window.supplyCancellationIds,results=[];
 for(const mode of ['old-replace','old-cancel','current-replace','current-cancel','old-duplicate','current-duplicate','old-corrupt','current-corrupt','pending-replace','pending-cancel','old-tagged-replace','current-tagged-cancel']){
  const s=structuredClone(fixture),w=s.worldExpansion,p=w.localSupplyPlans[ids.deposit],r=w.physicalDeliveries[0];
  if(mode.startsWith('old')){if(s.month===12){s.year++;s.month=1}else s.month++}
  if(mode.includes('duplicate')){const duplicate={...r,id:'WD-'+s.seq++,supplyDepositId:ids.deposit};delete duplicate.costReceipt;w.physicalDeliveries.push(duplicate)}
  if(mode.includes('corrupt'))r.amount++;
  if(mode.includes('tagged'))r.supplyDepositId=ids.deposit;
  if(mode.includes('pending')){p.lastDeliveredAt=null;p.receiptId=null}
  const before=JSON.stringify(s),cancel=mode.includes('cancel'),bad=mode.includes('duplicate')||mode.includes('corrupt');
  let rejected=false;try{worldSetLocalSupplyPlan(s,ids.deposit,p.buyerId,p.buyerPlantId,cancel?0:3,110)}catch(e){rejected=true}
  if(bad){results.push({mode,ok:rejected&&before===JSON.stringify(s)});continue}
  worldValidateLocalSupply(s);validateWorldPhysicalDeliveries(s);
  const after=w.localSupplyPlans[ids.deposit];
  const valid=cancel?!after:after?.quantity===3&&after.unitPrice===110&&after.lastDeliveredAt===null&&after.receiptId===null;
  let restore=true;if(!mode.startsWith('old')){const saved=parsePayload(savePayload(s));restore=!check(saved).length&&!consolidate(saved).errors.length}
  results.push({mode,ok:!rejected&&valid&&restore&&(mode.includes('pending')||r.supplyDepositId===ids.deposit)});
 }
 return results;
}""")
        assert len(plan_history)==12 and all(v["ok"] for v in plan_history),plan_history
        print("PASS local supply plan replacement/cancellation: 12 legacy, date, duplicate, corrupt and pending boundaries")
        cancellation=page.evaluate("""()=>{
 const s=window.supplyCancellationFixture,ids=window.supplyCancellationIds;
 const denied=(trial,actor)=>{const before=JSON.stringify(trial);try{worldCancelLocalSupplyPlan(trial,actor,ids.deposit);return false}catch{return before===JSON.stringify(trial)}};
 const wrong=denied(structuredClone(s),ids.buyer);
 const malformed=structuredClone(s);malformed.worldExpansion.physicalDeliveries[0].unitPrice++;
 const corrupt=denied(malformed,ids.seller);
 const stale=structuredClone(s);stale.month++;
 const old=stale.worldExpansion.physicalDeliveries[0];
 worldCancelLocalSupplyPlan(stale,ids.seller,ids.deposit);
 const history=old.supplyDepositId===ids.deposit&&!stale.worldExpansion.localSupplyPlans[ids.deposit];
 S=structuredClone(s);const pausedBuyer=company(ids.buyer,S);pausedBuyer.plants[0].paused=true;
 syncPlant(pausedBuyer); // Match the actual factory pause action's aggregate capacity update.
 const pausedFixtureClean=pausedBuyer.plants[0].paused&&!check(S).length&&!consolidate(S).errors.length;
 VIEW_FIRM=ids.seller;VIEW_COUNTRY='JP';PAGE='facilityProduction';saveAuto=async()=>true;render();
 return {wrong,corrupt,history,pausedFixtureClean,ids};
}""")
        assert all(cancellation[k] for k in ("wrong","corrupt","history","pausedFixtureClean")),cancellation
        page.locator('[data-world-supply-cancel="'+cancellation["ids"]["deposit"]+'"]').click()
        page.wait_for_function("!SAVE_BUSY")
        cancelled=page.evaluate("""({seller,buyer,deposit})=>{
 const w=S.worldExpansion,r=w.physicalDeliveries[0],saved=parsePayload(savePayload(S));
 return !w.localSupplyPlans[deposit]&&r.supplyDepositId===deposit&&r.sellerId===seller&&r.buyerId===buyer
  &&!saved.worldExpansion.localSupplyPlans[deposit]&&!check(saved).length&&!consolidate(saved).errors.length;
}""",cancellation["ids"])
        assert cancelled, "actual cancellation UI must work even when buyer facility is paused"
        print("PASS mining supply cancellation: owner authorization, corrupt refusal, legacy history, actual paused-buyer UI and restore")
        assert not errors,errors
        print("PASS Phase 6 known deposits: 19 checks, 18 minerals, 10 countries, independent titles, UI, extraction and restore")
        browser.close()
if __name__=="__main__":main()
