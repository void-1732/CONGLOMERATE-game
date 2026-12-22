"""Phase 6 fixed-duration construction, physical inputs, accounting and UI."""
from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]

def run_construction_succession(page, scenario, count, label):
    cash = page.evaluate(scenario, "cash")
    assert len(cash) == count and all(cash.values()), (label, "cash", cash)
    for mode in ("loan", "grant", "both"):
        result = page.evaluate(scenario, mode)
        assert len(result) == count + 6 and all(result.values()), (label, mode, result)
        print(f"PASS Phase 6/8 funded construction {label} {mode}: {count + 6}/{count + 6}")
        if mode == "grant" and label.startswith("construction_buyer_") and label.endswith("_offered_complete"):
            carried = page.evaluate("""async ()=>{
 const w=S.worldExpansion,c=w.constructionContracts.find(c=>c.status==='COMPLETE'&&c.funding?.approval?.grant>0&&c.funding.approval.loan===0);
 if(!c)throw Error('grant-only completed construction missing');
 const receipt=w.constructionReceipts.find(r=>r.id===c.receiptId),assetId=receipt.assetId,asset=phase8InfrastructureAssetById(S,assetId);
 const fromId=asset.ownerCompanyId,from=company(fromId,S),root=company(S.playerId,S),to=S.firms.find(f=>f.name==='Infrastructure lender'),toId=to.id;
 const fixedReceipt=JSON.stringify(receipt),fixedFunding=JSON.stringify(c.funding),projectId=c.id;
 const eligible=phase8InfrastructureMoves(S,from).some(m=>m.id===assetId&&m.cashConstructionReceiptId===receipt.id&&m.loanId===undefined);
 const lockBefore=worldInfrastructurePublicLock(S,asset)===true;
 const grantCount=()=>S.firms.flatMap(f=>f.journals).filter(j=>j.text==='官民事業の竣工補助金 '+projectId).length;
 const originalGrantCount=grantCount();
 const plan=startGroupMerger(S,root.id,fromId,toId);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);
 if(done?.status!=='completed')throw Error(done?.issue??'grant asset merger incomplete');
 const nextAsset=phase8InfrastructureAssetById(S,assetId),nextReceipt=S.worldExpansion.constructionReceipts.find(r=>r.id===receipt.id),nextProject=S.worldExpansion.constructionContracts.find(c=>c.id===projectId);
 const move=done.succession.infrastructureMoves?.find(m=>m.id===assetId),tj=company(toId,S).journals.find(j=>j.id===done.succession.targetJournal);
 const moved=!!move&&move.cashConstructionReceiptId===receipt.id&&move.loanId===undefined&&move.gross===receipt.amount&&Number.isSafeInteger(move.dep)&&move.dep>=0&&move.dep<=move.gross&&nextAsset.ownerCompanyId===toId;
 const history=worldDomesticAssetOwnerAt(nextAsset,[],receipt.id,S)===receipt.buyerId&&worldDomesticAssetOwnerAt(nextAsset,[],'J-'+(done.succession.targetJournal-1),S)===fromId&&worldDomesticAssetOwnerAt(nextAsset,[],'J-'+done.succession.targetJournal,S)===toId;
 const fixed=JSON.stringify(nextReceipt)===fixedReceipt&&JSON.stringify(nextProject.funding)===fixedFunding;
 const grantUnchanged=originalGrantCount===1&&grantCount()===1&&worldServiceJournalMatcher(S)(company(receipt.buyerId,S),nextProject.funding.payment.grantJournal,receipt.month,receipt.funding.grant,'cash','otherRevenue','investing','官民事業の竣工補助金 '+projectId);
 const noLoan=!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===projectId)&&!company(toId,S).loans.some(l=>l.infrastructureContractId===projectId);
 const balances=!!(tj&&move&&journalAccountFlow(tj,'ppe')>=move.gross&&-journalAccountFlow(tj,'accdep')>=move.dep&&nextAsset.accumulatedDepreciation>=move.dep);
 const samePlant=company(toId,S).plants.some(p=>p.id===c.buyerPlantId);
 const lockAfter=worldInfrastructurePublicLock(S,nextAsset)===true;
 const reject=x=>{try{parsePayload(savePayload(x));return false}catch{return true}};
 const omitted=structuredClone(S),om=groupMergerPlans(omitted).find(p=>p.id===plan.id);om.succession.infrastructureMoves=om.succession.infrastructureMoves.filter(m=>m.id!==assetId);
 const altered=structuredClone(S);altered.worldExpansion.constructionContracts.find(c=>c.id===projectId).funding.payment.grantJournal++;
 const missing=reject(omitted),tamper=reject(altered);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 S=parsePayload(savePayload(S));await close();
 const continuation=phase8InfrastructureAssetById(S,assetId).ownerCompanyId===toId&&worldInfrastructurePublicLock(S,phase8InfrastructureAssetById(S,assetId))===true&&grantCount()===1&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {eligible,lockBefore,moved,history,fixed,grantUnchanged,noLoan,balances,samePlant,lockAfter,missing,tamper,clean,continuation};
}""")
            assert len(carried) == 14 and all(carried.values()), (label, "grant-only completed asset", carried)
            print(f"PASS Phase 6/8 completed grant-only asset {label}: 14/14")
    return cash

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,args=["--no-sandbox"])
        page=browser.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        ids=page.evaluate("""()=>{
          saveAuto=async()=>true;S=newWorldGame({country:'JP',name:'Rail customer'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
          document.querySelector('#subName').value='Builder';
          document.querySelector('#subCountry').value='JP';
          document.querySelector('#subIndustry').value='service';
          document.querySelector('#subCapital').value='650000';
          createSub();syncWorldIdentities(S);
          const bid=S.playerId,buyer=company(bid,S),seller=S.firms.find(f=>f.name==='Builder'),sid=seller.id,bp=buyer.plants[0].id,sp=seller.plants[0].id;
          S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
          for(const f of [buyer,seller]){if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
          seller.staff.production=15;seller.staffTarget.production=15;
          const add=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用有償調達','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
          add(seller,'PRD-E14',1,300);add(seller,'PRD-E16',1,400);add(seller,'PRD-E17',1,120);add(seller,'PRD-M03',4,20);add(seller,'PRD-M09',4,10);
          VIEW_FIRM=sid;PAGE='worldInfrastructure';render();return {bid,sid,bp,sp};
        }""")
        page.locator("#worldConstructionMachinePlant").select_option(ids["sp"])
        page.locator('[data-world-build-contract="machine"]').click()
        quote_basis=page.evaluate("""({bid,sid,bp,sp})=>{
 const results=[];
 for(const [q,v,expected] of [[6,2,2],[6,5,4],[7,8,4],[8,5,2],[4,1,null],[5,1,null],[7,2,null],[3,100,null],[4,100,100],[6,600,400],[4,0,null]]){
  const s=structuredClone(S),f=company(sid,s);
  const c={kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerId:bid,sellerId:sid,buyerPlantId:bp,sellerPlantId:sp};
  const t=worldConstructionTerms(s,c.kind,c.profileId),needed=new Map();
  for(let i=0;i<t.months;i++)for(const x of worldConstructionRequirements(t,i===t.months-1))needed.set(x.productId,(needed.get(x.productId)??0)+x.quantity);
  if(t.months!==2||needed.get('PRD-M03')!==4)throw Error('construction fixture changed');
  let other=0;
  for(const [id,count] of needed){
   const st=f.stock[id];if(st?.q){const cost=consume(f,id,st.q);if(cost)post(f,{cogs:cost},{materials:cost},'検証用既存在庫払出','operating',s);}
   const quantity=id==='PRD-M03'?q:count,value=id==='PRD-M03'?v:count*100;
   if(value)post(f,{materials:value},{cash:value},'検証用有償資材','operating',s);
   f.stock[id]={q:quantity,v:value};if(id!=='PRD-M03')other+=value;
  }
  const wages=t.months*worldConstructionWage(s,f,t.workers),before=JSON.stringify(s);
  const quote=worldConstructionEstimate(s,c),want=expected===null?null:other+expected+wages;
  const immutable=before===JSON.stringify(s);let actual=0,possible=true;
  const trial=structuredClone(s),seller=company(sid,trial);
  outer:for(let i=0;i<t.months;i++)for(const x of worldConstructionRequirements(t,i===t.months-1)){
   const lot=seller.stock[x.productId];
   if(!lot||lot.q<x.quantity||lot.v<=0){possible=false;break outer;}
   const paid=consume(seller,x.productId,x.quantity);
   if(paid<1){possible=false;break outer;}
   post(seller,{cogs:paid},{materials:paid},'検証用月別実払出','operating',trial);actual+=paid;
  }
  results.push({q,v,quote,want,pass:immutable&&quote===want&&quote===(possible?actual+wages:null)});
 }
 return results;
}""",ids)
        assert len(quote_basis)==11 and all(r["pass"] for r in quote_basis),quote_basis
        print("PASS construction estimate monthly stock basis: 11 exact quote, sequential withdrawal and refusal boundaries")
        reserved_construction=page.evaluate("""({bid,sid,bp,sp})=>{
          const s=structuredClone(S),buyer=company(bid,s);
          const target=s.firms.find(f=>f.id!==bid&&f.id!==sid&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
          const args={kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:bp,sellerId:sid,sellerPlantId:sp,feeBase:40000};
          const c=worldPlaceConstructionContract(s,bid,args);
          const amount=localFromBase(maQuote(s,buyer,target,30,2.5).total,buyer.country,s);
          post(buyer,{cash:amount+c.fee+1000},{capital:amount+c.fee+1000},'検証用資本','financing',s);
          const r=phase7ProposeMA(s,bid,target.id,30,2.5);
          const spend=phase7AvailableCash(s,buyer)-(c.fee-1);
          post(buyer,{otherExpense:spend},{cash:spend},'検証用支出','operating',s);
          const reject=fn=>{try{fn();return false}catch(e){return e.message.includes('支払資金')}};
          const before=JSON.stringify(s);
          const acceptance=reject(()=>worldAcceptConstructionContract(s,sid,c.id))&&before===JSON.stringify(s);
          const completion=!worldConstructionFundingReady(s,c,buyer);
          // Use the same valid fixture without an already offered contract.
          s.worldExpansion.constructionContracts=[];
          const beforeOffer=JSON.stringify(s);
          const placement=reject(()=>worldPlaceConstructionContract(s,bid,args))&&beforeOffer===JSON.stringify(s);
          return {acceptance,completion,placement,reservation:phase7ReservedCash(s,bid)===r.amountLocal};
        }""",ids)
        assert len(reserved_construction)==4 and all(reserved_construction.values()),reserved_construction
        print("PASS Phase 6/7: reserved acquisition cash excluded from construction placement, acceptance and completion")
        reserved_jv = page.evaluate("""({bid,sid})=>{
 const result={};
 for(const role of ['sponsor','partner']){
  const trial=structuredClone(S),payerId=role==='sponsor'?bid:sid,payer=company(payerId,trial);
  const target=trial.firms.find(f=>f.id!==bid&&f.id!==sid&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
  const base=Math.round(450000*eraCostFactor(trial.year)),total=localFromBase(base,'JP',trial);
  const sponsorPart=Math.round(total*.6),contribution=role==='sponsor'?sponsorPart:total-sponsorPart;
  const bidAmount=localFromBase(maQuote(trial,payer,target,30,2.5).total,'JP',trial);
  const extra=bidAmount+total+1000;
  post(payer,{cash:extra},{capital:extra},'検証用資本','financing',trial);
  const proposal=phase7ProposeMA(trial,payerId,target.id,30,2.5);
  const spend=phase7AvailableCash(trial,payer)-contribution+1;
  post(payer,{otherExpense:spend},{cash:spend},'検証用支出','operating',trial);
  const before=JSON.stringify(trial);
  let denied=false;
  try{worldFormInfrastructureJointVenture(trial,bid,sid,'Reserved JV','JP-TOK',base);}
  catch(e){denied=e.message.includes('利用可能な現金');}
  result[role+'Funds']=acc(payer,'cash')>=contribution&&phase7AvailableCash(trial,payer)===contribution-1;
  result[role+'Atomic']=denied&&JSON.stringify(trial)===before&&phase7ReservedCash(trial,payerId)===proposal.amountLocal;
 }
 return result;
}""", ids)
        assert len(reserved_jv) == 4 and all(reserved_jv.values()), reserved_jv
        print("PASS Phase 6/7 infrastructure JV paired contribution preflight: 4/4")
        page.evaluate("bid=>{VIEW_FIRM=bid;PAGE='worldInfrastructure';render()}",ids["bid"])
        target="|".join(["DR","JP-SHIMBASHI-YOKOHAMA",ids["bp"],ids["sid"],ids["sp"]])
        page.locator("#worldConstructionTarget").select_option(target)
        page.locator("#worldConstructionFee").fill("40000")
        page.locator('[data-world-build-contract="offer"]').click()
        page.evaluate("sid=>{VIEW_FIRM=sid;PAGE='worldInfrastructure';render()}",ids["sid"])
        page.locator('[data-world-build-contract="accept"]').click()
        result=page.evaluate("""async({bid,sid,bp,sp})=>{
          const c=S.worldExpansion.constructionContracts[0],id=c.id,first=S.monthCommitted;
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          const add=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用有償調達','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
          const place=()=>worldPlaceConstructionContract(S,bid,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:bp,sellerId:sid,sellerPlantId:sp,feeBase:40000});
          const city='CITY-14-01',initialCity=worldCityEconomicActivity(S,city);
          const accepted=c.status==='ACTIVE'&&c.dueAt===c.acceptedAt+1;
          const rev0=acc(company(sid,S),'serviceRevenue');
          await close();let x=S.worldExpansion.constructionContracts.find(x=>x.id===id);
          const wip=x.status==='ACTIVE'&&x.work.length===1&&x.bookCost>0&&acc(company(sid,S),'worldConstructionWip')===x.bookCost&&acc(company(sid,S),'serviceRevenue')===rev0&&Object.keys(S.worldExpansion.domesticRoutes??{}).length===0;
          const savedPartial=parsePayload(savePayload(S)).worldExpansion.constructionContracts[0].bookCost===x.bookCost;
          await close();x=S.worldExpansion.constructionContracts.find(x=>x.id===id);const rec=S.worldExpansion.constructionReceipts.find(y=>y.contractId===id),asset=S.worldExpansion.domesticRoutes[rec.assetId],g=consolidate(S);
          const complete=x.status==='COMPLETE'&&asset.capacityQty===10&&asset.ownerCompanyId===bid;
          const account=acc(company(sid,S),'worldConstructionWip')===0&&acc(company(sid,S),'serviceRevenue')===rev0-x.fee&&g.errors.length===0&&g.cf.reconciled&&g.pl.unrealizedProfit===x.fee-x.bookCost;
          const quarter=Math.floor(rec.month/3)*3+3,review=structuredClone(S);
          review.year=Math.floor(quarter/12);review.month=quarter%12+1;review.monthCommitted=quarter-1;
          const reviewFirm=company(sid,review);reviewFirm.catalogMarkupHistory=[{fromQuarter:quarter,bps:2000}];
          const before=JSON.stringify(review),costs=worldDirectServiceQuarterCosts(review),row=costs.providers.get(costs.key(sid,'PRD-S11'));
          const constructionPrice=row?.quantity===1&&row.cost===rec.bookCost&&row.fee===rec.amount
            &&row.reference===worldCatalogDesiredPrice(rec.bookCost,1,2000)&&costs.rows.get(costs.key('JP','PRD-S11')).reference===worldCatalogDesiredPrice(rec.bookCost,1,500)
            &&JSON.stringify(review)===before;
          const service=constructionPrice&&worldServiceActivity(S,'PRD-S11').some(y=>y.ref===rec.id&&y.providerId===sid);
          const forged=structuredClone(S);forged.worldExpansion.constructionContracts[0].work[0].items[0].quantity++;let tamper=false;try{parsePayload(savePayload(forged))}catch{tamper=true}
          const rev1=acc(company(sid,S),'serviceRevenue'),maintenance=asset.constructionMaintenance;
          add(company(sid,S),'PRD-M03',2,20);add(company(sid,S),'PRD-M09',2,10);
          const c2=place();worldAcceptConstructionContract(S,sid,c2.id);await close();const interim=S.worldExpansion.constructionContracts.find(y=>y.id===c2.id);const work=interim.status==='ACTIVE'&&interim.bookCost>0;await close();
          const fail=S.worldExpansion.constructionContracts.find(y=>y.id===c2.id),ff=company(sid,S),bb=company(bid,S);
          const failed=work&&fail.status==='FAILED'&&fail.lossJournal!=null&&acc(ff,'worldConstructionWip')===0&&acc(ff,'serviceRevenue')===rev1&&Object.keys(S.worldExpansion.domesticRoutes).length===1;
          const upkeep=bb.journals.some(j=>j.text.includes('請負建設インフラの固定維持費 '+asset.id)&&j.dr.some(y=>y[0]==='maintenance'&&y[1]===maintenance));
          const clean=check(S).length===0&&consolidate(S).errors.length===0&&parsePayload(savePayload(S)).worldExpansion.constructionContracts.length===2;
          const snapshot=JSON.stringify(S),cityActivity=worldCityEconomicActivity(S,city);
          const cityConstruction=cityActivity.completedInfrastructure===initialCity.completedInfrastructure+1
            &&JSON.stringify(worldCityEconomicActivity(parsePayload(savePayload(S)),city))===JSON.stringify(cityActivity)
            &&JSON.stringify(S)===snapshot;
          return {accepted,wip,savedPartial,complete,account,service,tamper,failed,upkeep,clean,months:S.monthCommitted===first+4,cityConstruction};
        }""",ids)
        assert len(result)==12 and all(result.values()),result
        investment=page.evaluate("""()=>{
          // Isolated ranking fixture; not a live save or fabricated economic event.
          const trial=structuredClone(S),w=trial.worldExpansion,month=ym(trial.year,trial.month);
          const c=w.constructionContracts[0],route=Object.values(w.domesticRoutes)[0];
          const buyer=company(c.buyerId,trial),terms=worldConstructionTerms(trial,c.kind,c.profileId);
          const maintenance=localFromBase(terms.maintenanceBase,buyer.country,trial);
          const gross=12*(maintenance+10000),fuel=12*1000;
          w.domesticShipments=[{sellerId:buyer.id,routeId:route.id,status:'DELIVERED',receivedAt:month-1,freightCost:gross,fuelBookCost:fuel}];
          const low={...c,fee:18000},high={...c,fee:36000};
          const ranked=worldRankInfrastructureInvestments(trial,[high,low]);
          const actual=ranked.length===2&&ranked[0].c===low&&ranked[0].payback.net===9000&&ranked[0].payback.months===2&&ranked[1].payback.months===4;
          const protectedBuyer=worldPlanAiInfrastructure(trial).length===0;
          w.domesticShipments[0].status='DISPATCHED';
          const noDelivery=worldRankInfrastructureInvestments(trial,[low]).length===0;
          w.domesticShipments[0].status='DELIVERED';w.domesticShipments[0].freightCost=fuel;
          const loss=worldRankInfrastructureInvestments(trial,[low]).length===0;
          return {actual,protectedBuyer,noDelivery,loss};
        }""")
        assert len(investment)==4 and all(investment.values()),investment
        print("PASS Phase 6 infrastructure investment ranking: actual margin, shortest payback, controlled buyer, non-delivery and loss rejection")
        page.evaluate("""({bid,sid})=>{
          const buyer=company(bid,S),seller=company(sid,S);
          buyer.research.tree.done=[...new Set([...buyer.research.tree.done,'energy-1'])];
          for(const [f,key,q,unit] of [[buyer,'PRD-E04',1,400],[buyer,'PRD-R04',5,20],
                                     [seller,'PRD-E04',1,300],[seller,'PRD-M03',4,20],[seller,'PRD-M09',4,10]]){
            const amount=q*unit;
            post(f,{materials:amount},{cash:amount},'試験用有償調達','operating',S);
            const stock=f.stock[key]??={q:0,v:0};stock.q+=q;stock.v+=amount;
          }
          VIEW_FIRM=bid;PAGE='worldInfrastructure';render();
        }""",ids)
        plant_target="|".join(["PG","JP-TOK",ids["bp"],ids["sid"],ids["sp"]])
        page.locator("#worldConstructionTarget").select_option(plant_target)
        page.locator("#worldConstructionFee").fill("40000")
        page.locator('[data-world-build-contract="offer"]').click()
        page.evaluate("sid=>{VIEW_FIRM=sid;PAGE='worldInfrastructure';render()}",ids["sid"])
        page.locator('[data-world-build-contract="accept"]').click()
        power=page.evaluate("""async({bid,sid,bp,sp})=>{
          const reject=fn=>{try{fn();return false}catch{return true}};
          const initial=S.worldExpansion.constructionContracts.find(c=>c.kind==='PG'),id=initial.id;
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          const job=()=>S.worldExpansion.constructionContracts.find(c=>c.id===id);
          const gated=initial.status==='ACTIVE'&&reject(()=>worldSetGridPlan(S,bid,bp,'fuel',3))
            &&reject(()=>worldInstallGenerator(S,bid,bp))
            &&reject(()=>worldPlaceConstructionContract(S,bid,{kind:'PG',profileId:'JP-TOK',buyerPlantId:bp,sellerId:sid,sellerPlantId:sp,feeBase:40000}));
          await close();
          const partial=job().status==='ACTIVE'&&job().work.length===1&&!S.worldExpansion.powerGenerators[bp]
            &&job().work[0].items.every(x=>x.productId!=='PRD-E04')&&job().bookCost===acc(company(sid,S),'worldConstructionWip');
          await close();
          const asset=S.worldExpansion.powerGenerators[bp],receipt=S.worldExpansion.constructionReceipts.find(r=>r.id===job().receiptId);
          const delivered=job().status==='COMPLETE'&&asset?.id===receipt?.assetId&&asset.ownerCompanyId===bid
            &&company(sid,S).stock['PRD-E04'].q===0&&company(bid,S).stock['PRD-E04'].q===1
            &&job().work[1].items.some(x=>x.productId==='PRD-E04'&&x.quantity===1);
          const buyer=company(bid,S),seller=company(sid,S);
          const accounted=asset.assetValue===job().fee&&receipt.amount===job().fee&&receipt.bookCost===job().bookCost
            &&buyer.journals.some(j=>j.id===receipt.costReceipt.buyerJournal&&j.cr.some(([a,v])=>a==='cash'&&v===asset.assetValue))
            &&seller.journals.some(j=>j.id===receipt.costReceipt.sellerJournal&&j.dr.some(([a,v])=>a==='cash'&&v===asset.assetValue))
            &&acc(seller,'worldConstructionWip')===0&&consolidate(S).cf.reconciled;
          worldSetGridPlan(S,bid,bp,'fuel',3);
          await close();
          const w=S.worldExpansion,operating=w.energyReceipts.some(r=>r.plantId===bp&&r.fuelQty===3&&r.deliveredKwh===27)
            &&w.powerGenerators[bp].accumulatedDepreciation>0&&company(bid,S).stock['PRD-R04'].q===2;
          const restored=parsePayload(savePayload(S)),forged=structuredClone(restored);
          forged.worldExpansion.constructionReceipts.find(r=>r.contractId===id).assetId='GEN-other';
          const saved=restored.worldExpansion.powerGenerators[bp].constructionReceiptId===receipt.id
            &&!check(restored).length&&!consolidate(restored).errors.length&&reject(()=>parsePayload(savePayload(forged)));
          const g=w.powerGenerators[bp],f=company(bid,S),upkeep=worldPowerInfrastructureMaintenance(S,g,f);
          const booked=f.journals.filter(j=>j.when===S.monthCommitted&&j.text==='電力インフラの固定維持費 '+g.id);
          const fixedUpkeep=booked.length===1&&journalAccountFlow(booked[0],'maintenance')===upkeep
            &&!f.journals.some(j=>j.when===S.monthCommitted&&j.text==='請負建設インフラの固定維持費 '+g.id)
            &&g.constructionMaintenance===asset.constructionMaintenance;
          return {gated,partial,delivered,accounted,operating,saved,fixedUpkeep};
        }""",ids)
        assert len(power)==7 and all(power.values()),power
        print("PASS Phase 6 contracted power generation: UI order, physical construction, settlement, fuel and restore")
        regions=page.evaluate("""({sid})=>{
          const f=company(sid,S),site=findSite('DE-BER');
          const local=SITE_CATALOG.find(x=>x.country===f.country&&worldPublicPowerDemand(S,x.id)>0&&!worldConstructionSiteAvailable(S,x.id));
          if(!local)throw Error('Missing power-only location');
          const noForeign=!factorySiteAvailable(f,site,S);
          const earlier={...S,year:1914,month:12};
          const dateGate=!worldConstructionSiteAvailable(earlier,local.id)&&!factorySiteAvailable(f,local,earlier);
          post(f,{cash:1000000000},{capital:1000000000},'試験用資金拠出','financing',S);
          VIEW_FIRM=sid;PAGE='facilityExpansion';render();
          const select=document.querySelector('#factorySite'),listed=[...select.options].some(x=>x.value===local.id);
          document.querySelector('#factoryName').value='Regional power facility';select.value=local.id;
          factoryBuild();
          const p=f.plants.find(x=>x.name==='Regional power facility');
          const built=p?.siteId===local.id&&!!p.construction&&worldConstructionTerms(S,'PG',local.id)?.site===p.siteId;
          return {noForeign,dateGate,listed,built,clean:!check(parsePayload(savePayload(S))).length};
        }""",ids)
        assert len(regions)==5 and all(regions.values()),regions
        print("PASS Phase 6 power-only construction site selection, date gate and save")
        port=page.evaluate("""async()=>{
          saveAuto=async()=>true;S=newWorldGame({country:'JP',name:'Port customer'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
          document.querySelector('#subName').value='Port Builder';document.querySelector('#subCountry').value='JP';
          document.querySelector('#subIndustry').value='service';document.querySelector('#subCapital').value='650000';
          createSub();syncWorldIdentities(S);
          const bid=S.playerId,sid=S.firms.find(f=>f.name==='Port Builder').id;
          S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
          for(const id of [bid,sid]){
            const f=company(id,S);post(f,{cash:1000000000},{capital:1000000000},'試験用資金拠出','financing',S);
            if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
            f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
            VIEW_FIRM=id;PAGE='facilityExpansion';render();
            document.querySelector('#factoryScale').value='small';document.querySelector('#factoryKind').value='assembly';
            document.querySelector('#factoryName').value='Yokohama';document.querySelector('#factorySite').value='JP-YOK';
            factoryBuild();if(!f.plants.some(p=>p.name==='Yokohama'))throw Error('facility not built '+id);
          }
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          await close();await close();
          const buyer=company(bid,S),seller=company(sid,S),bp=buyer.plants.find(p=>p.name==='Yokohama').id,sp=seller.plants.find(p=>p.name==='Yokohama').id;
          seller.staff.production=20;seller.staffTarget.production=20;
          const add=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用有償調達','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
          add(seller,'PRD-E14',1,300);add(seller,'PRD-E20',2,400);add(seller,'PRD-E21',1,120);add(seller,'PRD-E18',1,1000);add(seller,'PRD-M03',12,20);add(seller,'PRD-M09',12,10);
          worldInstallConstructionMachine(S,sid,sp);const results={};
          for(const [kind,profile,table] of [['DW','JP-YOKOHAMA-SHINKO','domesticWarehouses'],['IR','JP-US-SEATTLE-STEAM','internationalRoutes'],['IW','US-JP-SEATTLE-STEAM','internationalWarehouses']]){
            const c=worldPlaceConstructionContract(S,bid,{kind,profileId:profile,buyerPlantId:bp,sellerId:sid,sellerPlantId:sp,feeBase:40000});worldAcceptConstructionContract(S,sid,c.id);await close();await close();
            const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),r=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id),asset=S.worldExpansion[table]?.[r?.assetId];
            results[kind]=row.status==='COMPLETE'&&!!asset&&asset.ownerCompanyId===bid&&asset.profileId===profile;
          }
          const g=consolidate(S);results.clean=check(S).length===0&&g.errors.length===0&&g.cf.reconciled;
          results.restore=parsePayload(savePayload(S)).worldExpansion.constructionReceipts.length===3;
          const inbound=Object.values(S.worldExpansion.internationalWarehouses)[0];
          const cargo=WORLD_INTERNATIONAL_ROUTE_EVIDENCE[inbound.profileId].products?.[0]??'PRD-R22',client=company(sid,S);
          add(client,cargo,6,300);
          const storage=worldStartStorageService(S,sid,sp,inbound.id,cargo,6,1,80000);
          const inCustody=parsePayload(savePayload(S));
          results.custody=worldInternationalWarehouseReservations(inCustody.worldExpansion,inbound.id)===6
            &&acc(company(sid,inCustody),'worldStoredStock')===1800;
          await close();await close();
          const stored=S.worldExpansion.storageServices.find(x=>x.id===storage.id);
          const provider=company(bid,S),payback=worldConstructionPayback(S,S.worldExpansion.constructionContracts.find(x=>x.kind==='IW'));
          results.storage=stored.closedAt!==null&&worldInternationalWarehouseReservations(S.worldExpansion,inbound.id)===0
            &&acc(company(sid,S),'worldStoredStock')===0&&provider.journals.some(j=>j.id===stored.closeJournal+2&&j.amount===480000);
          results.warehousePayback=payback.gross===40000&&payback.fuel===0&&payback.months!==null&&consolidate(S).cf.reconciled;
          return results;
        }""")
        assert len(port)==8 and all(port.values()),port
        print("PASS Phase 6 construction: 8 checks for warehouse custody and fees, domestic warehouse and international logistics")
        funded=page.evaluate("""async()=>{
          S=newWorldGame({country:'JP',name:'Infrastructure sponsor'});saveAuto=async()=>true;
          const bid=S.playerId;
          const addSub=name=>{
            VIEW_FIRM=bid;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
            document.querySelector('#subName').value=name;
            document.querySelector('#subCountry').value='JP';
            document.querySelector('#subIndustry').value='service';
            document.querySelector('#subCapital').value='650000';
            createSub();
            return S.firms.find(f=>f.name===name).id;
          };
          const bankId=addSub('Infrastructure lender'),sid=addSub('Infrastructure contractor');
          S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
          const sponsor=company(bid,S),partner=company(bankId,S),seller=company(sid,S);
          for(const f of [sponsor,partner,seller]){
            post(f,{cash:1000000000},{capital:1000000000},'試験用資金拠出','financing',S);
            f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
          }
          const a0=acc(sponsor,'cash'),b0=acc(partner,'cash');
          const capitalBase=Math.max(650000,Math.round(450000*eraCostFactor(S.year)));
          const p=worldFormInfrastructureJointVenture(S,bid,bankId,'Rail infrastructure JV','JP-TOK',capitalBase);
          const pid=p.id,j=S.worldExpansion.infrastructureJvs[0];
          const shares=p.owners.map(o=>o.vote).join('|')==='0.6|0.4'
            &&a0-acc(sponsor,'cash')===j.capital*.6&&b0-acc(partner,'cash')===j.capital*.4
            &&-acc(p,'capital')===capitalBase*100&&j.projectId===pid;
          const history=!worldInfrastructurePolicy('JP',ym(1999,6))&&!!worldInfrastructurePolicy('JP',ym(1999,7))
            &&!!worldInfrastructurePolicy('UK',ym(1995,1))&&!worldInfrastructurePolicy('FR',ym(1995,1));
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          const tax=20000000;
          post(sponsor,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);
          sponsor.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});
          await close();
          const buyer=company(pid,S),contractor=company(sid,S),sp=contractor.plants[0].id,bp=buyer.plants[0].id;
          for(const f of [buyer,contractor])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
          contractor.staff.production=15;contractor.staffTarget.production=15;
          const add=(key,q,unit)=>{const amount=q*unit;post(contractor,{materials:amount},{cash:amount},'試験用有償調達','operating',S);contractor.stock[key]={q,v:amount}};
          add('PRD-E14',1,300);add('PRD-E16',1,400);add('PRD-E17',1,120);add('PRD-M03',4,20);add('PRD-M09',4,10);
          worldInstallConstructionMachine(S,sid,sp);
          const ui=worldConstructionPanel(S,buyer,true).includes('worldConstructionGrant')
            &&worldConstructionPanel(S,buyer,true).includes('worldConstructionBank');
          const params={kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:bp,sellerId:sid,sellerPlantId:sp,feeBase:40000,grantRequested:true,bankId,loanBase:10000};
          const reject=fn=>{try{fn();return false}catch{return true}};
          const forbidden=reject(()=>worldPlaceConstructionContract(S,pid,{...params,bankId:sid}));
          const c=worldPlaceConstructionContract(S,pid,params);worldAcceptConstructionContract(S,sid,c.id);
          const reserved=c.funding.approval.grant===1000000&&c.funding.approval.loan===1000000&&c.funding.approval.own===2000000;
          await close();
          const current=()=>S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
          const noPremature=current().status==='ACTIVE'&&current().funding.payment===null
            &&!company(pid,S).loans.length&&acc(company(bankId,S),'loanrec')===0
            &&parsePayload(savePayload(S)).worldExpansion.constructionContracts[0].status==='ACTIVE';
          await close();
          const done=current(),rec=S.worldExpansion.constructionReceipts[0],l=company(pid,S).loans.find(x=>x.id===rec.funding.loanId);
          const debit=company(pid,S),credit=company(bankId,S),g=consolidate(S);
          const grant=done.status==='COMPLETE'&&rec.funding.grant===1000000&&acc(debit,'otherRevenue')<=-1000000;
          const grantJournal=debit.journals.find(j=>j.id===done.funding.payment.grantJournal);
          const grantSnapshot=JSON.stringify(S),grantGroups=new Map();
          const sectorGrant=worldSectorDevelopmentIndex(S,debit.country,[debit],grantGroups).get(debit.industry);
          const withoutGrant={...debit,journals:debit.journals.filter(j=>j!==grantJournal)};
          const beforeGrant=worldSectorDevelopmentIndex(S,debit.country,[withoutGrant]).get(debit.industry);
          const grantEntryFlow=!!grantJournal&&worldBookedDevelopmentFlows(grantJournal).grants===rec.funding.grant
            &&sectorGrant.grants-beforeGrant.grants===rec.funding.grant
            &&[...grantGroups.values()].reduce((n,r)=>n+r.grants,0)===sectorGrant.grants
            &&grantSnapshot===JSON.stringify(S);
          const loan=l.outstanding===1000000&&l.parent===bankId&&l.due===done.finishedAt+36
            &&acc(credit,'loanrec')===1000000&&-acc(debit,'debt')===1000000;
          const lock=reject(()=>worldRetireDomesticAsset(S,pid,'route',rec.assetId))
            &&S.worldExpansion.domesticRoutes[rec.assetId].ownerCompanyId===pid;
          const restored=parsePayload(savePayload(S));
          const forged=structuredClone(restored);forged.worldExpansion.constructionContracts[0].funding.approval.grant++;
          const clean=!check(restored).length&&!g.errors.length&&g.cf.reconciled&&reject(()=>parsePayload(savePayload(forged)));
          const risk=worldBankCreditRisk(S,credit);
          const bankExposure=risk.total===1000000&&risk.sector[debit.industry]===1000000
            &&risk.liquid===Math.max(0,acc(credit,'cash'))&&risk.totalLimit===Math.floor(risk.equity*2)
            &&risk.sectorLimit===Math.floor(risk.equity*1.5);
          const boundary=structuredClone(S),lender=company(bankId,boundary),borrower=company(pid,boundary);
          const cap=worldBankCreditRisk(boundary,lender),room=cap.sectorLimit-cap.sector[borrower.industry];
          // Isolate the policy boundary from the unrelated liquidity and borrower-capital constraints.
          // The temporary quote fixture is not persisted or used as evidence of a real loan.
          post(lender,{cash:cap.totalLimit+100000000},{debt:cap.totalLimit+100000000},'審査境界の資金フィクスチャ','financing',boundary);
          post(borrower,{cash:cap.totalLimit+100000000},{capital:cap.totalLimit+100000000},'審査境界の資本フィクスチャ','financing',boundary);
          const concentration=room>0&&worldInfrastructureBankReady(boundary,lender,borrower,room)
            &&!worldInfrastructureBankReady(boundary,lender,borrower,room+1);
          const restoredRisk=worldBankCreditRisk(restored,company(bankId,restored));
          const riskRestore=restoredRisk.total===risk.total&&restoredRisk.sector[debit.industry]===1000000;
          const installment=Math.floor(l.outstanding/36)+(l.outstanding%36?1:0),principalBefore=l.outstanding;
          await close();
          const borrowerAfter=company(pid,S),bankAfter=company(bankId,S),after=borrowerAfter.loans.find(x=>x.id===l.id);
          const amortized=after?.outstanding===principalBefore-installment&&after.parentRemaining===after.outstanding
            &&acc(bankAfter,'loanrec')===after.outstanding&&worldBankCreditRisk(S,bankAfter).total===after.outstanding;
          const principalJournal=borrowerAfter.journals.some(j=>j.when===S.monthCommitted&&j.text==='借入元本返済'&&j.amount===installment)
            &&bankAfter.journals.some(j=>j.when===S.monthCommitted&&j.text.includes('貸付元本の回収')&&j.amount===installment);
          const repaymentRestore=parsePayload(savePayload(S)),loanRestored=company(pid,repaymentRestore).loans.find(x=>x.id===l.id);
          const repaymentClean=loanRestored?.outstanding===after.outstanding&&!check(S).length&&!consolidate(S).errors.length&&consolidate(S).cf.reconciled;
          const bankRow=repaymentRestore.worldExpansion.bankLoans.find(x=>x.id===l.id);
          const auditedLoan=bankRow.infrastructureContractId===c.id&&bankRow.remaining===after.outstanding
            &&bankRow.payments.some(x=>x.kind==='principal'&&x.amount===installment)&&bankRow.interestPaid>0
            &&worldServiceActivity(repaymentRestore,'PRD-S06').some(x=>x.ref===l.id&&x.providerId===bankId);
          const legacy=structuredClone(repaymentRestore);
          delete legacy.worldExpansion.bankLoans;
          delete company(pid,legacy).loans.find(x=>x.id===l.id).bankLoanId;
          const oldSavedContract=company(pid,parsePayload(savePayload(legacy))).loans.find(x=>x.id===l.id).outstanding===after.outstanding;
          const trial=repaymentRestore,trialBuyer=company(pid,trial),trialBank=company(bankId,trial),cash=acc(trialBuyer,'cash');
          post(trialBuyer,{otherExpense:cash},{cash},'支払不能検証用支出','operating',trial);
          phase7UpdateBankCreditLosses(trial);
          const provision=Math.ceil(after.outstanding/4),riskWithLoss=worldBankCreditRisk(trial,trialBank);
          const impaired=bankRow.allowance===provision&&-acc(trialBank,'bankLoanAllowance')===provision
            &&-acc(trialBuyer,'debt')===after.outstanding&&riskWithLoss.netExposure===after.outstanding-provision;
          const savedLoss=parsePayload(savePayload(trial));
          const invalidLoss=structuredClone(savedLoss);invalidLoss.worldExpansion.bankLoans[0].lossChanges[0].remaining++;
          const lossAudited=savedLoss.worldExpansion.bankLoans[0].allowance===provision&&reject(()=>parsePayload(savePayload(invalidLoss)));
          post(trialBuyer,{cash:500000000},{otherRevenue:500000000},'返済再開の営業収入','operating',trial);
          for(const f of trial.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
          financeMonthly(trial,[]);
          const recovered=bankRow.allowance===0&&acc(trialBank,'bankLoanAllowance')===0&&bankRow.remaining===after.outstanding-installment
            &&bankRow.lossChanges.at(-1).delta===-provision&&!check(parsePayload(savePayload(trial))).length;
          return {history,shares,ui,forbidden,reserved,noPremature,grant,grantEntryFlow,loan,lock,clean,bankExposure,concentration,riskRestore,amortized,principalJournal,repaymentClean,
            auditedLoan,oldSavedContract,impaired,lossAudited,recovered};
        }""")
        assert len(funded)==22 and all(funded.values()),funded
        print("PASS Phase 6/7 funded infrastructure: 22 checks including real grant entry flow, loan impairment, recovery and save evidence")
        infrastructure_lender=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Infrastructure lender succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,seller,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,bank.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=reject(()=>startGroupMerger(S,survivor.id,bank.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=reject(()=>startGroupMerger(S,survivor.id,bank.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const plan=startGroupMerger(S,survivor.id,bank.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),active=company(buyer.id,S).loans.find(l=>l.id===id),source=company(bank.id,S),target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active.parent===target.id&&row.bankId===source.id&&acc(target,'loanrec')===row.remaining&&!acc(source,'loanrec');
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).funding.bankId===source.id&&S.worldExpansion.domesticRoutes[asset].ownerCompanyId===buyer.id&&phase8LoanLenderAt(S,row,row.fromJournal)===source.id;
 // Fork the same completed construction after the lender merger. The lien
 // belongs to the new lender; no second construction or synthetic loan.
 const estate=structuredClone(S),debtor=company(buyer.id,estate),creditor=company(target.id,estate);
 const bidder=initFirm(estate,{name:'Rail bidder',country:'JP',industry:'service',seedBase:20000000});
 ensureV09Firm(bidder,estate);ensureMAState(estate);syncWorldIdentities(estate);
 for(const f of estate.firms)f.auto=f===bidder;
 bidder.research.tree.done.push('production-1');
 const month=ym(estate.year,estate.month),lot={firmId:debtor.id,startedMonth:month,lastProcessedMonth:month,disposals:0,proceedsLocal:0,repaidLocal:0};
 const blocked=reject(()=>worldTransferDomesticAsset(estate,{kind:'route',assetId:asset,fromCompanyId:debtor.id,toCompanyId:bidder.id,toPlantId:bidder.plants[0].id}));
 debtor.lifecycle.phase='withdrawn';debtor.lifecycle.exited=month;phase7StopLiquidationPlants(estate,debtor);
 estate.bankruptcyLiquidations.push(lot);
 const before=[acc(debtor,'cash'),acc(creditor,'cash'),acc(bidder,'cash')];
 // A lower net book value leaves a deficiency on the same debtor.
 const low=structuredClone(estate),rail=low.worldExpansion.domesticRoutes[asset],owner=company(debtor.id,low);
 const proceeds=Math.floor(row.remaining/2),extra=rail.assetValue-rail.accumulatedDepreciation-proceeds;
 post(owner,{depreciation:extra},{accdep:extra},'清算前減価償却','operating',low);
 rail.accumulatedDepreciation+=extra;rail.lastDepreciatedAt=month;
 const lowLot=low.bankruptcyLiquidations.at(-1);
 const shortSale=phase7SellEstateLogistics(low,owner,lowLot,[],1);
 phase7ValidateEstateCreditors(low);phase7ValidateEstateFacilities(low);phase7ValidateBankLoans(low);
 const residual=row.remaining-proceeds;
 const deficiency=shortSale===1&&lowLot.repaidLocal===proceeds&&-acc(owner,'debt')===residual&&
  low.worldExpansion.domesticAssetTransfers.at(-1).collateralSettlement.shortfall===residual&&
  acc(company(creditor.id,low),'loanrec')===residual&&!acc(company(bidder.id,low),'debt');
 const sold=phase7SellEstateLogistics(estate,debtor,lot,[],1);
 const secured=deficiency&&blocked&&sold===1&&lot.repaidLocal===row.remaining&&lot.creditorPayments[0].creditorId===creditor.id&&
  acc(creditor,'cash')===before[1]+row.remaining&&acc(debtor,'cash')===before[0]+lot.proceedsLocal-row.remaining&&
  acc(bidder,'cash')===before[2]-lot.proceedsLocal&&!acc(creditor,'loanrec')&&!acc(debtor,'debt')&&
  estate.worldExpansion.domesticRoutes[asset].ownerCompanyId===bidder.id&&phase7SellEstateLogistics(estate,debtor,lot,[],1)===0;
 phase7ValidateEstateCreditors(estate);phase7ValidateEstateFacilities(estate);phase7ValidateBankLoans(estate);worldValidateDomesticLogistics(estate);
 const forged=structuredClone(estate);forged.worldExpansion.domesticAssetTransfers.at(-1).securedJournal++;
 const settlement=estate.worldExpansion.domesticAssetTransfers.at(-1).collateralSettlement;
 const altered=structuredClone(estate);altered.worldExpansion.domesticAssetTransfers.at(-1).collateralSettlement.shortfall++;
 const securedAudit=reject(()=>phase7ValidateEstateFacilities(forged))&&reject(()=>phase7ValidateEstateFacilities(altered))
  &&settlement.shortfall===0&&settlement.paid===row.remaining&&settlement.surplus===lot.proceedsLocal-row.remaining;
 const prev=row.remaining,oldPay=row.payments.length;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.bankJournal))&&acc(t,'loanrec')===rr.remaining;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.lenderMoves;
 return {secured,securedAudit,offered,pending,claim,history,repayment,saved,corruption:reject(()=>parsePayload(savePayload(bad)))};
}""")
        assert len(infrastructure_lender)==9 and all(infrastructure_lender.values()),infrastructure_lender
        print("PASS Phase 6/8 infrastructure lender succession and collateral: 9/9")
        infrastructure_borrower=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Funded domestic route carries undelivered cargo while the borrower,
 // its secured debt, equipment and customer advance transfer together.
 const receiver=add('Freight receiver');syncWorldIdentities(S);executeMADeal(S,root.id,receiver.id,100,2.5);
 receiver.auto=false;receiver.delegate.mode='manual';receiver.rnd.budgetBase=0;
 post(receiver,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);
 receiver.plants[0].siteId='JP-YOK';syncPlant(receiver);syncWorldIdentities(S);
 if(!receiver.research.tree.done.includes('production-1'))receiver.research.tree.done.push('production-1');
 const carrier=company(buyer.id,S);
 const put=(f,key,q,amount)=>{post(f,{materials:amount},{cash:amount},'試験用調達','operating',S);f.stock[key]={q,v:amount};};
 put(receiver,'PRD-E20',1,400);worldInstallDomesticWarehouse(S,receiver.id,receiver.plants[0].id,'JP-YOKOHAMA-SHINKO');
 put(carrier,'PRD-R19',10,100);put(carrier,'PRD-R04',10,50);
 const cargo=worldDispatchDomesticShipment(S,asset,carrier.id,carrier.plants[0].id,receiver.id,receiver.plants[0].id,'PRD-R19',3,10);
 receiver.plants[0].paused=true;syncPlant(receiver);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.domesticRoutes[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===gross&&move.dep>=dep;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const cargoMoved=done.succession.cargoSellerMoves?.some(m=>m.id===cargo.id)&&phase8CargoSellerAt(S,cargo)===survivor.id&&acc(target,'worldShipmentStock')===cargo.bookCost;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));worldRefundDomesticShipment(S,cargo.id);await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.domesticRoutes[asset].accumulatedDepreciation>oldDep;
 const cargoSettled=S.worldExpansion.domesticShipments.find(t=>t.id===cargo.id).status==='REFUNDED'&&!acc(t,'worldShipmentStock')&&!acc(t,'worldCustomerAdvances');
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {cargoMoved,cargoSettled,offered,pending,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_borrower)==12 and all(infrastructure_borrower.values()),infrastructure_borrower
        print("PASS Phase 6/8 completed infrastructure borrower succession with cargo: 12/12")
        infrastructure_paid_off=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.domesticRoutes[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===gross&&move.dep>=dep;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.domesticRoutes[asset].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_paid_off)==11 and all(infrastructure_paid_off.values()),infrastructure_paid_off
        print("PASS Phase 6/8 paid-off DR borrower asset succession: 11/11")
        infrastructure_dw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 const carrier=add('Freight carrier');syncWorldIdentities(S);executeMADeal(S,root.id,carrier.id,100,2.5);
 carrier.auto=false;carrier.delegate.mode='manual';carrier.rnd.budgetBase=0;
 post(carrier,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);
 if(!carrier.research.tree.done.includes('production-1'))carrier.research.tree.done.push('production-1');
 const put=(key,q,amount)=>{post(carrier,{materials:amount},{cash:amount},'試験用調達','operating',S);carrier.stock[key]={q,v:amount};};
 put('PRD-E16',1,400);put('PRD-E17',1,120);put('PRD-R19',10,100);put('PRD-R04',10,50);
 const route=worldRegisterDomesticRoute(S,carrier.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const receiver=company(buyer.id,S),cargo=worldDispatchDomesticShipment(S,route.id,carrier.id,carrier.plants[0].id,receiver.id,receiver.plants[0].id,'PRD-R19',3,10);
 receiver.plants[0].paused=true;syncPlant(receiver);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.domesticWarehouses[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===gross&&move.dep>=dep;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const cargoMoved=done.succession.cargoBuyerMoves?.some(m=>m.id===cargo.id)&&phase8CargoBuyerAt(S,cargo)===survivor.id&&acc(target,'worldSupplierAdvances')===cargo.prepaid;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));worldRefundDomesticShipment(S,cargo.id);await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.domesticWarehouses[asset].accumulatedDepreciation>oldDep;
 const cargoSettled=S.worldExpansion.domesticShipments.find(x=>x.id===cargo.id).status==='REFUNDED'&&!acc(t,'worldSupplierAdvances');
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 // Liquidate the inherited warehouse after releasing the cargo reservation.
 const estate=structuredClone(S),debtor=company(t.id,estate),creditor=company(bank.id,estate);
 const bidder=initFirm(estate,{name:'Warehouse bidder',country:'JP',industry:'service',seedBase:20000000});
 bidder.plants[0].siteId='JP-YOK';bidder.plants[0].siteCountry='JP';
 ensureV09Firm(bidder,estate);ensureMAState(estate);syncWorldIdentities(estate);
 for(const f of estate.firms)f.auto=f===bidder;
 bidder.research.tree.done.push('production-1');
 const month=ym(estate.year,estate.month),lot={firmId:debtor.id,startedMonth:month,lastProcessedMonth:month,disposals:0,proceedsLocal:0,repaidLocal:0};
 debtor.lifecycle.phase='withdrawn';debtor.lifecycle.exited=month;phase7StopLiquidationPlants(estate,debtor);
 estate.bankruptcyLiquidations.push(lot);
 const cash=acc(creditor,'cash'),sold=phase7SellEstateLogistics(estate,debtor,lot,[],1);
 phase7ValidateEstateCreditors(estate);phase7ValidateEstateFacilities(estate);phase7ValidateBankLoans(estate);worldValidateDomesticLogistics(estate);
 const sale=estate.worldExpansion.domesticAssetTransfers.at(-1);
 const secured=sold===1&&sale.assetId===asset&&sale.collateralSettlement.principal===rr.remaining&&
  lot.repaidLocal===rr.remaining&&acc(creditor,'cash')===cash+rr.remaining&&!acc(debtor,'debt')&&!acc(bidder,'debt')&&
  estate.worldExpansion.domesticWarehouses[asset].ownerCompanyId===bidder.id&&phase7SellEstateLogistics(estate,debtor,lot,[],1)===0;
 delete sale.collateralSettlement;delete lot.creditorPayments[0].settlementVersion;
 delete phase8PMIJournal(debtor,sale.securedJournal).collateralSettlement;
 const missingEvidence=reject(()=>phase7ValidateEstateFacilities(estate));
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {secured,missingEvidence,cargoMoved,cargoSettled,offered,pending,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_dw)==14 and all(infrastructure_dw.values()),infrastructure_dw
        print("PASS Phase 6/8 completed DW borrower succession, cargo and lien: 14/14")
        infrastructure_ir=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR','JP-US-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:'JP-US-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;

 // Reuse the completed, financed asset in a liquidation fork.
 const estate=structuredClone(S),debtor=company(buyer.id,estate),creditor=company(bank.id,estate);
 const bidder=initFirm(estate,{name:'Secured asset bidder',country:'JP',industry:'service',seedBase:20000000});
 ensureV09Firm(bidder,estate);ensureMAState(estate);
 bidder.plants[0].siteId='JP-YOK';bidder.plants[0].siteCountry='JP';syncWorldIdentities(estate);
 for(const f of estate.firms)f.auto=f===bidder;
 for(const tech of ['production-1','energy-1'])if(!bidder.research.tree.done.includes(tech))bidder.research.tree.done.push(tech);
 bidder.monthly.profit=1;
 const month=ym(estate.year,estate.month),lot={firmId:debtor.id,startedMonth:month,lastProcessedMonth:month,disposals:0,proceedsLocal:0,repaidLocal:0};
 debtor.lifecycle.phase='withdrawn';debtor.lifecycle.exited=month;phase7StopLiquidationPlants(estate,debtor);
 estate.bankruptcyLiquidations.push(lot);
 
 const cash=[acc(debtor,'cash'),acc(creditor,'cash'),acc(bidder,'cash')],principal=r.remaining;
 // A low book-value fork must leave the difference on the original
 // borrower and the lender's own loan ledger, not the asset purchaser.
 const low=structuredClone(estate),owner=company(debtor.id,low),lowLot=low.bankruptcyLiquidations.at(-1);
 const pledged=low.worldExpansion.internationalRoutes[asset],half=Math.floor(principal/2),
  extra=pledged.assetValue-(pledged.accumulatedDepreciation??0)-half;
 post(owner,{depreciation:extra},{accdep:extra},'清算前減価償却','operating',low);
 pledged.accumulatedDepreciation=(pledged.accumulatedDepreciation??0)+extra;pledged.lastDepreciatedAt=month;
 const deficientCount=phase7SellEstateInternational(low,owner,lowLot,[],1);
 const deficient=lowLot.internationalSales?.at(-1)?.collateralSettlement;
 const deficiency=deficientCount===1&&deficient?.paid===half&&deficient.shortfall===principal-half&&deficient.surplus===0&&
  -acc(owner,'debt')===principal-half&&acc(company(creditor.id,low),'loanrec')===principal-half&&!acc(company(bidder.id,low),'debt');
 phase7ValidateEstateCreditors(low);phase7ValidateEstateFacilities(low);phase7ValidateBankLoans(low);
 const saleCount=phase7SellEstateInternational(estate,debtor,lot,[],1);
 const sale=lot.internationalSales?.at(-1),paid=Math.min(principal,lot.proceedsLocal);
 const securedSale=saleCount===1&&sale?.collateralSettlement?.paid===paid&&paid>0&&sale.collateralSettlement.shortfall===principal-paid&&
  sale.collateralSettlement.surplus===lot.proceedsLocal-paid&&acc(creditor,'cash')===cash[1]+paid&&
  acc(debtor,'cash')===cash[0]+lot.proceedsLocal-paid&&acc(bidder,'cash')===cash[2]-lot.proceedsLocal&&
  -acc(debtor,'debt')===principal-paid&&acc(creditor,'loanrec')===principal-paid&&!acc(bidder,'debt')&&phase7SellEstateInternational(estate,debtor,lot,[],1)===0;
 phase7ValidateEstateCreditors(estate);phase7ValidateEstateFacilities(estate);phase7ValidateBankLoans(estate);
 const forged=structuredClone(estate);
 if(sale)forged.bankruptcyLiquidations.at(-1).internationalSales.at(-1).collateralSettlement.shortfall++;
 const erased=structuredClone(estate);
 delete phase8PMIJournal(company(debtor.id,erased),sale.securedJournal).collateralSettlement;
 delete (erased.bankruptcyLiquidations.at(-1).internationalSales??erased.bankruptcyLiquidations.at(-1).toolSales).at(-1).collateralSettlement;
 const securedAudit=!!sale&&reject(()=>phase7ValidateEstateFacilities(forged))&&reject(()=>phase7ValidateEstateFacilities(erased));
 for(const scenario of [estate,low]){
  const reopened=parsePayload(savePayload(scenario));
  if(check(reopened).length||consolidate(reopened).errors.length)throw Error('担保処分の復元後に元帳が不整合');
  if(scenario===low){
   const firm=company(debtor.id,reopened),e=reopened.bankruptcyLiquidations.at(-1);
   const bank=reopened.worldExpansion.bankLoans.find(x=>x.id===id),unpaid=bank.remaining;
   const cash=acc(firm,'cash'),lender=company(creditor.id,reopened),prior=acc(lender,'cash');
   if(!unpaid||bank.allowance!==unpaid||unpaid!==deficient.shortfall)throw Error('残債・貸倒引当が不一致');
   phase7PayEstateCreditors(reopened,firm,e,[]);
   if(bank.remaining||bank.allowance||acc(firm,'debt')||acc(lender,'loanrec')||
    acc(firm,'cash')!==cash-unpaid||acc(lender,'cash')!==prior+unpaid||
    phase7PayEstateCreditors(reopened,firm,e,[])!==0)throw Error('残元本の追加弁済が不一致');
   parsePayload(savePayload(reopened));
  }
 }
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.internationalRoutes[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===gross&&move.dep>=dep;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.internationalRoutes[asset].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {deficiency,securedSale,securedAudit,offered,pending,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_ir)==13 and all(infrastructure_ir.values()),infrastructure_ir
        print("PASS Phase 6/8 completed IR borrower succession: 13/13")
        infrastructure_iw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW','US-JP-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:'US-JP-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;

 // Reuse the completed, financed asset in a liquidation fork.
 const estate=structuredClone(S),debtor=company(buyer.id,estate),creditor=company(bank.id,estate);
 const bidder=initFirm(estate,{name:'Secured asset bidder',country:'JP',industry:'service',seedBase:20000000});
 ensureV09Firm(bidder,estate);ensureMAState(estate);
 bidder.plants[0].siteId='JP-YOK';bidder.plants[0].siteCountry='JP';syncWorldIdentities(estate);
 for(const f of estate.firms)f.auto=f===bidder;
 for(const tech of ['production-1','energy-1'])if(!bidder.research.tree.done.includes(tech))bidder.research.tree.done.push(tech);
 bidder.monthly.profit=1;
 const month=ym(estate.year,estate.month),lot={firmId:debtor.id,startedMonth:month,lastProcessedMonth:month,disposals:0,proceedsLocal:0,repaidLocal:0};
 debtor.lifecycle.phase='withdrawn';debtor.lifecycle.exited=month;phase7StopLiquidationPlants(estate,debtor);
 estate.bankruptcyLiquidations.push(lot);
 
 const cash=[acc(debtor,'cash'),acc(creditor,'cash'),acc(bidder,'cash')],principal=r.remaining;
 // A low book-value fork must leave the difference on the original
 // borrower and the lender's own loan ledger, not the asset purchaser.
 const low=structuredClone(estate),owner=company(debtor.id,low),lowLot=low.bankruptcyLiquidations.at(-1);
 const pledged=low.worldExpansion.internationalWarehouses[asset],half=Math.floor(principal/2),
  extra=pledged.assetValue-(pledged.accumulatedDepreciation??0)-half;
 post(owner,{depreciation:extra},{accdep:extra},'清算前減価償却','operating',low);
 pledged.accumulatedDepreciation=(pledged.accumulatedDepreciation??0)+extra;pledged.lastDepreciatedAt=month;
 const deficientCount=phase7SellEstateInternational(low,owner,lowLot,[],1);
 const deficient=lowLot.internationalSales?.at(-1)?.collateralSettlement;
 const deficiency=deficientCount===1&&deficient?.paid===half&&deficient.shortfall===principal-half&&deficient.surplus===0&&
  -acc(owner,'debt')===principal-half&&acc(company(creditor.id,low),'loanrec')===principal-half&&!acc(company(bidder.id,low),'debt');
 phase7ValidateEstateCreditors(low);phase7ValidateEstateFacilities(low);phase7ValidateBankLoans(low);
 const saleCount=phase7SellEstateInternational(estate,debtor,lot,[],1);
 const sale=lot.internationalSales?.at(-1),paid=Math.min(principal,lot.proceedsLocal);
 const securedSale=saleCount===1&&sale?.collateralSettlement?.paid===paid&&paid>0&&sale.collateralSettlement.shortfall===principal-paid&&
  sale.collateralSettlement.surplus===lot.proceedsLocal-paid&&acc(creditor,'cash')===cash[1]+paid&&
  acc(debtor,'cash')===cash[0]+lot.proceedsLocal-paid&&acc(bidder,'cash')===cash[2]-lot.proceedsLocal&&
  -acc(debtor,'debt')===principal-paid&&acc(creditor,'loanrec')===principal-paid&&!acc(bidder,'debt')&&phase7SellEstateInternational(estate,debtor,lot,[],1)===0;
 phase7ValidateEstateCreditors(estate);phase7ValidateEstateFacilities(estate);phase7ValidateBankLoans(estate);
 const forged=structuredClone(estate);
 if(sale)forged.bankruptcyLiquidations.at(-1).internationalSales.at(-1).collateralSettlement.shortfall++;
 const erased=structuredClone(estate);
 delete phase8PMIJournal(company(debtor.id,erased),sale.securedJournal).collateralSettlement;
 delete (erased.bankruptcyLiquidations.at(-1).internationalSales??erased.bankruptcyLiquidations.at(-1).toolSales).at(-1).collateralSettlement;
 const securedAudit=!!sale&&reject(()=>phase7ValidateEstateFacilities(forged))&&reject(()=>phase7ValidateEstateFacilities(erased));
 for(const scenario of [estate,low]){
  const reopened=parsePayload(savePayload(scenario));
  if(check(reopened).length||consolidate(reopened).errors.length)throw Error('担保処分の復元後に元帳が不整合');
  if(scenario===low){
   const firm=company(debtor.id,reopened),e=reopened.bankruptcyLiquidations.at(-1);
   const bank=reopened.worldExpansion.bankLoans.find(x=>x.id===id),unpaid=bank.remaining;
   const cash=acc(firm,'cash'),lender=company(creditor.id,reopened),prior=acc(lender,'cash');
   if(!unpaid||bank.allowance!==unpaid||unpaid!==deficient.shortfall)throw Error('残債・貸倒引当が不一致');
   phase7PayEstateCreditors(reopened,firm,e,[]);
   if(bank.remaining||bank.allowance||acc(firm,'debt')||acc(lender,'loanrec')||
    acc(firm,'cash')!==cash-unpaid||acc(lender,'cash')!==prior+unpaid||
    phase7PayEstateCreditors(reopened,firm,e,[])!==0)throw Error('残元本の追加弁済が不一致');
   parsePayload(savePayload(reopened));
  }
 }
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.internationalWarehouses[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===gross&&move.dep>=dep;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.internationalWarehouses[asset].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {deficiency,securedSale,securedAudit,offered,pending,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_iw)==13 and all(infrastructure_iw.values()),infrastructure_iw
        print("PASS Phase 6/8 completed IW borrower succession: 13/13")
        infrastructure_pg=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Generator borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.powerGenerators[asset.slice(4)],gross=before.assetValue,dep=before.accumulatedDepreciation??0;

 // Reuse the completed, financed asset in a liquidation fork.
 const estate=structuredClone(S),debtor=company(buyer.id,estate),creditor=company(bank.id,estate);
 const bidder=initFirm(estate,{name:'Secured asset bidder',country:'JP',industry:'service',seedBase:20000000});
 ensureV09Firm(bidder,estate);ensureMAState(estate);
 bidder.plants[0].siteId='JP-TOK';bidder.plants[0].siteCountry='JP';syncWorldIdentities(estate);
 for(const f of estate.firms)f.auto=f===bidder;
 for(const tech of ['production-1','energy-1'])if(!bidder.research.tree.done.includes(tech))bidder.research.tree.done.push(tech);
 bidder.monthly.profit=1;
 const month=ym(estate.year,estate.month),lot={firmId:debtor.id,startedMonth:month,lastProcessedMonth:month,disposals:0,proceedsLocal:0,repaidLocal:0};
 debtor.lifecycle.phase='withdrawn';debtor.lifecycle.exited=month;phase7StopLiquidationPlants(estate,debtor);
 estate.bankruptcyLiquidations.push(lot);
 post(bidder,{materials:1000},{cash:1000},'検証用燃料','operating',estate);bidder.stock[before.fuelProductId]={q:10,v:1000};
 const cash=[acc(debtor,'cash'),acc(creditor,'cash'),acc(bidder,'cash')],principal=r.remaining;
 // A low book-value fork must leave the difference on the original
 // borrower and the lender's own loan ledger, not the asset purchaser.
 const low=structuredClone(estate),owner=company(debtor.id,low),lowLot=low.bankruptcyLiquidations.at(-1);
 const pledged=low.worldExpansion.powerGenerators[asset.slice(4)],half=Math.floor(principal/2),
  extra=pledged.assetValue-(pledged.accumulatedDepreciation??0)-half;
 post(owner,{depreciation:extra},{accdep:extra},'清算前減価償却','operating',low);
 pledged.accumulatedDepreciation=(pledged.accumulatedDepreciation??0)+extra;pledged.lastDepreciatedAt=month;
 const deficientCount=phase7SellEstateTools(low,owner,lowLot,[],1,'GEN');
 const deficient=lowLot.toolSales?.at(-1)?.collateralSettlement;
 const deficiency=deficientCount===1&&deficient?.paid===half&&deficient.shortfall===principal-half&&deficient.surplus===0&&
  -acc(owner,'debt')===principal-half&&acc(company(creditor.id,low),'loanrec')===principal-half&&!acc(company(bidder.id,low),'debt');
 phase7ValidateEstateCreditors(low);phase7ValidateEstateFacilities(low);phase7ValidateBankLoans(low);
 const saleCount=phase7SellEstateTools(estate,debtor,lot,[],1,'GEN');
 const sale=lot.toolSales?.at(-1),paid=Math.min(principal,lot.proceedsLocal);
 const securedSale=saleCount===1&&sale?.collateralSettlement?.paid===paid&&paid>0&&sale.collateralSettlement.shortfall===principal-paid&&
  sale.collateralSettlement.surplus===lot.proceedsLocal-paid&&acc(creditor,'cash')===cash[1]+paid&&
  acc(debtor,'cash')===cash[0]+lot.proceedsLocal-paid&&acc(bidder,'cash')===cash[2]-lot.proceedsLocal&&
  -acc(debtor,'debt')===principal-paid&&acc(creditor,'loanrec')===principal-paid&&!acc(bidder,'debt')&&phase7SellEstateTools(estate,debtor,lot,[],1,'GEN')===0;
 phase7ValidateEstateCreditors(estate);phase7ValidateEstateFacilities(estate);phase7ValidateBankLoans(estate);
 const forged=structuredClone(estate);
 if(sale)forged.bankruptcyLiquidations.at(-1).toolSales.at(-1).collateralSettlement.shortfall++;
 const erased=structuredClone(estate);
 delete phase8PMIJournal(company(debtor.id,erased),sale.securedJournal).collateralSettlement;
 delete (erased.bankruptcyLiquidations.at(-1).internationalSales??erased.bankruptcyLiquidations.at(-1).toolSales).at(-1).collateralSettlement;
 const securedAudit=!!sale&&reject(()=>phase7ValidateEstateFacilities(forged))&&reject(()=>phase7ValidateEstateFacilities(erased));
 for(const scenario of [estate,low]){
  const reopened=parsePayload(savePayload(scenario));
  if(check(reopened).length||consolidate(reopened).errors.length)throw Error('担保処分の復元後に元帳が不整合');
  if(scenario===low){
   const firm=company(debtor.id,reopened),e=reopened.bankruptcyLiquidations.at(-1);
   const bank=reopened.worldExpansion.bankLoans.find(x=>x.id===id),unpaid=bank.remaining;
   const cash=acc(firm,'cash'),lender=company(creditor.id,reopened),prior=acc(lender,'cash');
   if(!unpaid||bank.allowance!==unpaid||unpaid!==deficient.shortfall)throw Error('残債・貸倒引当が不一致');
   phase7PayEstateCreditors(reopened,firm,e,[]);
   if(bank.remaining||bank.allowance||acc(firm,'debt')||acc(lender,'loanrec')||
    acc(firm,'cash')!==cash-unpaid||acc(lender,'cash')!==prior+unpaid||
    phase7PayEstateCreditors(reopened,firm,e,[])!==0)throw Error('残元本の追加弁済が不一致');
   parsePayload(savePayload(reopened));
  }
 }
 const currentBuyer=company(buyer.id,S),fuel=before.fuelProductId;
 post(currentBuyer,{materials:1000},{cash:1000},'検証用発電燃料','operating',S);currentBuyer.stock[fuel]??={q:0,v:0};currentBuyer.stock[fuel].q+=10;currentBuyer.stock[fuel].v+=1000;
 const generated=worldGeneratePower(S,currentBuyer.id,before.plantId,1);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.powerGenerators[asset.slice(4)],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===gross&&move.dep>=dep;
 const generationHistory=S.worldExpansion.energyReceipts.some(r=>r.id===generated.id&&r.ownerCompanyId===source.id)&&worldDomesticAssetOwnerAt(equipment,[],generated.id,S)===source.id;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.powerGenerators[asset.slice(4)].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {deficiency,securedSale,securedAudit,offered,pending,claim,assets,history,generationHistory,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_pg)==14 and all(infrastructure_pg.values()),infrastructure_pg
        print("PASS Phase 6/8 completed PG borrower succession: 14/14")
        infrastructure_paid_off_dw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.domesticWarehouses[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===gross&&move.dep>=dep;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.domesticWarehouses[asset].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_paid_off_dw)==11 and all(infrastructure_paid_off_dw.values()),infrastructure_paid_off_dw
        print("PASS Phase 6/8 paid-off DW asset succession: 11/11")
        infrastructure_paid_off_ir=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR','JP-US-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:'JP-US-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.internationalRoutes[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===gross&&move.dep>=dep;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.internationalRoutes[asset].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_paid_off_ir)==11 and all(infrastructure_paid_off_ir.values()),infrastructure_paid_off_ir
        print("PASS Phase 6/8 paid-off IR asset succession: 11/11")
        infrastructure_paid_off_iw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW','US-JP-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:'US-JP-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.internationalWarehouses[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===gross&&move.dep>=dep;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.internationalWarehouses[asset].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_paid_off_iw)==11 and all(infrastructure_paid_off_iw.values()),infrastructure_paid_off_iw
        print("PASS Phase 6/8 paid-off IW asset succession: 11/11")
        infrastructure_paid_off_pg=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Generator borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.powerGenerators[asset.slice(4)],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.powerGenerators[asset.slice(4)],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===gross&&move.dep>=dep;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.powerGenerators[asset.slice(4)].accumulatedDepreciation>oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_paid_off_pg)==11 and all(infrastructure_paid_off_pg.values()),infrastructure_paid_off_pg
        print("PASS Phase 6/8 paid-off PG asset succession: 11/11")
        infrastructure_retired_pg=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Generator borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.powerGenerators[asset.slice(4)],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 const currentBuyer=company(buyer.id,S),fuel=before.fuelProductId;
 post(currentBuyer,{materials:1000},{cash:1000},'検証用発電燃料','operating',S);currentBuyer.stock[fuel]??={q:0,v:0};currentBuyer.stock[fuel].q+=10;currentBuyer.stock[fuel].v+=1000;
 const generated=worldGeneratePower(S,currentBuyer.id,before.plantId,1);
 worldRetireEnergyAsset(S,currentBuyer.id,before.plantId,'generator');
 const retirement=before.retirementJournal,pre=phase8InfrastructureMoves(S,currentBuyer).find(m=>m.id===asset);
 const eligible=pre?.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===id;
 const unsafe=structuredClone(S);unsafe.worldExpansion.powerGenerators[asset.slice(4)].retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.powerGenerators[asset.slice(4)],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===0&&move.dep===0&&equipment.retirementJournal===retirement&&move.retirementJournal===retirement;
 const generationHistory=S.worldExpansion.energyReceipts.some(r=>r.id===generated.id&&r.ownerCompanyId===source.id)&&worldDomesticAssetOwnerAt(equipment,[],generated.id,S)===source.id;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.powerGenerators[asset.slice(4)].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {offered,pending,eligible,guarded,claim,assets,history,generationHistory,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_pg)==13 and all(infrastructure_retired_pg.values()),infrastructure_retired_pg
        print("PASS Phase 6/8 retired PG with outstanding loan: 13/13")
        infrastructure_retired_paid_pg=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Generator borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.powerGenerators[asset.slice(4)],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 const g=S.worldExpansion.powerGenerators[asset.slice(4)];
 worldRetireEnergyAsset(S,src.id,g.plantId,'generator');const retirement=g.retirementJournal;
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id&&m.gross===0&&m.dep===0&&m.retirementJournal===retirement);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.powerGenerators[asset.slice(4)],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.powerGenerators[asset.slice(4)].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_paid_pg)==11 and all(infrastructure_retired_paid_pg.values()),infrastructure_retired_paid_pg
        print("PASS Phase 6/8 retired PG with paid-off loan: 11/11")
        infrastructure_retired_drOutstanding=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 const src=company(buyer.id,S);worldRetireDomesticAsset(S,src.id,'route',asset);
 const retirement=before.retirementJournal,pre=phase8InfrastructureMoves(S,src).find(m=>m.id===asset);
 const eligible=pre?.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===id;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.domesticRoutes[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===0&&move.dep===0&&equipment.retirementJournal===retirement&&move.retirementJournal===retirement;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.domesticRoutes[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {offered,pending,eligible,guarded,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_drOutstanding)==12 and all(infrastructure_retired_drOutstanding.values()),infrastructure_retired_drOutstanding
        print("PASS Phase 6/8 retired construction drOutstanding: 12/12")
        infrastructure_retired_drPaidOff=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 worldRetireDomesticAsset(S,src.id,'route',asset);const retirement=phase8InfrastructureAssetById(S,asset).retirementJournal;
 delete phase8InfrastructureAssetById(S,asset).retirementJournal; // legacy save: recover the unique disposal journal.
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id&&m.gross===0&&m.dep===0&&m.retirementJournal===retirement);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.domesticRoutes[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.domesticRoutes[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,guarded,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_drPaidOff)==12 and all(infrastructure_retired_drPaidOff.values()),infrastructure_retired_drPaidOff
        print("PASS Phase 6/8 retired construction drPaidOff: 12/12")
        infrastructure_retired_dwOutstanding=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 const src=company(buyer.id,S);worldRetireDomesticAsset(S,src.id,'warehouse',asset);
 const retirement=before.retirementJournal,pre=phase8InfrastructureMoves(S,src).find(m=>m.id===asset);
 const eligible=pre?.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===id;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.domesticWarehouses[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===0&&move.dep===0&&equipment.retirementJournal===retirement&&move.retirementJournal===retirement;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.domesticWarehouses[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {offered,pending,eligible,guarded,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_dwOutstanding)==12 and all(infrastructure_retired_dwOutstanding.values()),infrastructure_retired_dwOutstanding
        print("PASS Phase 6/8 retired construction dwOutstanding: 12/12")
        infrastructure_retired_dwPaidOff=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.domesticWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 worldRetireDomesticAsset(S,src.id,'warehouse',asset);const retirement=phase8InfrastructureAssetById(S,asset).retirementJournal;
 delete phase8InfrastructureAssetById(S,asset).retirementJournal; // legacy save: recover the unique disposal journal.
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id&&m.gross===0&&m.dep===0&&m.retirementJournal===retirement);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.domesticWarehouses[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.domesticWarehouses[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,guarded,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_dwPaidOff)==12 and all(infrastructure_retired_dwPaidOff.values()),infrastructure_retired_dwPaidOff
        print("PASS Phase 6/8 retired construction dwPaidOff: 12/12")
        infrastructure_retired_irOutstanding=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR','JP-US-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:'JP-US-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 const src=company(buyer.id,S);worldRetireInternationalAsset(S,src.id,asset);
 const retirement=before.retirementJournal,pre=phase8InfrastructureMoves(S,src).find(m=>m.id===asset);
 const eligible=pre?.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===id;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.internationalRoutes[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===0&&move.dep===0&&equipment.retirementJournal===retirement&&move.retirementJournal===retirement;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.internationalRoutes[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {offered,pending,eligible,guarded,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_irOutstanding)==12 and all(infrastructure_retired_irOutstanding.values()),infrastructure_retired_irOutstanding
        print("PASS Phase 6/8 retired construction irOutstanding: 12/12")
        infrastructure_retired_irPaidOff=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR','JP-US-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:'JP-US-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalRoutes[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 worldRetireInternationalAsset(S,src.id,asset);const retirement=phase8InfrastructureAssetById(S,asset).retirementJournal;
 
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id&&m.gross===0&&m.dep===0&&m.retirementJournal===retirement);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.internationalRoutes[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.internationalRoutes[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,guarded,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_irPaidOff)==12 and all(infrastructure_retired_irPaidOff.values()),infrastructure_retired_irPaidOff
        print("PASS Phase 6/8 retired construction irPaidOff: 12/12")
        infrastructure_retired_iwOutstanding=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW','US-JP-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:'US-JP-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 const src=company(buyer.id,S);worldRetireInternationalAsset(S,src.id,asset);
 const retirement=before.retirementJournal,pre=phase8InfrastructureMoves(S,src).find(m=>m.id===asset);
 const eligible=pre?.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===id;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),row=S.worldExpansion.bankLoans.find(x=>x.id===id),source=company(buyer.id,S),target=company(survivor.id,S),active=target.loans.find(l=>l.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const claim=active?.parent===bank.id&&row.borrowerId===source.id&&!source.loans.some(l=>l.id===id)&&active.outstanding===row.remaining&&phase8LoanBorrowerAt(S,row)===target.id;
 const equipment=S.worldExpansion.internationalWarehouses[asset],move=done.succession.infrastructureMoves[0];
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&equipment.accumulatedDepreciation>=dep&&move.id===asset&&move.loanId===id&&move.gross===0&&move.dep===0&&equipment.retirementJournal===retirement&&move.retirementJournal===retirement;
 const history=S.worldExpansion.constructionContracts.find(x=>x.id===c.id).buyerId===source.id&&phase8LoanBorrowerAt(S,row,row.toJournal)===source.id&&worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===source.id;
 const prev=row.remaining,oldPay=row.payments.length,oldDep=equipment.accumulatedDepreciation;
 S=parsePayload(savePayload(S));await close();const rr=S.worldExpansion.bankLoans.find(x=>x.id===id),t=company(survivor.id,S);
 const repayment=rr.remaining<prev&&rr.payments.slice(oldPay).every(p=>t.journals.some(j=>j.id===p.borrowerJournal));
 const depreciation=S.worldExpansion.internationalWarehouses[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].gross++;
 return {offered,pending,eligible,guarded,claim,assets,history,repayment,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongGross:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_iwOutstanding)==12 and all(infrastructure_retired_iwOutstanding.values()),infrastructure_retired_iwOutstanding
        print("PASS Phase 6/8 retired construction iwOutstanding: 12/12")
        infrastructure_retired_iwPaidOff=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW','US-JP-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:'US-JP-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.internationalWarehouses[asset],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 // Move the fixture clock to contractual maturity; the actual month engine
 // posts the full principal, interest and allowance settlement.
 const due=r.due;S.year=Math.floor(due/12);S.month=due%12+1;S.monthCommitted=due-1;applyWorldHistory(S);syncWorldIdentities(S);
 await close();
 const settled=S.worldExpansion.bankLoans.find(x=>x.id===id),src=company(buyer.id,S);
 const payoff=settled.remaining===0&&!src.loans.some(l=>l.id===id)&&!check(S).length;
 if(!payoff)throw Error('payoff fixture failed');
 worldRetireInternationalAsset(S,src.id,asset);const retirement=phase8InfrastructureAssetById(S,asset).retirementJournal;
 
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,asset).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(m=>m.id===asset)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const snapshot=JSON.stringify(settled),candidate=phase8InfrastructureMoves(S,src);
 const eligible=candidate.some(m=>m.id===asset&&m.paidOff===true&&m.loanId===id&&m.gross===0&&m.dep===0&&m.retirementJournal===retirement);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),equipment=S.worldExpansion.internationalWarehouses[asset],target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(m=>m.id===asset);
 const assets=equipment.ownerCompanyId===target.id&&equipment.assetValue===gross&&move?.paidOff===true&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement;
 const debtUnchanged=JSON.stringify(S.worldExpansion.bankLoans.find(x=>x.id===id))===snapshot&&!done.succession.loanMoves.some(m=>m.id===id)&&!target.loans.some(l=>l.id===id);
 const history=worldDomesticAssetOwnerAt(equipment,[],S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).id,S)===buyer.id;
 const oldDep=equipment.accumulatedDepreciation;S=parsePayload(savePayload(S));await close();
 const depreciation=S.worldExpansion.internationalWarehouses[asset].accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves;
 const altered=structuredClone(S);delete groupMergerPlans(altered).find(p=>p.id===plan.id).succession.infrastructureMoves[0].paidOff;
 return {offered,pending,payoff,eligible,guarded,assets,debtUnchanged,history,depreciation,saved,missing:reject(()=>parsePayload(savePayload(bad))),wrongKind:reject(()=>parsePayload(savePayload(altered)))};
}""")
        assert len(infrastructure_retired_iwPaidOff)==12 and all(infrastructure_retired_iwPaidOff.values()),infrastructure_retired_iwPaidOff
        print("PASS Phase 6/8 retired construction iwPaidOff: 12/12")
        infrastructure_linked_transfer=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Linked transshipment succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=(name,country='JP')=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Transfer operator'),survivor=add('Successor'),importer=add('Seattle importer','US');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [survivor,importer])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=1920;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,survivor,importer]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 source.plants[0].siteId='JP-TOK';importer.plants[0].siteId='US-SEA';
 const terminal={id:'P'+S.seq++,name:'横浜新港',siteId:'JP-YOK',siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
 const cost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP');
 post(source,{ppe:cost},{cash:cost},'検証用の有償荷役拠点','investing',S);source.plants.push(terminal);syncPlant(source);syncWorldIdentities(S);
 for(const f of [source,importer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 const stock=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用調達','operating',S);f.stock[key]={q,v:amount}};
 for(const key of ['PRD-E16','PRD-E17','PRD-E18','PRD-E20'])stock(source,key,1,400);
 stock(source,'PRD-M14',10,100);stock(source,'PRD-R04',30,100);stock(importer,'PRD-E20',1,400);stock(importer,'PRD-E21',1,400);
 const profile='JP-US-YOKOHAMA-TRANSFER',depot=worldInstallDomesticWarehouse(S,source.id,terminal.id,'JP-YOKOHAMA-SHINKO'),route=worldInternationalRegisterRoute(S,source.id,profile);
 const warehouse=worldInternationalInstallWarehouse(S,importer.id,importer.plants[0].id,profile);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const reject=fn=>{try{fn();return false}catch{return true}};
 const linked=route.transferWarehouseId===depot.id&&phase8InfrastructureMoves(S,source).length===2;
 const transferTrial=structuredClone(S),tw=transferTrial.worldExpansion,wh=tw.domesticWarehouses[depot.id],terms=worldStorageTerms(tw,wh);
 const full=worldInternationalPlaceOrder(transferTrial,importer.id,{routeId:route.id,warehouseId:warehouse.id,
  productId:'PRD-M14',quantity:4,cargoLitres:16,unitPriceSeller:1200,maxPaymentBuyer:100000,orderDay:1,paymentDays:0});
 worldInternationalActOrder(transferTrial,source.id,full.id,'approve');worldResolvePhysicalOrders(transferTrial);
 if(worldDomesticWarehouseReservations(tw,depot.id)!==8||!worldInfrastructureWarehouseSaturated(tw,wh,terms,ym(1920,2)))
  throw Error('Intermodal rail capacity omitted from warehouse investment history');
 for(let m=2;m<=3;m++){
  transferTrial.month=m;transferTrial.monthCommitted=ym(1920,m)-1;applyWorldHistory(transferTrial);syncWorldIdentities(transferTrial);
  worldInternationalReceiveShipments(transferTrial);
 }
 if(worldDomesticWarehouseReservations(tw,depot.id)!==0||worldInfrastructureWarehouseSaturated(tw,wh,terms,ym(1921,3))
  ||!worldInfrastructureWarehouseSaturated(tw,wh,terms,ym(1921,2))||check(parsePayload(savePayload(transferTrial))).length)
  throw Error('Intermodal capacity after boarding or rolling year');
 const unsafe=structuredClone(S);unsafe.worldExpansion.domesticWarehouses[depot.id].retiredAt=ym(S.year,S.month);
 const noPartial=phase8InfrastructureMoves(unsafe,company(source.id,unsafe)).length===0;
 const opts={routeId:route.id,warehouseId:warehouse.id,productId:'PRD-M14',quantity:1,cargoLitres:2,unitPriceSeller:1200,maxPaymentBuyer:100000,paymentDays:60};
 const order=worldInternationalPlaceOrder(S,importer.id,opts);
 const openEligible=!reject(()=>siblingMergerEligibility(S,survivor,source,survivor))&&phase8LogisticsOrderMoves(S,source,survivor)?.some(m=>m.id===order.id&&m.role==='seller'&&m.assetId===route.id)===true;
 worldInternationalActOrder(S,source.id,order.id,'approve');await close();await close();
 const cargo=S.worldExpansion.internationalShipments.find(t=>t.orderId===order.id);
 if(!cargo)throw Error('shipment fixture missing');
 const transitEligible=!reject(()=>siblingMergerEligibility(S,company(survivor.id,S),company(source.id,S),company(survivor.id,S)))&&phase8InternationalCargoMoves(S,company(source.id,S),company(survivor.id,S))?.some(m=>m.id===cargo.id&&m.role==='seller'&&m.assetId===route.id)===true;
 const broken=structuredClone(S);broken.worldExpansion.domesticWarehouses[depot.id].retiredAt=ym(S.year,S.month);
 const transitBlocked=reject(()=>siblingMergerEligibility(broken,company(survivor.id,broken),company(source.id,broken),company(survivor.id,broken)));
 for(let i=0;i<12&&worldInternationalShipmentOutstanding(S.worldExpansion.internationalShipments.find(t=>t.id===cargo.id));i++)await close();
 const settled=S.worldExpansion.internationalShipments.find(t=>t.id===cargo.id);
 if(settled.status!=='DELIVERED'||worldInternationalShipmentOutstanding(settled))throw Error('delivery fixture incomplete: '+JSON.stringify(settled));
 const historySnapshot=JSON.stringify(settled);
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),after=S.worldExpansion,target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const d=after.domesticWarehouses[depot.id],q=after.internationalRoutes[route.id];
 const moved=done.succession.infrastructureMoves.length===2&&done.succession.infrastructureMoves.every(m=>m.direct===true&&m.loanId===undefined)&&d.ownerCompanyId===target.id&&q.ownerCompanyId===target.id&&q.transferWarehouseId===d.id;
 const history=worldDomesticAssetOwnerAt(d,[],depot.id,S)===source.id&&worldDomesticAssetOwnerAt(q,[],route.id,S)===source.id&&JSON.stringify(after.internationalShipments.find(t=>t.id===cargo.id))===historySnapshot;
 const usable=worldInternationalTransferWarehouse(S,target,worldInternationalProfile(q.profileId,S),q.transferWarehouseId)?.id===d.id;
 const bad=structuredClone(S);groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves.pop();
 const tampered=reject(()=>parsePayload(savePayload(bad)));
 S=parsePayload(savePayload(S));await close();
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {linked,noPartial,openEligible,transitEligible,transitBlocked,moved,history,usable,tampered,saved};
}""")
        assert len(infrastructure_linked_transfer)==10 and all(infrastructure_linked_transfer.values()),infrastructure_linked_transfer
        print("PASS Phase 6/8 linked route and transshipment depot succession: 10/10")
        purchased_succession=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Purchased logistics succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const original=add('Original owner'),source=add('Purchaser'),survivor=add('Successor'),final=add('Next purchaser');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [original,survivor,final])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,original,source,survivor,final]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [original,source,survivor,final]){
  f.plants[0].siteId='JP-TOK';f.plants[0].siteCountry='JP';
  const p={id:'P'+S.seq++,name:'横浜新港',siteId:'JP-YOK',siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
  const cost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP');
  post(f,{ppe:cost},{cash:cost},'検証用の有償荷役拠点','investing',S);f.plants.push(p);syncPlant(f);if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 }
 syncWorldIdentities(S);
 for(const [key,value] of [['PRD-E16',12000],['PRD-E17',1200],['PRD-E20',12000]]){post(original,{materials:value},{cash:value},'試験用調達','operating',S);original.stock[key]={q:1,v:value}}
 const profile='JP-SHIMBASHI-YOKOHAMA',terms=WORLD_DOMESTIC_CORRIDORS[profile];
 const route=worldRegisterDomesticRoute(S,original.id,terms.from,terms.to,terms.km,'VERIFIED',profile),depot=worldInstallDomesticWarehouse(S,original.id,original.plants[1].id,'JP-YOKOHAMA-SHINKO');
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const reject=fn=>{try{fn();return false}catch{return true}};
 await close();
 const sell=(kind,id,from,to,i)=>worldTransferDomesticAsset(S,{kind,assetId:id,fromCompanyId:from,toCompanyId:to,toPlantId:company(to,S).plants[i].id});
 const dr=sell('route',route.id,original.id,source.id,0),dw=sell('warehouse',depot.id,original.id,source.id,1);
 const basis=dr.net>0&&dw.net>0&&dr.dep>0&&dw.dep>0;
 await close();
 const movedBefore=phase8InfrastructureMoves(S,company(source.id,S));
 const candidates=movedBefore.length===2&&[dr,dw].every(e=>movedBefore.some(m=>m.saleId===e.id&&m.gross===e.net&&m.dep>0));
 const snapshot=JSON.stringify(S.worldExpansion.domesticAssetTransfers);
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),w=S.worldExpansion,target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const q=w.domesticRoutes[route.id],d=w.domesticWarehouses[depot.id];
 const moved=q.ownerCompanyId===target.id&&d.ownerCompanyId===target.id&&done.succession.infrastructureMoves.length===2&&done.succession.infrastructureMoves.every(m=>m.saleId&&m.loanId===undefined);
 const history=JSON.stringify(w.domesticAssetTransfers)===snapshot&&worldDomesticAssetOwnerAt(q,[dr],q.id,S)===original.id&&worldDomesticAssetOwnerAt(q,[dr],dr.id,S)===source.id;
 const book=q.assetValue===dr.net&&d.assetValue===dw.net&&q.accumulatedDepreciation>0&&d.accumulatedDepreciation>0;
 const bad=structuredClone(S);groupMergerPlans(bad).find(p=>p.id===plan.id).succession.infrastructureMoves[0].saleId='DT-1';
 const tampered=reject(()=>parsePayload(savePayload(bad)));
 S=parsePayload(savePayload(S));await close();
 const restored=!check(S).length&&!consolidate(S).errors.length;
 const later=sell('route',route.id,survivor.id,final.id,0);const laterDepot=sell('warehouse',depot.id,survivor.id,final.id,1);
 const resold=later.fromCompanyId===survivor.id&&laterDepot.fromCompanyId===survivor.id&&S.worldExpansion.domesticRoutes[route.id].ownerCompanyId===final.id;
 const saved=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return {basis,candidates,moved,history,book,tampered,restored,resold,saved};
}""")
        assert len(purchased_succession)==9 and all(purchased_succession.values()),purchased_succession
        print("PASS Phase 6/8 purchased logistics asset succession: 9/9")
        public_succession=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Generator borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,bankId:bank.id,loanBase:10000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),id=completed.funding.payment?.loanId,r=S.worldExpansion.bankLoans.find(x=>x.id===id);
 if(!r)throw Error('construction not completed: '+JSON.stringify(completed));
 const asset=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId;
 const before=S.worldExpansion.powerGenerators[asset.slice(4)],gross=before.assetValue,dep=before.accumulatedDepreciation??0;
 const currentBuyer=company(buyer.id,S),fuel=before.fuelProductId;
 const addStock=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用実物購入','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount;};
 addStock(currentBuyer,'PRD-M06',2,100);addStock(currentBuyer,fuel,100,100);
 const line=worldInstallPublicPowerLine(S,buyer.id,before.plantId,'JP-TOK');
 worldSetGridPlan(S,buyer.id,before.plantId,'fuel',3);
 const tax=120000,payer=company(root.id,S);
 post(payer,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);payer.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});
 await close();await close();
 const sale=S.worldExpansion.publicPowerSales.find(t=>t.lineId===line.id);
 if(!sale)throw Error('public supply missing');
 const original=JSON.stringify(sale);
 const current=company(buyer.id,S),moves=phase8InfrastructureMoves(S,current);
 const eligible=moves.length===2&&moves.some(m=>m.publicLine&&m.id===line.id)&&moves.some(m=>m.id===asset);
 const bad=structuredClone(S);bad.worldExpansion.publicPowerLines[line.id].retiredAt=ym(S.year,S.month);
 const noPartial=phase8InfrastructureMoves(bad,company(buyer.id,bad)).length===0;
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),w=S.worldExpansion,target=company(survivor.id,S),g=w.powerGenerators[asset.slice(4)],l=w.publicPowerLines[line.id];
 if(done.status!=='completed')throw Error(done.issue);
 const moved=done.succession.infrastructureMoves.length===2&&g.ownerCompanyId===target.id&&l.ownerCompanyId===target.id;
 const book=l.assetValue===line.assetValue&&l.accumulatedDepreciation>0&&g.assetValue===gross;
 const preserved=JSON.stringify(w.publicPowerSales.find(t=>t.id===sale.id))===original&&worldDomesticAssetOwnerAt(l,[],sale.id,S)===buyer.id;
 const borrower=phase8LoanBorrowerAt(S,w.bankLoans.find(x=>x.id===id))===target.id&&target.loans.some(x=>x.id===id);
 const tampered=structuredClone(S);groupMergerPlans(tampered).find(p=>p.id===plan.id).succession.infrastructureMoves.pop();
 const denied=reject(()=>parsePayload(savePayload(tampered)));
 const latest=w.publicPowerSales.length;
 S=parsePayload(savePayload(S));await close();
 const continued=S.worldExpansion.publicPowerSales.length>latest&&S.worldExpansion.energyReceipts.some(x=>x.id===S.worldExpansion.publicPowerSales.at(-1).parentReceiptId&&x.ownerCompanyId===target.id);
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {eligible,noPartial,moved,book,preserved,borrower,denied,continued,saved};
}""")
        assert len(public_succession)==9 and all(public_succession.values()),public_succession
        print("PASS Phase 6/8 linked generator and public power line succession: 9/9")
        power_offer_succession=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Power offer buyer succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Original recipient'),survivor=add('Successor recipient'),supplier=add('Independent generator');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [supplier,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,survivor,supplier]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');}
 const stock=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用購入','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
 stock(supplier,'PRD-E04',1,300);stock(supplier,'PRD-R04',100,20);stock(source,'PRD-M06',2,100);
 const a=supplier.plants[0],p=source.plants[0];
 worldInstallGenerator(S,supplier.id,a.id,'coal');worldSetGridPlan(S,supplier.id,a.id,'fuel',3);
 const options={sellerId:supplier.id,sourcePlantId:a.id,targetPlantId:p.id,requestKwh:10,unitPriceBase:3};
 const cancelled=worldOfferPowerSupply(S,source.id,options);worldCancelPowerOffer(S,source.id,cancelled.id);
 const c=worldOfferPowerSupply(S,source.id,options),snapshot=JSON.stringify(c);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id),w=S.worldExpansion,offer=w.powerSupplyContracts.find(x=>x.id===c.id),target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const preserved=JSON.stringify(offer)===snapshot&&offer.buyerId===source.id&&phase8PowerBuyerAt(S,offer)===target.id&&phase8PowerBuyerAt(S,offer,Number(offer.id.slice(4)))===source.id;
 const moved=done.succession.powerBuyerMoves.length===2&&target.plants.some(x=>x.id===p.id)&&phase8PowerBuyerAt(S,w.powerSupplyContracts.find(x=>x.id===cancelled.id))===target.id;
 const invalid=structuredClone(S);groupMergerPlans(invalid).find(x=>x.id===plan.id).succession.powerBuyerMoves.pop();
 const tamper=reject(()=>parsePayload(savePayload(invalid)));
 S=parsePayload(savePayload(S));
 const oldRights=reject(()=>worldCancelPowerOffer(S,source.id,c.id));
 const line=worldAcceptPowerSupply(S,supplier.id,c.id);
 const accepted=line.ownerCompanyId===target.id&&line.acquisitionJournal>done.succession.targetJournal&&S.worldExpansion.powerSupplyContracts.find(x=>x.id===c.id).buyerId===source.id;
 await close();
 const tx=S.worldExpansion.powerTransfers.find(x=>x.contractId===c.id);
 const paid=tx?.buyerId===target.id&&tx.sellerId===supplier.id&&company(target.id,S).journals.some(j=>j.id===tx.costReceipt.buyerJournal);
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const forged=structuredClone(S);forged.worldExpansion.powerLines[p.id].acquisitionJournal=done.succession.targetJournal;
 const badJournal=reject(()=>parsePayload(savePayload(forged)));
 return {preserved,moved,tamper,oldRights,accepted,paid,saved,badJournal};
}""")
        assert len(power_offer_succession)==8 and all(power_offer_succession.values()),power_offer_succession
        print("PASS Phase 6/8 unaccepted power buyer contract succession: 8/8")
        active_power_succession=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Power offer buyer succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Original recipient'),survivor=add('Successor recipient'),supplier=add('Independent generator');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [supplier,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,survivor,supplier]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');}
 const stock=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用購入','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
 stock(supplier,'PRD-E04',1,300);stock(supplier,'PRD-R04',100,20);stock(source,'PRD-M06',2,100);
 const a=supplier.plants[0],p=source.plants[0];
 worldInstallGenerator(S,supplier.id,a.id,'coal');worldSetGridPlan(S,supplier.id,a.id,'fuel',3);
 const options={sellerId:supplier.id,sourcePlantId:a.id,targetPlantId:p.id,requestKwh:10,unitPriceBase:3};
 const cancelled=worldOfferPowerSupply(S,source.id,options);worldCancelPowerOffer(S,source.id,cancelled.id);
 const c=worldOfferPowerSupply(S,source.id,options),snapshot=JSON.stringify(c);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const originalLine=worldAcceptPowerSupply(S,supplier.id,c.id),acquisition=originalLine.acquisitionJournal;
 // Simulate a valid legacy line whose acquisition journal was not yet indexed.
 delete originalLine.acquisitionJournal;
 await close();
 const previous=S.worldExpansion.powerTransfers.find(x=>x.contractId===c.id);
 if(!previous)throw Error('prior electricity delivery missing');
 const originalTransfer=JSON.stringify(previous),before=phase8InfrastructureMoves(S,company(source.id,S));
 const candidate=before.some(m=>m.id===originalLine.id&&m.acquisitionJournal===acquisition&&m.privateBuyerLine===true);
 const unknown=structuredClone(S),oldBuyer=company(source.id,unknown),asset=unknown.worldExpansion.powerLines[p.id];
 const badOrigin=oldBuyer.journals.find(j=>j.id===acquisition);badOrigin.text='不明';
 const guarded=!phase8InfrastructureMoves(unknown,oldBuyer).some(m=>m.id===asset.id);
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),w=S.worldExpansion,target=company(survivor.id,S),line=w.powerLines[p.id],contract=w.powerSupplyContracts.find(x=>x.id===c.id);
 if(done.status!=='completed')throw Error(done.issue);
 const moved=done.succession.powerBuyerMoves.length===2&&done.succession.infrastructureMoves.some(m=>m.id===line.id&&m.privateBuyerLine===true)
  &&line.ownerCompanyId===target.id&&line.sourceFirmId===supplier.id&&line.acquisitionJournal===acquisition&&contract.buyerId===source.id;
 const basis=line.assetValue===originalLine.assetValue&&line.accumulatedDepreciation>0;
 const history=JSON.stringify(w.powerTransfers.find(t=>t.id===previous.id))===originalTransfer&&phase8PowerBuyerAt(S,contract,previous.costReceipt.buyerJournal)===source.id&&worldDomesticAssetOwnerAt(line,[],previous.id,S)===source.id;
 const oldSource=company(source.id,S),oldJournal=oldSource.journals.find(j=>j.id===previous.costReceipt.buyerJournal);
 const originalPaid=oldJournal&&oldJournal.text.includes('法人間電力の実受電');
 const tampered=structuredClone(S);delete groupMergerPlans(tampered).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const rejected=reject(()=>parsePayload(savePayload(tampered)));
 const prior=w.powerTransfers.length;S=parsePayload(savePayload(S));await close();
 const after=S.worldExpansion.powerTransfers.at(-1);
 const continued=S.worldExpansion.powerTransfers.length>prior&&after.contractId===c.id&&after.buyerId===target.id&&company(target.id,S).journals.some(j=>j.id===after.costReceipt.buyerJournal);
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {candidate,guarded,moved,basis,history,originalPaid,rejected,continued,saved};
}""")
        assert len(active_power_succession)==9 and all(active_power_succession.values()),active_power_succession
        print("PASS Phase 6/8 active power buyer and private line succession: 9/9")
        for accept_before in (False, True):
            seller_succession=page.evaluate("""async(acceptBefore)=>{S=newWorldGame({country:'JP',name:'Power seller succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Original supplier'),survivor=add('Successor supplier'),buyer=add('Independent recipient');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,survivor,buyer]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');}
 const stock=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用購入','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
 stock(source,'PRD-E04',1,300);stock(source,'PRD-R04',100,20);stock(buyer,'PRD-M06',2,100);
 const a=source.plants[0],p=buyer.plants[0];
 const g=worldInstallGenerator(S,source.id,a.id,'coal'),journal=g.acquisitionJournal;delete g.acquisitionJournal;
 worldSetGridPlan(S,source.id,a.id,'fuel',3);
 const options={sellerId:source.id,sourcePlantId:a.id,targetPlantId:p.id,requestKwh:10,unitPriceBase:3};
 const cancelled=worldOfferPowerSupply(S,buyer.id,options);worldCancelPowerOffer(S,buyer.id,cancelled.id);
 const c=worldOfferPowerSupply(S,buyer.id,options);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 if(acceptBefore)worldAcceptPowerSupply(S,source.id,c.id);
 const snapshot=JSON.stringify(c);
 await close();
 const previous=S.worldExpansion.powerTransfers?.find(x=>x.contractId===c.id),historical=JSON.stringify(previous);
 if(acceptBefore&&!previous)throw Error('prior seller delivery missing');
 const candidate=phase8InfrastructureMoves(S,company(source.id,S)).some(m=>m.id===g.id&&m.directGenerator&&m.acquisitionJournal===journal);
 const invalid=structuredClone(S);company(source.id,invalid).journals.find(j=>j.id===journal).text='不明';
 const guarded=!phase8InfrastructureMoves(invalid,company(source.id,invalid)).some(m=>m.id===g.id);
 const self=phase8PowerMergerSelfContract(S,source.id,buyer.id)&&phase8PowerMergerSelfContract(S,buyer.id,source.id);
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),w=S.worldExpansion,target=company(survivor.id,S),contract=w.powerSupplyContracts.find(x=>x.id===c.id);
 if(done.status!=='completed')throw Error(done.issue);
 const moved=done.succession.powerSellerMoves.length===2&&done.succession.infrastructureMoves.some(m=>m.id===g.id&&m.directGenerator)
  &&w.powerGenerators[a.id].ownerCompanyId===target.id&&w.powerGenerators[a.id].acquisitionJournal===journal&&JSON.stringify(contract)===snapshot;
 const roles=phase8PowerSellerAt(S,contract)===target.id&&phase8PowerSellerAt(S,contract,Number(contract.id.slice(4)))===source.id&&phase8PowerSellerAt(S,w.powerSupplyContracts.find(x=>x.id===cancelled.id))===target.id;
 const history=!acceptBefore||(JSON.stringify(w.powerTransfers.find(x=>x.id===previous.id))===historical&&phase8PowerSellerAt(S,contract,previous.costReceipt.sellerJournal)===source.id&&company(source.id,S).journals.some(j=>j.id===previous.costReceipt.sellerJournal));
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.powerSellerMoves.pop();
 const tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const rights=acceptBefore||reject(()=>worldAcceptPowerSupply(S,source.id,c.id));
 if(!acceptBefore)worldAcceptPowerSupply(S,target.id,c.id);
 const line=S.worldExpansion.powerLines[p.id],bound=line.sourceFirmId===source.id&&phase8PowerLineSellerAt(S,line)===target.id;
 const prior=S.worldExpansion.powerTransfers?.length??0;await close();
 const after=S.worldExpansion.powerTransfers.at(-1);
 const paid=S.worldExpansion.powerTransfers.length>prior&&after.contractId===c.id&&after.sellerId===target.id&&after.buyerId===buyer.id&&company(target.id,S).journals.some(j=>j.id===after.costReceipt.sellerJournal);
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {candidate,guarded,self,moved,roles,history,tamper,rights,bound,paid,saved};
}""", accept_before)
            assert len(seller_succession)==11 and all(seller_succession.values()),seller_succession
        print("PASS Phase 6/8 offered and active power seller succession: 22/22")
        for grid_mode in (0, 1, 2):
            own_grid_succession=page.evaluate("""async(mode)=>{S=newWorldGame({country:'JP',name:'Own grid succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Original grid owner'),survivor=add('Grid successor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 executeMADeal(S,root.id,survivor.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');}
 const a=source.plants[0];a.siteId='JP-TOK';a.siteCountry='JP';
 const plant=(site,name)=>{const p={id:'P'+S.seq++,name,siteId:site,siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
  const cost=localFromBase(siteInvestmentQuote(site,'small','assembly',S),'JP');post(source,{ppe:cost},{cash:cost},'検証用の有償拠点','investing',S);source.plants.push(p);return p;};
 const b=plant('JP-TOK','Local receiver'),d=plant('JP-YOK','Regional receiver');syncPlant(source);syncWorldIdentities(S);
 const stock=(key,q,unit)=>{const amount=q*unit;post(source,{materials:amount},{cash:amount},'試験用購入','operating',S);const st=source.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
 stock('PRD-E04',1,300);stock('PRD-R04',100,20);stock('PRD-M06',10,100);stock('PRD-E29',1,200);
 const g=worldInstallGenerator(S,source.id,a.id,'coal'),l=worldInstallPowerLine(S,source.id,a.id,b.id),q=worldInstallPowerLine(S,source.id,a.id,d.id),u=worldInstallPublicPowerLine(S,source.id,a.id,'JP-TOK');
 worldSetGridPlan(S,source.id,a.id,'fuel',5);worldSetGridPlan(S,source.id,b.id,'request',5);worldSetGridPlan(S,source.id,d.id,'request',5);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const reject=fn=>{try{fn();return false}catch{return true}};
 await close();
 const prior=S.worldExpansion.powerTransfers.filter(x=>x.ownerCompanyId===source.id),historical=JSON.stringify(prior);
 if(!prior.some(x=>x.lineId===l.id)||!prior.some(x=>x.lineId===q.id))throw Error('own grid transfers missing');
 const w0=S.worldExpansion;
 delete w0.powerLines[b.id].acquisitionJournal; // recover a unique legacy acquisition journal
 if(mode>=1){worldRetireEnergyAsset(S,source.id,d.id,'line');worldRetirePublicPowerLine(S,source.id,u.id);}
 if(mode===2){worldRetireEnergyAsset(S,source.id,b.id,'line');worldRetireEnergyAsset(S,source.id,a.id,'generator');}
 const ids=[g.id,l.id,q.id,u.id],retired=mode===0?[]:mode===1?[q.id,u.id]:ids;
 const moves=phase8InfrastructureMoves(S,company(source.id,S));
 const complete=moves.length===4&&ids.every(id=>moves.some(m=>m.id===id));
 const basis=moves.every(m=>retired.includes(m.id)?m.gross===0&&m.dep===0&&Number.isSafeInteger(m.retirementJournal):m.gross>0&&m.dep>0&&m.retirementJournal===undefined);
 const damaged=structuredClone(S),broken=damaged.worldExpansion.powerLines[d.id];
 const badId=mode>=1?broken.retirementJournal:broken.acquisitionJournal;
 company(source.id,damaged).journals.find(j=>j.id===badId).text='破損証憑';
 const noPartial=!phase8InfrastructureMoves(damaged,company(source.id,damaged)).some(m=>ids.includes(m.id));
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),w=S.worldExpansion,target=company(survivor.id,S);
 if(done.status!=='completed')throw Error(done.issue);
 const records=[w.powerGenerators[a.id],w.powerLines[b.id],w.powerLines[d.id],w.publicPowerLines[u.id]];
 const moved=records.every(x=>x.ownerCompanyId===target.id)&&done.succession.infrastructureMoves.length===4&&target.plants.some(p=>p.id===d.id);
 const zero=done.succession.infrastructureMoves.every(m=>retired.includes(m.id)?m.gross===0&&m.dep===0&&Number.isSafeInteger(m.retirementJournal):m.gross>0);
 const preserved=JSON.stringify(w.powerTransfers.filter(x=>prior.some(y=>x.id===y.id)))===historical&&records.every(x=>worldDomesticAssetOwnerAt(x,[],'J-'+done.succession.sourceJournal,S)===source.id);
 const oldRights=reject(()=>worldSetGridPlan(S,source.id,a.id,'fuel',5));
 const forged=structuredClone(S),fm=groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(m=>m.id===q.id);fm.gross++;
 const tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));const n=S.worldExpansion.powerTransfers.length;await close();
 const after=S.worldExpansion.powerTransfers.slice(n),continued=mode===2?after.length===0:after.some(x=>x.lineId===l.id&&x.ownerCompanyId===target.id)&&(mode===0?after.some(x=>x.lineId===q.id):!after.some(x=>x.lineId===q.id));
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {complete,basis,noPartial,moved,zero,preserved,oldRights,tamper,continued,saved};
}""", grid_mode)
            assert len(own_grid_succession)==10 and all(own_grid_succession.values()),own_grid_succession
        print("PASS Phase 6/8 own grid and retired assets: 30/30")
        retired_receiver=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Power offer buyer succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Original recipient'),survivor=add('Successor recipient'),supplier=add('Independent generator');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [supplier,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,survivor,supplier]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');}
 const stock=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用購入','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
 stock(supplier,'PRD-E04',1,300);stock(supplier,'PRD-R04',100,20);stock(source,'PRD-M06',2,100);
 const a=supplier.plants[0],p=source.plants[0];
 worldInstallGenerator(S,supplier.id,a.id,'coal');worldSetGridPlan(S,supplier.id,a.id,'fuel',3);
 const options={sellerId:supplier.id,sourcePlantId:a.id,targetPlantId:p.id,requestKwh:10,unitPriceBase:3};
 const cancelled=worldOfferPowerSupply(S,source.id,options);worldCancelPowerOffer(S,source.id,cancelled.id);
 const c=worldOfferPowerSupply(S,source.id,options),snapshot=JSON.stringify(c);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const originalLine=worldAcceptPowerSupply(S,supplier.id,c.id),acquisition=originalLine.acquisitionJournal;
 // Simulate a valid legacy line whose acquisition journal was not yet indexed.
 delete originalLine.acquisitionJournal;
 await close();
 const previous=S.worldExpansion.powerTransfers.find(x=>x.contractId===c.id);
 if(!previous)throw Error('prior electricity delivery missing');
 worldRetireEnergyAsset(S,source.id,p.id,'line');
 const retired=S.worldExpansion.powerLines[p.id].retirementJournal;
 const originalTransfer=JSON.stringify(previous),before=phase8InfrastructureMoves(S,company(source.id,S));
 const candidate=before.some(m=>m.id===originalLine.id&&m.acquisitionJournal===acquisition&&m.privateBuyerLine===true&&m.gross===0&&m.dep===0&&m.retirementJournal===retired);
 const unknown=structuredClone(S),oldBuyer=company(source.id,unknown),asset=unknown.worldExpansion.powerLines[p.id];
 const badOrigin=oldBuyer.journals.find(j=>j.id===acquisition);badOrigin.text='不明';
 const guarded=!phase8InfrastructureMoves(unknown,oldBuyer).some(m=>m.id===asset.id);
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),w=S.worldExpansion,target=company(survivor.id,S),line=w.powerLines[p.id],contract=w.powerSupplyContracts.find(x=>x.id===c.id);
 if(done.status!=='completed')throw Error(done.issue);
 const moved=done.succession.powerBuyerMoves.length===2&&done.succession.infrastructureMoves.some(m=>m.id===line.id&&m.privateBuyerLine===true)
  &&line.ownerCompanyId===target.id&&line.sourceFirmId===supplier.id&&line.acquisitionJournal===acquisition&&contract.buyerId===source.id;
 const basis=line.assetValue===originalLine.assetValue&&line.accumulatedDepreciation>0&&line.retirementJournal===retired&&line.retiredAt!=null;
 const history=JSON.stringify(w.powerTransfers.find(t=>t.id===previous.id))===originalTransfer&&phase8PowerBuyerAt(S,contract,previous.costReceipt.buyerJournal)===source.id&&worldDomesticAssetOwnerAt(line,[],previous.id,S)===source.id;
 const oldSource=company(source.id,S),oldJournal=oldSource.journals.find(j=>j.id===previous.costReceipt.buyerJournal);
 const originalPaid=oldJournal&&oldJournal.text.includes('法人間電力の実受電');
 const tampered=structuredClone(S);delete groupMergerPlans(tampered).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const rejected=reject(()=>parsePayload(savePayload(tampered)));
 const prior=w.powerTransfers.length;S=parsePayload(savePayload(S));await close();
 const after=S.worldExpansion.powerTransfers.at(-1);
 const continued=S.worldExpansion.powerTransfers.length===prior&&after.contractId===c.id&&after.buyerId===source.id;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {candidate,guarded,moved,basis,history,originalPaid,rejected,continued,saved};
}""")
        assert len(retired_receiver)==9 and all(retired_receiver.values()),retired_receiver
        retired_supplier=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Power seller succession'});saveAuto=async()=>true;const acceptBefore=true,root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Original supplier'),survivor=add('Successor supplier'),buyer=add('Independent recipient');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,source.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,survivor,buyer]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');}
 const stock=(f,key,q,unit)=>{const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用購入','operating',S);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
 stock(source,'PRD-E04',1,300);stock(source,'PRD-R04',100,20);stock(buyer,'PRD-M06',2,100);
 const a=source.plants[0],p=buyer.plants[0];
 const g=worldInstallGenerator(S,source.id,a.id,'coal'),journal=g.acquisitionJournal;delete g.acquisitionJournal;
 worldSetGridPlan(S,source.id,a.id,'fuel',3);
 const options={sellerId:source.id,sourcePlantId:a.id,targetPlantId:p.id,requestKwh:10,unitPriceBase:3};
 const cancelled=worldOfferPowerSupply(S,buyer.id,options);worldCancelPowerOffer(S,buyer.id,cancelled.id);
 const c=worldOfferPowerSupply(S,buyer.id,options);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 if(acceptBefore)worldAcceptPowerSupply(S,source.id,c.id);
 const snapshot=JSON.stringify(c);
 await close();
 const previous=S.worldExpansion.powerTransfers?.find(x=>x.contractId===c.id),historical=JSON.stringify(previous);
 if(!previous)throw Error('prior seller delivery missing');
 worldRetireEnergyAsset(S,buyer.id,p.id,'line');worldRetireEnergyAsset(S,source.id,a.id,'generator');
 const retirement=S.worldExpansion.powerGenerators[a.id].retirementJournal;
 const candidate=phase8InfrastructureMoves(S,company(source.id,S)).some(m=>m.id===g.id&&m.directGenerator&&m.acquisitionJournal===journal&&m.gross===0&&m.dep===0&&m.retirementJournal===retirement);
 const invalid=structuredClone(S);company(source.id,invalid).journals.find(j=>j.id===journal).text='不明';
 const guarded=!phase8InfrastructureMoves(invalid,company(source.id,invalid)).some(m=>m.id===g.id);
 const self=phase8PowerMergerSelfContract(S,source.id,buyer.id)&&phase8PowerMergerSelfContract(S,buyer.id,source.id);
 const plan=startGroupMerger(S,survivor.id,source.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),w=S.worldExpansion,target=company(survivor.id,S),contract=w.powerSupplyContracts.find(x=>x.id===c.id);
 if(done.status!=='completed')throw Error(done.issue);
 const moved=done.succession.powerSellerMoves.length===2&&done.succession.infrastructureMoves.some(m=>m.id===g.id&&m.directGenerator)
  &&w.powerGenerators[a.id].ownerCompanyId===target.id&&w.powerGenerators[a.id].acquisitionJournal===journal&&JSON.stringify(contract)===snapshot;
 const roles=phase8PowerSellerAt(S,contract)===target.id&&phase8PowerSellerAt(S,contract,Number(contract.id.slice(4)))===source.id&&phase8PowerSellerAt(S,w.powerSupplyContracts.find(x=>x.id===cancelled.id))===target.id;
 const history=!acceptBefore||(JSON.stringify(w.powerTransfers.find(x=>x.id===previous.id))===historical&&phase8PowerSellerAt(S,contract,previous.costReceipt.sellerJournal)===source.id&&company(source.id,S).journals.some(j=>j.id===previous.costReceipt.sellerJournal));
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.powerSellerMoves.pop();
 const tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const rights=acceptBefore||reject(()=>worldAcceptPowerSupply(S,source.id,c.id));
 if(!acceptBefore)worldAcceptPowerSupply(S,target.id,c.id);
 const line=S.worldExpansion.powerLines[p.id],bound=line.sourceFirmId===source.id&&phase8PowerLineSellerAt(S,line)===target.id;
 const prior=S.worldExpansion.powerTransfers?.length??0;await close();
 const after=S.worldExpansion.powerTransfers.at(-1);
 const paid=S.worldExpansion.powerTransfers.length===prior&&after.contractId===c.id&&after.sellerId===source.id&&S.worldExpansion.powerGenerators[a.id].retirementJournal===retirement;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {candidate,guarded,self,moved,roles,history,tamper,rights,bound,paid,saved};
}""")
        assert len(retired_supplier)==11 and all(retired_supplier.values()),retired_supplier
        print("PASS Phase 6/8 retired private contract buyer and seller succession: 20/20")
        autonomous=page.evaluate("""async()=>{
          S=newWorldGame({country:'JP',name:'Domestic freight customer'});saveAuto=async()=>true;
          S.year=1980;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);
          const buyer=company(S.playerId,S),bid=buyer.id,plant=buyer.plants[0],bp=plant.id;
          plant.siteId='JP-NGO';
          const carrier=initFirm(S,{name:'Autonomous road operator',country:'JP',industry:'service',seedBase:10000000});
          const builder=initFirm(S,{name:'Autonomous contractor',country:'JP',industry:'service',seedBase:10000000});
          const cid=carrier.id,sid=builder.id,sp=builder.plants[0].id;
          for(const f of [buyer,carrier,builder])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
          for(const f of [carrier,builder]){f.staff.production=20;f.staffTarget.production=20;}
          syncWorldIdentities(S);
          const add=(f,id,q,unit)=>{
            const amount=q*unit;post(f,{materials:amount},{cash:amount},'試験用有償調達','operating',S);f.stock[id]={q,v:amount};
          };
          add(buyer,'PRD-E20',1,400);add(carrier,'PRD-E15',1,800);
          add(carrier,'PRD-R22',100,100);add(carrier,'PRD-M16',50,20);
          add(builder,'PRD-E14',1,300);add(builder,'PRD-E15',1,800);
          add(builder,'PRD-M03',4,20);add(builder,'PRD-M09',4,10);
          const corridor='JP-TOMEI-TOKYO-KOMAKI';
          const route=worldRegisterDomesticRoute(S,cid,'JP-TOK','JP-NGO',347,'VERIFIED',corridor);
          const warehouse=worldInstallDomesticWarehouse(S,bid,bp,'JP-NAGOYA-SILO'),wid=warehouse.id;
          const order=(routeId,quantity)=>worldPlaceDomesticOrder(S,bid,{routeId,warehouseId:wid,
            productId:'PRD-R22',quantity,unitPrice:300,maxFreight:1000000});
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
          // Real calendar credit sale with two receipt dates. The carrier
          // cannot fund expansion on uncollected revenue. A paid partial lot
          // does count, even if the outstanding cargo is later refunded.
          const creditCase=split=>{
            const g=structuredClone(S),w=g.worldExpansion;
            const date=m=>{g.month=m;g.monthCommitted=ym(g.year,m)-1;applyWorldHistory(g);syncWorldIdentities(g);};
            const o=worldPlaceDomesticOrder(g,bid,{routeId:route.id,warehouseId:wid,productId:'PRD-R22',
              quantity:8,unitPrice:300,maxFreight:1000000,orderDay:15,paymentDays:90});
            worldDepreciateInfrastructure(g);worldResolvePhysicalOrders(g);
            const t=w.domesticShipments[0],c={buyerId:cid,kind:'DR',profileId:corridor,fee:100000};
            if(o.status!=='PARTIAL'||t.quantity!==5)throw Error('Missing capacity pressure '+JSON.stringify(o));
            const h=w.domesticWarehouses[wid],terms=worldStorageTerms(w,h);
            date(2);
            worldAcceptDomesticShipment(g,bid,t.id,split?4:5);
            date(3);
            const snapshot=JSON.stringify(g);
            if(worldConstructionPayback(g,c)!==null||worldPlanAiInfrastructure(g).length||snapshot!==JSON.stringify(g))
              throw Error('Investment on unpaid domestic freight');
            date(4);worldSettleDomesticCredit(g);
            if(!worldDomesticFunded(t)||worldConstructionPayback(g,c)!==null)throw Error('Unclosed funding month');
            worldPlaceDomesticOrder(g,bid,{routeId:route.id,warehouseId:wid,productId:'PRD-R22',
              quantity:4,unitPrice:300,maxFreight:1000000,orderDay:15,paymentDays:0});
            worldResolvePhysicalOrders(g);
            const extra=w.domesticShipments[1];
            date(5);worldAcceptDomesticShipment(g,bid,extra.id,4);
            const paid=split?worldDomesticCargoPortion(t,0,4):t;
            if(worldConstructionPayback(g,c)?.gross!==paid.freightCost/12||worldPlanAiInfrastructure(g).length)
              throw Error('Unprofitable expansion or unclosed receipt');
            date(6);
            const pb=worldConstructionPayback(g,c),created=worldPlanAiInfrastructure(g);
            if(!(pb?.gross===(paid.freightCost+extra.freightCost)/12&&pb.fuel===(paid.fuelBookCost+extra.fuelBookCost)/12&&pb.months>0
              &&created.length===1&&created[0].buyerId===cid&&created[0].status==='ACTIVE'
              &&!worldPlanAiInfrastructure(g).length))throw Error('Missing paid lot investment '+JSON.stringify({pb,created}));
            if(split){
              if(worldInfrastructureWarehouseSaturated(w,h,terms,ym(1981,5)))throw Error('Released cargo still counted');
              worldRefundDomesticShipment(g,t.id);
              date(7);
              if(JSON.stringify(pb)!==JSON.stringify(worldConstructionPayback(g,c)))throw Error('Refund displaced paid lot');
            }
            if(check(parsePayload(savePayload(g))).length||consolidate(g).errors.length)throw Error('Credit investment restore');
          };
          creditCase(false);creditCase(true);
          order(route.id,6);await close();
          order(route.id,6);for(let i=0;i<6;i++)await close();
          const w=S.worldExpansion,job=(w.constructionContracts??[]).find(x=>x.buyerId===cid&&x.sellerId===sid&&x.profileId===corridor);
          const historic=w.domesticOrders.filter(x=>x.routeId===route.id);
          const realDemand=historic.length===2&&historic.every(x=>x.status==='PARTIAL'&&x.acceptedQty<6)
            &&w.domesticShipments.filter(x=>x.routeId===route.id&&x.status==='DELIVERED').length===2;
          if(!job)return {realDemand,orders:historic.map(x=>[x.status,x.acceptedQty]),shipments:w.domesticShipments,
            payback:worldConstructionPayback(S,{buyerId:cid,kind:'DR',profileId:corridor,fee:100000}),events:S.lastReport.events};
          const receipt=w.constructionReceipts.find(x=>x.id===job.receiptId),newRoute=w.domesticRoutes[receipt?.assetId];
          const autoBuild=job.status==='COMPLETE'&&job.work.length===2&&newRoute?.ownerCompanyId===cid
            &&w.constructionMachines[sp].ownerCompanyId===sid&&company(sid,S).stock['PRD-E14'].q===0;
          const accepted=order(newRoute.id,1);
          await close();await close();await close();
          const used=S.worldExpansion.domesticShipments.some(t=>t.orderId===accepted.id&&t.routeId===newRoute.id&&t.status==='DELIVERED');
          const clean=!check(parsePayload(savePayload(S))).length&&consolidate(S).cf.reconciled;
          return {realDemand,autoBuild,used,clean};
        }""")
        assert len(autonomous)==4 and all(autonomous.values()),autonomous
        print("PASS Phase 6 AI freight investment: unpaid, paid, split and residual refund, capacity release, save")
        print("PASS Phase 6 autonomous infrastructure: prior partial orders, actual freight receipts, AI construction and operation")
        cash_construction_dr=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===gross&&pre.loanId===undefined;
 const unsafe=structuredClone(S);unsafe.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id).amount++;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===gross&&move.dep>=0&&move.dep<=gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation>=oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_construction_dr)==12 and all(cash_construction_dr.values()),cash_construction_dr
        print("PASS Phase 6/8 cash-funded DR construction asset succession: 12/12")
        cash_construction_dw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===gross&&pre.loanId===undefined;
 const unsafe=structuredClone(S);unsafe.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id).amount++;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===gross&&move.dep>=0&&move.dep<=gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation>=oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_construction_dw)==12 and all(cash_construction_dw.values()),cash_construction_dw
        print("PASS Phase 6/8 cash-funded DW construction asset succession: 12/12")
        cash_construction_ir=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR','JP-US-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:'JP-US-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===gross&&pre.loanId===undefined;
 const unsafe=structuredClone(S);unsafe.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id).amount++;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===gross&&move.dep>=0&&move.dep<=gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation>=oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_construction_ir)==12 and all(cash_construction_ir.values()),cash_construction_ir
        print("PASS Phase 6/8 cash-funded IR construction asset succession: 12/12")
        cash_construction_iw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW','US-JP-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:'US-JP-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===gross&&pre.loanId===undefined;
 const unsafe=structuredClone(S);unsafe.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id).amount++;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===gross&&move.dep>=0&&move.dep<=gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation>=oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_construction_iw)==12 and all(cash_construction_iw.values()),cash_construction_iw
        print("PASS Phase 6/8 cash-funded IW construction asset succession: 12/12")
        cash_construction_pg=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Generator borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===gross&&pre.loanId===undefined;
 const unsafe=structuredClone(S);unsafe.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id).amount++;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===gross&&move.dep>=0&&move.dep<=gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation>=oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_construction_pg)==12 and all(cash_construction_pg.values()),cash_construction_pg
        print("PASS Phase 6/8 cash-funded PG construction asset succession: 12/12")
        cash_retired_dr=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 worldRetireDomesticAsset(S,source.id,'route',assetId);const retirement=asset.retirementJournal;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===undefined;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,assetId).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement&&equipment.assetValue===gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_retired_dr)==12 and all(cash_retired_dr.values()),cash_retired_dr
        print("PASS Phase 6/8 cash-funded retired DR construction asset succession: 12/12")
        cash_retired_dw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 worldRetireDomesticAsset(S,source.id,'warehouse',assetId);const retirement=asset.retirementJournal;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===undefined;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,assetId).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement&&equipment.assetValue===gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_retired_dw)==12 and all(cash_retired_dw.values()),cash_retired_dw
        print("PASS Phase 6/8 cash-funded retired DW construction asset succession: 12/12")
        cash_retired_ir=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR','JP-US-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:'JP-US-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 worldRetireInternationalAsset(S,source.id,assetId);const retirement=asset.retirementJournal;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===undefined;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,assetId).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement&&equipment.assetValue===gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_retired_ir)==12 and all(cash_retired_ir.values()),cash_retired_ir
        print("PASS Phase 6/8 cash-funded retired IR construction asset succession: 12/12")
        cash_retired_iw=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW','US-JP-SEATTLE-STEAM').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:'US-JP-SEATTLE-STEAM',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 worldRetireInternationalAsset(S,source.id,assetId);const retirement=asset.retirementJournal;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===undefined;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,assetId).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement&&equipment.assetValue===gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_retired_iw)==12 and all(cash_retired_iw.values()),cash_retired_iw
        print("PASS Phase 6/8 cash-funded retired IW construction asset succession: 12/12")
        cash_retired_pg=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Generator borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000});
 const reject=fn=>{try{fn();return false}catch{return true}};
 const offered=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 worldAcceptConstructionContract(S,seller.id,c.id);
 const pending=!reject(()=>startGroupMerger(structuredClone(S),survivor.id,buyer.id,survivor.id));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();await close();
 const completed=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);
 if(completed?.status!=='COMPLETE'||!receipt||receipt.funding!==undefined)throw Error('cash construction not completed');
 const assetId=receipt.assetId,source=company(buyer.id,S),asset=phase8InfrastructureAssetById(S,assetId),gross=asset.assetValue;
 worldRetireEnergyAsset(S,source.id,asset.plantId,'generator');const retirement=asset.retirementJournal;
 const origin=JSON.stringify(receipt),contract=JSON.stringify(completed),pre=phase8InfrastructureMoves(S,source).find(x=>x.id===assetId);
 const eligible=pre?.cashConstructionReceiptId===receipt.id&&pre.gross===0&&pre.dep===0&&pre.retirementJournal===retirement&&pre.loanId===undefined;
 const unsafe=structuredClone(S);phase8InfrastructureAssetById(unsafe,assetId).retirementJournal=1;
 const guarded=!phase8InfrastructureMoves(unsafe,company(buyer.id,unsafe)).some(x=>x.id===assetId)&&reject(()=>startGroupMerger(unsafe,survivor.id,buyer.id,survivor.id));
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===plan.id),equipment=phase8InfrastructureAssetById(S,assetId);
 if(done.status!=='completed')throw Error(done.issue);
 const move=done.succession.infrastructureMoves.find(x=>x.id===assetId);
 const transferred=equipment.ownerCompanyId===survivor.id&&move?.cashConstructionReceiptId===receipt.id&&move.gross===0&&move.dep===0&&move.retirementJournal===retirement&&equipment.retirementJournal===retirement&&equipment.assetValue===gross;
 const unchanged=JSON.stringify(S.worldExpansion.constructionReceipts.find(x=>x.id===receipt.id))===origin&&JSON.stringify(S.worldExpansion.constructionContracts.find(x=>x.id===c.id))===contract;
 const historical=worldDomesticAssetOwnerAt(equipment,[],receipt.id,S)===buyer.id;
 const noDebt=!company(survivor.id,S).loans.some(x=>x.infrastructureContractId===c.id)&&!(S.worldExpansion.bankLoans??[]).some(x=>x.infrastructureContractId===c.id);
 S=parsePayload(savePayload(S));const oldDep=phase8InfrastructureAssetById(S,assetId).accumulatedDepreciation;await close();
 const next=phase8InfrastructureAssetById(S,assetId),depreciation=next.ownerCompanyId===survivor.id&&next.accumulatedDepreciation===oldDep;
 const saved=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(x=>x.id===plan.id).succession.infrastructureMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.infrastructureMoves.find(x=>x.id===assetId).cashConstructionReceiptId='ICR-1';
 return {offered,pending,eligible,guarded,transferred,unchanged,historical,noDebt,depreciation,saved,missing:reject(()=>parsePayload(savePayload(missing))),forged:reject(()=>parsePayload(savePayload(forged)))};
}""")
        assert len(cash_retired_pg)==12 and all(cash_retired_pg.values()),cash_retired_pg
        print("PASS Phase 6/8 cash-funded retired PG construction asset succession: 12/12")
        construction_buyer_dr_offered_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldAcceptConstructionContract(S,seller.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dr_offered_complete")
        assert len(construction_buyer_dr_offered_complete)==12 and all(construction_buyer_dr_offered_complete.values()),construction_buyer_dr_offered_complete
        print("PASS Phase 6/8 DR construction buyer offered_complete: 12/12")
        construction_buyer_dr_offered_cancel=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dr_offered_cancel")
        assert len(construction_buyer_dr_offered_cancel)==12 and all(construction_buyer_dr_offered_cancel.values()),construction_buyer_dr_offered_cancel
        print("PASS Phase 6/8 DR construction buyer offered_cancel: 12/12")
        construction_buyer_dr_active_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dr_active_complete")
        assert len(construction_buyer_dr_active_complete)==12 and all(construction_buyer_dr_active_complete.values()),construction_buyer_dr_active_complete
        print("PASS Phase 6/8 DR construction buyer active_complete: 12/12")
        construction_buyer_dr_active_fail=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 const contractor=company(seller.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dr_active_fail")
        assert len(construction_buyer_dr_active_fail)==12 and all(construction_buyer_dr_active_fail.values()),construction_buyer_dr_active_fail
        print("PASS Phase 6/8 DR construction buyer active_fail: 12/12")
        construction_buyer_dw_offered_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldAcceptConstructionContract(S,seller.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dw_offered_complete")
        assert len(construction_buyer_dw_offered_complete)==12 and all(construction_buyer_dw_offered_complete.values()),construction_buyer_dw_offered_complete
        print("PASS Phase 6/8 DW construction buyer offered_complete: 12/12")
        construction_buyer_dw_offered_cancel=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dw_offered_cancel")
        assert len(construction_buyer_dw_offered_cancel)==12 and all(construction_buyer_dw_offered_cancel.values()),construction_buyer_dw_offered_cancel
        print("PASS Phase 6/8 DW construction buyer offered_cancel: 12/12")
        construction_buyer_dw_active_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dw_active_complete")
        assert len(construction_buyer_dw_active_complete)==12 and all(construction_buyer_dw_active_complete.values()),construction_buyer_dw_active_complete
        print("PASS Phase 6/8 DW construction buyer active_complete: 12/12")
        construction_buyer_dw_active_fail=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 const contractor=company(seller.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_dw_active_fail")
        assert len(construction_buyer_dw_active_fail)==12 and all(construction_buyer_dw_active_fail.values()),construction_buyer_dw_active_fail
        print("PASS Phase 6/8 DW construction buyer active_fail: 12/12")
        construction_buyer_ir_offered_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldAcceptConstructionContract(S,seller.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_ir_offered_complete")
        assert len(construction_buyer_ir_offered_complete)==12 and all(construction_buyer_ir_offered_complete.values()),construction_buyer_ir_offered_complete
        print("PASS Phase 6/8 IR construction buyer offered_complete: 12/12")
        construction_buyer_ir_offered_cancel=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_ir_offered_cancel")
        assert len(construction_buyer_ir_offered_cancel)==12 and all(construction_buyer_ir_offered_cancel.values()),construction_buyer_ir_offered_cancel
        print("PASS Phase 6/8 IR construction buyer offered_cancel: 12/12")
        construction_buyer_ir_active_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_ir_active_complete")
        assert len(construction_buyer_ir_active_complete)==12 and all(construction_buyer_ir_active_complete.values()),construction_buyer_ir_active_complete
        print("PASS Phase 6/8 IR construction buyer active_complete: 12/12")
        construction_buyer_ir_active_fail=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 const contractor=company(seller.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_ir_active_fail")
        assert len(construction_buyer_ir_active_fail)==12 and all(construction_buyer_ir_active_fail.values()),construction_buyer_ir_active_fail
        print("PASS Phase 6/8 IR construction buyer active_fail: 12/12")
        construction_buyer_iw_offered_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldAcceptConstructionContract(S,seller.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_iw_offered_complete")
        assert len(construction_buyer_iw_offered_complete)==12 and all(construction_buyer_iw_offered_complete.values()),construction_buyer_iw_offered_complete
        print("PASS Phase 6/8 IW construction buyer offered_complete: 12/12")
        construction_buyer_iw_offered_cancel=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_iw_offered_cancel")
        assert len(construction_buyer_iw_offered_cancel)==12 and all(construction_buyer_iw_offered_cancel.values()),construction_buyer_iw_offered_cancel
        print("PASS Phase 6/8 IW construction buyer offered_cancel: 12/12")
        construction_buyer_iw_active_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_iw_active_complete")
        assert len(construction_buyer_iw_active_complete)==12 and all(construction_buyer_iw_active_complete.values()),construction_buyer_iw_active_complete
        print("PASS Phase 6/8 IW construction buyer active_complete: 12/12")
        construction_buyer_iw_active_fail=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 const contractor=company(seller.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_iw_active_fail")
        assert len(construction_buyer_iw_active_fail)==12 and all(construction_buyer_iw_active_fail.values()),construction_buyer_iw_active_fail
        print("PASS Phase 6/8 IW construction buyer active_fail: 12/12")
        construction_seller_dr_offered_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldAcceptConstructionContract(S,seller.id,c.id));worldAcceptConstructionContract(S,survivor.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dr_offered_complete")
        assert len(construction_seller_dr_offered_complete)==13 and all(construction_seller_dr_offered_complete.values()),construction_seller_dr_offered_complete
        print("PASS Phase 6/8 DR construction seller offered_complete: 13/13")
        construction_seller_dr_offered_cancel=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dr_offered_cancel")
        assert len(construction_seller_dr_offered_cancel)==13 and all(construction_seller_dr_offered_cancel.values()),construction_seller_dr_offered_cancel
        print("PASS Phase 6/8 DR construction seller offered_cancel: 13/13")
        construction_seller_dr_active_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dr_active_complete")
        assert len(construction_seller_dr_active_complete)==13 and all(construction_seller_dr_active_complete.values()),construction_seller_dr_active_complete
        print("PASS Phase 6/8 DR construction seller active_complete: 13/13")
        construction_seller_dr_active_fail=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 const contractor=company(survivor.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(survivor.id,S),'worldConstructionWip')===0&&company(survivor.id,S).journals.some(j=>j.id===final.lossJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dr_active_fail")
        assert len(construction_seller_dr_active_fail)==13 and all(construction_seller_dr_active_fail.values()),construction_seller_dr_active_fail
        print("PASS Phase 6/8 DR construction seller active_fail: 13/13")
        construction_seller_dw_offered_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldAcceptConstructionContract(S,seller.id,c.id));worldAcceptConstructionContract(S,survivor.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dw_offered_complete")
        assert len(construction_seller_dw_offered_complete)==13 and all(construction_seller_dw_offered_complete.values()),construction_seller_dw_offered_complete
        print("PASS Phase 6/8 DW construction seller offered_complete: 13/13")
        construction_seller_dw_offered_cancel=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dw_offered_cancel")
        assert len(construction_seller_dw_offered_cancel)==13 and all(construction_seller_dw_offered_cancel.values()),construction_seller_dw_offered_cancel
        print("PASS Phase 6/8 DW construction seller offered_cancel: 13/13")
        construction_seller_dw_active_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dw_active_complete")
        assert len(construction_seller_dw_active_complete)==13 and all(construction_seller_dw_active_complete.values()),construction_seller_dw_active_complete
        print("PASS Phase 6/8 DW construction seller active_complete: 13/13")
        construction_seller_dw_active_fail=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 const contractor=company(survivor.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(survivor.id,S),'worldConstructionWip')===0&&company(survivor.id,S).journals.some(j=>j.id===final.lossJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_dw_active_fail")
        assert len(construction_seller_dw_active_fail)==13 and all(construction_seller_dw_active_fail.values()),construction_seller_dw_active_fail
        print("PASS Phase 6/8 DW construction seller active_fail: 13/13")
        construction_seller_ir_offered_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldAcceptConstructionContract(S,seller.id,c.id));worldAcceptConstructionContract(S,survivor.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_ir_offered_complete")
        assert len(construction_seller_ir_offered_complete)==13 and all(construction_seller_ir_offered_complete.values()),construction_seller_ir_offered_complete
        print("PASS Phase 6/8 IR construction seller offered_complete: 13/13")
        construction_seller_ir_offered_cancel=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_ir_offered_cancel")
        assert len(construction_seller_ir_offered_cancel)==13 and all(construction_seller_ir_offered_cancel.values()),construction_seller_ir_offered_cancel
        print("PASS Phase 6/8 IR construction seller offered_cancel: 13/13")
        construction_seller_ir_active_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_ir_active_complete")
        assert len(construction_seller_ir_active_complete)==13 and all(construction_seller_ir_active_complete.values()),construction_seller_ir_active_complete
        print("PASS Phase 6/8 IR construction seller active_complete: 13/13")
        construction_seller_ir_active_fail=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 const contractor=company(survivor.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(survivor.id,S),'worldConstructionWip')===0&&company(survivor.id,S).journals.some(j=>j.id===final.lossJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_ir_active_fail")
        assert len(construction_seller_ir_active_fail)==13 and all(construction_seller_ir_active_fail.values()),construction_seller_ir_active_fail
        print("PASS Phase 6/8 IR construction seller active_fail: 13/13")
        construction_seller_iw_offered_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldAcceptConstructionContract(S,seller.id,c.id));worldAcceptConstructionContract(S,survivor.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_iw_offered_complete")
        assert len(construction_seller_iw_offered_complete)==13 and all(construction_seller_iw_offered_complete.values()),construction_seller_iw_offered_complete
        print("PASS Phase 6/8 IW construction seller offered_complete: 13/13")
        construction_seller_iw_offered_cancel=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_iw_offered_cancel")
        assert len(construction_seller_iw_offered_cancel)==13 and all(construction_seller_iw_offered_cancel.values()),construction_seller_iw_offered_cancel
        print("PASS Phase 6/8 IW construction seller offered_cancel: 13/13")
        construction_seller_iw_active_complete=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_iw_active_complete")
        assert len(construction_seller_iw_active_complete)==13 and all(construction_seller_iw_active_complete.values()),construction_seller_iw_active_complete
        print("PASS Phase 6/8 IW construction seller active_complete: 13/13")
        construction_seller_iw_active_fail=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 const contractor=company(survivor.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(survivor.id,S),'worldConstructionWip')===0&&company(survivor.id,S).journals.some(j=>j.id===final.lossJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_iw_active_fail")
        assert len(construction_seller_iw_active_fail)==13 and all(construction_seller_iw_active_fail.values()),construction_seller_iw_active_fail
        print("PASS Phase 6/8 IW construction seller active_fail: 13/13")
        construction_both_dr_buyer_first=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===target.id&&phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===seller.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionBuyerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_dr_buyer_first")
        assert len(construction_both_dr_buyer_first)==12 and all(construction_both_dr_buyer_first.values()),construction_both_dr_buyer_first
        print("PASS Phase 6/8 DR both construction parties buyer_first: 12/12")
        construction_both_dr_seller_first=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E16',1,400);stock('PRD-E17',1,120);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DR',profileId:'JP-SHIMBASHI-YOKOHAMA',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,sellerSurvivor.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===source.id&&phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===buyer.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionSellerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_dr_seller_first")
        assert len(construction_both_dr_seller_first)==12 and all(construction_both_dr_seller_first.values()),construction_both_dr_seller_first
        print("PASS Phase 6/8 DR both construction parties seller_first: 12/12")
        construction_both_dw_buyer_first=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===target.id&&phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===seller.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionBuyerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_dw_buyer_first")
        assert len(construction_both_dw_buyer_first)==12 and all(construction_both_dw_buyer_first.values()),construction_both_dw_buyer_first
        print("PASS Phase 6/8 DW both construction parties buyer_first: 12/12")
        construction_both_dw_seller_first=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'DW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-YOK';f.plants[0].siteCountry='JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'DW','JP-YOKOHAMA-SHINKO').equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'DW',profileId:'JP-YOKOHAMA-SHINKO',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,sellerSurvivor.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===source.id&&phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===buyer.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionSellerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_dw_seller_first")
        assert len(construction_both_dw_seller_first)==12 and all(construction_both_dw_seller_first.values()),construction_both_dw_seller_first
        print("PASS Phase 6/8 DW both construction parties seller_first: 12/12")
        construction_both_ir_buyer_first=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===target.id&&phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===seller.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionBuyerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_ir_buyer_first")
        assert len(construction_both_ir_buyer_first)==12 and all(construction_both_ir_buyer_first.values()),construction_both_ir_buyer_first
        print("PASS Phase 6/8 IR both construction parties buyer_first: 12/12")
        construction_both_ir_seller_first=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IR borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IR',(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IR',profileId:(grantEra?'UK-FR-CHANNEL-1994':'JP-US-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,sellerSurvivor.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===source.id&&phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===buyer.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionSellerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_ir_seller_first")
        assert len(construction_both_ir_seller_first)==12 and all(construction_both_ir_seller_first.values()),construction_both_ir_seller_first
        print("PASS Phase 6/8 IR both construction parties seller_first: 12/12")
        construction_both_iw_buyer_first=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===target.id&&phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===seller.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionBuyerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_iw_buyer_first")
        assert len(construction_both_iw_buyer_first)==12 and all(construction_both_iw_buyer_first.values()),construction_both_iw_buyer_first
        print("PASS Phase 6/8 IW both construction parties buyer_first: 12/12")
        construction_both_iw_seller_first=run_construction_succession(page,"""async fundingMode=>{const grantEra=fundingMode==='grant'||fundingMode==='both';S=newWorldGame({country:grantEra?'UK':'JP',name:'IW borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:grantEra?'UK':'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=grantEra?2001:1935;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller]){f.plants[0].siteId=grantEra?'UK-LON':'JP-YOK';f.plants[0].siteCountry=grantEra?'UK':'JP';}syncWorldIdentities(S);
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);for(const key of worldConstructionTerms(S,'IW',(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM')).equipment)stock(key,1,400);stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'IW',profileId:(grantEra?'FR-UK-CHANNEL-1994':'US-JP-SEATTLE-STEAM'),buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,sellerSurvivor.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===source.id&&phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===buyer.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionSellerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_iw_seller_first")
        assert len(construction_both_iw_seller_first)==12 and all(construction_both_iw_seller_first.values()),construction_both_iw_seller_first
        print("PASS Phase 6/8 IW both construction parties seller_first: 12/12")
        construction_buyer_pg_offered_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldAcceptConstructionContract(S,seller.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_pg_offered_complete")
        assert len(construction_buyer_pg_offered_complete)==12 and all(construction_buyer_pg_offered_complete.values()),construction_buyer_pg_offered_complete
        print("PASS Phase 6/8 PG buyer_pg_offered_complete: 12/12")
        construction_buyer_pg_offered_cancel=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_pg_offered_cancel")
        assert len(construction_buyer_pg_offered_cancel)==12 and all(construction_buyer_pg_offered_cancel.values()),construction_buyer_pg_offered_cancel
        print("PASS Phase 6/8 PG buyer_pg_offered_cancel: 12/12")
        construction_buyer_pg_active_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===survivor.id&&receipt.sellerId===seller.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===survivor.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_pg_active_complete")
        assert len(construction_buyer_pg_active_complete)==12 and all(construction_buyer_pg_active_complete.values()),construction_buyer_pg_active_complete
        print("PASS Phase 6/8 PG buyer_pg_active_complete: 12/12")
        construction_buyer_pg_active_fail=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.buyerPlantId;
 const eligible=phase8ConstructionBuyerMoves(S,buyer,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionBuyerMoves(S,buyer,seller)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,buyer.id,buyer.plants[0]);
 const plan=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionBuyerMoves?.some(x=>x.id===c.id)&&phase8ConstructionBuyerAt(S,row)===survivor.id&&row.buyerId===buyer.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionBuyerAt(S,row,p.succession.sourceJournal)===buyer.id&&phase8ConstructionBuyerAt(S,row,p.succession.targetJournal+1)===survivor.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionBuyerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionBuyerMoves[0].id='CC-1';
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,buyer.id,c.id));
 const contractor=company(seller.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,progress,missing,tamper,former,terminal,clean,...audit};
} """,12,"construction_buyer_pg_active_fail")
        assert len(construction_buyer_pg_active_fail)==12 and all(construction_buyer_pg_active_fail.values()),construction_buyer_pg_active_fail
        print("PASS Phase 6/8 PG buyer_pg_active_fail: 12/12")
        construction_seller_pg_offered_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldAcceptConstructionContract(S,seller.id,c.id));worldAcceptConstructionContract(S,survivor.id,c.id);
 
 await close();await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_pg_offered_complete")
        assert len(construction_seller_pg_offered_complete)==13 and all(construction_seller_pg_offered_complete.values()),construction_seller_pg_offered_complete
        print("PASS Phase 6/8 PG seller_pg_offered_complete: 13/13")
        construction_seller_pg_offered_cancel=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='OFFERED'&&row.work.length===0&&row.bookCost===0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));worldCancelConstructionOffer(S,survivor.id,c.id);
 
 
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='CANCELLED'&&Number.isSafeInteger(final.closedSequence)&&!receipt;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_pg_offered_cancel")
        assert len(construction_seller_pg_offered_cancel)==13 and all(construction_seller_pg_offered_cancel.values()),construction_seller_pg_offered_cancel
        print("PASS Phase 6/8 PG seller_pg_offered_cancel: 13/13")
        construction_seller_pg_active_complete=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===buyer.id&&receipt.sellerId===survivor.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===buyer.id&&company(survivor.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&acc(company(survivor.id,S),'worldConstructionWip')===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_pg_active_complete")
        assert len(construction_seller_pg_active_complete)==13 and all(construction_seller_pg_active_complete.values()),construction_seller_pg_active_complete
        print("PASS Phase 6/8 PG seller_pg_active_complete: 13/13")
        construction_seller_pg_active_fail=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving lender');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [buyer,bank,survivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,seller.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(c),plantId=c.sellerPlantId,machine=S.worldExpansion.constructionMachines[plantId],machineId=machine.id;
 const eligible=phase8ConstructionSellerMoves(S,seller,survivor)?.some(x=>x.id===c.id);
 const self=phase8ConstructionSellerMoves(S,seller,buyer)===null;
 const protectedPlant=worldDomesticBlocksReorganization(S,seller.id,seller.plants[0]);
 const plan=startGroupMerger(S,survivor.id,seller.id,survivor.id);
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let n=0;n<plan.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const p=groupMergerPlans(S).find(x=>x.id===plan.id),row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 if(p.status!=='completed')throw Error(p.issue);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const carried=p.succession.constructionSellerMoves?.some(x=>x.id===c.id&&x.bookCost===row.bookCost)&&phase8ConstructionSellerAt(S,row)===survivor.id&&row.sellerId===seller.id&&company(survivor.id,S).plants.some(p=>p.id===plantId);
 const historical=phase8ConstructionSellerAt(S,row,p.succession.sourceJournal)===seller.id&&phase8ConstructionSellerAt(S,row,p.succession.targetJournal+1)===survivor.id&&worldDomesticAssetOwnerAt(S.worldExpansion.constructionMachines[plantId],[],machineId,S)===seller.id;
 const original=JSON.parse(snapshot),terms=['id','kind','profileId','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===original[k]);
 const asset=S.worldExpansion.constructionMachines[plantId],machineCarried=asset.ownerCompanyId===survivor.id&&p.succession.infrastructureMoves?.some(x=>x.id===machineId&&x.constructionMachine===true);
 const progress=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost>0&&acc(company(seller.id,S),'worldConstructionWip')===0&&acc(company(survivor.id,S),'worldConstructionWip')===row.bookCost;
 const bad=structuredClone(S);delete groupMergerPlans(bad).find(x=>x.id===plan.id).succession.constructionSellerMoves;
 const forged=structuredClone(S);groupMergerPlans(forged).find(x=>x.id===plan.id).succession.constructionSellerMoves[0].bookCost++;
 const missing=reject(()=>parsePayload(savePayload(bad))),tamper=reject(()=>parsePayload(savePayload(forged)));
 S=parsePayload(savePayload(S));
 const former=reject(()=>worldCancelConstructionOffer(S,seller.id,c.id));
 const contractor=company(survivor.id,S);contractor.staff.production=0;contractor.staffTarget.production=0;
 await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===c.id),receipt=(S.worldExpansion.constructionReceipts??[]).find(x=>x.contractId===c.id);
 const terminal=final.status==='FAILED'&&Number.isSafeInteger(final.closedSequence)&&!receipt&&acc(company(survivor.id,S),'worldConstructionWip')===0&&company(survivor.id,S).journals.some(j=>j.id===final.lossJournal);
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {eligible,self,protectedPlant,carried,historical,original:terms,machineCarried,progress,missing,tamper,former,terminal,clean,...audit};
} """,13,"construction_seller_pg_active_fail")
        assert len(construction_seller_pg_active_fail)==13 and all(construction_seller_pg_active_fail.values()),construction_seller_pg_active_fail
        print("PASS Phase 6/8 PG seller_pg_active_fail: 13/13")
        construction_both_pg_buyer_first=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,seller.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===target.id&&phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===seller.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionBuyerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_pg_buyer_first")
        assert len(construction_both_pg_buyer_first)==12 and all(construction_both_pg_buyer_first.values()),construction_both_pg_buyer_first
        print("PASS Phase 6/8 PG both_pg_buyer_first: 12/12")
        construction_both_pg_seller_first=run_construction_succession(page,"""async fundingMode=>{S=newWorldGame({country:'JP',name:'Infrastructure borrower succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const buyer=add('Infrastructure customer'),seller=add('Infrastructure contractor'),bank=add('Infrastructure lender'),survivor=add('Surviving buyer'),sellerSurvivor=add('Surviving contractor');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [bank,survivor,sellerSurvivor])executeMADeal(S,root.id,f.id,100,2.5);
 post(sellerSurvivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,sellerSurvivor.id,seller.id,100,2.5);
 post(survivor,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);executeMADeal(S,survivor.id,buyer.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,buyer,seller,bank,survivor,sellerSurvivor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [buyer,seller])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 seller.staff.production=15;seller.staffTarget.production=15;
 const stock=(key,q,unit)=>{const amount=q*unit;post(seller,{materials:amount},{cash:amount},'試験用調達','operating',S);seller.stock[key]={q,v:amount}};
 stock('PRD-E14',1,300);stock('PRD-E04',1,400);if(!buyer.research.tree.done.includes('energy-1'))buyer.research.tree.done.push('energy-1');stock('PRD-M03',4,20);stock('PRD-M09',4,10);
 worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const funded=fundingMode!=='cash',wantGrant=fundingMode==='grant'||fundingMode==='both',wantLoan=fundingMode==='loan'||fundingMode==='both';
 const fundingOptions=funded?{grantRequested:wantGrant,bankId:wantLoan?bank.id:null,loanBase:wantLoan?10000:0}:{};
 const fundTax=()=>{if(!wantGrant)return;const f=company(S.playerId,S),tax=20000000;post(f,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);f.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});};
 if(wantGrant){fundTax();const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));}
 const c=worldPlaceConstructionContract(S,buyer.id,{kind:'PG',profileId:'JP-TOK',buyerPlantId:buyer.plants[0].id,sellerId:seller.id,sellerPlantId:seller.plants[0].id,feeBase:40000,...fundingOptions});
 const fundingGuard=!funded||(wantLoan?phase8ConstructionBuyerMoves(S,company(buyer.id,S),company(bank.id,S))===null&&phase8ConstructionSellerMoves(S,company(seller.id,S),company(bank.id,S))===null&&worldDomesticBlocksReorganization(S,bank.id,null,true):worldConstructionGrantAvailable(S,c,company(buyer.id,S).country,ym(S.year,S.month))>0);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const old=JSON.parse(JSON.stringify(c)),machine=S.worldExpansion.constructionMachines[c.sellerPlantId],machineId=machine.id;
 const close=async()=>{const m=S.monthCommitted;fundTax();await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const first=startGroupMerger(S,sellerSurvivor.id,seller.id,sellerSurvivor.id);
 for(let n=0;n<first.duration;n++)await close();
 const firstDone=groupMergerPlans(S).find(x=>x.id===first.id);if(firstDone.status!=='completed')throw Error(firstDone.issue);
 S=parsePayload(savePayload(S));
 const second=startGroupMerger(S,survivor.id,buyer.id,survivor.id);
 for(let n=0;n<second.duration-1;n++)await close();
 worldAcceptConstructionContract(S,sellerSurvivor.id,c.id);
 await close();
 const secondDone=groupMergerPlans(S).find(x=>x.id===second.id);if(secondDone.status!=='completed')throw Error(secondDone.issue);
 const row=S.worldExpansion.constructionContracts.find(x=>x.id===c.id);
 const source=company(sellerSurvivor.id,S),target=company(survivor.id,S);
 const preFunding=!funded||row.funding?.payment===null&&!(S.worldExpansion.bankLoans??[]).some(r=>r.infrastructureContractId===row.id),beforeApproval=JSON.stringify(row.funding?.approval??null);
 const roles=phase8ConstructionBuyerAt(S,row)===target.id&&phase8ConstructionSellerAt(S,row)===source.id;
 const history=phase8ConstructionBuyerAt(S,row,firstDone.succession.sourceJournal)===buyer.id&&phase8ConstructionSellerAt(S,row,firstDone.succession.sourceJournal)===seller.id;
 const between=phase8ConstructionSellerAt(S,row,secondDone.succession.sourceJournal)===source.id&&phase8ConstructionBuyerAt(S,row,secondDone.succession.sourceJournal)===buyer.id;
 const original=['id','buyerId','sellerId','buyerPlantId','sellerPlantId','fee','feeBase','offeredAt','duration','workers'].every(k=>row[k]===old[k]);
 const work=row.status==='ACTIVE'&&row.work.length===1&&row.bookCost===acc(source,'worldConstructionWip')&&acc(company(seller.id,S),'worldConstructionWip')===0;
 const equipment=S.worldExpansion.constructionMachines[row.sellerPlantId],machineHeld=equipment.id===machineId&&equipment.ownerCompanyId===source.id&&worldDomesticAssetOwnerAt(equipment,[],machineId,S)===seller.id;
 const before=JSON.stringify(row.work[0]);S=parsePayload(savePayload(S));await close();
 const final=S.worldExpansion.constructionContracts.find(x=>x.id===row.id),receipt=S.worldExpansion.constructionReceipts.find(x=>x.contractId===row.id);
 const terminal=final.status==='COMPLETE'&&receipt?.buyerId===target.id&&receipt.sellerId===source.id&&phase8InfrastructureAssetById(S,receipt.assetId).ownerCompanyId===target.id;
 const unchanged=JSON.stringify(final.work[0])===before;
 const accounts=acc(company(source.id,S),'worldConstructionWip')===0&&company(source.id,S).journals.some(j=>j.id===receipt.costReceipt.sellerJournal)&&company(target.id,S).journals.some(j=>j.id===receipt.costReceipt.buyerJournal);
 const evidence=funded?(wantLoan?phase8InfrastructureLenderEligible(S,S.worldExpansion.bankLoans.find(r=>r.id===receipt.funding.loanId)):receipt.funding.grant>0&&receipt.funding.loanId===null):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,receipt.assetId),receipt,receipt.amount);
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(x=>x.id===first.id);delete plan.succession.constructionSellerMoves;
 const missing=reject(()=>parsePayload(savePayload(bad)));
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 const audit={};
 if(funded){
  const o=final.funding,approval=o.approval,payment=o.payment,loan=(S.worldExpansion.bankLoans??[]).find(r=>r.infrastructureContractId===final.id);
  audit.fundingGuard=fundingGuard;
  audit.preFunding=preFunding;
  audit.fundingTerms=o.grantRequested===wantGrant&&o.bankId===(wantLoan?bank.id:null)&&o.loanBase===(wantLoan?10000:0)
   &&(beforeApproval==='null'||JSON.stringify(approval)===beforeApproval)
   &&(final.status==='CANCELLED'?approval===null:approval&&approval.grant+approval.loan+approval.own===final.fee&&((approval.grant>0)===wantGrant)&&((approval.loan>0)===wantLoan));
  const match=worldServiceJournalMatcher(S),completed=final.status==='COMPLETE';
  audit.paymentEvidence=completed?!!payment&&receipt.funding.grant===approval.grant&&receipt.funding.loanId===payment.loanId
   &&(wantGrant?match(company(receipt.buyerId,S),payment.grantJournal,final.finishedAt,approval.grant,'cash','otherRevenue','investing'):payment.grantJournal===null)
   &&(wantLoan?!!loan&&phase8InfrastructureLenderEligible(S,loan)&&loan.borrowerId===receipt.buyerId&&loan.bankId===bank.id&&loan.remaining===approval.loan
    &&match(company(receipt.buyerId,S),payment.borrowerJournal,final.finishedAt,approval.loan,'cash','debt','financing')
    &&match(company(bank.id,S),payment.lenderJournal,final.finishedAt,approval.loan,'loanrec','cash','investing'):!loan&&payment.loanId===null&&payment.lenderJournal===null&&payment.borrowerJournal===null)
   :!receipt&&!loan&&payment===null;
  const badFunding=structuredClone(S),badRow=badFunding.worldExpansion.constructionContracts.find(x=>x.id===final.id);
  if(completed){if(wantLoan)badRow.funding.payment.borrowerJournal++;else badRow.funding.payment.grantJournal++;}else badRow.funding.loanBase=-1;
  audit.fundingTamper=reject(()=>parsePayload(savePayload(badFunding)));
  if(completed){
   const previous=loan?.remaining,loanId=loan?.id,assetId=receipt.assetId,ownerId=receipt.buyerId;
   S=parsePayload(savePayload(S));await close();
   const nextLoan=(S.worldExpansion.bankLoans??[]).find(r=>r.id===loanId),nextAsset=phase8InfrastructureAssetById(S,assetId);
   audit.fundingContinuation=(wantLoan?!!nextLoan&&nextLoan.remaining<previous&&nextLoan.payments.some(p=>p.kind==='principal'&&company(ownerId,S).journals.some(j=>j.id===p.borrowerJournal)):(S.worldExpansion.bankLoans??[]).every(r=>r.infrastructureContractId!==final.id))
    &&nextAsset.ownerCompanyId===ownerId&&worldInfrastructurePublicLock(S,nextAsset)===wantGrant&&!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
  }else audit.fundingContinuation=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 }
 return {roles,history,between,original,work,machineHeld,terminal,unchanged,accounts,evidence,missing,clean,...audit};
}""",12,"construction_both_pg_seller_first")
        assert len(construction_both_pg_seller_first)==12 and all(construction_both_pg_seller_first.values()),construction_both_pg_seller_first
        print("PASS Phase 6/8 PG both_pg_seller_first: 12/12")
        assert not errors,errors
        print("PASS Phase 6 construction: 11 checks, UI, real monthly work, completion, failed contract, fixed upkeep, accounting and restore")
        browser.close()

if __name__=="__main__":main()
