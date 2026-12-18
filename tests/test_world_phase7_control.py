"""Phase 7 SPEC-126: actual paid purchases, control boundaries and save checks."""
import os
import shutil
from pathlib import Path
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
        # SPEC-084: exercise the actual capital page and its delegated click handler.
        for pct in (5, 35):
            for factor in (80, 120):
                before=page.evaluate("""({pct,factor})=>{
 S=newWorldGame({country:'JP',name:'SPEC084 primary issuance'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='capital';
 const root=company(S.playerId,S),target=S.firms.find(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 post(root,{cash:1000000000},{capital:1000000000},'検証資本','financing',S);
 executeMADeal(S,root.id,target.id,80,2.5);VIEW_FIRM=target.id;render();
 const q=capitalQuote(S,target,pct,factor/100);
 return {id:target.id,root:root.id,cash:acc(target,'cash'),capital:acc(target,'capital'),shares:target.sharesOutstanding,
 rootCash:acc(root,'cash'),rootCount:target.shareRegistry.owners.find(o=>o.id===root.id).count,
 publicCount:target.shareRegistry.owners.find(o=>o.id==='PUBLIC').count,
 history:S.capitalHistory.length,seq:S.seq,q};
}""",{"pct":pct,"factor":factor})
                page.locator("#capitalIssuePct").select_option(str(pct))
                page.locator("#capitalIssueFactor").select_option(str(factor))
                page.locator("#capitalInvestor").select_option("institutional")
                page.locator('[data-action="issueShares"]').click()
                proof=page.evaluate("""before=>{
 const target=company(before.id,S),root=company(before.root,S),q=before.q,entry=S.capitalHistory[0];
 const journal=target.journals.find(j=>j.id>=before.seq&&j.text.startsWith('外部向け新株発行：'));
 const loaded=parsePayload(savePayload(S)),saved=company(before.id,loaded);
 return {cash:acc(target,'cash')-before.cash===q.proceedsLocal,
 capital:before.capital-acc(target,'capital')===q.proceedsLocal,shares:target.sharesOutstanding===before.shares+q.newShares,
 parentCash:acc(root,'cash')===before.rootCash,rootCount:target.shareRegistry.owners.find(o=>o.id===root.id).count===before.rootCount,
 publicCount:target.shareRegistry.owners.find(o=>o.id==='PUBLIC').count===before.publicCount+q.newShares,
 dilution:target.owners.find(o=>o.id===root.id).econ===before.rootCount/q.postShares,
 control:controller(S,target.id)===(before.rootCount/q.postShares>=.7),
 history:S.capitalHistory.length===before.history+1&&entry.firmId===target.id&&entry.actor==='player'&&entry.proceedsLocal===q.proceedsLocal&&entry.newShares===q.newShares,
 journal:journal?.kind==='financing'&&journal.dr.length===1&&journal.cr.length===1&&journal.dr[0][0]==='cash'&&journal.cr[0][0]==='capital'&&journal.dr[0][1]===q.proceedsLocal&&journal.cr[0][1]===q.proceedsLocal,
 restored:acc(saved,'cash')===acc(target,'cash')&&acc(saved,'capital')===acc(target,'capital')&&JSON.stringify(saved.shareRegistry)===JSON.stringify(target.shareRegistry),
 clean:!check(S).length&&!consolidate(S).errors.length&&!check(loaded).length&&!consolidate(loaded).errors.length};
}""",before)
                assert all(proof.values()),(pct,factor,proof)
                assert page.locator('[data-action="issueShares"]').is_disabled()
        print("PASS SPEC-084 four actual capital UI boundaries: cash, capital, shares, ownership, dilution, financing journal and restore")
        founding=page.evaluate("""()=>{
const old={state:S,view:VIEW_FIRM,country:VIEW_COUNTRY,page:PAGE,render,inputValue,toast};
let message='',values={};
try{
 S=newWorldGame({country:'JP',name:'Foreign founding test'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
 render=()=>{};inputValue=id=>values[id];toast=x=>message=x;
 const parent=()=>company(S.playerId,S);
 const fund=650000,amount=localFromBase(fund,'JP',S);
 const expected=Math.round(amount*S.world.JP.fx/S.world.IT.fx),cash=acc(parent(),'cash');
 values={subName:'Italian subsidiary',subCountry:'IT',subIndustry:'service',subCapital:String(fund)};
 createSub();
 const it=S.firms.find(f=>f.name===values.subName);
 const exact=!!it&&-acc(it,'capital')===expected&&cash-acc(parent(),'cash')===amount&&it.owners[0].id===parent().id;
 const identity=!!it&&S.worldExpansion.companies[it.id]?.currencyId==='CUR-EUR';
 VIEW_FIRM=S.playerId;values={salesCorpCountry:'US'};
 S.world.US.fx*=1.25;worldMatchLedgerCurrencyRates(S);
 const salesAmount=localFromBase(450000,'JP',S),salesExpected=Math.round(salesAmount*S.world.JP.fx/S.world.US.fx),beforeSales=acc(parent(),'cash');
 establishSalesCorporation();
 const agent=company(parent().distribution.salesCorporations.US,S);
 const salesExact=!!agent&&-acc(agent,'capital')===salesExpected&&beforeSales-acc(parent(),'cash')===salesAmount;
 const agentIdentity=!!agent&&S.worldExpansion.companies[agent.id]?.currencyId==='CUR-USD';
 const clean=!check(S).length&&!consolidate(S).errors.length;
 const saved=parsePayload(savePayload(S));
 const restored=!!it&&!!agent&&-acc(company(it.id,saved),'capital')===expected&&-acc(company(agent.id,saved),'capital')===salesExpected&&!check(saved).length;
 // Force a late exception after the actual parent debit and child creation.
 VIEW_FIRM=S.playerId;values={subName:'Rollback subsidiary',subCountry:'FR',subIndustry:'service',subCapital:String(fund)};
 const before=JSON.stringify(S),original=registerEquityLink;let injected=false;
 registerEquityLink=(...args)=>{original(...args);injected=true;throw Error('検証用設立中断')};
 try{createSub()}finally{registerEquityLink=original}
 const rollback=injected&&JSON.stringify(S)===before&&VIEW_FIRM===S.playerId&&message==='検証用設立中断';
 values={subName:'Bad capital',subCountry:'FR',subIndustry:'service',subCapital:'1'};
 createSub();const undercapital=JSON.stringify(S)===before&&!S.firms.some(f=>f.name==='Bad capital');
 values={subName:'Bad industry',subCountry:'FR',subIndustry:'invalid',subCapital:String(fund)};
 createSub();const invalidIndustry=JSON.stringify(S)===before;
 return {exact,identity,salesExact,agentIdentity,clean,restored,rollback,undercapital,invalidIndustry};
}finally{S=old.state;VIEW_FIRM=old.view;VIEW_COUNTRY=old.country;PAGE=old.page;render=old.render;inputValue=old.inputValue;toast=old.toast;}
}""")
        assert len(founding)==9 and all(founding.values()),founding
        print("PASS Phase 7 SPEC-034/040/051: exact foreign capital conversion, account/save integrity and founding rollback")
        liquidation=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Cash liquidation and quarter review'}),root=company(s.playerId,s);
 ensureBankruptcyLiquidationState(s);
 const pool=s.firms.filter(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 const [seller,target,buyer]=pool;
 if(!buyer)throw Error('liquidation fixture unavailable');
 post(seller,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeCapitalIssuance(s,target.id,5,1,'institutional','ai');
 executeMADeal(s,seller.id,target.id,20,2.5,'ai');
 const basis=bankruptcyHoldingBasis(s,seller,target),before=JSON.stringify(s);
 const noOffset=bankruptcyBankOffset(s,seller,target,basis,{})===null&&JSON.stringify(s)===before;
 const step=phase7LiquidationUnitStep(target)===20&&phase7LiquidationUnitStep({sharesOutstanding:1000000})===1
  &&phase7LiquidationUnitStep({sharesOutstanding:1050000,treasuryShares:50000})===1;
 let rejected=false;try{bankruptcySaleToFirm(s,seller,target,basis,{buyer,units:1,payment:100},{});}catch(e){rejected=e.message.includes('整数株数')}
 const unchanged=JSON.stringify(s)===before;
 const bid=bankruptcyCashBid(s,seller,target,basis.oldUnits),quote=!!bid&&bid.units%20===0&&phase7WholeShareQuantity(target,bid.units)>0;
 const buyerCash=acc(buyer,'cash'),sellerCash=acc(seller,'cash'),payment=bankruptcyQuoteLocal(s,target,seller.country,20,.70);
 const sale=bankruptcySaleToFirm(s,seller,target,basis,{buyer,units:20,payment},{});
 const cash=sale.kind==='sale'&&acc(buyer,'cash')===buyerCash-payment&&acc(seller,'cash')===sellerCash+payment;
 const quarter=Array.from({length:12},(_,i)=>i+1).filter(month=>phase7MAReviewDue({worldExpansion:{},month})).join(',')==='1,4,7,10';
 const legacy=Array.from({length:12},(_,i)=>i+1).filter(month=>phase7MAReviewDue({month})).join(',')==='1,7';
 return {noOffset,step,rejected,unchanged,quote,cash,quarter,legacy,clean:!check(s).length&&!check(parsePayload(savePayload(s))).length};
}""")
        assert len(liquidation)==9 and all(liquidation.values()),liquidation
        print("PASS Phase 7 SPEC-056/117/120: whole share liquidation, cash only, quarter review")
        estate_plants=page.evaluate("""async()=>{
 const s=newWorldGame({country:'JP',name:'Liquidation plant'}),f=initFirm(s,{name:'Estate',country:'JP',industry:'manufacturing',seedBase:2000000}),b=initFirm(s,{name:'Buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 for(const q of [f,b]){ensureV09Firm(q,s);ensureCompetitionPolicy(q,s);q.factoryOps.staffAssignments={};q.step4OrgV1=undefined;}
 const p=f.plants[0];
 f.lifecycle.phase='withdrawn';f.lifecycle.exited=ym(s.year,s.month);f.auto=false;
 f.plans=Object.fromEntries(Object.keys(f.plans).map(id=>[id,0]));syncPlant(f);ensureFactoryV21(f);
 b.monthly.profit=1000;b.staff.production=200;
 b.plans=Object.fromEntries(Object.keys(b.plans).map(id=>[id,b.plant.capacity]));
 b.competitive.annualCapexBudgetBase=100000000;b.competitive.reserveBase=0;
 post(b,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);
 for(const q of s.firms)if(q!==b)q.auto=false;
 post(f,{labor:5000},{wagesDue:5000},'未払給与','operating',s);
 post(f,{depreciation:1234},{accdep:1234},'償却','operating',s);

 const debtor=initFirm(s,{name:'Cash only',country:'JP',industry:'service',seedBase:2000000});
 ensureV09Firm(debtor,s);debtor.lifecycle.phase='withdrawn';debtor.auto=false;
 const due=ym(s.year,s.month)+1;
 post(debtor,{otherExpense:10000},{payable:10000},'未払費用','operating',s);
 debtor.payables.push({account:'payable',due,amount:10000});
 post(debtor,{labor:2500},{wagesDue:2500},'未払給与','operating',s);
 const spend=acc(debtor,'cash')-4000;
 post(debtor,{otherExpense:spend},{cash:spend},'現金支出','operating',s);
 syncWorldIdentities(s);
 const cash=acc(f,'cash'),buyerCash=acc(b,'cash'),gross=acc(f,'ppe'),buyerPpe=acc(b,'ppe'),macro=worldMacroInputs(s).JP.investment;
 const expected=Math.round((gross-1234)*.8*p.condition/100);
 const blocked=structuredClone(s),bf=company(f.id,blocked),bb=company(b.id,blocked);
 bb.staff.production=0;processBankruptcyLiquidations(blocked,[]);
 const specialized=structuredClone(s),sf=company(f.id,specialized),sp=sf.plants[0];
 sp.kind='components';syncPlant(sf);
 processBankruptcyLiquidations(specialized,[]);
 const pendingEstate=specialized.bankruptcyLiquidations.find(e=>e.firmId===sf.id);
 const specialistStopped=sp.paused&&sf.plant.capacity===0&&pendingEstate.status==='auction'&&pendingEstate.remainingPlants===1;
 const specialistHeld=sf.plants[0].id===p.id&&acc(sf,'ppe')===gross&&pendingEstate.disposals===0&&specialized.worldExpansion.facilities['FAC-'+sp.id].ownerCompanyId===sf.id;
 sp.renovation={kind:'upgrade',delta:0,monthsLeft:1,resumeAfter:true};
 advanceFactoryJobsV21(specialized,[]);
 const noRestart=sp.paused&&sp.renovation===null&&sf.plant.capacity===0;
 const specialistRestore=parsePayload(savePayload(specialized));
 const specialistRoundtrip=company(sf.id,specialistRestore).plants[0].paused&&specialistRestore.bankruptcyLiquidations.find(e=>e.firmId===sf.id).remainingPlants===1&&!check(specialistRestore).length;
 const events=[];processBankruptcyLiquidations(s,events);
 const estate=s.bankruptcyLiquidations.find(e=>e.firmId===f.id),sale=estate.plantSales[0];
 const serviceEstate=s.bankruptcyLiquidations.find(e=>e.firmId===debtor.id);
 const serviceStopped=debtor.plants.every(p=>p.paused)&&debtor.plant.capacity===0&&serviceEstate.status==='auction'&&serviceEstate.remainingPlants===debtor.plants.length;
 const claimsOperating=debtor.journals.filter(j=>j.text.startsWith('倒産清算・')).length===2&&debtor.journals.filter(j=>j.text.startsWith('倒産清算・')).every(j=>j.kind==='operating');
 const snapshot=JSON.stringify(s);processBankruptcyLiquidations(s,events);
 const once=snapshot===JSON.stringify(s);
 const restored=parsePayload(savePayload(s));
 const reject=change=>{const x=structuredClone(s);change(x,x.bankruptcyLiquidations.find(e=>e.firmId===f.id));try{parsePayload(savePayload(x));return false}catch(e){return true}};
 const archived=structuredClone(s);
 for(const [id,jid] of [[f.id,sale.sellerJournal],[b.id,sale.buyerJournal]]){
  const firm=company(id,archived);post(firm,{cash:1},{capital:1},'繰越','financing',archived);
  phase7ArchiveFunding(archived,firm,firm.journals.splice(0,firm.journals.findIndex(j=>j.id===jid)+1));
 }
 phase7ValidateLiquidationPlants(archived);
 const rollover=!check(archived).length;
 delete company(f.id,archived).phase7FundingArchive.pmiJournals[sale.sellerJournal];
 S=blocked;const waiting=bankruptcyLiquidationPanel();
 S=restored;const panel=bankruptcyLiquidationPanel();
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const m=S.monthCommitted;await runMonth();
 if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 return {panel:waiting.includes('工場1件')&&panel.includes('最近の工場売却')&&panel.includes(p.id)&&panel.includes(b.name),
  next:!company(f.id,S).plants.length&&!check(S).length&&S.bankruptcyLiquidations.find(e=>e.firmId===f.id).disposals===1,
  stopped:bf.plants[0].paused&&bf.plant.capacity===0,
  noSale:acc(bf,'ppe')===gross&&acc(bb,'cash')===buyerCash&&blocked.bankruptcyLiquidations.find(e=>e.firmId===f.id).remainingPlants===1,
  buyer:sale.buyerId===b.id&&sale.id===p.id&&sale.price===expected,
  cash:acc(f,'cash')===cash+expected-5000&&acc(b,'cash')===buyerCash-expected,
  ppe:acc(f,'ppe')===0&&acc(f,'accdep')===0&&acc(b,'ppe')===buyerPpe+expected,
  loss:acc(f,'otherExpense')===gross-1234-expected,
  asset:!f.plants.length&&b.plants.some(q=>q.id===p.id&&!q.paused&&q.assetTracked===expected)&&s.worldExpansion.facilities['FAC-'+p.id].ownerCompanyId===b.id,
  macro:worldMacroInputs(s).JP.investment===macro,
  claims:estate.disposals===1&&estate.proceedsLocal===expected&&estate.remainingPlants===0&&estate.repaidLocal===5000&&acc(f,'wagesDue')===0,
  partial:acc(debtor,'cash')===0&&acc(debtor,'wagesDue')===0&&acc(debtor,'payable')===-8500&&debtor.payables[0].amount===8500&&s.bankruptcyLiquidations.find(e=>e.firmId===debtor.id).repaidLocal===4000,
  specialistStopped,specialistHeld,specialistRoundtrip,serviceStopped,claimsOperating,noRestart,
  once,rollover,archivedMissing:check(archived).length>0,
  clean:!check(s).length&&!check(restored).length&&!consolidate(restored).errors.length&&!consolidate(restored,b.id).errors.length,
  forged:reject((x,e)=>e.plantSales[0].price++),deleted:reject((x,e)=>delete e.plantSales),
  duplicate:reject((x,e)=>e.plantSales.push({...sale})),
  journal:reject(x=>company(b.id,x).journals.find(j=>j.id===sale.buyerJournal).cr[0][0]='capital')};
}""")
        assert len(estate_plants)==26 and all(estate_plants.values()),estate_plants
        print("PASS Phase 7 SPEC-026/060: ordinary plant liquidation, paired sale, partial claims, archive, specialist/service suspension, claim CF, no renovation restart and next close: 26/26")

        estate_stock=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Estate catalog stock'}),f=initFirm(s,{name:'Estate stock',country:'JP',industry:'manufacturing',seedBase:2000000}),b=initFirm(s,{name:'Stock buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 for(const q of [f,b]){ensureV09Firm(q,s);ensureCompetitionPolicy(q,s);}
 for(const q of s.firms)q.auto=q===b;
 const p=b.plants[0],key=WIRE_RECIPE.inputProductId;
 f.plants[0].siteId=p.siteId;p.wirePlan=5;p.wireInputStockKey=key;p.worldPlan=null;
 f.lifecycle.phase='withdrawn';f.lifecycle.exited=ym(s.year,s.month);
 f.stock[key]={q:12,v:1200};post(f,{materials:1200},{capital:1200},'検証在庫','financing',s);
 b.stock[key]={q:0,v:0};post(b,{cash:100000},{capital:100000},'検証資本','financing',s);
 const cash=acc(f,'cash'),bc=acc(b,'cash'),entry={firmId:f.id,startedMonth:ym(s.year,s.month),proceedsLocal:0,disposals:0};
 s.bankruptcyLiquidations=[entry];
 const moved=phase7SellEstateStock(s,f,entry,[],2),r=entry.stockSales?.[0];
 if(!r)throw Error('stock liquidation fixture: no sale');
 phase7ValidateEstateStock(s);
 const clean=acc(f,'cash')===cash+400&&acc(b,'cash')===bc-400&&f.stock[key].q===7&&f.stock[key].v===700&&b.stock[key].q===5&&b.stock[key].v===400&&r.cost===500&&entry.proceedsLocal===400;
 const once=phase7SellEstateStock(s,f,entry,[],2)===0;
 r.price++;let rejected=false;try{phase7ValidateEstateStock(s)}catch(e){rejected=true}r.price--;
 return {moved:moved===1,clean,once,rejected};
}""")
        assert all(estate_stock.values()),estate_stock
        print("PASS Phase 7 SPEC-026/060: local catalog estate stock cash sale and receipt")

        multi_lot_liquidation=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Multi-lot liquidation'}),root=company(s.playerId,s);
 ensureBankruptcyLiquidationState(s);
 const [seller,target,buyer]=s.firms.filter(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 for(const f of [seller,buyer])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 for(let i=0;i<3;i++)executeMADeal(s,seller.id,target.id,phase7SharePercent(target,1),2.5,'ai');
 const lots=s.equityLinks.filter(l=>l.parentId===seller.id&&l.childId===target.id);
 if(lots.length!==3||lots.some(l=>l.shareQuantity!==1))throw Error('multi-lot setup');
 const historical=lots.map(l=>[l.id,l.shareQuantity,l.ratio,l.considerationLocal]);
 const before=acc(seller,'investment'),basis=bankruptcyHoldingBasis(s,seller,target);
 const payment=bankruptcyQuoteLocal(s,target,seller.country,1,.70);
 bankruptcySaleToFirm(s,seller,target,basis,{buyer,units:1,payment},{});
 const count=lots.reduce((n,l)=>n+l.remainingShares,0),cost=lots.reduce((n,l)=>n+l.remainingConsiderationLocal,0);
 const clean=!check(s).length&&!check(parsePayload(savePayload(s))).length;
 const valid=lots.every(l=>l.remainingShares>=0&&l.remainingShares<=l.shareQuantity&&
   (l.remainingShares>0||l.remainingConsiderationLocal===0));
 const history=JSON.stringify(historical)===JSON.stringify(lots.map(l=>[l.id,l.shareQuantity,l.ratio,l.considerationLocal]));
 const exact=count===2&&target.shareRegistry.owners.find(o=>o.id===seller.id)?.count===2
   &&target.shareRegistry.owners.find(o=>o.id===buyer.id)?.count===1;
 return {clean,valid,history,exact,cost:cost===acc(seller,'investment')&&before-cost===Math.round(before/3)};
}""")
        assert len(multi_lot_liquidation)==5 and all(multi_lot_liquidation.values()),multi_lot_liquidation
        print("PASS Phase 7 multi-lot liquidation: exact retained shares, historical lots, carrying cost and save roundtrip")
        # Recreate the actual F49 four acquisition quantities before the failed 188th close.
        f49_liquidation=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'F49 four-lot liquidation replay'}),root=company(s.playerId,s);
 ensureBankruptcyLiquidationState(s);
 const [seller,target,buyer]=s.firms.filter(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 for(const f of [seller,buyer])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const acquired=[338224,124877,51314,17619];
 for(const q of acquired)executeMADeal(s,seller.id,target.id,phase7SharePercent(target,q),2.5,'ai');
 const lots=s.equityLinks.filter(l=>l.parentId===seller.id&&l.childId===target.id);
 const historical=JSON.stringify(lots.map(l=>[l.id,l.shareQuantity,l.ratio,l.considerationLocal]));
 const setup=lots.length===4&&lots.every((l,i)=>l.shareQuantity===acquired[i])&&target.shareRegistry.owners.find(o=>o.id===seller.id)?.count===532034;
 const before=acc(seller,'investment'),basis=bankruptcyHoldingBasis(s,seller,target);
 const payment=bankruptcyQuoteLocal(s,target,seller.country,1,.70),sale=bankruptcySaleToFirm(s,seller,target,basis,{buyer,units:1,payment},{});
 const remaining=lots.map(l=>l.remainingShares),cost=lots.reduce((n,l)=>n+l.remainingConsiderationLocal,0);
 const actual=remaining.join(',')==='338223,124877,51314,17619';
 const bounds=lots.every(l=>l.remainingShares>=0&&l.remainingShares<=l.shareQuantity);
 const owners=target.shareRegistry.owners.find(o=>o.id===seller.id)?.count===532033&&target.shareRegistry.owners.find(o=>o.id===buyer.id)?.count===1;
 const history=historical===JSON.stringify(lots.map(l=>[l.id,l.shareQuantity,l.ratio,l.considerationLocal]));
 const book=cost===acc(seller,'investment')&&before-cost===sale.costLocal&&before-cost===Math.round(before/532034);
 const clean=!check(s).length&&!check(parsePayload(savePayload(s))).length;
 return {setup,actual,bounds,owners,history,book,clean};
}""")
        assert len(f49_liquidation)==7 and all(f49_liquidation.values()),f49_liquidation
        print("PASS Phase 7 F49 exact four-lot liquidation replay: 7/7")
        rollback=page.evaluate("""()=>{
          const s=newWorldGame({country:'JP',name:'Atomic acquisition rollback'}),buyer=company(s.playerId,s);
          const target=s.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
          post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
          const row=phase7ProposeMA(s,buyer.id,target.id,30,2.5);
          const expected=structuredClone(s);expected.worldExpansion.maReservations=[];
          const original=registerEquityLink;let injected=false,failed=false;
          // Inject a failure after cash and ownership have already changed.
          registerEquityLink=(...args)=>{original(...args);injected=true;throw Error('injected settlement failure')};
          try{phase7SettleMA(s,buyer.id,row.id)}catch(e){failed=e.message==='injected settlement failure'}
          finally{registerEquityLink=original}
          const unchanged=JSON.stringify(s)===JSON.stringify(expected);
          const references=company(buyer.id,s)===buyer&&company(target.id,s)===target;
          const restored=!check(parsePayload(savePayload(s))).length;
          const second=phase7ProposeMA(s,buyer.id,target.id,30,2.5),postExpected=structuredClone(s);postExpected.worldExpansion.maReservations=[];
          const audit=check;let auditInjected=false,auditFailed=false;
          check=(state,...args)=>{if(state===s&&company(target.id,state).owners.some(o=>o.id===buyer.id)){auditInjected=true;return ['injected final M&A audit failure'];}return audit(state,...args);};
          try{phase7SettleMA(s,buyer.id,second.id)}catch(e){auditFailed=e.message.includes('injected final M&A audit failure')}
          finally{check=audit}
          const auditRollback=auditInjected&&auditFailed&&JSON.stringify(s)===JSON.stringify(postExpected)&&company(buyer.id,s)===buyer&&company(target.id,s)===target;
          const settled=executeMADeal(s,buyer.id,target.id,30,2.5).actor==='player';
          return {injected,failed,unchanged,references,restored,auditRollback,settled,clean:!check(s).length};
        }""")
        assert len(rollback)==8 and all(rollback.values()),rollback
        print("PASS Phase 7 SPEC-140: late acquisition failure rolls back cash, stock registry and history; reservation released")
        result=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Phase7 thresholds'});
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
 const root=company(S.playerId,S),target=S.firms.find(f=>f.id!==root.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 if(!target)throw Error('target unavailable');
 post(root,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 const boundaries=[29.99,30,69.99,70,99.99,100],results=[];
 let prior=0;
 for(const pct of boundaries){
  const amount=Math.round((pct-prior)*100)/100;
  const quote=maQuote(S,root,target,amount,2.5),cash=acc(root,'cash'),targetCash=acc(target,'cash');
  executeMADeal(S,root.id,target.id,amount,2.5,'player');
  const r=phase7ShareholderRights(S,root.id,target.id);
  const group=controlSet(S,root.id),member=group.has(target.id);
  const co=consolidate(S),starts=consolidatedMonths(S,S.equityLinks,S.firms.filter(f=>group.has(f.id)),root.id);
  results.push({pct,rights:r,member,consolidated:co.members.includes(target.id),start:starts[target.id]??null,
    errors:[...check(S),...co.errors],cash:cash-acc(root,'cash')===localFromBase(quote.total,root.country,S)&&acc(target,'cash')===targetCash});
  prior=pct;
 }
 const loaded=parsePayload(savePayload(S));const good=phase7ShareholderRights(loaded,root.id,target.id);
 const bad=structuredClone(loaded),b=company(target.id,bad);b.owners.push({...b.owners[0],econ:0,vote:0});let duplicate=false;try{parsePayload(savePayload(bad))}catch(e){duplicate=e.message.includes('株主名簿')}
 const noCash=structuredClone(loaded),buyer=company(root.id,noCash),other=noCash.firms.find(f=>f.id!==root.id&&f.id!==target.id&&f.owners.every(o=>o.id==='PUBLIC'));
 const available=acc(buyer,'cash');if(available>0)post(buyer,{otherExpense:available},{cash:available},'検証用現金ゼロ','operating',noCash);
 const before=JSON.stringify({o:other.owners,gl:buyer.ledger,j:buyer.journals,links:noCash.equityLinks});let denied=false;try{executeMADeal(noCash,buyer.id,other.id,30,2.5,'player')}catch(e){denied=e.message.includes('資金')}
 const atomic=before===JSON.stringify({o:other.owners,gl:buyer.ledger,j:buyer.journals,links:noCash.equityLinks});
 const fixture={playerId:'a',worldExpansion:{},firms:[{id:'a',owners:[{id:'PUBLIC',econ:1,vote:1}]},{id:'b',owners:[{id:'a',econ:.7,vote:.7},{id:'PUBLIC',econ:.3,vote:.3}]},{id:'c',owners:[{id:'a',econ:.3,vote:.3},{id:'b',econ:.4,vote:.4},{id:'PUBLIC',econ:.3,vote:.3}]}]};
 const indirect=controller(fixture,'c','a')&&!controller(fixture,'c','b')&&phase7ShareholderRights(fixture,'a','c').control;
 const legacy={...fixture,worldExpansion:null};
 const legacyRule=phase7ControlThreshold(legacy,.55)&&!phase7ControlThreshold(fixture,.55);
 return {results,save:good.whollyOwned,duplicate,denied,atomic,indirect,legacyRule};
}""")
        assert [r["pct"] for r in result["results"]]==[29.99,30,69.99,70,99.99,100],result
        for r in result["results"]:
            assert not r["errors"] and r["cash"],r
            assert r["member"]==r["consolidated"]==r["rights"]["control"]==(r["pct"]>=70),r
            assert r["rights"]["meeting"]==(r["pct"]>=30),r
            assert r["rights"]["whollyOwned"]==(r["pct"]==100),r
            assert (r["start"] is not None)==(r["pct"]>=70),r
        assert all(result[k] for k in ("save","duplicate","denied","atomic","indirect","legacyRule")),result
        whole_shares=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Whole share quote'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
 const root=company(S.playerId,S),target=S.firms.find(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 post(root,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 const issue=executeCapitalIssuance(S,target.id,5,1,'institutional','ai');
 const before=JSON.stringify(S);
 let rejected=false;try{executeMADeal(S,root.id,target.id,.0001,2.5)}catch(e){rejected=e.message.includes('整数株数')}
 const atomic=before===JSON.stringify(S);
 const q=maQuote(S,root,target,.002,2.5);
 executeMADeal(S,root.id,target.id,.002,2.5);
 const own=target.owners.find(o=>o.id===root.id);
 const loaded=parsePayload(savePayload(S)),restored=company(target.id,loaded);
 const treasury={sharesOutstanding:1050000,treasuryShares:50000};
 return {issued:issue.totalShares===1050000,rejected,atomic,quantity:q.shareQuantity===21,
  paid:Math.round(own.econ*1000000)===20,restored:restored.sharesOutstanding===1050000&&restored.owners.find(o=>o.id===root.id)?.econ===own.econ,
  treasury:phase7WholeShareQuantity(treasury,1)===1,clean:!check(S).length&&!check(loaded).length};
}""")
        assert len(whole_shares)==8 and all(whole_shares.values()),whole_shares
        print("PASS Phase 7 SPEC-056/134: whole-share quote after issuance, rejection before reservation, and save")
        integer_register=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Integer share register audit'}),root=company(s.playerId,s);
 const [a,b]=s.firms.filter(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 post(root,{cash:10000000000},{capital:10000000000},'検証資本','financing',s);
 const reject=fn=>{try{fn();return false}catch{return true}};
 executeMADeal(s,root.id,a.id,80,2.5);const before=a.shareRegistry.owners.find(o=>o.id===root.id).count;
 executeCapitalIssuance(s,a.id,5,1,'institutional','ai');
 const issued=a.shareRegistry.issued===1050000&&a.shareRegistry.owners.find(o=>o.id===root.id).count===before&&a.owners.find(o=>o.id===root.id).econ===800000/1050000;
 const buyback=executeShareBuybackV0271(s,a.id,5,1.5);
 const treasury=a.shareRegistry.treasury===52500&&a.shareRegistry.owners.find(o=>o.id===root.id).count===before&&buyback.quantity===52500;
 cancelTreasurySharesV0271(s,a.id);
 const cancel=a.shareRegistry.issued===997500&&a.shareRegistry.treasury===0&&a.shareRegistry.owners.find(o=>o.id===root.id).count===before;
 post(a,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);
 executeMADeal(s,a.id,b.id,80,2.5);
 const old=b.shareRegistry.owners.find(o=>o.id===a.id).count;
 const proposed=phase7ProposeCorporateMA(s,root.id,b.id,a.id,20,'group',1),expected=structuredClone(s);
 expected.worldExpansion.maReservations=expected.worldExpansion.maReservations.filter(r=>r.id!==proposed.id);
 const audit=check;let injected=false,rejected=false;
 check=(state,...args)=>{if(state===s&&company(b.id,state).shareRegistry.owners.some(o=>o.id===root.id)){injected=true;return ['injected corporate share post audit'];}return audit(state,...args);};
 try{phase7SettleMA(s,root.id,proposed.id)}catch(e){rejected=e.message.includes('injected corporate share post audit')}
 finally{check=audit}
 if(!injected||!rejected||JSON.stringify(s)!==JSON.stringify(expected)||company(a.id,s)!==a||company(b.id,s)!==b||company(root.id,s)!==root)throw Error('corporate post-audit rollback');
 executeCorporateShareTransfer(s,root.id,b.id,a.id,20,'group',1);
 const corporate=b.shareRegistry.owners.find(o=>o.id===a.id).count===old-200000&&b.shareRegistry.owners.find(o=>o.id===root.id).count===200000;
 const saved=parsePayload(savePayload(s)),tampered=structuredClone(saved);company(a.id,tampered).shareRegistry.owners[0].count++;
 const tamper=reject(()=>parsePayload(savePayload(tampered)));
 const clean=!check(saved).length&&!consolidate(saved).errors.length;
 return {before:before===800000,issued,treasury,cancel,corporate,tamper,clean,roundTrip:company(a.id,saved).shareRegistry.issued===997500};
}""")
        assert len(integer_register)==8 and all(integer_register.values()),integer_register
        print("PASS Phase 7 integer share registry: issue, buyback, cancellation, transfer, restore and tamper")
        defense=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Repurchase defense'}),root=company(s.playerId,s);
 const target=s.firms.find(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 post(root,{cash:10000000000},{capital:10000000000},'検証資本','financing',s);
 executeMADeal(s,root.id,target.id,65,2.5);
 const reserve=phase7ProposeMA(s,root.id,target.id,5,2.5),before=JSON.stringify(s);
 const small=shareBuybackQuoteV0271(s,target,5,1.5),large=shareBuybackQuoteV0271(s,target,10,1.5);
 let denied=false;try{executeShareBuybackV0271(s,target.id,10,1.5)}catch(e){denied=e.message.includes('買収防衛')}
 const atomic=before===JSON.stringify(s);
 const loaded=parsePayload(savePayload(s)),restored=company(target.id,loaded);
 const retained=shareBuybackQuoteV0271(loaded,restored,10,1.5).controlRisk===root.id;
 phase7CancelMA(s,root.id,reserve.id);
 return {small:small.controlRisk===null,large:large.controlRisk===root.id,denied,atomic,retained,
  released:shareBuybackQuoteV0271(s,target,10,1.5).controlRisk===null,clean:!check(s).length&&!check(loaded).length};
}""")
        assert all(defense.values()),defense
        print("PASS Phase 7 repurchase control-risk guard and reservation restore",defense,flush=True)
        exact_share=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Exact one share'}),root=company(s.playerId,s),target=s.firms.find(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 post(root,{cash:10000000000},{capital:10000000000},'検証資本','financing',s);
 executeMADeal(s,root.id,target.id,80,2.5);const first=s.equityLinks.at(-1),originalBasis=first.considerationLocal,oldRatio=first.ratio;
 executeCapitalIssuance(s,target.id,5,1,'institutional','ai');
 const diluted=first.remainingShares===800000&&first.remainingRatio===800000/1050000&&first.originalRatio===oldRatio&&first.considerationLocal===originalBasis;
 const pct=phase7SharePercent(target,1),proposal=phase7ProposeMA(s,root.id,target.id,pct,2.5);
 const exact=proposal.shareSnapshot.quantity===1;
 phase7SettleMA(s,root.id,proposal.id);
 const bought=target.shareRegistry.owners.find(o=>o.id===root.id).count===800001&&s.equityLinks.at(-1).remainingShares===1;
 const all=target.shareRegistry.owners.reduce((n,o)=>n+o.count,0)+target.shareRegistry.treasury===target.sharesOutstanding;
 const saved=parsePayload(savePayload(s)),fake=structuredClone(saved);fake.equityLinks.at(-1).remainingShares++;
 let tamper=false;try{parsePayload(savePayload(fake))}catch(e){tamper=e.message.includes('株主名簿')}
 return {diluted,exact,bought,all,tamper,clean:!check(saved).length&&!consolidate(saved).errors.length};
}""")
        assert len(exact_share)==6 and all(exact_share.values()),exact_share
        print("PASS Phase 7 exact one-share acquisition, lot dilution, reservation and saved registry")
        staged=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Staged acquisition'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const root=company(S.playerId,S),rootId=root.id;
 post(root,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 await close();
 // Use a standalone company after the first AI review to isolate direct entry.
 const t=S.firms.find(f=>f.id!==rootId&&f.country==='JP'&&f.owners.length===1
   &&f.owners[0].id==='PUBLIC'&&controlSet(S,f.id).size===1);
 if(!t)throw Error('Direct acquisition fixture has no standalone target');
 const targetId=t.id;t.auto=false;t.delegate.mode='manual';for(const m of t.models)t.plans[m.id]=0;
 executeMADeal(S,rootId,targetId,30,2.5,'player');
 post(t,{cash:12345},{otherRevenue:12345},'支配前の外部売上','operating',S);
 executeMADeal(S,rootId,targetId,40,2.5,'player');
 const crossing=S.equityLinks.at(-1),atControl=acc(t,'cash');
 post(t,{cash:23456},{otherRevenue:23456},'支配後の外部売上','operating',S);
 await close();
 const c=consolidate(S),targetNow=company(targetId,S),audit=accountingFxReview(S,rootId,c);
 const expected=targetNow.journals.filter(j=>j.when===S.monthCommitted&&j.id>=crossing.buyerJournal).reduce((n,j)=>n+Math.round(journalIncome(j).revenue*Number(j.fxAtPost??worldReferenceFx(targetNow.country,S))),0);
 return {income:audit.periodEntries[targetId].revenue===expected,cf:c.cf.reconciled,scopeCash:c.cf.scopeAdded===Math.round(atControl*crossing.targetFxOnAcq),clean:!c.errors.length&&!check(S).length,restore:!check(parsePayload(savePayload(S))).length};
}""")
        assert len(staged)==5 and all(staged.values()),staged
        indirect=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Inherited control'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const root=company(S.playerId,S),p=S.firms.find(f=>f.id!==root.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 // Freeze this fixture's parent and child scope during the first AI review.
 p.maCooldown=ym(S.year,S.month);
 post(root,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 const parentId=p.id,rootId=root.id,amount=65000000,payer=S.seq;
 post(p,{investment:amount},{cash:amount},'検証用子会社出資','investing',S);
 const child=initFirm(S,{name:'Inherited subsidiary',country:'JP',industry:'service',seedBase:650000,publicOwnership:false});
 child.owners=[{id:parentId,econ:1,vote:1}];
 registerEquityLink(S,{parentId,childId:child.id,ratio:1,kind:'foundation',considerationLocal:amount,buyerJournal:payer,childJournal:child.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(amount,'JP',S),cashAcquiredBase:baseFromLocal(acc(child,'cash'),'JP',S)});
 syncWorldIdentities(S);const childId=child.id;
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 await close();
 const parent=company(parentId,S),sub=company(childId,S);
 parent.auto=false;sub.auto=false;parent.delegate.mode='manual';sub.delegate.mode='manual';
 for(const f of [parent,sub])for(const m of f.models)f.plans[m.id]=0;
 for(let i=0;i<10000;i++)post(sub,{cash:1},{otherRevenue:1},'取得前の検証売上','operating',S);
 const archived=sub.journals.length===10000&&!sub.journals.some(j=>j.text==='創業資本');
 post(sub,{cash:12345},{otherRevenue:12345},'支配前の外部売上','operating',S);
 executeMADeal(S,rootId,parentId,70,2.5,'player');
 const crossing=S.equityLinks.at(-1),expectedScope=acc(parent,'cash')+acc(sub,'cash');
 const ids=controlSet(S,rootId),members=S.firms.filter(f=>ids.has(f.id));
 const scope=consolidationScope(S,S.equityLinks.filter(l=>ids.has(l.parentId)&&ids.has(l.childId)),members,rootId);
 const inherited=scope.entries[childId].scopeInherited&&scope.entries[childId].buyerJournal===crossing.buyerJournal;
 post(sub,{cash:23456},{otherRevenue:23456},'支配後の外部売上','operating',S);
 await close();
 const c=consolidate(S),audit=accountingFxReview(S,rootId,c),subNow=company(childId,S);
 const expected=subNow.journals.filter(j=>j.when===S.monthCommitted&&j.id>=crossing.buyerJournal).reduce((n,j)=>n+Math.round(journalIncome(j).revenue*Number(j.fxAtPost??worldReferenceFx(subNow.country,S))),0);
 return {archived,inherited,income:audit.periodEntries[childId].revenue===expected,scopeCash:c.cf.scopeAdded===expectedScope,cf:c.cf.reconciled,clean:!c.errors.length&&!check(S).length,restored:!check(parsePayload(savePayload(S))).length};
}""")
        assert len(indirect)==7 and all(indirect.values()),indirect
        registry=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Registry audit'});
 const root=company(s.playerId,s),other=s.firms.find(f=>f.id!==root.id&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 if(!other)throw Error('registry fixture unavailable');
 const bad=mutate=>{
  const copy=structuredClone(s),f=company(other.id,copy);
  mutate(f);
  const prior=JSON.stringify(f.owners);
  const live=check(copy).some(e=>e.includes('株主名簿'));
  let restored=false;
  try{parsePayload(savePayload(copy))}catch(e){restored=e.message.includes('株主名簿')}
  return live&&restored&&prior===JSON.stringify(f.owners);
 };
 return {
  valid:!check(s).length&&!check(parsePayload(savePayload(s))).length,
  duplicate:bad(f=>f.owners.push({...f.owners[0],econ:0,vote:0})),
  self:bad(f=>f.owners[0].id=f.id),
  unknown:bad(f=>f.owners[0].id='MISSING-OWNER'),
  invalidEquity:bad(f=>f.owners[0].econ=-0.1),
  invalidVotes:bad(f=>f.owners[0].vote=0.5),
  empty:bad(f=>f.owners=[]),
  nonFiniteLive:(()=>{const copy=structuredClone(s);company(other.id,copy).owners[0].vote=NaN;return check(copy).some(e=>e.includes('株主名簿'))})()
 };
}""")
        assert len(registry)==8 and all(registry.values()),registry
        lots=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Whole holding units'}),buyer=company(s.playerId,s);
 const seller=initFirm(s,{name:'Four-lot seller',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const target=initFirm(s,{name:'Four-lot target',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);
 for(const f of [buyer,seller])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,seller.id,70,2.5);
 for(let n=0;n<4;n++)executeMADeal(s,seller.id,target.id,20,2.5);
 const entries=s.equityLinks.filter(l=>l.parentId===seller.id&&l.childId===target.id);
 const original=entries.reduce((n,l)=>n+l.considerationLocal,0);
 executeCorporateShareTransfer(s,buyer.id,target.id,seller.id,79.9998,'group',1);
 const first=s.equityTransfers.at(-1),remainders=entries.map(l=>Math.round(l.remainingRatio*1000000));
 const balance=remainders.every(x=>x>=0)&&remainders.reduce((a,b)=>a+b,0)===2
  &&target.owners.find(o=>o.id===seller.id)?.econ===.000002;
 const basis=entries.every(l=>l.remainingConsiderationLocal>=0&&(l.remainingRatio>0||l.remainingConsiderationLocal===0))
  &&entries.reduce((n,l)=>n+l.remainingConsiderationLocal,0)===original-first.bookCostLocal;
 const loaded=parsePayload(savePayload(s));
 executeCorporateShareTransfer(loaded,buyer.id,target.id,seller.id,.0002,'group',1);
 const closed=loaded.equityLinks.filter(l=>l.parentId===seller.id&&l.childId===target.id)
  .every(l=>l.remainingRatio===0&&l.remainingConsiderationLocal===0)
  &&!company(target.id,loaded).owners.some(o=>o.id===seller.id)&&company(target.id,loaded).owners.find(o=>o.id===buyer.id)?.econ===.8;
 return {balance,basis,closed,clean:!check(loaded).length&&!consolidate(loaded).errors.length};
}""")
        assert len(lots)==4 and all(lots.values()),lots
        print("PASS Phase 7 SPEC-134: nonnegative whole holding units and basis through multi-lot resale and reload")
        circular=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Cross ownership audit'});
 const root=company(s.playerId,s),targets=s.firms.filter(f=>f.id!==root.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 if(targets.length<2)throw Error('two acquisition targets required');
 const [b,c]=targets;
 post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 for(const f of [b,c])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,b.id,70,2.5,'player');
 executeMADeal(s,root.id,c.id,70,2.5,'player');
 executeMADeal(s,b.id,c.id,20,2.5,'player');
 executeMADeal(s,c.id,b.id,20,2.5,'player');
 const g=ownedGroup(s,root.id),co=consolidate(s,root.id);
 const restored=parsePayload(savePayload(s)),r=ownedGroup(restored,root.id);
 const reversed=structuredClone(s);reversed.firms.reverse();const other=ownedGroup(reversed,root.id);
 const exact=x=>Math.abs(x-.875)<1e-9;
 return {
  retained:b.owners.some(o=>o.id===c.id&&o.econ===.2)&&c.owners.some(o=>o.id===b.id&&o.econ===.2),
  shares:exact(g.shares[b.id])&&exact(g.shares[c.id])&&!g.issues.length,
  unique:g.members.length===3&&new Set(co.members).size===3&&co.members.length===3,
  ledger:!check(s).length&&!co.errors.length&&co.bs.liabEquityDiff===0&&co.spot.checkDifference===0,
  order:exact(other.shares[b.id])&&exact(other.shares[c.id])&&!other.issues.length,
  restored:exact(r.shares[b.id])&&exact(r.shares[c.id])&&!check(restored).length&&!consolidate(restored).errors.length,
  unseeded:!controlSet(s,b.id).has(c.id)&&!controlSet(s,c.id).has(b.id)
 };
}""")
        assert len(circular)==7 and all(circular.values()),circular
        print("PASS Phase 7 SPEC-132: seven paid mutual-holding and consolidation checks")
        reserve=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Reserved funds audit'}),buyer=company(s.playerId,s);
 const target=s.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const cash=acc(buyer,'cash'),r=phase7ProposeMA(s,buyer.id,target.id,30,2.5);
 const held=phase7ReservedCash(s,buyer.id)===r.amountLocal&&phase7AvailableCash(s,buyer)===cash-r.amountLocal&&acc(buyer,'cash')===cash;
 const seq=s.seq,ledger=JSON.stringify(buyer.ledger);
 const blocked=reject(()=>post(buyer,{otherExpense:cash},{cash:cash},'予約済資金の競合支出','operating',s))&&seq===s.seq&&ledger===JSON.stringify(buyer.ledger);
 const duplicate=reject(()=>phase7ProposeMA(s,buyer.id,target.id,30,2.5));
 const loaded=parsePayload(savePayload(s)),saved=phase7ReservedCash(loaded,buyer.id)===r.amountLocal;
 const forged=structuredClone(loaded);forged.worldExpansion.maReservations[0].amountLocal++;
 const tamper=reject(()=>parsePayload(savePayload(forged)));
 phase7CancelMA(s,buyer.id,r.id);const cancelled=phase7AvailableCash(s,buyer)===cash;
 const low=phase7ProposeMA(s,buyer.id,target.id,100,.75);
 const refused=reject(()=>phase7SettleMA(s,buyer.id,low.id))&&phase7ReservedCash(s,buyer.id)===0&&acc(buyer,'cash')===cash;
 const success=phase7ProposeMA(s,buyer.id,target.id,30,2.5);
 phase7SettleMA(s,buyer.id,success.id);
 const paid=cash-acc(buyer,'cash')===success.amountLocal&&phase7ReservedCash(s,buyer.id)===0&&target.owners.some(o=>o.id===buyer.id&&o.econ===.3);
 phase7ProposeMA(s,buyer.id,target.id,10,2.5);phase7ExpireMAReservations(s);
 return {held,blocked,duplicate,saved,tamper,cancelled,refused,paid,expired:phase7ReservedCash(s,buyer.id)===0,clean:!check(s).length&&!check(parsePayload(savePayload(s))).length};
}""")
        assert len(reserve)==10 and all(reserve.values()),reserve
        print("PASS Phase 7 SPEC-128: ten reservation, settlement, release and integrity checks")
        legacy_reserved_supply=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Legacy supply reserved cash'});
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
 document.querySelector('#subName').value='Reserved supply seller';
 document.querySelector('#subCountry').value='JP';
 document.querySelector('#subIndustry').value='resource';
 document.querySelector('#subCapital').value='650000';
 createSub();syncWorldIdentities(S);
 const root=company(S.playerId,S),seller=S.firms.find(f=>f.name==='Reserved supply seller');
 if(!seller)throw Error('resource subsidiary fixture');
 ensureSupplyNetwork(S);
 const bin=rawBinV032(seller,'steel');
 if(bin.v)post(seller,{otherExpense:bin.v},{goods:bin.v},'検証用旧在庫払出','operating',S);
 bin.q=0;bin.v=0;post(seller,{goods:200},{cash:200},'検証用現物棚卸','operating',S);bin.q=2;bin.v=200;
 post(root,{cash:1000000000},{otherRevenue:1000000000},'検証用営業収入','operating',S);
 const target=S.firms.find(f=>f.id!==root.id&&f.id!==seller.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 const reserve=localFromBase(maQuote(S,root,target,30,2.5).total,'JP',S);
 const month=ym(S.year,S.month);
 const result=[];
 for(const available of [0,99,100,199,200]){
  const s=structuredClone(S),buyer=company(root.id,s),provider=company(seller.id,s),src=rawBinV032(provider,'steel');
  const spend=acc(buyer,'cash')-reserve-available;if(spend<0)throw Error('fixture cash');
  if(spend)post(buyer,{otherExpense:spend},{cash:spend},'検証用現金支出','operating',s);
  const hold=phase7ProposeMA(s,buyer.id,target.id,30,2.5);
  if(phase7AvailableCash(s,buyer)!==available)throw Error('fixture reserve');
  const q=Math.min(2,Math.floor(available/100)),before=buyer.stock.steel.q,cash=acc(buyer,'cash'),providerCash=acc(provider,'cash');
  const order={id:'SHIP'+s.seq++,type:'steel',origin:'JP',supplierId:'CORP:'+provider.id+':steel',qty:2,totalBase:2,due:month};
  buyer.supply.inbound.push(order);deliverMaterials(s,buyer,[]);
  const pending=buyer.supply.inbound.filter(o=>o.id===order.id),received=buyer.stock.steel.q-before;
  const ok=received===q&&src.q===2-q&&src.v===200-q*100&&acc(buyer,'cash')===cash-100*q&&acc(provider,'cash')===providerCash+100*q
   &&phase7ReservedCash(s,buyer.id)===hold.amountLocal&&pending.length===(q===2?0:1)
   &&(pending[0]?.qty??0)===2-q&&!check(s).length&&!check(parsePayload(savePayload(s))).length;
  result.push({available,ok});
 }
 return result;
}""")
        assert len(legacy_reserved_supply)==5 and all(x["ok"] for x in legacy_reserved_supply),legacy_reserved_supply
        print("PASS legacy group supply reserved cash boundaries: 5/5")
        delegated_reserved_cash=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Delegated reserved funds audit'}),buyer=company(s.playerId,s);
 const target=s.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 post(buyer,{cash:1000000000},{otherRevenue:1000000000},'検証用営業収入','operating',s);
 ensureV10Delegation(buyer);const d=buyer.delegate;
 d.mode='delegated';d.minCashBase=0;d.automation={price:false,procurement:false,marketing:true,maintenance:false,limitBase:100000};
 const ai=ensureAiCenter(buyer);ai.modes.marketing='budget';ai.caps.sales=100000;
 buyer.marketPresence=['JP'];
 const cost=Math.round(4500*eraCostFactor(s.year)),local=localFromBase(cost,'JP',s);
 const reserved=localFromBase(maQuote(s,buyer,target,30,2.5).total,'JP',s);
 const out=[];
 for(const available of [0,local-1,local]){
  const st=structuredClone(s),f=company(buyer.id,st);
  const use=acc(f,'cash')-reserved-available;if(use<0)throw Error('fixture cash');
  if(use)post(f,{otherExpense:use},{cash:use},'検証用現金支出','operating',st);
  const hold=phase7ProposeMA(st,f.id,target.id,30,2.5);
  if(phase7AvailableCash(st,f)!==available)throw Error('fixture reserve');
  const before=acc(f,'cash'),brand=f.brand.JP||0;
  autoOperations(st,f);
  const paid=available===local;
  out.push({available,ok:acc(f,'cash')===before-(paid?local:0)
   &&f.delegate.monthSpendBase===(paid?cost:0)
   &&Math.abs((f.brand.JP||0)-(paid?Math.min(95,brand+1.3):brand))<1e-8
   &&phase7ReservedCash(st,f.id)===hold.amountLocal
   &&!check(st).length&&!check(parsePayload(savePayload(st))).length});
 }
 return out;
}""")
        assert len(delegated_reserved_cash)==3 and all(x["ok"] for x in delegated_reserved_cash),delegated_reserved_cash
        print("PASS delegated marketing reserved cash boundaries: 3/3")
        vehicle_quarter=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Shared quarterly vehicle price review',era:2020}),f=company(s.playerId,s);
 ensureV10Delegation(f);const d=f.delegate;d.mode='delegated';d.minCashBase=0;d.automation={price:true,procurement:false,marketing:false,maintenance:false,limitBase:100000};
 ensureAiCenter(f).modes.price='budget';
 const m=f.models.find(x=>x.status==='active');if(!m)throw Error('vehicle fixture missing');
 m.priceBase=100;const quarter=worldVehiclePriceReviewQuarter(s),firstCost=productCostQuote(f,m.design||DESIGN_DEFAULT,s).unitCost;
 autoOperations(s,f);const first=m.priceBase,firstReview=m.worldPriceReviewQuarter===quarter&&first===Math.floor((firstCost*105+99)/100)&&m.worldPriceReviewBasis.cost===firstCost;
 worldSetCatalogMarkup(s,f,2300);
 autoOperations(s,f);const sameMonth=m.priceBase===first;
 s.month=2;s.monthCommitted=ym(s.year,2)-1;applyWorldHistory(s);
 autoOperations(s,f);const sameQuarter=m.priceBase===first;
 const saved=parsePayload(savePayload(s)),restored=company(f.id,saved),rm=restored.models.find(x=>x.id===m.id);
 autoOperations(saved,restored);const restore=rm.priceBase===first&&rm.worldPriceReviewQuarter===quarter;
 s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);
 const nextCost=productCostQuote(f,m.design||DESIGN_DEFAULT,s).unitCost;
 autoOperations(s,f);const next=m.worldPriceReviewQuarter===quarter+3&&m.priceBase===Math.floor((nextCost*123+99)/100)&&m.worldPriceReviewBasis.marginBps===2300;
 const tamper=structuredClone(s);company(f.id,tamper).models.find(x=>x.id===m.id).worldPriceReviewQuarter=quarter+6;
 let rejected=false;try{worldValidateCatalogDesiredPrices(tamper)}catch(e){rejected=e.message.includes('四半期見直し台帳')}
 const independent=s.firms.find(x=>x.id!==f.id&&!controller(s,x.id)&&x.auto&&x.models.some(m=>m.status==='active'));
 if(!independent)throw Error('rival fixture missing');
 const im=independent.models.find(x=>x.status==='active');
 independent.competitive.lastPriceMonth=quarter-3;independent.rivalV20={lastDecision:quarter-3,launches:0,priceChanges:0};
 const rivalCost=productCostQuote(independent,im.design||DESIGN_DEFAULT,s).unitCost;
 rivalMonthlyStrategy(s,independent,[]);const rivalPrice=im.priceBase;
 const rival=im.worldPriceReviewQuarter===quarter+3&&independent.rivalV20.priceChanges===0&&rivalPrice===Math.floor((rivalCost*105+99)/100);
 const secondary=structuredClone(s),sf=company(independent.id,secondary),sm=sf.models.find(x=>x.id===im.id);delete sm.worldPriceReviewQuarter;delete sm.worldPriceReviewBasis;sf.competitive.lastPriceMonth=quarter+3;sf.rivalV20.lastDecision=quarter;
 const sc=productCostQuote(sf,sm.design||DESIGN_DEFAULT,secondary).unitCost;rivalMonthlyStrategy(secondary,sf,[]);
 const secondPath=sm.priceBase===Math.floor((sc*105+99)/100)&&sm.worldPriceReviewBasis.cost===sc;
 const corrupt=structuredClone(s);company(f.id,corrupt).models.find(x=>x.id===m.id).worldPriceReviewBasis.price++;
 let invalidBasis=false;try{worldValidateCatalogDesiredPrices(corrupt)}catch(e){invalidBasis=e.message.includes('車種希望価格')}
 s.month=5;s.monthCommitted=ym(s.year,5)-1;applyWorldHistory(s);
 rivalMonthlyStrategy(s,independent,[]);const rivalFrozen=im.priceBase===rivalPrice;
 const legacy={...s,worldExpansion:null};const nonWorld=worldVehicleCanReviewPrice(legacy,m);
 return {firstReview,sameMonth,sameQuarter,restore,next,rejected,rival,rivalFrozen,nonWorld,secondPath,invalidBasis,books:!check(s).length&&!consolidate(s).errors.length};
}""")
        assert len(vehicle_quarter)==12 and all(vehicle_quarter.values()),vehicle_quarter
        print("PASS shared cost-plus calendar-quarter vehicle price review, delegated/independent and restore: 12/12")
        vehicle_reference=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Vehicle desired reference lifecycle',era:2020}),f=company(s.playerId,s);
 const m=f.models.find(x=>x.status==='active'),quarter=worldVehiclePriceReviewQuarter(s),actual=m.priceBase;
 const base=productCostQuote(f,m.design||DESIGN_DEFAULT,s).unitCost;
 worldRefreshCatalogDesiredPrices(s);const r=m.worldVehicleReferenceBasis;
 const checks={initial:r.quarter===quarter&&r.cost===base&&r.price===worldVehiclePriceFromMargin(base,500),manualActual:m.priceBase===actual};
 worldSetCatalogMarkup(s,f,2300);m.priceBase=actual+123;worldRefreshCatalogDesiredPrices(s);
 checks.sameQuarter=m.worldVehicleReferenceBasis===r&&m.priceBase===actual+123;
 s.month=2;s.monthCommitted=ym(s.year,2)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 checks.sameMonth=worldVehicleReadReference(s,m)===r;
 const old=parsePayload(savePayload(s)),om=company(f.id,old).models.find(x=>x.id===m.id);
 checks.restore=JSON.stringify(om.worldVehicleReferenceBasis)===JSON.stringify(r)&&om.priceBase===actual+123;
 s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 checks.next=m.worldVehicleReferenceBasis.quarter===quarter+3&&m.worldVehicleReferenceBasis.marginBps===2300&&m.priceBase===actual+123;
 const project={name:'Fresh vehicle',priceBase:9000,design:{...DESIGN_DEFAULT}},grade={kind:'grade',gradeParent:m.id,gradeKey:'standard',optionPacks:[],name:'Grade',priceBase:10000,design:{...DESIGN_DEFAULT}},revision={kind:'facelift',fromModel:m.id,name:'Revision',priceBase:11000,design:{...DESIGN_DEFAULT}};
 finishNewModelProject(s,f,project,[]);const n=f.models.at(-1);
 finishGradeProject(s,f,grade,[]);const g=f.models.at(-1);
 completeModelProject(s,f,revision,[]);const v=f.models.at(-1);
 checks.manualLaunch=[n,g,v].every((x,i)=>x.priceBase===[9000,10000,11000][i]&&x.worldVehicleReferenceBasis?.quarter===quarter+3&&x.worldVehicleReferenceBasis.marginBps===2300);
 const rival=s.firms.find(x=>x.auto&&!x.player&&!controller(s,x.id)&&x.models.some(m=>m.status==='active')),prior=rival.models.find(x=>x.status==='active');
 const np={name:'AI Fresh',priceBase:1,design:{...DESIGN_DEFAULT}},gp={...grade,gradeParent:prior.id,name:'AI Grade',priceBase:1},vp={...revision,fromModel:prior.id,name:'AI Revision',priceBase:1};
 finishNewModelProject(s,rival,np,[]);const an=rival.models.at(-1);
 finishGradeProject(s,rival,gp,[]);const ag=rival.models.at(-1);
 completeModelProject(s,rival,vp,[]);const av=rival.models.at(-1);
 checks.aiLaunch=[an,ag,av].every(x=>x.priceBase===x.worldPriceReviewBasis.price&&x.worldPriceReviewQuarter===quarter+3&&x.priceBase>1);
 checks.independentFrozen=[an,ag,av].every(x=>!worldVehicleCanReviewPrice(s,x));
 const bad=structuredClone(s);company(f.id,bad).models.find(x=>x.id===n.id).worldVehicleReferenceBasis.price++;
 try{worldValidateCatalogDesiredPrices(bad);checks.reject=false}catch(e){checks.reject=e.message.includes('車種希望価格')}
 const unknown=structuredClone(s);company(f.id,unknown).models.find(x=>x.id===n.id).worldVehicleReferenceBasis.policyFirmId='MISSING';
 try{worldValidateCatalogDesiredPrices(unknown);checks.badOrigin=false}catch(e){checks.badOrigin=e.message.includes('車種希望価格')}
 checks.books=!check(s).length&&!check(parsePayload(savePayload(s))).length;
 const legacy={...s,worldExpansion:null},l=structuredClone(n);delete l.worldVehicleReferenceBasis;worldVehicleInitializeLaunchPrice(legacy,f,l);
 checks.nonWorld=l.priceBase===9000&&!l.worldVehicleReferenceBasis;
 return checks;
}""")
        assert len(vehicle_reference)==13 and all(vehicle_reference.values()),vehicle_reference
        print("PASS manual vehicle reference, quarterly policy and three launch paths: 13/13",flush=True)
        manual_legacy=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Manual legacy seven'}),f=company(s.playerId,s);
 ensureNetwork(f,s);ensureSupplyNetwork(s);produceNpcV033(s,[]);
 post(f,{cash:1000000000},{otherRevenue:1000000000},'検証用営業収入','operating',s);
 const checks={};
 for(const type of SUPPLY_TYPES){
  const market=npcMarketV033(s,f.country,type),q0=f.stock[type].q,v0=f.stock[type].v,cash=acc(f,'cash'),stock=market.stock,dispatched=market.dispatchedTotal;
  const cost=worldLegacyManualPurchase(s,f,type,1,'market');
  checks[type]=f.stock[type].q===q0+1&&f.stock[type].v===v0+cost&&acc(f,'cash')===cash-cost&&market.stock===stock-1&&market.dispatchedTotal===dispatched+1;
 }
 const before=JSON.stringify(s);
 try{worldLegacyManualPurchase(s,f,'steel',0,'market');checks.reject=false}catch{checks.reject=JSON.stringify(s)===before}
 checks.restore=!check(s).length&&!check(parsePayload(savePayload(s))).length;
 for(const type of SUPPLY_TYPES)f.supply.contracts[type].autoOrder=true;
 const cash=acc(f,'cash'),stocks=JSON.stringify(f.stock),inbound=f.supply.inbound.length;
 procureNetwork(s,[]);
 checks.manual=acc(f,'cash')===cash&&JSON.stringify(f.stock)===stocks&&f.supply.inbound.length===inbound&&SUPPLY_TYPES.every(t=>f.supply.lastAttempt[t].ordered===0);
 const flow={},month=ym(s.year,s.month);f.supply.monthFlow=Object.fromEntries(SUPPLY_TYPES.map(type=>[type,legacySupplyFlowStart(f,type,month)]));
 for(const type of SUPPLY_TYPES){legacySupplyFlowFinish(f,type);const fl=f.supply.monthFlow[type];flow[type]=fl.received===1&&fl.consumed===0;}
 worldLegacyManualPurchase(s,f,'steel',1,'market');legacySupplyFlowFinish(f,'steel');
 flow.during=f.supply.monthFlow.steel.received===2&&f.supply.monthFlow.steel.consumed===0;
 const restored=parsePayload(savePayload(s)),rf=company(f.id,restored);flow.persist=legacySupplyReceiptQty(rf,'steel',month)===2&&!check(restored).length;
 return {checks,flow};
}""")
        assert len(manual_legacy["checks"])==10 and all(manual_legacy["checks"].values()),manual_legacy
        print("PASS SPEC-096 legacy seven manual purchasing and no automatic replenishment: 10/10")
        assert len(manual_legacy["flow"])==9 and all(manual_legacy["flow"].values()),manual_legacy
        print("PASS SPEC-096/100 manual procurement receipt flow and save: 9/9")
        delayed_manual=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Delayed manual group procurement'});
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
 document.querySelector('#subName').value='Delayed resource seller';
 document.querySelector('#subCountry').value='JP';document.querySelector('#subIndustry').value='resource';document.querySelector('#subCapital').value='650000';
 createSub();syncWorldIdentities(S);ensureV20(S);ensureSupplyNetwork(S);
 const buyer=company(S.playerId,S),seller=S.firms.find(f=>f.name==='Delayed resource seller');
 if(!seller)throw Error('missing seller');
 const bin=rawBinV032(seller,'steel');
 if(bin.v)post(seller,{otherExpense:bin.v},{goods:bin.v},'検証用旧在庫払出','operating',S);
 bin.q=0;bin.v=0;post(seller,{goods:400},{cash:400},'検証用現物棚卸','operating',S);bin.q=4;bin.v=400;
 post(buyer,{cash:1000000000},{otherRevenue:1000000000},'検証用営業収入','operating',S);
 const node='CORP:'+seller.id+':steel',month=ym(S.year,S.month),q0=buyer.stock.steel.q,v0=buyer.stock.steel.v,c0=acc(buyer,'cash'),p0=acc(seller,'cash');
 buyer.supply.contracts.steel.supplierId=node;
 S.supplyRisk.active[node]={delay:2,capacityFactor:1,remaining:2,start:month,type:'steel',country:'JP',supplierName:seller.name,reason:'輸送障害',pricePct:0};
 const cost=worldLegacyManualPurchase(S,buyer,'steel',3,'primary'),order=buyer.supply.inbound.at(-1),out={};
 out.reserved=cost===300&&order.manualGroup===true&&order.due===month+2&&order.qty===3&&bin.q===4&&buyer.stock.steel.q===q0&&acc(buyer,'cash')===c0;
 try{worldLegacyManualPurchase(S,buyer,'steel',2,'primary');out.overbook=false}catch{out.overbook=buyer.supply.inbound.filter(x=>x.id===order.id).length===1}
 deliverMaterials(S,buyer,[]);out.early=buyer.stock.steel.q===q0&&buyer.supply.inbound.some(x=>x.id===order.id);
 const restored=parsePayload(savePayload(S));out.restore=company(buyer.id,restored).supply.inbound.some(x=>x.id===order.id&&x.manualGroup===true&&x.qty===3);
 const switched=structuredClone(restored),sb=company(buyer.id,switched);
 ensureV10Delegation(sb);
 const keep=JSON.stringify(sb.supply.inbound);
 for(const mode of ['delegated','manual']){
  sb.delegate.mode=mode;sb.auto=mode==='delegated';
  sb.delegate.automation={procurement:true,price:false,marketing:false,maintenance:false,limitBase:100000};
  for(const type of SUPPLY_TYPES)sb.supply.contracts[type].autoOrder=true;
  autoOperations(switched,sb);procureNetwork(switched,[]);
  out[mode]=JSON.stringify(sb.supply.inbound)===keep&&acc(sb,'cash')===c0&&sb.stock.steel.q===q0&&
    SUPPLY_TYPES.every(t=>sb.supply.lastAttempt[t].ordered===0);
 }
 // Existing purchase reservations protect cash even at a delayed delivery.
 switched.worldExpansion.maReservations=[{buyerId:sb.id,amountLocal:c0}];
 sb.supply.inbound.find(x=>x.id===order.id).due=month;
 deliverMaterials(switched,sb,[]);
 out.held=sb.stock.steel.q===q0&&acc(sb,'cash')===c0&&sb.supply.inbound.some(x=>x.id===order.id&&x.qty===3&&x.due===month+1);
 switched.worldExpansion.maReservations=[];
 sb.supply.inbound.find(x=>x.id===order.id).due=month;
 deliverMaterials(switched,sb,[]);
 out.released=sb.stock.steel.q===q0+3&&acc(sb,'cash')===c0-cost&&!sb.supply.inbound.some(x=>x.id===order.id);
 const lost=structuredClone(S),lb=company(buyer.id,lost),ls=company(seller.id,lost);
 lb.supply.inbound.find(x=>x.id===order.id).due=month;
 lost.supplyNetwork.nodes=lost.supplyNetwork.nodes.filter(x=>x.id!==node);
 const ev=[];deliverMaterials(lost,lb,ev);
 out.cancelled=lb.stock.steel.q===q0&&acc(lb,'cash')===c0&&rawBinV032(ls,'steel').q===4&&lb.payables.length===buyer.payables.length&&!lb.supply.inbound.some(x=>x.id===order.id)&&ev.some(x=>x.includes(order.id));
 order.due=month;deliverMaterials(S,buyer,[]);
 out.delivered=buyer.stock.steel.q===q0+3&&buyer.stock.steel.v===v0+300&&bin.q===1&&bin.v===100&&acc(buyer,'cash')===c0-300&&acc(seller,'cash')===p0+300&&!buyer.supply.inbound.some(x=>x.id===order.id);
 deliverMaterials(S,buyer,[]);out.once=buyer.stock.steel.q===q0+3;
 delete S.supplyRisk.active[node];out.clean=!check(S).length&&!check(parsePayload(savePayload(S))).length;
 return out;
}""")
        assert len(delayed_manual)==12 and all(delayed_manual.values()),delayed_manual
        print("PASS SPEC-096/100 delegation, protected cash, delayed procurement and cancellation: 12/12")
        shareholder_premium=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Individual shareholder thresholds'}),buyer=company(s.playerId,s);
 const target=s.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC')&&f.shareBlocks?.length===5);
 if(!target)throw Error('missing current five-class public holder fixture');
 const fresh=initFirm(s,{name:'Fresh public holder fixture',country:'JP',industry:'trade',seedBase:2000000});
 const freshRegistry=phase7ReadShareRegistry(fresh);
 const newClasses=fresh.shareBlocks.length===5&&freshRegistry.external.reduce((n,h)=>n+h.count,0)===freshRegistry.issued
  &&new Set(fresh.shareBlocks.map(h=>h.id)).size===5;
 syncWorldIdentities(s);
 post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const holders=[...target.shareBlocks].sort((a,b)=>a.reserve-b.reserve),registry=phase7ReadShareRegistry(target);
 const counts=new Map(registry.external.map(h=>[h.id,h.count])),cash=acc(buyer,'cash');
 const low=maQuote(s,buyer,target,40,holders[0].reserve),mid=maQuote(s,buyer,target,40,holders[1].reserve);
 const distinct=holders.length===5&&holders.every((h,i)=>i===0||h.reserve>holders[i-1].reserve);
 const limited=!low.consent&&low.lots.length===1&&low.lots.every(l=>l.id===holders[0].id)
  &&low.lots[0].quantity===counts.get(holders[0].id);
 const boundaries=holders.every(h=>{
  const q=maQuote(s,buyer,target,100,h.reserve);
  return q.lots.every(l=>l.reserve<=h.reserve)&&q.lots.reduce((n,l)=>n+l.quantity,0)===
   holders.filter(b=>b.reserve<=h.reserve).reduce((n,b)=>n+(counts.get(b.id)??0),0);
 });
 const eligible=mid.accepted&&mid.lots.length===2&&mid.lots.every(l=>l.reserve<=holders[1].reserve)
  &&mid.lots.reduce((n,l)=>n+l.quantity,0)===400000;
 const quoted=JSON.stringify(target.shareRegistry),proposal=phase7ProposeMA(s,buyer.id,target.id,40,holders[1].reserve);
 const reservedOnly=JSON.stringify(target.shareRegistry)===quoted&&acc(buyer,'cash')===cash;
 phase7SettleMA(s,buyer.id,proposal.id);
 const remaining=new Map(phase7ReadShareRegistry(target).external.map(h=>[h.id,h.count]));
 const exact=mid.lots.every(l=>(counts.get(l.id)??0)-(remaining.get(l.id)??0)===l.quantity)
  &&holders.slice(2).every(h=>remaining.get(h.id)===counts.get(h.id));
 const restored=parsePayload(savePayload(s)),rt=company(target.id,restored);
 return {newClasses,distinct,limited,boundaries,eligible,reservedOnly,exact,paid:cash-acc(buyer,'cash')===proposal.amountLocal,
  restored:JSON.stringify(phase7ReadShareRegistry(rt))===JSON.stringify(phase7ReadShareRegistry(target))&&!check(restored).length};
}""")
        assert all(shareholder_premium.values()),shareholder_premium
        print("PASS SPEC-127 shareholder-specific minimum premium, exact settlement and restore:",len(shareholder_premium),flush=True)
        reservation_quantity=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Reservation quantity audit'}),buyer=company(s.playerId,s);
 const target=s.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const r=phase7ProposeMA(s,buyer.id,target.id,30,2.5),cash=acc(buyer,'cash');
 const loaded=parsePayload(savePayload(s)),saved=loaded.worldExpansion.maReservations[0];
 const snapshot=saved.shareSnapshot.issued===1000000&&saved.shareSnapshot.treasury===0&&saved.shareSnapshot.quantity===300000;
 const forged=structuredClone(loaded);forged.worldExpansion.maReservations[0].shareSnapshot.quantity++;
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('買収資金予約')}
 // Isolate a share-count change with constant valuation so monetary re-quote alone cannot detect it.
 target.sharesOutstanding=1100000;
 const samePrice=maQuote(s,buyer,target,30,2.5).total===r.totalBase;
 let stale=false;try{phase7SettleMA(s,buyer.id,r.id)}catch(e){stale=e.message.includes('株数')}
 const released=phase7ReservedCash(s,buyer.id)===0&&acc(buyer,'cash')===cash&&target.owners.every(o=>o.id==='PUBLIC');
 const fresh=phase7ProposeMA(s,buyer.id,target.id,30,2.5);
 delete fresh.shareSnapshot;
 const old=parsePayload(savePayload(s));let legacy=false;
 try{phase7SettleMA(old,buyer.id,fresh.id)}catch(e){legacy=e.message.includes('旧予約')}
 return {snapshot,tamper,samePrice,stale,released,legacy,oldReleased:phase7ReservedCash(old,buyer.id)===0,clean:!check(old).length};
}""")
        assert len(reservation_quantity)==8 and all(reservation_quantity.values()),reservation_quantity
        print("PASS Phase 7 SPEC-128: fixed share quantity, stale and legacy proposal release, restore audit")
        repayment=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Monthly external loan'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;PAGE='financeFunding';render();
 const root=company(S.playerId,S),id=root.id;
 post(root,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 root.auto=false;root.delegate.mode='manual';
 const field=document.getElementById('borrowBase');
 if(field)field.value='360000';else throw Error('borrowBase not found');
 borrow();
 const loan=root.loans.at(-1);if(!loan?.repayment)throw Error('monthly contract missing');
 const principal=loan.outstanding,installment=Math.floor(principal/36)+(principal%36?1:0),loanId=loan.id;
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 const issue=loan.repayment.principal===principal&&loan.due===loan.repayment.origin+36&&phase7ScheduledPrincipal(S,loan)===0;
 await close();const first=company(id,S).loans.find(l=>l.id===loanId);
 const noEarly=first?.outstanding===principal;
 await close();const debtor=company(id,S),current=debtor.loans.find(l=>l.id===loanId);
 const monthly=current?.outstanding===principal-installment&&debtor.journals.some(j=>j.when===S.monthCommitted&&j.text==='借入元本返済'&&j.amount===installment);
 const interest=debtor.journals.some(j=>j.when===S.monthCommitted&&j.text==='当月借入利息発生'&&j.amount===Math.round(principal*loan.rate/12));
 const restored=parsePayload(savePayload(S)),loaded=company(id,restored).loans.find(l=>l.id===loanId);
 const forged=structuredClone(restored);company(id,forged).loans.find(l=>l.id===loanId).repayment.principal++;
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('返済')}
 return {issue,noEarly,monthly,interest,restored:loaded?.outstanding===current.outstanding&&loaded.repayment.principal===principal,tamper,clean:!check(S).length&&!consolidate(S).errors.length&&consolidate(S).cf.reconciled};
}""")
        assert len(repayment)==7 and all(repayment.values()),repayment
        print("PASS Phase 7 SPEC-086: seven external monthly principal, interest and save checks")
        funding=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Acquisition funding audit'}),buyer=company(s.playerId,s),target=s.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC');
 const reject=fn=>{try{fn();return false}catch{return true}};
 const own=acc(buyer,'cash');post(buyer,{otherExpense:own},{cash:own},'検証用現金支出','operating',s);
 const borrowed=1000000000;post(buyer,{cash:borrowed},{debt:borrowed},'銀行借入','financing',s);
 const debtBlocked=phase7RestrictedCash(s,buyer)===borrowed&&phase7AcquisitionCash(s,buyer)===0&&!maQuote(s,buyer,target,30,2.5).affordable;
 const before=JSON.stringify(s),denied=reject(()=>phase7ProposeMA(s,buyer.id,target.id,30,2.5))&&before===JSON.stringify(s);
 const issued=200000000;post(buyer,{cash:issued},{capital:issued},'外部向け新株発行：検証','financing',s);
 const issueBlocked=phase7RestrictedCash(s,buyer)===borrowed+issued&&phase7AcquisitionCash(s,buyer)===0;
 const raw=JSON.stringify(buyer.ledger),seq=s.seq;
 const guard=reject(()=>post(buyer,{investment:1},{cash:1},'株式取得：検証','investing',s))&&raw===JSON.stringify(buyer.ledger)&&seq===s.seq;
 post(buyer,{otherExpense:issued},{cash:issued},'通常事業支出','operating',s);
 const consumed=phase7RestrictedCash(s,buyer)===borrowed;
 post(buyer,{cash:500000000},{otherRevenue:500000000},'外部営業収入','operating',s);
 const earned=phase7AcquisitionCash(s,buyer)===500000000;
 const r=phase7ProposeMA(s,buyer.id,target.id,30,2.5),reserved=phase7AcquisitionCash(s,buyer)===500000000-r.amountLocal;
 const loaded=parsePayload(savePayload(s)),restored=phase7RestrictedCash(loaded,company(buyer.id,loaded))===borrowed&&phase7AcquisitionCash(loaded,company(buyer.id,loaded))===500000000-r.amountLocal;
 phase7SettleMA(s,buyer.id,r.id);const settled=phase7RestrictedCash(s,buyer)===borrowed&&phase7AcquisitionCash(s,buyer)===500000000-r.amountLocal;
 return {debtBlocked,denied,issueBlocked,guard,consumed,earned,reserved,restored,settled,clean:!check(s).length&&!consolidate(s).errors.length};
}""")
        assert len(funding)==10 and all(funding.values()),funding
        print("PASS Phase 7 SPEC-117: ten financing source audit and acquisition checks")
        deposit_funding=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Deposit funding audit'}),buyer=company(s.playerId,s);
 const target=s.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 const bank=initFirm(s,{name:'Funding audit bank',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);
 post(buyer,{cash:500000000},{capital:500000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,bank.id,70,2.5);
 const cash=acc(buyer,'cash');post(buyer,{otherExpense:cash},{cash},'検証用現金支出','operating',s);
 const restricted=maQuote(s,buyer,target,30,2.5).total*100+100,own=120;
 post(buyer,{cash:restricted},{debt:restricted},'銀行借入','financing',s);
 post(buyer,{cash:own},{otherRevenue:own},'外部営業収入','operating',s);
 const a=worldOpenBankDeposit(s,buyer.id,bank.id,restricted-50);
 const b=worldOpenBankDeposit(s,buyer.id,bank.id,80);
 const parked=phase7RestrictedCash(s,buyer)===0&&phase7AcquisitionCash(s,buyer)===90;
 const loaded=parsePayload(savePayload(s)),client=company(buyer.id,loaded);
 worldWithdrawBankDeposit(loaded,client.id,b.id);
 const mixed=phase7RestrictedCash(loaded,client)===50&&phase7AcquisitionCash(loaded,client)===own;
 worldWithdrawBankDeposit(loaded,client.id,a.id);
 const roundTrip=phase7RestrictedCash(loaded,client)===restricted&&phase7AcquisitionCash(loaded,client)===own
   &&!maQuote(loaded,client,company(target.id,loaded),30,2.5).affordable;
 for(let i=0;i<10000;i++)post(buyer,{otherExpense:1},{otherRevenue:1},'繰越検証用仕訳','operating',s);
 const archived=parsePayload(savePayload(s)),archivedClient=company(buyer.id,archived);
 const forged=structuredClone(archived);
 company(buyer.id,forged).phase7FundingArchive.depositRestricted[b.journal]=b.principal+1;
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('繰越預金')}
 worldWithdrawBankDeposit(archived,archivedClient.id,b.id);
 worldWithdrawBankDeposit(archived,archivedClient.id,a.id);
 const carried=phase7RestrictedCash(archived,archivedClient)===restricted&&phase7AcquisitionCash(archived,archivedClient)===own
   &&phase7AcquisitionCash(parsePayload(savePayload(archived)),archivedClient)===own;
 const oldArchive=structuredClone(archived);
 delete company(buyer.id,oldArchive).phase7FundingArchive.depositRestricted;
 const restoredOld=parsePayload(savePayload(oldArchive));
 const oldArchiveSafe=phase7AcquisitionCash(restoredOld,company(buyer.id,restoredOld))===own-30;
 return {parked,mixed,roundTrip,carried,tamper,oldArchiveSafe};
}""")
        assert all(deposit_funding.values()),deposit_funding
        print("PASS Phase 7 SPEC-117: deposit provenance through refunds, saves and journal archival")
        loan_funding=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Related-party funds'});
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
 document.querySelector('#subName').value='Related-party borrower';
 document.querySelector('#subCountry').value='JP';
 document.querySelector('#subIndustry').value='service';
 document.querySelector('#subCapital').value='650000';
 createSub();syncWorldIdentities(S);
 const lender=company(S.playerId,S),borrower=S.firms.find(f=>f.name==='Related-party borrower');
 const initial=acc(lender,'cash'),restricted=600000,own=400000;
 post(lender,{otherExpense:initial},{cash:initial},'検証用現金支出','operating',S);
 post(lender,{cash:restricted},{debt:restricted},'銀行借入','financing',S);
 post(lender,{cash:own},{otherRevenue:own},'検証用営業収入','operating',S);
 VIEW_FIRM=lender.id;render();
 document.querySelector('#loanSubs').value=borrower.id;
 // The subsidiary has cash, but the parent cannot use it to make an oversized loan.
 const preCash=acc(borrower,'cash'),preParent=acc(lender,'cash'),draws=borrower.loans.length;
 document.querySelector('#loanAmount').value='20000';groupLoan();
 const separate=preCash===acc(borrower,'cash')&&preParent===acc(lender,'cash')&&borrower.loans.length===draws;
 document.querySelector('#loanAmount').value='10000';groupLoan();
 const pair=S.intercompanyTx.findLast(x=>x.groupDraw);
 const balanced=acc(lender,'cash')===preParent-pair.groupDraw.amount&&acc(borrower,'cash')===preCash+pair.groupDraw.recv;
 const rejectsPair=change=>{
  const bad=structuredClone(S),row=bad.intercompanyTx.find(t=>t.id===pair.id);
  change(bad,row);
  try{parsePayload(savePayload(bad))}catch(e){return e.message.includes('会社間貸付')}
  return false;
 };
 const rejected=rejectsPair((s,t)=>t.groupDraw.recv++)&&rejectsPair((s,t)=>t.buyer=t.seller)&&
  rejectsPair((s,t)=>s.intercompanyTx.splice(s.intercompanyTx.indexOf(t),1));
 const loan=borrower.loans.find(l=>l.parent===lender.id),id=loan.id;
 const opened=loan.acquisitionFunding.remaining===restricted&&phase7AcquisitionCash(S,lender)===0;
 const asLegacy=save=>{
  const copy=structuredClone(save),origin=company(borrower.id,copy).loans.find(l=>l.id===id);
  delete origin.acquisitionFunding;
  for(const j of company(lender.id,copy).journals){
   if(j.acquisitionLoanOrigin?.loanId===id)delete j.acquisitionLoanOrigin;
   if(j.acquisitionLoanReturn?.loanId===id)delete j.acquisitionLoanReturn;
  }
  return copy;
 };
 const recovered=parsePayload(savePayload(asLegacy(S))),recoveredLoan=company(borrower.id,recovered).loans.find(l=>l.id===id);
 const recoveredOrigin=recoveredLoan.acquisitionFunding?.remaining===restricted
  &&company(lender.id,recovered).journals.find(j=>j.id===recoveredLoan.acquisitionFunding.journal)?.acquisitionLoanOrigin?.loanId===id;
 const restored=parsePayload(savePayload(S)),f=company(lender.id,restored),debtor=company(borrower.id,restored);
 const closeFinance=s=>{
  s.month++;s.monthCommitted=ym(s.year,s.month)-1;
  for(const firm of s.firms){firm._profitStart=financials(firm).profit;firm._salesNow=0;firm._unitsNow=0;}
  financeMonthly(s,[]);
 };
 closeFinance(restored);closeFinance(recovered);
 const repayment=f.journals.findLast(j=>j.acquisitionLoanReturn),interest=f.journals.findLast(j=>j.text.includes('利息の回収'));
 const repaid=cashOfJournal(repayment)===41667&&repayment.acquisitionLoanReturn.cash===41667
   &&debtor.loans.find(l=>l.id===id).acquisitionFunding.remaining===restricted-41667;
 const audited=phase7RestrictedCash(restored,f)===41667&&phase7AcquisitionCash(restored,f)===cashOfJournal(interest);
 const loaded=parsePayload(savePayload(restored)),forged=structuredClone(loaded);
 company(lender.id,forged).journals.find(j=>j.id===repayment.id).acquisitionLoanReturn.cash--;
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('貸付元本')}
 const recoveredCash=phase7AcquisitionCash(recovered,company(lender.id,recovered))===cashOfJournal(interest);
 const partial=parsePayload(savePayload(asLegacy(restored))),partialLender=company(lender.id,partial);
 const unproved=company(borrower.id,partial).loans.find(l=>l.id===id).acquisitionFunding===undefined;
 const previousRestricted=phase7RestrictedCash(partial,partialLender),taxDue=-acc(partialLender,'taxDue');
 closeFinance(partial);
 const partialReceipt=partialLender.journals.findLast(j=>j.text===PHASE7_LOAN_PRINCIPAL_RECEIPT);
 const fallback=unproved&&previousRestricted===41667&&partialReceipt.acquisitionLoanReturn===undefined
  &&phase7RestrictedCash(partial,partialLender)===previousRestricted-taxDue+cashOfJournal(partialReceipt)
  &&!check(parsePayload(savePayload(partial))).length;
 const clean=!check(loaded).length&&!consolidate(loaded).errors.length&&phase7RestrictedCash(loaded,company(lender.id,loaded))===41667;
 return {opened,repaid,audited,tamper,recoveredOrigin,recoveredCash,fallback,clean,separate,balanced,rejected};
}""")
        assert all(loan_funding.values()),loan_funding
        print("PASS Phase 7 SPEC-117: audited loan repayment, legacy origin recovery and restriction of unproven principal")
        dividend=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Dividend audit'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const root=company(S.playerId,S),target=S.firms.find(f=>f.id!==root.id&&f.country==='JP'&&f.owners.length===1&&f.owners[0].id==='PUBLIC'),rootId=root.id,targetId=target.id;
 post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',S);
 executeMADeal(S,rootId,targetId,70,2.5);
 post(target,{cash:1000000},{otherRevenue:1000000},'配当原資の営業収益','operating',S);
 const before=consolidate(S),cash=acc(target,'cash'),parentCash=acc(root,'cash'),profit=financials(target).profit;
 const reject=fn=>{try{fn();return false}catch{return true}};
 const snapshot=JSON.stringify(S),rejectOver=reject(()=>phase7PayDividend(S,targetId,phase7DividendLimit(S,target)+1))&&snapshot===JSON.stringify(S);
 const r=phase7PayDividend(S,targetId,100001),p=r.allocations.find(a=>a.ownerId===rootId),ext=r.allocations.find(a=>a.ownerId==='PUBLIC');
 const allocated=p.paid===70001&&ext.paid===30000&&p.paid+ext.paid===r.amount;
 const balances=cash-acc(target,'cash')===r.amount&&acc(root,'cash')-parentCash===p.received&&acc(target,'dividendsPaid')===r.amount;
 const profitPreserved=financials(target).profit===profit;
 const after=consolidate(S),eliminated=after.pl.profit===before.pl.profit&&before.bs.cash-after.bs.cash===ext.paid&&after.bs.liabEquityDiff===0&&after.spot.checkDifference===0;
 const loaded=parsePayload(savePayload(S)),restore=loaded.worldExpansion.dividends[0].amount===r.amount&&!check(loaded).length;
 const forged=structuredClone(loaded);forged.worldExpansion.dividends[0].allocations[0].paid++;
 const tamper=reject(()=>parsePayload(savePayload(forged)));
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 await close();
 const g=consolidate(S),monthly=g.cf.reconciled&&!g.errors.length&&!check(S).length;
 return {rejectOver,allocated,balances,profitPreserved,eliminated,restore,tamper,monthly};
}""")
        assert len(dividend)==8 and all(dividend.values()),dividend
        print("PASS Phase 7 SPEC-056/080/100: eight discretionary distribution and consolidation checks")
        taxation=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Historical tax audit'});s.year=2023;s.month=1;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const f=company(s.playerId,s),profiles=Object.keys(WORLD_ENGINE_TERRITORY);
 const coverage=profiles.length===46&&Object.keys(WORLD_CORPORATE_TAX_BPS).length===45&&profiles.every(code=>{const p=phase7CorporateTaxProfile(code,2023);return Number.isSafeInteger(p.bps)&&p.bps>=0&&p.bps<=10000});
 const country=phase7CorporateTaxProfile('JP',2023).bps===2974&&phase7CorporateTaxProfile('UK',2023,4).bps===2500&&phase7CorporateTaxProfile('US',2023).bps===2577;
 const era=phase7CorporateTaxProfile('JP',2000).bps===4087&&phase7CorporateTaxProfile('UK',1980).bps===5200;
 const missing=phase7CorporateTaxProfile('JP',1900).status==='provisional'&&phase7CorporateTaxProfile('YU',2023).status==='provisional'&&phase7CorporateTaxProfile('JP',2030).dataYear===2023&&phase7CorporateTaxProfile('JP',2030).status==='carried';
 for(const x of s.firms){x._profitStart=financials(x).profit;x._salesNow=0;x._unitsNow=0;}
 post(f,{cash:100000000},{otherRevenue:100000000},'課税利益の検証用売上','operating',s);
 financeMonthly(s,[]);
 const j=f.journals.findLast(j=>j.taxAssessment),a=j?.taxAssessment;
 const journal=!!a&&a.country==='JP'&&a.bps===2974&&a.taxableProfit>0&&j.amount===Math.round(a.taxableProfit*2974/10000)&&acc(f,'taxDue')===-j.amount;
 const payable=f.payables.some(p=>p.account==='taxDue'&&p.amount===j.amount&&p.due===ym(s.year,s.month)+1);
 const loaded=parsePayload(savePayload(s)),restore=company(f.id,loaded).journals.some(x=>x.id===j.id&&x.taxAssessment?.bps===2974);
 const forged=structuredClone(loaded);company(f.id,forged).journals.find(x=>x.id===j.id).taxAssessment.bps++;
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('法人税率')}
 return {coverage,country,era,missing,journal,payable,restore,tamper,clean:!check(s).length};
}""")
        assert len(taxation)==9 and all(taxation.values()),taxation
        print("PASS Phase 7 SPEC-082: nine country/year tax profile, accounting and restoration checks")
        early_tax=page.evaluate("""()=>{
 const old=newWorldGame({country:'US',name:'Historical corporate tax'});
 old.year=1968;old.month=3;old.monthCommitted=ym(old.year,old.month)-1;
 applyWorldHistory(old);syncWorldIdentities(old);
 delete old.worldExpansion.corporateTaxFromSeq;
 const revenue=100000;
 const assess=s=>{
  for(const f of s.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
  const firm=company(s.playerId,s);
  post(firm,{cash:revenue},{otherRevenue:revenue},'法人税率検証用の営業収益','operating',s);
  financeMonthly(s,[]);
  return firm.journals.findLast(j=>j.taxAssessment);
 };
 const previous=assess(old),cutoff=old.seq,loaded=parsePayload(savePayload(old));
 const migrated=previous.amount===15000&&previous.taxAssessment.status==='provisional'
   &&loaded.worldExpansion.corporateTaxFromSeq===cutoff&&company(loaded.playerId,loaded).journals.some(j=>j.id===previous.id&&j.amount===previous.amount);
 loaded.month++;loaded.monthCommitted=ym(loaded.year,loaded.month)-1;
 const current=assess(loaded),a=current.taxAssessment;
 const federal=a.sourceId==='IRS_SOI_TABLE_1'&&a.bps===5280&&a.dataYear===1968&&current.amount===52800
   &&phase7CorporateTaxProfile('US',1908).bps===0&&phase7CorporateTaxProfile('US',1908).sourceId==='IRS_PRE_1909'&&phase7CorporateTaxProfile('US',1909).bps===100
   &&phase7CorporateTaxProfile('US',1979).bps===4600&&phase7CorporateTaxProfile('US',1980).bps===4970;
 const uk=phase7CorporateTaxProfile('UK',1973,3).bps===4000&&phase7CorporateTaxProfile('UK',1973,4).bps===5200
   &&phase7CorporateTaxProfile('UK',1980,1).sourceId==='HMRC_TABLE_A6';
 const saved=parsePayload(savePayload(loaded)),forged=structuredClone(saved);
 company(forged.playerId,forged).journals.find(j=>j.id===current.id).taxAssessment.sourceId='HMRC_TABLE_A6';
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('法人税率')}
 const clean=!check(saved).length&&acc(company(saved.playerId,saved),'taxExpense')===67800;
 const japan=newWorldGame({country:'JP',name:'Japan fiscal-rate migration'});
 japan.year=1984;japan.month=3;japan.monthCommitted=ym(japan.year,japan.month)-1;
 applyWorldHistory(japan);syncWorldIdentities(japan);
 delete japan.worldExpansion.corporateTaxJPFromSeq;
 const jpOld=assess(japan),jpCutoff=japan.seq,jpLoaded=parsePayload(savePayload(japan));
 jpLoaded.month++;jpLoaded.monthCommitted=ym(jpLoaded.year,jpLoaded.month)-1;
 const jpNew=assess(jpLoaded),jpSaved=parsePayload(savePayload(jpLoaded));
 const japanMigration=jpSaved.worldExpansion.corporateTaxJPFromSeq===jpCutoff&&jpOld.amount===15000&&jpNew.amount===43300
   &&jpNew.taxAssessment.sourceId==='JP_TAX_COMMISSION_FISCAL_RATES'&&!check(jpSaved).length
   &&acc(company(jpSaved.playerId,jpSaved),'taxExpense')===58300;
 const japanBoundaries=phase7CorporateTaxProfile('JP',1950,3).status==='provisional'
   &&phase7CorporateTaxProfile('JP',1950,4).bps===3500&&phase7CorporateTaxProfile('JP',1970,4).bps===3675
   &&phase7CorporateTaxProfile('JP',1984,3).bps===4200&&phase7CorporateTaxProfile('JP',1984,4).bps===4330
   &&phase7CorporateTaxProfile('JP',1989,4).bps===4000&&phase7CorporateTaxProfile('JP',1990,1).bps===4998;
 return {migrated,federal,uk,tamper,clean,japanMigration,japanBoundaries};
}""")
        assert all(early_tax.values()),early_tax
        print("PASS Phase 7 SPEC-082: historical US/UK/JP rates, fiscal-year boundaries and preserved saved assessments")
        uk_early=page.evaluate("""()=>{const s=newWorldGame({country:'UK',name:'UK enacted tax'});s.year=1967;s.month=3;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const assess=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}const f=company(st.playerId,st);post(f,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',st);financeMonthly(st,[]);return f.journals.findLast(j=>j.taxAssessment)};
 delete s.worldExpansion.corporateTaxUKEarlyFromSeq;const prior=assess(s),cutoff=s.seq,loaded=parsePayload(savePayload(s));loaded.month++;loaded.monthCommitted=ym(loaded.year,loaded.month)-1;
 const current=assess(loaded),saved=parsePayload(savePayload(loaded));
 const reject=mutate=>{const x=structuredClone(saved);mutate(company(x.playerId,x).journals.find(j=>j.id===current.id));try{parsePayload(savePayload(x));return false}catch(e){return e.message.includes('法人税率')}};
 return {legacy:prior.amount===15000&&prior.taxAssessment.status==='provisional',migration:loaded.worldExpansion.corporateTaxUKEarlyFromSeq===cutoff,
  actual:current.amount===42500&&current.taxAssessment.sourceId==='UK_FA_1968',saved:!check(saved).length&&acc(company(saved.playerId,saved),'taxExpense')===57500,
  missing:reject(j=>delete j.taxAssessment),wrongRate:reject(j=>j.taxAssessment.bps++),wrongSource:reject(j=>j.taxAssessment.sourceId='UK_FA_1969'),
  boundaries:phase7CorporateTaxProfile('UK',1964,3).status==='provisional'&&[4000,4000,4000,4250,4500,4500,4000,4000,4000,5200].every((bps,i)=>phase7CorporateTaxProfile('UK',1964+i,4).bps===bps)};
}""")
        assert len(uk_early)==8 and all(uk_early.values()),uk_early
        print("PASS Phase 7 UK enacted fiscal-year tax and audit: 8 checks")
        uk_modern_tax=page.evaluate("""()=>{const s=newWorldGame({country:'UK',name:'UK modern fiscal-rate migration'});s.year=2023;s.month=2;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const assess=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}const f=company(st.playerId,st);post(f,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',st);financeMonthly(st,[]);return f.journals.findLast(j=>j.taxAssessment)};
 delete s.worldExpansion.corporateTaxUKModernFromSeq;const prior=assess(s),cutoff=s.seq,loaded=parsePayload(savePayload(s));
 const set=(year,month)=>{loaded.year=year;loaded.month=month;loaded.monthCommitted=ym(year,month)-1;applyWorldHistory(loaded);syncWorldIdentities(loaded);};
 set(2023,3);const march=assess(loaded);
 set(2023,4);const april=assess(loaded);
 const saved=parsePayload(savePayload(loaded)),reject=mut=>{const x=structuredClone(saved);mut(x);try{parsePayload(savePayload(x));return false}catch(e){return e.message.includes('法人税率')}};
 return {legacy:prior.amount===25000&&prior.taxAssessment.sourceId===undefined,migration:loaded.worldExpansion.corporateTaxUKModernFromSeq===cutoff,
 march:march.amount===19000&&march.taxAssessment.dataYear===2022&&march.taxAssessment.sourceId==='HMRC_FY2022_2026',april:april.amount===25000&&april.taxAssessment.dataYear===2023,
 saved:!check(saved).length&&acc(company(saved.playerId,saved),'taxExpense')===69000,
 forgery:reject(x=>company(x.playerId,x).journals.find(j=>j.id===march.id).taxAssessment.bps++),
 cutoffForgery:reject(x=>x.worldExpansion.corporateTaxUKModernFromSeq=1),
 source:reject(x=>company(x.playerId,x).journals.find(j=>j.id===april.id).taxAssessment.sourceId='HMRC_TABLE_A6'),
 observed:[2023,2024,2025,2026].every(y=>{const p=phase7CorporateTaxProfile('UK',y,4);return p.bps===2500&&p.dataYear===y&&p.status==='observed'}),
 carried:phase7CorporateTaxProfile('UK',2027,4).dataYear===2026&&phase7CorporateTaxProfile('UK',2027,4).status==='carried'};
}""")
        assert len(uk_modern_tax)==10 and all(uk_modern_tax.values()),uk_modern_tax
        print("PASS Phase 7 UK modern fiscal-year tax: 10/10")
        uk_fiscal_tax=page.evaluate("""()=>{const s=newWorldGame({country:'UK',name:'UK financial-year main tax'});s.year=1984;s.month=2;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const assess=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}const f=company(st.playerId,st);post(f,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',st);financeMonthly(st,[]);return f.journals.findLast(j=>j.taxAssessment)};
 delete s.worldExpansion.corporateTaxUKFiscalFromSeq;const prior=assess(s),cutoff=s.seq,loaded=parsePayload(savePayload(s));
 const set=(y,m)=>{loaded.year=y;loaded.month=m;loaded.monthCommitted=ym(y,m)-1;applyWorldHistory(loaded);syncWorldIdentities(loaded)};
 set(1984,3);const march=assess(loaded);set(1984,4);const april=assess(loaded);
 const saved=parsePayload(savePayload(loaded)),reject=mut=>{const x=structuredClone(saved);mut(x);try{parsePayload(savePayload(x));return false}catch(e){return e.message.includes('法人税率')}};
 return {legacy:prior.taxAssessment.sourceId===undefined&&prior.amount===WORLD_CORPORATE_TAX_BPS.UK[4]*10,migration:loaded.worldExpansion.corporateTaxUKFiscalFromSeq===cutoff,
 march:march.amount===50000&&march.taxAssessment.dataYear===1983&&march.taxAssessment.sourceId==='HMRC_FY1980_2016',april:april.amount===45000&&april.taxAssessment.dataYear===1984,
 saved:!check(saved).length&&acc(company(saved.playerId,saved),'taxExpense')===prior.amount+95000,
 forged:reject(x=>company(x.playerId,x).journals.find(j=>j.id===march.id).taxAssessment.bps++),
 cutoffForgery:reject(x=>x.worldExpansion.corporateTaxUKFiscalFromSeq=1),
 source:reject(x=>company(x.playerId,x).journals.find(j=>j.id===april.id).taxAssessment.sourceId='HMRC_TABLE_A6'),
 annual:WORLD_UK_FISCAL_TAX_BPS.length===43&&WORLD_UK_FISCAL_TAX_BPS.every((bps,i)=>phase7CorporateTaxProfile('UK',1980+i,4).bps===bps),
 boundaries:phase7CorporateTaxProfile('UK',2017,3).bps===2000&&phase7CorporateTaxProfile('UK',2017,4).bps===1900&&phase7CorporateTaxProfile('UK',2022,4).bps===1900&&phase7CorporateTaxProfile('UK',2023,4).bps===2500,
 sourceDates:phase7CorporateTaxProfile('UK',2017,4).sourceId==='HMRC_FY2017_2022'&&phase7CorporateTaxProfile('UK',2017,3).sourceId==='HMRC_FY1980_2016'};
}""")
        assert len(uk_fiscal_tax)==11 and all(uk_fiscal_tax.values()),uk_fiscal_tax
        print("PASS Phase 7 UK fiscal-year main tax 1980-2022: 11/11")
        kr_modern_tax=page.evaluate("""()=>{const s=newWorldGame({country:'KR',name:'Korea combined corporate tax'});const set=(st,y,m)=>{st.year=y;st.month=m;st.monthCommitted=ym(y,m)-1;applyWorldHistory(st);syncWorldIdentities(st)};
 const assess=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}const f=company(st.playerId,st);post(f,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',st);financeMonthly(st,[]);return f.journals.findLast(j=>j.taxAssessment)};
 set(s,2025,11);delete s.worldExpansion.corporateTaxKRModernFromSeq;
 const prior=assess(s),cutoff=s.seq,loaded=parsePayload(savePayload(s));
 set(loaded,2025,12);const dec=assess(loaded);set(loaded,2026,1);const jan=assess(loaded);
 const saved=parsePayload(savePayload(loaded)),reject=mut=>{const x=structuredClone(saved);mut(x);try{parsePayload(savePayload(x));return false}catch(e){return e.message.includes('法人税率')}};
 return {old:prior.taxAssessment.bps===2650&&prior.amount===26500&&prior.taxAssessment.sourceId===undefined,
 migration:loaded.worldExpansion.corporateTaxKRModernFromSeq===cutoff,
 dec:dec.amount===26400&&dec.taxAssessment.dataYear===2025&&dec.taxAssessment.status==='observed',
 jan:jan.amount===27500&&jan.taxAssessment.dataYear===2026&&jan.taxAssessment.sourceId==='KR_NTS_LTA_2023_2026',
 oldYears:phase7CorporateTaxProfile('KR',2022,12).bps===2750&&phase7CorporateTaxProfile('KR',2023,1).bps===2640,
 carried:phase7CorporateTaxProfile('KR',2027,1).status==='carried'&&phase7CorporateTaxProfile('KR',2027,1).dataYear===2026,
 save:!check(saved).length&&acc(company(saved.playerId,saved),'taxExpense')===80400,
 tamper:reject(x=>company(x.playerId,x).journals.find(j=>j.id===jan.id).taxAssessment.bps++),
 cutoff:reject(x=>x.worldExpansion.corporateTaxKRModernFromSeq=1),
 source:reject(x=>company(x.playerId,x).journals.find(j=>j.id===dec.id).taxAssessment.sourceId='fake')};
}""")
        assert len(kr_modern_tax)==10 and all(kr_modern_tax.values()),kr_modern_tax
        print("PASS Korea 2023-26 combined top tax: 10/10")
        pt_modern_tax = page.evaluate("""()=>{
 const state=newWorldGame({country:'PT',name:'Portugal IRC assessment'});
 const setMonth=(s,year,month)=>{
  s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;
  applyWorldHistory(s);syncWorldIdentities(s);
 };
 const assess=s=>{
  for(const f of s.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
  const firm=company(s.playerId,s);
  post(firm,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',s);
  financeMonthly(s,[]);
  return firm.journals.findLast(j=>j.taxAssessment);
 };
 setMonth(state,2025,11);
 delete state.worldExpansion.corporateTaxPTModernFromSeq;
 const prior=assess(state),cutoff=state.seq,loaded=parsePayload(savePayload(state));
 setMonth(loaded,2025,12);const dec=assess(loaded);
 setMonth(loaded,2026,1);const jan=assess(loaded);
 const saved=parsePayload(savePayload(loaded)),firm=company(saved.playerId,saved);
 const reject=mutate=>{
  const bad=structuredClone(saved);mutate(bad);
  try{parsePayload(savePayload(bad));return false;}catch(e){return e.message.includes('法人税率');}
 };
 const p2027=phase7CorporateTaxProfile('PT',2027),p2028=phase7CorporateTaxProfile('PT',2028);
 const p2029=phase7CorporateTaxProfile('PT',2029);
 return {
  legacy:prior.amount===31500&&prior.taxAssessment.sourceId===undefined,
  cutoff:loaded.worldExpansion.corporateTaxPTModernFromSeq===cutoff,
  oldYear:phase7CorporateTaxProfile('PT',2024,12).bps===3150,
  dec:dec.amount===30500&&dec.taxAssessment.dataYear===2025&&dec.taxAssessment.sourceId==='PT_IRC_2025',
  jan:jan.amount===29500&&jan.taxAssessment.sourceId==='PT_IRC_2026_2028',
  scheduled:p2027.bps===2850&&p2028.bps===2750&&p2028.status==='observed',
  carried:p2029.bps===2750&&p2029.dataYear===2028&&p2029.status==='carried',
  save:!check(saved).length&&acc(firm,'taxExpense')===91500&&acc(firm,'taxDue')===-29500,
  rateForgery:reject(bad=>company(bad.playerId,bad).journals.find(j=>j.id===jan.id).taxAssessment.bps++),
  sourceForgery:reject(bad=>company(bad.playerId,bad).journals.find(j=>j.id===dec.id).taxAssessment.sourceId='PT_IRC_2026_2028'),
  cutoffForgery:reject(bad=>bad.worldExpansion.corporateTaxPTModernFromSeq=1)
 };
}""")
        assert len(pt_modern_tax) == 11 and all(pt_modern_tax.values()), pt_modern_tax
        print("PASS Portugal 2025–28 corporate tax: 11/11")
        at_ru_modern_tax=page.evaluate("""()=>{
 const cases=[{country:'AT',year:2024,oldBps:2400,newBps:2300,source:'AT_KSTG_22'},{country:'RU',year:2025,oldBps:2000,newBps:2500,source:'RU_FNS_2025'}],out={};
 const set=(s,y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 const assess=s=>{for(const f of s.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}const f=company(s.playerId,s);post(f,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',s);financeMonthly(s,[]);return f.journals.findLast(j=>j.taxAssessment);};
 for(const k of cases){const s=newWorldGame({country:k.country,name:'Statutory corporate tax'});set(s,k.year,1);
  out[k.country+'NewCutoff']=s.worldExpansion.corporateTaxATRUModernFromSeq===1;
  delete s.worldExpansion.corporateTaxATRUModernFromSeq;
  const prior=assess(s),cut=s.seq,loaded=parsePayload(savePayload(s));
  set(loaded,k.year,2);const actual=assess(loaded);const saved=parsePayload(savePayload(loaded)),firm=company(saved.playerId,saved);
  const reject=mut=>{const x=structuredClone(saved);mut(x);try{parsePayload(savePayload(x));return false;}catch(e){return e.message.includes('法人税率');}};
  const future=phase7CorporateTaxProfile(k.country,2027);
  out[k.country+'Legacy']=prior.amount===k.oldBps*10&&prior.taxAssessment.sourceId===undefined;
  out[k.country+'Migration']=loaded.worldExpansion.corporateTaxATRUModernFromSeq===cut;
  out[k.country+'Actual']=actual.amount===k.newBps*10&&actual.taxAssessment.bps===k.newBps&&actual.taxAssessment.sourceId===k.source&&actual.taxAssessment.dataYear===k.year;
  out[k.country+'Saved']=!check(saved).length&&acc(firm,'taxExpense')===(k.oldBps+k.newBps)*10&&acc(firm,'taxDue')===-k.newBps*10;
  out[k.country+'Carried']=future.bps===k.newBps&&future.status==='carried'&&future.dataYear===2026;
  out[k.country+'RateForgery']=reject(x=>company(x.playerId,x).journals.find(j=>j.id===actual.id).taxAssessment.bps++);
  out[k.country+'SourceForgery']=reject(x=>company(x.playerId,x).journals.find(j=>j.id===actual.id).taxAssessment.sourceId='fake');
  out[k.country+'CutoffForgery']=reject(x=>x.worldExpansion.corporateTaxATRUModernFromSeq=1);
  out[k.country+'ReverseCutoffForgery']=reject(x=>x.worldExpansion.corporateTaxATRUModernFromSeq=x.seq);
 }
 out.ATBoundary=phase7CorporateTaxProfile('AT',2022,12).bps===2500&&phase7CorporateTaxProfile('AT',2023,1).bps===2400&&phase7CorporateTaxProfile('AT',2024,1).bps===2300;
 out.RUBoundary=phase7CorporateTaxProfile('RU',2024,12).bps===2000&&phase7CorporateTaxProfile('RU',2025,1).bps===2500;
 return out;
}""")
        assert len(at_ru_modern_tax)==22 and all(at_ru_modern_tax.values()),at_ru_modern_tax
        print("PASS Austria and Russia modern standard corporate tax: 22/22")
        lu_modern_tax=page.evaluate("""()=>{
 const cases=[{country:'LU',year:2025,oldBps:2494,newBps:2387,source:'LU_ACD_COMBINED_2024_2026'}],out={};
 const set=(s,y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 const assess=s=>{for(const f of s.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}const f=company(s.playerId,s);post(f,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',s);financeMonthly(s,[]);return f.journals.findLast(j=>j.taxAssessment);};
 for(const k of cases){const s=newWorldGame({country:k.country,name:'Statutory corporate tax'});set(s,k.year,1);
  out[k.country+'NewCutoff']=s.worldExpansion.corporateTaxLUModernFromSeq===1;
  delete s.worldExpansion.corporateTaxLUModernFromSeq;
  const prior=assess(s),cut=s.seq,loaded=parsePayload(savePayload(s));
  set(loaded,k.year,2);const actual=assess(loaded);const saved=parsePayload(savePayload(loaded)),firm=company(saved.playerId,saved);
  const reject=mut=>{const x=structuredClone(saved);mut(x);try{parsePayload(savePayload(x));return false;}catch(e){return e.message.includes('法人税率');}};
  const future=phase7CorporateTaxProfile(k.country,2027);
  out[k.country+'Legacy']=prior.amount===k.oldBps*10&&prior.taxAssessment.sourceId===undefined;
  out[k.country+'Migration']=loaded.worldExpansion.corporateTaxLUModernFromSeq===cut;
  out[k.country+'Actual']=actual.amount===k.newBps*10&&actual.taxAssessment.bps===k.newBps&&actual.taxAssessment.sourceId===k.source&&actual.taxAssessment.dataYear===k.year;
  out[k.country+'Saved']=!check(saved).length&&acc(firm,'taxExpense')===(k.oldBps+k.newBps)*10&&acc(firm,'taxDue')===-k.newBps*10;
  out[k.country+'Carried']=future.bps===k.newBps&&future.status==='carried'&&future.dataYear===2026;
  out[k.country+'RateForgery']=reject(x=>company(x.playerId,x).journals.find(j=>j.id===actual.id).taxAssessment.bps++);
  out[k.country+'SourceForgery']=reject(x=>company(x.playerId,x).journals.find(j=>j.id===actual.id).taxAssessment.sourceId='fake');
  out[k.country+'CutoffForgery']=reject(x=>x.worldExpansion.corporateTaxLUModernFromSeq=1);
  out[k.country+'ReverseCutoffForgery']=reject(x=>x.worldExpansion.corporateTaxLUModernFromSeq=x.seq);
 }
 out.LUBoundary=phase7CorporateTaxProfile('LU',2023,12).bps===2494&&phase7CorporateTaxProfile('LU',2024,12).bps===2494&&phase7CorporateTaxProfile('LU',2025,1).bps===2387;
 out.LU2024=phase7CorporateTaxProfile('LU',2024).status==='observed'&&phase7CorporateTaxProfile('LU',2024).sourceId==='LU_ACD_COMBINED_2024_2026';
 return out;
}""")
        assert len(lu_modern_tax)==12 and all(lu_modern_tax.values()),lu_modern_tax
        print("PASS Luxembourg City combined corporate tax proxy: 12/12")
        ph_create_tax=page.evaluate("""()=>{
 const s=newWorldGame({country:'PH',name:'CREATE corporate tax'}),out={};
 const set=(state,year,month)=>{
  state.year=year;state.month=month;state.monthCommitted=ym(year,month)-1;
  applyWorldHistory(state);syncWorldIdentities(state);
 };
 const assess=state=>{
  for(const f of state.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
  const firm=company(state.playerId,state);
  post(firm,{cash:100000},{otherRevenue:100000},'試験用営業収益','operating',state);
  financeMonthly(state,[]);
  return firm.journals.findLast(j=>j.taxAssessment);
 };
 out.newCutoff=s.worldExpansion.corporateTaxPHCreateFromSeq===1;
 const june=phase7CorporateTaxProfile('PH',2020,6),july=phase7CorporateTaxProfile('PH',2020,7);
 out.boundary=june.bps===3000&&july.bps===2500&&july.dataYear===2020&&july.sourceId==='PH_BIR_CREATE';
 out.observed=[2021,2024,2025,2026].every(year=>{
  const p=phase7CorporateTaxProfile('PH',year);
  return p.bps===2500&&p.status==='observed'&&p.dataYear===year;
 });
 const future=phase7CorporateTaxProfile('PH',2027);
 out.carried=future.bps===2500&&future.status==='carried'&&future.dataYear===2026;
 set(s,2020,7);delete s.worldExpansion.corporateTaxPHCreateFromSeq;
 const prior=assess(s),cut=s.seq,loaded=parsePayload(savePayload(s));
 out.legacy=prior.amount===30000&&prior.taxAssessment.bps===3000&&prior.taxAssessment.sourceId===undefined;
 out.migrated=loaded.worldExpansion.corporateTaxPHCreateFromSeq===cut;
 const opening=consolidate(loaded);
 loaded.consoHistory.push({month:ym(2020,7),cash:opening.bs.cash,fxCash:opening.fxBalance.cash,firmCash:opening.cashByFirm});
 set(loaded,2020,8);
 const actual=assess(loaded);
 set(loaded,2020,9);
 const saved=parsePayload(savePayload(loaded)),firm=company(saved.playerId,saved);
 out.provision=actual.amount===25000&&actual.taxAssessment.bps===2500&&actual.taxAssessment.sourceId==='PH_BIR_CREATE';
 out.accounts=acc(firm,'taxExpense')===55000&&acc(firm,'taxDue')===-25000
  &&firm.payables.some(p=>p.account==='taxDue'&&p.amount===25000&&p.due===ym(2020,9));
 const report=consolidate(saved);
 out.saved=!check(saved).length&&!report.errors.length&&report.cf.reconciled
  &&firm.journals.find(j=>j.id===prior.id).amount===30000;
 const reject=mutate=>{
  const state=structuredClone(saved),journal=company(state.playerId,state).journals.find(j=>j.id===actual.id);
  mutate(state,journal);
  try{parsePayload(savePayload(state));return false;}catch(e){return e.message.includes('法人税率');}
 };
 out.rateForgery=reject((_,j)=>j.taxAssessment.bps++);
 out.sourceForgery=reject((_,j)=>j.taxAssessment.sourceId='fake');
 out.cutoffForgery=reject(state=>state.worldExpansion.corporateTaxPHCreateFromSeq=1)
  &&reject(state=>state.worldExpansion.corporateTaxPHCreateFromSeq=state.seq);
 return out;
}""")
        assert len(ph_create_tax)==12 and all(ph_create_tax.values()), ph_create_tax
        print("PASS Philippines CREATE ordinary corporate tax: 12/12")
        ke_relief_tax=page.evaluate("""()=>{
 const s=newWorldGame({country:'KE',name:'Kenya resident corporation tax'}),out={};
 const set=(state,year,month)=>{
  state.year=year;state.month=month;state.monthCommitted=ym(year,month)-1;
  applyWorldHistory(state);syncWorldIdentities(state);
 };
 const assess=state=>{
  for(const f of state.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
  const firm=company(state.playerId,state);
  post(firm,{cash:100000},{otherRevenue:100000},'試験用営業収益','operating',state);
  financeMonthly(state,[]);
  return firm.journals.findLast(j=>j.taxAssessment);
 };
 const profile=(year,month)=>phase7CorporateTaxProfile('KE',year,month);
 out.pre=profile(2020,3).bps===3000&&profile(2019,12).bps===3000;
 out.relief=Array.from({length:9},(_,i)=>profile(2020,i+4)).every(p=>p.bps===2500&&p.dataYear===2020
  &&p.status==='observed'&&p.sourceId==='KE_KRA_2020_RELIEF');
 out.after=profile(2021,1).bps===3000&&profile(2026,1).bps===3000;
 out.newCutoff=s.worldExpansion.corporateTaxKEReliefFromSeq===1&&company(s.playerId,s).country==='KE';
 set(s,2020,4);delete s.worldExpansion.corporateTaxKEReliefFromSeq;
 const prior=assess(s),cut=s.seq,loaded=parsePayload(savePayload(s));
 out.legacy=prior.amount===30000&&prior.taxAssessment.bps===3000&&prior.taxAssessment.sourceId===undefined;
 out.migration=loaded.worldExpansion.corporateTaxKEReliefFromSeq===cut;
 const opening=consolidate(loaded);
 loaded.consoHistory.push({month:ym(2020,4),cash:opening.bs.cash,fxCash:opening.fxBalance.cash,firmCash:opening.cashByFirm});
 set(loaded,2020,5);
 const actual=assess(loaded),live=company(loaded.playerId,loaded);
 out.booking=actual.amount===25000&&actual.taxAssessment.sourceId==='KE_KRA_2020_RELIEF'
  &&acc(live,'taxExpense')===55000&&acc(live,'taxDue')===-25000
  &&live.payables.length===1&&live.payables[0].due===ym(2020,6)&&live.payables[0].amount===25000;
 set(loaded,2020,6);
 const saved=parsePayload(savePayload(loaded)),firm=company(saved.playerId,saved),report=consolidate(saved);
 out.restore=!check(saved).length&&!report.errors.length&&report.cf.reconciled&&firm.journals.find(j=>j.id===prior.id).amount===30000;
 const reject=mutate=>{
  const trial=structuredClone(saved),j=company(trial.playerId,trial).journals.find(j=>j.id===actual.id);
  mutate(trial,j);
  try{parsePayload(savePayload(trial));return false;}catch(e){return e.message.includes('法人税率');}
 };
 out.rate=reject((_,j)=>j.taxAssessment.bps=3000);
 out.source=reject((_,j)=>delete j.taxAssessment.sourceId);
 out.cutoff=reject(state=>state.worldExpansion.corporateTaxKEReliefFromSeq=1)
  &&reject(state=>delete state.worldExpansion.corporateTaxKEReliefFromSeq);
 set(loaded,2021,1);
 const resumed=assess(loaded),after=company(loaded.playerId,loaded);
 out.january=resumed.amount===30000&&resumed.taxAssessment.sourceId===undefined&&acc(after,'taxDue')===-30000;
 return out;
}""")
        assert len(ke_relief_tax)==12 and all(ke_relief_tax.values()),ke_relief_tax
        print("PASS Kenya resident corporation tax temporary relief: 12/12")
        cl_general_tax=page.evaluate("""()=>{
 const s=newWorldGame({country:'CL',name:'Chile general first category tax'}),out={};
 const set=(state,year,month)=>{
  state.year=year;state.month=month;state.monthCommitted=ym(year,month)-1;
  applyWorldHistory(state);syncWorldIdentities(state);
 };
 const assess=state=>{
  for(const f of state.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
  const firm=company(state.playerId,state);
  post(firm,{cash:100000},{otherRevenue:100000},'試験用営業収益','operating',state);
  financeMonthly(state,[]);
  return firm.journals.findLast(j=>j.taxAssessment);
 };
 const profile=(year,month=1)=>phase7CorporateTaxProfile('CL',year,month);
 out.transition=profile(2016,12).bps===2400&&profile(2017).bps===2550
  &&profile(2017).sourceId==='CL_SII_SEMI_INTEGRATED'&&profile(2018).bps===2700;
 out.modern=[2020,2021,2022,2023,2024,2025].every(y=>profile(y).bps===2700
  &&profile(y).sourceId==='CL_SII_GENERAL'&&profile(y).dataYear===y);
 out.enacted=[[2026,2700],[2027,2550],[2028,2400],[2029,2300]].every(([y,bps])=>[1,12].every(month=>{
  const p=profile(y,month);return p.bps===bps&&p.dataYear===y&&p.status==='observed'&&p.sourceId==='CL_LAW_21850';
 }));
 out.future=profile(2030).bps===2300&&profile(2030).dataYear===2029&&profile(2030).status==='carried';
 out.newCutoff=s.worldExpansion.corporateTaxCLGeneralFromSeq===1;
 set(s,2021,1);delete s.worldExpansion.corporateTaxCLGeneralFromSeq;
 const prior=assess(s),cutoff=s.seq,loaded=parsePayload(savePayload(s));
 out.legacy=prior.amount===10000&&prior.taxAssessment.bps===1000&&prior.taxAssessment.sourceId===undefined;
 out.migration=loaded.worldExpansion.corporateTaxCLGeneralFromSeq===cutoff;
 const opening=consolidate(loaded);
 loaded.consoHistory.push({month:ym(2021,1),cash:opening.bs.cash,fxCash:opening.fxBalance.cash,firmCash:opening.cashByFirm});
 set(loaded,2021,2);const current=assess(loaded),live=company(loaded.playerId,loaded);
 out.booking=current.amount===27000&&current.taxAssessment.sourceId==='CL_SII_GENERAL'
  &&acc(live,'taxExpense')===37000&&acc(live,'taxDue')===-27000
  &&live.payables.filter(p=>p.account==='taxDue').length===1&&live.payables.some(p=>p.due===ym(2021,3)&&p.amount===27000&&p.account==='taxDue');
 set(loaded,2021,3);const saved=parsePayload(savePayload(loaded)),report=consolidate(saved),firm=company(saved.playerId,saved);
 out.restored=!check(saved).length&&!report.errors.length&&report.cf.reconciled&&firm.journals.find(j=>j.id===prior.id).amount===10000;
 const reject=mutate=>{
  const trial=structuredClone(saved),j=company(trial.playerId,trial).journals.find(j=>j.id===current.id);
  mutate(trial,j);
  try{parsePayload(savePayload(trial));return false;}catch(e){return e.message.includes('法人税率');}
 };
 out.rate=reject((_,j)=>j.taxAssessment.bps=1000);
 out.source=reject((_,j)=>j.taxAssessment.sourceId='CL_LAW_21850');
 out.cutoff=reject(state=>state.worldExpansion.corporateTaxCLGeneralFromSeq=1)
  &&reject(state=>delete state.worldExpansion.corporateTaxCLGeneralFromSeq);
 set(loaded,2027,1);const statutory=assess(loaded),after=company(loaded.playerId,loaded);
 out.statutory=statutory.amount===25500&&statutory.taxAssessment.sourceId==='CL_LAW_21850'&&acc(after,'taxDue')===-25500
  &&!check(parsePayload(savePayload(loaded))).length;
 return out;
}""")
        assert len(cl_general_tax)==13 and all(cl_general_tax.values()),cl_general_tax
        print("PASS Chile general first-category tax and enacted reductions: 13/13")
        us_bank_limit=page.evaluate("""()=>{const s=newWorldGame({country:'US',name:'US unsecured lending limit'}),root=company(s.playerId,s);
 const bank=initFirm(s,{name:'US bank',country:'US',industry:'service',seedBase:650000,publicOwnership:true});
 bank.plants[0].siteId=worldBankServiceProfile('US').siteId;bank.plants[0].siteCountry='US';
 syncWorldIdentities(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 post(bank,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(1983,4);
 const risk=worldBankCreditRisk(s,bank),cap=Number(BigInt(risk.equity)*15n/100n);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&worldBankCreditReady(s,bank,root,cap+1);
 set(1983,5);
 const exact=worldBankBorrowerLimit(s,bank,risk)===cap&&worldBankCreditReady(s,bank,root,cap)&&!worldBankCreditReady(s,bank,root,cap+1);
 const first=Math.floor(cap/2),a=phase7IssueBankLoan(s,bank.id,root.id,first,12);
 const remaining=cap-first,exposure=worldBankCreditRisk(s,bank).byBorrower[root.id]===first;
 const snap=JSON.stringify(s);let denied=false;try{phase7IssueBankLoan(s,bank.id,root.id,remaining+1,12)}catch(e){denied=JSON.stringify(s)===snap}
 const b=phase7IssueBankLoan(s,bank.id,root.id,remaining,12);
 const total=worldBankCreditRisk(s,bank).byBorrower[root.id]===cap&&a.principal+b.principal===cap&&!worldBankCreditReady(s,bank,root,1);
 const restored=parsePayload(savePayload(s)),rb=company(bank.id,restored),rr=company(root.id,restored);
 const saved=!check(restored).length&&worldBankCreditRisk(restored,rb).byBorrower[rr.id]===cap&&!worldBankCreditReady(restored,rb,rr,1);
 const jp=worldBankBorrowerLimit(s,{country:'JP'},risk)===null;
 return {before,exact,exposure,denied,total,saved,jp};
}""")
        assert len(us_bank_limit)==7 and all(us_bank_limit.values()),us_bank_limit
        print("PASS Phase 7 US per-borrower loan limit: 7/7")

        eu_bank_limit=page.evaluate("""()=>{const result={};for(const country of ['DE','FR']){const s=newWorldGame({country,name:'EU lending limit'}),root=company(s.playerId,s);
 const bank=initFirm(s,{name:'EU bank',country,industry:'service',seedBase:650000,publicOwnership:true});
 bank.plants[0].siteId=worldBankServiceProfile(country).siteId;bank.plants[0].siteCountry=country;
 syncWorldIdentities(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 post(bank,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2013,12);
 const risk=worldBankCreditRisk(s,bank),cap=Number(BigInt(risk.equity)*25n/100n);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&worldBankCreditReady(s,bank,root,cap+1);
 set(2014,1);
 const exact=worldBankBorrowerLimit(s,bank,risk)===cap&&worldBankCreditReady(s,bank,root,cap)&&!worldBankCreditReady(s,bank,root,cap+1);
 const first=Math.floor(cap/2),a=phase7IssueBankLoan(s,bank.id,root.id,first,12);
 const remaining=cap-first,exposure=worldBankCreditRisk(s,bank).byBorrower[root.id]===first;
 const snap=JSON.stringify(s);let denied=false;try{phase7IssueBankLoan(s,bank.id,root.id,remaining+1,12)}catch(e){denied=JSON.stringify(s)===snap}
 const b=phase7IssueBankLoan(s,bank.id,root.id,remaining,12);
 const total=worldBankCreditRisk(s,bank).byBorrower[root.id]===cap&&a.principal+b.principal===cap&&!worldBankCreditReady(s,bank,root,1);
 const restored=parsePayload(savePayload(s)),rb=company(bank.id,restored),rr=company(root.id,restored);
 const saved=!check(restored).length&&worldBankCreditRisk(restored,rb).byBorrower[rr.id]===cap&&!worldBankCreditReady(restored,rb,rr,1);
 const otherRegimes=worldBankBorrowerLimit(s,{country:'JP'},risk)===cap
  &&worldBankBorrowerLimit(s,{country:'NO'},risk)===null;
 Object.entries({before,exact,exposure,denied,total,saved,otherRegimes}).forEach(([k,v])=>result[country+k]=v); }return result;
}""")
        assert len(eu_bank_limit)==14 and all(eu_bank_limit.values()),eu_bank_limit
        print("PASS Phase 7 EU DE/FR per-borrower proxy limit: 14/14")

        connected_bank_limit=page.evaluate("""()=>{
 const result={},starts={DE:[2014,1],FR:[2014,1],UK:[2014,1],AU:[2006,7],CA:[1995,1],SG:[2021,7]};
 for(const [country,[startYear,startMonth]] of Object.entries(starts)){
 const s=newWorldGame({country,name:'Connected borrowers '+country}),root=company(s.playerId,s);
 const bank=initFirm(s,{name:'Independent bank',country,industry:'service',seedBase:650000,publicOwnership:true});
 const child=initFirm(s,{name:'Controlled borrower',country,industry:'service',seedBase:650000,publicOwnership:true});
 const outsider=initFirm(s,{name:'Independent borrower',country,industry:'service',seedBase:650000,publicOwnership:true});
 bank.plants[0].siteId=worldBankServiceProfile(country).siteId;bank.plants[0].siteCountry=country;
 syncWorldIdentities(s);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 if(startMonth===1)set(startYear-1,12);else set(startYear,startMonth-1);
 const cap=worldBankBorrowerLimit(s,bank,worldBankCreditRisk(s,bank));
 result[country+'before']=cap===null;
 if(country==='SG')result.SGclosed=!worldBankCanReceive(s,bank)&&!worldBankSiteOpen(country,'SG-SIN',ym(s.year,s.month));
 set(startYear,startMonth);
 if(country==='SG'){
  const site=findSite('SG-SIN');
  result.SGopen=worldBankCanReceive(s,bank)&&factorySiteAvailable(bank,site,s)&&firmCurrency(bank,s)==='SGD';
  const depositBank=initFirm(s,{name:'Deposit subsidiary',country,industry:'service',seedBase:650000,publicOwnership:true});
  depositBank.plants[0].siteId=site.id;depositBank.plants[0].siteCountry=country;
  syncWorldIdentities(s);executeMADeal(s,root.id,depositBank.id,70,2.5);
  const branch=depositBank.plants[0],cash=acc(root,'cash');
  branch.paused=true;
  let denied=false;try{worldOpenBankDeposit(s,root.id,depositBank.id,100)}catch{denied=true;}
  result.SGpaused=denied&&acc(root,'cash')===cash;
  branch.paused=false;
  const deposit=worldOpenBankDeposit(s,root.id,depositBank.id,100);
  result.SGreserve=acc(root,'cash')===cash-100&&acc(depositBank,'worldBankReserve')===100;
  worldWithdrawBankDeposit(s,root.id,deposit.id);
  result.SGwithdraw=acc(root,'cash')===cash&&acc(depositBank,'worldBankReserve')===0;
 }
 const limit=worldBankBorrowerLimit(s,bank,worldBankCreditRisk(s,bank)),first=Math.floor(limit/2),remaining=limit-first;
 result[country+'boundary']=limit===Number(BigInt(worldBankCreditRisk(s,bank).equity)*25n/100n)&&worldBankCreditReady(s,bank,root,limit)&&!worldBankCreditReady(s,bank,root,limit+1);
 const a=phase7IssueBankLoan(s,bank.id,root.id,first,12);
 result[country+'group']=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),child)===first&&worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),outsider)===0;
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,12)}catch(e){refused=JSON.stringify(s)===snapshot}
 result[country+'refused']=refused;
 const b=phase7IssueBankLoan(s,bank.id,child.id,remaining,12);
 result[country+'sum']=a.principal+b.principal===limit&&!worldBankCreditReady(s,bank,root,1)&&!worldBankCreditReady(s,bank,child,1)&&worldBankCreditReady(s,bank,outsider,1);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved);
 result[country+'saved']=!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,rb),rc)===limit&&!worldBankCreditReady(saved,rb,rc,1);
 if(country==='AU'){
  const probe={...s,year:2018,month:12},borrowerRisk=worldBankCreditRisk(s,bank);
  result.AUlegacyContinuity=worldBankBorrowerLimit(probe,bank,borrowerRisk)===limit;
  probe.year=2019;probe.month=1;
  result.AUtransition=worldBankBorrowerLimit(probe,bank,borrowerRisk)===limit&&!worldBankCreditReady(probe,bank,child,1);
  probe.year=2020;
  result.AUmodern=worldBankBorrowerLimit(probe,bank,borrowerRisk)===limit&&!worldBankCreditReady(probe,bank,child,1);
 }
 }
 const s=newWorldGame({country:'JP',name:'EU model markets'});s.year=2014;s.month=1;
 const risk={equity:1000000};result.members=['DE','FR','UK','SE','NL','IT','ES','AT','PL','GR','BE','PT','LU','IE'].every(country=>worldBankBorrowerLimit(s,{country},risk)===250000);
 result.nonmembers=['CH','NO','SG'].every(country=>worldBankBorrowerLimit(s,{country},risk)===null)
  &&['JP','AU'].every(country=>worldBankBorrowerLimit(s,{country},risk)===250000);
 s.year=2022;result.ukContinuity=worldBankBorrowerLimit(s,{country:'UK'},risk)===250000;
 return result;}""")
        assert len(connected_bank_limit)==47 and all(connected_bank_limit.values()),connected_bank_limit
        india_bank_limit=page.evaluate("""()=>{const s=newWorldGame({country:'IN',name:'India LEF'}),root=company(s.playerId,s);
 const bank=initFirm(s,{name:'India bank',country:'IN',industry:'service',seedBase:650000,publicOwnership:true});
 const child=initFirm(s,{name:'India related borrower',country:'IN',industry:'service',seedBase:650000,publicOwnership:true});
 bank.plants[0].siteId='IN-BOM';bank.plants[0].siteCountry='IN';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2019,3);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),pct=n=>Number(BigInt(risk.equity)*BigInt(n)/100n),single=pct(20),group=pct(25),relief=pct(30);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&!worldBankCanReceive(s,bank);
 set(2019,4);
 const opening=worldBankCanReceive(s,bank)&&worldBankBorrowerLimit(s,bank,risk)===single;
 const singleBoundary=worldBankCreditReady(s,bank,root,single)&&!worldBankCreditReady(s,bank,root,single+1);
 phase7IssueBankLoan(s,bank.id,root.id,single,36);
 const groupBoundary=worldBankCreditReady(s,bank,child,group-single)&&!worldBankCreditReady(s,bank,child,group-single+1);
 phase7IssueBankLoan(s,bank.id,child.id,group-single,36);
 const groupFull=!worldBankCreditReady(s,bank,child,1);
 set(2020,5);const may=!worldBankCreditReady(s,bank,child,1);
 set(2020,6);const june=worldBankCreditReady(s,bank,child,relief-group)&&!worldBankCreditReady(s,bank,child,relief-group+1)&&!worldBankCreditReady(s,bank,root,1);
 set(2021,6);const end=worldBankCreditReady(s,bank,child,relief-group);
 set(2021,7);const restoredLimit=!worldBankCreditReady(s,bank,child,1);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved);
 const restored=!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,rb),rc)===group&&!worldBankCreditReady(saved,rb,rc,1);
 return {before,opening,singleBoundary,groupBoundary,groupFull,may,june,end,restoredLimit,restored};
}""")
        assert len(india_bank_limit)==10 and all(india_bank_limit.values()),india_bank_limit
        print("PASS India LEF single/group and COVID relief: 10/10")
        print("PASS Phase 7 connected bank borrower limits, including Australian APS 221 and Singapore MAS Notice 656: 47/47")
        poland_bank_limit=page.evaluate("""()=>{
 const s=newWorldGame({country:'PL',name:'Polish Banking Act limits'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'PL',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Polish bank'),child=make('Related borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId='PL-GDY';bank.plants[0].siteCountry='PL';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(1997,12);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,bank.id,70,2.5);executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),cap=pct=>Number(BigInt(risk.equity)*BigInt(pct)/100n),cap20=cap(20),cap25=cap(25);
 const boundary=(borrower,amount)=>worldBankCreditReady(s,bank,borrower,amount)&&!worldBankCreditReady(s,bank,borrower,amount+1);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&worldBankCreditReady(s,bank,child,cap25+1);
 set(1998,1);const original=boundary(root,cap25)&&boundary(child,cap25);
 set(2001,12);const unchanged=boundary(child,cap25);
 const opening=consolidate(s);
 s.consoHistory.push({month:ym(2001,12),cash:opening.bs.cash,fxCash:opening.fxBalance.cash,firmCash:opening.cashByFirm});
 set(2002,1);const internal=boundary(root,cap20)&&boundary(child,cap20),external=boundary(outsider,cap25);
 const first=Math.floor(cap20/2),remaining=cap20-first;
 phase7IssueBankLoan(s,bank.id,root.id,first,36);
 const snapshot=JSON.stringify(s);let refused=false;
 try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,36)}catch{refused=JSON.stringify(s)===snapshot;}
 const summed=boundary(child,remaining)&&boundary(outsider,cap25);
 phase7IssueBankLoan(s,bank.id,child.id,remaining,36);
 set(2002,2);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved),report=consolidate(saved);
 const restored=!check(saved).length&&!report.errors.length&&report.cf.reconciled
  &&acc(rb,'loanrec')===cap20&&!worldBankCreditReady(saved,rb,rc,1);
 set(2011,7);const lastMonth=!worldBankCreditReady(s,bank,child,1);
 set(2011,8);const reform=boundary(child,cap25-cap20)&&boundary(outsider,cap25);
 set(2013,12);const legacyEnd=boundary(child,cap25-cap20);
 set(2014,1);const crr=boundary(child,cap25-cap20);
 return {before,original,unchanged,internal,external,refused,summed,restored,lastMonth,reform,legacyEnd,crr};
}""")
        assert len(poland_bank_limit)==12 and all(poland_bank_limit.values()),poland_bank_limit
        print("PASS Polish Banking Act Art. 71 ordinary borrower limits: 12/12")
        gr_lu_bank_limits=page.evaluate("""()=>{
 const out={};
 for(const [country,preYear,startYear] of [['GR',2007,2008],['LU',2010,2011]]){
  const s=newWorldGame({country,name:'Historical credit limits '+country}),root=company(s.playerId,s);
  const make=name=>initFirm(s,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
  const bank=make('Bank'),child=make('Related borrower'),outsider=make('Independent borrower');
  bank.plants[0].siteId=worldBankServiceProfile(country).siteId;bank.plants[0].siteCountry=country;
  const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
  set(preYear,12);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
  executeMADeal(s,root.id,bank.id,70,2.5);executeMADeal(s,root.id,child.id,70,2.5);
  for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
  const risk=worldBankCreditRisk(s,bank),cap20=Number(BigInt(risk.equity)*20n/100n),cap25=Number(BigInt(risk.equity)*25n/100n);
  const opening=consolidate(s);
  s.consoHistory.push({month:ym(preYear,12),cash:opening.bs.cash,fxCash:opening.fxBalance.cash,firmCash:opening.cashByFirm});
  const boundary=(firm,amount)=>worldBankCreditReady(s,bank,firm,amount)&&!worldBankCreditReady(s,bank,firm,amount+1);
  out[country+'Earlier']=country==='GR'?worldBankBorrowerLimit(s,bank,risk)===null&&worldBankCreditReady(s,bank,child,cap25+1)
    :boundary(child,cap20)&&boundary(outsider,cap25);
  set(startYear,1);
  const relatedCap=country==='GR'?cap20:cap25;
  out[country+'Related']=boundary(root,relatedCap)&&boundary(child,relatedCap);
  out[country+'External']=boundary(outsider,cap25);
  if(country==='GR'){
   set(2010,12);out.GRLast=boundary(child,cap20);
   set(2011,1);out.GRReform=boundary(child,cap25);
   set(startYear,1);
  }
  const first=Math.floor(cap25/2),remaining=cap25-first;
  phase7IssueBankLoan(s,bank.id,root.id,first,36);
  const prior=JSON.stringify(s);let denied=false;
  try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,36);}catch{denied=JSON.stringify(s)===prior;}
  out[country+'Atomic']=denied&&boundary(child,remaining);
  phase7IssueBankLoan(s,bank.id,child.id,remaining,36);
  out[country+'Total']=acc(bank,'loanrec')===cap25&&!worldBankCreditReady(s,bank,root,1)&&boundary(outsider,cap25);
  set(startYear,2);
  const saved=parsePayload(savePayload(s)),lender=company(bank.id,saved),borrower=company(child.id,saved),report=consolidate(saved);
  out[country+'Saved']=!check(saved).length&&!report.errors.length&&report.cf.reconciled&&!worldBankCreditReady(saved,lender,borrower,1);
  set(2013,12);out[country+'LegacyEnd']=!worldBankCreditReady(s,bank,child,1);
  set(2014,1);out[country+'CRR']=worldBankBorrowerLimit(s,bank,risk)===cap25&&!worldBankCreditReady(s,bank,child,1);
 }
 return out;
}""")
        assert len(gr_lu_bank_limits)==18 and all(gr_lu_bank_limits.values()),gr_lu_bank_limits
        print("PASS Greece and Luxembourg ordinary borrower limits before CRR: 18/18")
        lu_legacy_bank_limit=page.evaluate("""()=>{
 const s=newWorldGame({country:'LU',name:'Luxembourg IML and CSSF lending limits'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'LU',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Bank'),child=make('Related borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId='LU-LUX';bank.plants[0].siteCountry='LU';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(1996,5);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,bank.id,70,2.5);executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),pct=n=>Number(BigInt(risk.equity)*BigInt(n)/100n),out={};
 const atCap=(firm,n)=>worldBankCreditReady(s,bank,firm,n)&&!worldBankCreditReady(s,bank,firm,n+1);
 out.before=worldBankBorrowerLimit(s,bank,risk)===null&&worldBankCreditReady(s,bank,child,pct(40)+1);
 set(1996,6);out.first=atCap(root,pct(30))&&atCap(outsider,pct(40));
 set(1998,12);out.last=atCap(child,pct(30))&&atCap(outsider,pct(40));
 const first=pct(15),remaining=pct(30)-first;
 phase7IssueBankLoan(s,bank.id,root.id,first,36);
 const snapshot=JSON.stringify(s);let refused=false;
 try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,36);}catch{refused=JSON.stringify(s)===snapshot;}
 out.group=atCap(child,remaining)&&refused;
 phase7IssueBankLoan(s,bank.id,child.id,remaining,36);
 set(1999,1);out.lower=atCap(outsider,pct(25))&&acc(bank,'loanrec')===pct(30)&&!worldBankCreditReady(s,bank,child,1);
 const saved=parsePayload(savePayload(s)),lender=company(bank.id,saved),borrower=company(child.id,saved);
 out.carryLoan=!check(saved).length&&!consolidate(saved).errors.length&&acc(lender,'loanrec')===pct(30)
  &&saved.worldExpansion.bankLoans.filter(l=>l.bankId===bank.id).length===2&&!worldBankCreditReady(saved,lender,borrower,1);
 out.continuity=[[2000,4],[2007,1],[2010,12],[2011,1],[2014,1]].every(([y,m])=>{
  set(y,m);return worldBankBorrowerLimit(s,bank,risk)===pct(25)&&atCap(outsider,pct(25));
 });
 return out;
}""")
        assert len(lu_legacy_bank_limit)==7 and all(lu_legacy_bank_limit.values()),lu_legacy_bank_limit
        print("PASS Luxembourg IML 96/127 and CSSF lending limits: 7/7")
        swiss_bank_limit=page.evaluate("""()=>{const s=newWorldGame({country:'CH',name:'Swiss connected borrower limit'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'CH',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),child=make('Controlled borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId=worldBankServiceProfile('CH').siteId;bank.plants[0].siteCountry='CH';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2018,12);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),limit=Number(BigInt(risk.equity)*25n/100n);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&!worldBankConnectedLimitApplies(s,bank)&&worldBankCreditReady(s,bank,root,limit+1);
 set(2019,1);
 const date=worldBankConnectedLimitApplies(s,bank)&&worldBankBorrowerLimit(s,bank,risk)===limit;
 const exact=worldBankCreditReady(s,bank,root,limit)&&!worldBankCreditReady(s,bank,root,limit+1);
 const first=Math.floor(limit/2),remaining=limit-first;
 const a=phase7IssueBankLoan(s,bank.id,root.id,first,36);
 const group=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),child)===first;
 const separate=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),outsider)===0;
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,36)}catch(e){refused=JSON.stringify(s)===snapshot}
 const b=phase7IssueBankLoan(s,bank.id,child.id,remaining,36);
 const sum=a.principal+b.principal===limit&&!worldBankCreditReady(s,bank,root,1)&&!worldBankCreditReady(s,bank,child,1);
 const unrelated=worldBankCreditReady(s,bank,outsider,1);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved);
 const restored=!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,rb),rc)===limit&&!worldBankCreditReady(saved,rb,rc,1);
 set(2026,11);const later=worldBankBorrowerLimit(s,bank,worldBankCreditRisk(s,bank))===limit&&!worldBankCreditReady(s,bank,child,1);
 return {before,date,exact,group,separate,refused,sum,unrelated,restored,later};
}""")
        assert len(swiss_bank_limit)==10 and all(swiss_bank_limit.values()),swiss_bank_limit
        print("PASS Swiss connected bank borrower limits: 10/10")
        jp_bank_limit=page.evaluate("""()=>{const s=newWorldGame({country:'JP',name:'Japan connected borrower limit'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),child=make('Controlled borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId=worldBankServiceProfile('JP').siteId;bank.plants[0].siteCountry='JP';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2014,11);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),limit=Number(BigInt(risk.equity)*25n/100n);
 const preCoverage={...s,year:2012,month:8},firstCoverage={...s,year:2012,month:9};
 const before=worldBankBorrowerLimit(preCoverage,bank,risk)===null&&!worldBankConnectedLimitApplies(preCoverage,bank)&&worldBankCreditReady(preCoverage,bank,root,limit+1);
 const firstDate=worldBankBorrowerLimit(firstCoverage,bank,risk)===limit&&worldBankConnectedLimitApplies(firstCoverage,bank);
 const old=structuredClone(s),ob=company(bank.id,old),or=company(root.id,old),oc=company(child.id,old),oo=company(outsider.id,old);
 const groupCap=Number(BigInt(risk.equity)*40n/100n),rest=groupCap-limit;
 const oldSingle=worldBankCreditReady(old,ob,or,limit)&&!worldBankCreditReady(old,ob,or,limit+1);
 phase7IssueBankLoan(old,ob.id,or.id,limit,36);
 const oldGroup=worldBankCreditReady(old,ob,oc,rest)&&!worldBankCreditReady(old,ob,oc,rest+1)&&worldBankCreditReady(old,ob,oo,limit);
 phase7IssueBankLoan(old,ob.id,oc.id,rest,36);
 const oldRestored=parsePayload(savePayload(old));
 const prior=worldBankCreditRisk(oldRestored,company(ob.id,oldRestored));
 const oldSave=!check(oldRestored).length&&prior.total===groupCap&&!worldBankCreditReady(oldRestored,company(ob.id,oldRestored),company(oc.id,oldRestored),1);
 oldRestored.year=2014;oldRestored.month=12;oldRestored.monthCommitted=ym(2014,12)-1;applyWorldHistory(oldRestored);syncWorldIdentities(oldRestored);
 const transition=worldBankCreditRisk(oldRestored,company(ob.id,oldRestored)).total===groupCap&&!worldBankCreditReady(oldRestored,company(ob.id,oldRestored),company(oc.id,oldRestored),1);
 set(2014,12);
 const date=worldBankConnectedLimitApplies(s,bank)&&worldBankBorrowerLimit(s,bank,risk)===limit;
 const exact=worldBankCreditReady(s,bank,root,limit)&&!worldBankCreditReady(s,bank,root,limit+1);
 const first=Math.floor(limit/2),remaining=limit-first;
 const a=phase7IssueBankLoan(s,bank.id,root.id,first,36);
 const group=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),child)===first;
 const separate=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),outsider)===0;
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,36)}catch(e){refused=JSON.stringify(s)===snapshot}
 const b=phase7IssueBankLoan(s,bank.id,child.id,remaining,36);
 const sum=a.principal+b.principal===limit&&!worldBankCreditReady(s,bank,root,1)&&!worldBankCreditReady(s,bank,child,1);
 const unrelated=worldBankCreditReady(s,bank,outsider,1);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved);
 const restored=!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,rb),rc)===limit&&!worldBankCreditReady(saved,rb,rc,1);
 set(2026,11);const later=worldBankBorrowerLimit(s,bank,worldBankCreditRisk(s,bank))===limit&&!worldBankCreditReady(s,bank,child,1);
 return {before,firstDate,oldSingle,oldGroup,oldSave,transition,date,exact,group,separate,refused,sum,unrelated,restored,later};
}""")
        assert len(jp_bank_limit)==15 and all(jp_bank_limit.values()),jp_bank_limit
        print("PASS Japan connected bank borrower limits and legacy transition: 15/15")
        kr_bank_limit=page.evaluate("""()=>{const s=newWorldGame({country:'KR',name:'Korean connected borrower limits'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'KR',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),child=make('Controlled borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId='KR-BUS';bank.plants[0].siteCountry='KR';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2010,11);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),single=Number(BigInt(risk.equity)*20n/100n),group=Number(BigInt(risk.equity)*25n/100n);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&!worldBankConnectedLimitApplies(s,bank)&&!worldBankCanReceive(s,bank);
 const frozen=JSON.stringify(s);let early=false;try{phase7IssueBankLoan(s,bank.id,root.id,1,36)}catch(e){early=JSON.stringify(s)===frozen;}
 set(2010,12);
 const opens=worldBankCanReceive(s,bank)&&worldBankSiteOpen('KR','KR-BUS',ym(2010,12));
 const date=worldBankConnectedLimitApplies(s,bank)&&worldBankBorrowerLimit(s,bank,risk)===single;
 const boundary=worldBankCreditReady(s,bank,root,single)&&!worldBankCreditReady(s,bank,root,single+1);
 const first=phase7IssueBankLoan(s,bank.id,root.id,single,36),rest=group-single;
 const related=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),child)===single;
 const individual=!worldBankCreditReady(s,bank,root,1);
 const exact=worldBankCreditReady(s,bank,child,rest)&&!worldBankCreditReady(s,bank,child,rest+1);
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,rest+1,36)}catch(e){refused=JSON.stringify(s)===snapshot;}
 const second=phase7IssueBankLoan(s,bank.id,child.id,rest,36);
 const accounting=first.principal+second.principal===group&&acc(bank,'loanrec')===group;
 const cap=!worldBankCreditReady(s,bank,root,1)&&!worldBankCreditReady(s,bank,child,1);
 const unrelated=worldBankCreditReady(s,bank,outsider,single);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved);
 const restored=!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,rb),rc)===group&&!worldBankCreditReady(saved,rb,rc,1);
 set(2026,11);const later=worldBankBorrowerLimit(s,bank,worldBankCreditRisk(s,bank))===single&&!worldBankCreditReady(s,bank,child,1);
 return {before,early,opens,date,boundary,related,individual,exact,refused,accounting,cap,unrelated,restored,later};
}""")
        assert len(kr_bank_limit)==14 and all(kr_bank_limit.values()),kr_bank_limit
        print("PASS Korea ordinary bank connected borrower limits: 14/14")
        br_bank_limit=page.evaluate("""()=>{const s=newWorldGame({country:'BR',name:'Brazil connected borrower limit'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'BR',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),child=make('Controlled borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId=worldBankServiceProfile('BR').siteId;bank.plants[0].siteCountry='BR';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2019,12);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),limit=Number(BigInt(risk.equity)*25n/100n);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&!worldBankConnectedLimitApplies(s,bank)&&worldBankCreditReady(s,bank,root,limit+1);
 const closed=!worldBankCanReceive(s,bank)&&!worldBankSiteOpen('BR','BR-RIO',ym(2019,12));
 const snapBefore=JSON.stringify(s);let premature=false;try{phase7IssueBankLoan(s,bank.id,root.id,1,12)}catch(e){premature=JSON.stringify(s)===snapBefore;}
 set(2020,1);
 const open=worldBankCanReceive(s,bank)&&worldBankSiteOpen('BR','BR-RIO',ym(2020,1));
 const date=worldBankConnectedLimitApplies(s,bank)&&worldBankBorrowerLimit(s,bank,risk)===limit;
 const exact=worldBankCreditReady(s,bank,root,limit)&&!worldBankCreditReady(s,bank,root,limit+1);
 const first=Math.floor(limit/2),remaining=limit-first;
 const a=phase7IssueBankLoan(s,bank.id,root.id,first,36);
 const group=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),child)===first;
 const separate=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),outsider)===0;
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,36)}catch(e){refused=JSON.stringify(s)===snapshot}
 const b=phase7IssueBankLoan(s,bank.id,child.id,remaining,36);
 const sum=a.principal+b.principal===limit&&!worldBankCreditReady(s,bank,root,1)&&!worldBankCreditReady(s,bank,child,1);
 const unrelated=worldBankCreditReady(s,bank,outsider,1);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved);
 const restored=!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,rb),rc)===limit&&!worldBankCreditReady(saved,rb,rc,1);
 set(2026,11);const later=worldBankBorrowerLimit(s,bank,worldBankCreditRisk(s,bank))===limit&&!worldBankCreditReady(s,bank,child,1);
 return {before,closed,premature,open,date,exact,group,separate,refused,sum,unrelated,restored,later};
}""")
        assert len(br_bank_limit)==13 and all(br_bank_limit.values()),br_bank_limit
        print("PASS Brazil connected bank borrower limits: 13/13")
        za_bank_limit=page.evaluate("""()=>{const s=newWorldGame({country:'ZA',name:'South Africa connected borrower limit'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'ZA',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),child=make('Controlled borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId=worldBankServiceProfile('ZA').siteId;bank.plants[0].siteCountry='ZA';
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2022,3);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const risk=worldBankCreditRisk(s,bank),limit=Number(BigInt(risk.equity)*25n/100n);
 const before=worldBankBorrowerLimit(s,bank,risk)===null&&!worldBankConnectedLimitApplies(s,bank)&&worldBankCreditReady(s,bank,root,limit+1);
 const closed=!worldBankCanReceive(s,bank)&&!worldBankSiteOpen('ZA','ZA-CPT',ym(2022,3));
 const snapBefore=JSON.stringify(s);let premature=false;try{phase7IssueBankLoan(s,bank.id,root.id,1,12)}catch(e){premature=JSON.stringify(s)===snapBefore;}
 set(2022,4);
 const open=worldBankCanReceive(s,bank)&&worldBankSiteOpen('ZA','ZA-CPT',ym(2022,4));
 const date=worldBankConnectedLimitApplies(s,bank)&&worldBankBorrowerLimit(s,bank,risk)===limit;
 const exact=worldBankCreditReady(s,bank,root,limit)&&!worldBankCreditReady(s,bank,root,limit+1);
 const first=Math.floor(limit/2),remaining=limit-first;
 const a=phase7IssueBankLoan(s,bank.id,root.id,first,36);
 const group=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),child)===first;
 const separate=worldBankConnectedExposure(s,worldBankCreditRisk(s,bank),outsider)===0;
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,remaining+1,36)}catch(e){refused=JSON.stringify(s)===snapshot}
 const b=phase7IssueBankLoan(s,bank.id,child.id,remaining,36);
 const sum=a.principal+b.principal===limit&&!worldBankCreditReady(s,bank,root,1)&&!worldBankCreditReady(s,bank,child,1);
 const unrelated=worldBankCreditReady(s,bank,outsider,1);
 const saved=parsePayload(savePayload(s)),rb=company(bank.id,saved),rc=company(child.id,saved);
 const restored=!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,rb),rc)===limit&&!worldBankCreditReady(saved,rb,rc,1);
 set(2026,11);const later=worldBankBorrowerLimit(s,bank,worldBankCreditRisk(s,bank))===limit&&!worldBankCreditReady(s,bank,child,1);
 return {before,closed,premature,open,date,exact,group,separate,refused,sum,unrelated,restored,later};
}""")
        assert len(za_bank_limit)==13 and all(za_bank_limit.values()),za_bank_limit
        print("PASS South Africa connected bank borrower limits: 13/13")
        mx_bank_transition=page.evaluate("""()=>{
 const s=newWorldGame({country:'MX',name:'Mexico transitional bank exposure'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'MX',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),child=make('Controlled borrower'),outsider=make('Independent borrower');
 bank.plants[0].siteId=worldBankServiceProfile('MX').siteId;bank.plants[0].siteCountry='MX';
 const set=(y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2023,12);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,outsider])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 let risk=worldBankCreditRisk(s,bank);const limit=Number(BigInt(risk.equity)*25n/100n);
 const before=worldBankBorrowerLimit(s,bank,risk)===worldMexicoLegacyLimit(risk.equity,financials(bank).assets)&&worldBankConnectedLimitApplies(s,bank);
 const old=phase7IssueBankLoan(s,bank.id,root.id,limit+1,36);
 const site=worldBankSiteOpen('MX','MX-VER',ym(1900,1))&&worldBankCanReceive(s,bank);
 set(2024,1);risk=worldBankCreditRisk(s,bank);
 const date=worldBankBorrowerLimit(s,bank,risk)===limit&&worldBankConnectedLimitApplies(s,bank);
 const split=risk.mxLegacyByBorrower[root.id]===old.principal&&!risk.mxCurrentByBorrower[root.id]&&risk.total===old.principal;
 const exact=worldBankCreditReady(s,bank,child,limit)&&!worldBankCreditReady(s,bank,child,limit+1);
 const first=Math.floor(limit/2),a=phase7IssueBankLoan(s,bank.id,root.id,first,36),rest=limit-first;
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,rest+1,36)}catch(e){refused=JSON.stringify(s)===snapshot;}
 const b=phase7IssueBankLoan(s,bank.id,child.id,rest,36);
 risk=worldBankCreditRisk(s,bank);
 const full=a.principal+b.principal===limit&&!worldBankCreditReady(s,bank,root,1)&&!worldBankCreditReady(s,bank,child,1);
 const gross=risk.total===old.principal+limit&&worldBankConnectedExposure(s,risk,child)===old.principal+limit;
 const unrelated=worldBankCreditReady(s,bank,outsider,1);
 const restored=parsePayload(savePayload(s)),rb=company(bank.id,restored),rc=company(child.id,restored),rr=worldBankCreditRisk(restored,rb);
 const saved=!check(restored).length&&rr.mxLegacyByBorrower[root.id]===old.principal&&rr.mxCurrentByBorrower[root.id]===first&&!worldBankCreditReady(restored,rb,rc,1);
 const forged=structuredClone(restored);forged.worldExpansion.bankLoans.find(r=>r.id===a.id).month=ym(2023,12);let dateForgery=false;try{parsePayload(savePayload(forged))}catch(e){dateForgery=true;}
 const oldUnchanged=old.month===ym(2023,12)&&old.remaining===old.principal&&company(root.id,s).loans.find(l=>l.id===old.id).outstanding===old.principal;
 return {before,site,date,split,exact,refused,full,gross,unrelated,saved,dateForgery,oldUnchanged};
}""")
        assert len(mx_bank_transition)==12 and all(mx_bank_transition.values()),mx_bank_transition
        print("PASS Mexico transitional connected bank lending: 12/12")
        mx_legacy_limit=page.evaluate("""()=>{
 const band=(e,a=10000)=>worldMexicoLegacyLimit(e,a),out={};
 out.bands=[800,801,900,901,1000,1001,1200,1201,1500,1501].every((e,i)=>band(e)===Math.floor(e*[0,12,12,15,15,25,25,30,30,40][i]/100));
 out.zero=band(0,0)===0;out.integer=band(1501)===600;
 const s=newWorldGame({country:'MX',name:'Mexico old CUB'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'MX',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),child=make('Controlled borrower'),other=make('Other borrower'),third=make('Third borrower'),fourth=make('Fourth borrower');
 bank.plants[0].siteId='MX-VER';bank.plants[0].siteCountry='MX';
 const set=(y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 set(2005,12);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,child.id,70,2.5);
 for(const f of [bank,child,other,third,fourth])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 let risk=worldBankCreditRisk(s,bank);out.before=worldBankBorrowerLimit(s,bank,risk)===null&&!worldBankConnectedLimitApplies(s,bank);
 set(2006,1);risk=worldBankCreditRisk(s,bank);const limit=worldMexicoLegacyLimit(risk.equity,financials(bank).assets);
 out.date=worldBankConnectedLimitApplies(s,bank)&&worldBankBorrowerLimit(s,bank,risk)===limit&&limit===Number(BigInt(risk.equity)*40n/100n);
 out.exact=worldBankCreditReady(s,bank,root,limit)&&!worldBankCreditReady(s,bank,root,limit+1);
 const p=Math.floor(limit/2),a=phase7IssueBankLoan(s,bank.id,root.id,p,36),b=phase7IssueBankLoan(s,bank.id,child.id,limit-p,36);
 risk=worldBankCreditRisk(s,bank);out.connected=worldBankConnectedExposure(s,risk,root)===limit&&!worldBankCreditReady(s,bank,child,1);
 out.oldAudit=worldMexicoLegacyExposureReview(s,bank,risk).compliant;
 const fake={...risk,byBorrower:{[root.id]:limit,[child.id]:0,[other.id]:limit,[third.id]:limit,[fourth.id]:1}};
 const review=worldMexicoLegacyExposureReview(s,bank,fake);out.top3=review.top3===3*limit&&!review.compliant;
 const same={...risk,byBorrower:{[root.id]:p,[child.id]:limit-p,[other.id]:1}};const grouped=worldMexicoLegacyExposureReview(s,bank,same);
 out.groupDedup=grouped.top3===limit+1&&grouped.largest===limit;
 const snapshot=JSON.stringify(s);let refused=false;try{phase7IssueBankLoan(s,bank.id,child.id,1,36)}catch(e){refused=JSON.stringify(s)===snapshot};out.atomic=refused;
 const loaded=parsePayload(savePayload(s));out.saved=!check(loaded).length&&worldMexicoLegacyExposureReview(loaded,company(bank.id,loaded),worldBankCreditRisk(loaded,company(bank.id,loaded))).compliant;
 set(2024,1);risk=worldBankCreditRisk(s,bank);out.transition=worldBankBorrowerLimit(s,bank,risk)===Number(BigInt(risk.equity)*25n/100n)&&worldMexicoLegacyExposureReview(s,bank,risk).largest===limit&&a.principal+b.principal===limit;
 return out;
}""")
        assert len(mx_legacy_limit)==13 and all(mx_legacy_limit.values()),mx_legacy_limit
        print("PASS Mexico old CUB tiered bank limits: 13/13")

        split_bank_control = page.evaluate("""()=>{
 const s=newWorldGame({country:'BR',name:'Connected lending through split voting stakes'});
 s.year=2020;s.month=1;s.monthCommitted=ym(2020,1)-1;applyWorldHistory(s);
 const root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'BR',industry:'service',seedBase:650000,publicOwnership:true});
 const bank=make('Independent bank'),holder=make('Holding subsidiary'),target=make('Controlled joint holding'),half=make('Exactly half'),outsider=make('Outside borrower');
 bank.plants[0].siteId='BR-RIO';bank.plants[0].siteCountry='BR';
 syncWorldIdentities(s);ensureMAState(s);
 post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,holder.id,100,2.5);
 post(holder,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,target.id,40,2.5);executeMADeal(s,holder.id,target.id,30,2.5);
 executeMADeal(s,root.id,half.id,30,2.5);executeMADeal(s,holder.id,half.id,20,2.5);
 for(const firm of [bank,target,half,outsider])post(firm,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 const group=controlSet(s,root.id,true),initial=worldBankCreditRisk(s,bank);
 const limit=Number(BigInt(initial.equity)*25n/100n),first=phase7IssueBankLoan(s,bank.id,root.id,Math.floor(limit/2),36);
 const risk=worldBankCreditRisk(s,bank),remaining=limit-first.principal;
 const before=JSON.stringify(s);let denied=false;
 try{phase7IssueBankLoan(s,bank.id,target.id,remaining+1,36);}catch{denied=JSON.stringify(s)===before;}
 const second=phase7IssueBankLoan(s,bank.id,target.id,remaining,36);
 const full=worldBankCreditRisk(s,bank);
 const saved=parsePayload(savePayload(s)),savedBank=company(bank.id,saved),savedTarget=company(target.id,saved);
 return {
  split:target.owners.filter(o=>o.id!=='PUBLIC').every(o=>o.vote<0.5)&&controller(s,target.id)&&group.has(target.id),
  half:!group.has(half.id)&&worldBankConnectedExposure(s,risk,half)===0,
  outside:worldBankConnectedExposure(s,risk,outsider)===0,
  downstream:worldBankConnectedExposure(s,risk,target)===first.principal,
  holder:worldBankConnectedExposure(s,risk,holder)===first.principal,
  denied,exact:first.principal+second.principal===limit,
  upstream:worldBankConnectedExposure(s,full,root)===limit,
  newLoans:!worldBankCreditReady(s,bank,holder,1)&&!worldBankCreditReady(s,bank,target,1)&&worldBankCreditReady(s,bank,outsider,1),
  restorable:!check(saved).length&&worldBankConnectedExposure(saved,worldBankCreditRisk(saved,savedBank),savedTarget)===limit
 };
}""")
        assert len(split_bank_control) == 10 and all(split_bank_control.values()), split_bank_control
        print("PASS bank connected exposure through split voting stakes: 10/10")

        us_pre1909_tax=page.evaluate("""()=>{const s=newWorldGame({country:'US',name:'US pre-1909 federal tax migration'});
 s.year=1908;s.month=10;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const assess=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}const f=company(st.playerId,st);const start=st.seq;post(f,{cash:100000},{otherRevenue:100000},'検証用営業収益','operating',st);financeMonthly(st,[]);return f.journals.findLast(j=>j.id>=start&&j.taxAssessment);};
 delete s.worldExpansion.corporateTaxUSPre1909FromSeq;const prior=assess(s),cutoff=s.seq,loaded=parsePayload(savePayload(s));
 const preserved=prior.amount===15000&&prior.taxAssessment.status==='provisional'&&loaded.worldExpansion.corporateTaxUSPre1909FromSeq===cutoff;
 loaded.month++;loaded.monthCommitted=ym(loaded.year,loaded.month)-1;const zero=assess(loaded)===undefined;
 const before=acc(company(loaded.playerId,loaded),'taxExpense');
 loaded.year=1909;loaded.month=1;loaded.monthCommitted=ym(1909,1)-1;applyWorldHistory(loaded);syncWorldIdentities(loaded);
 const next=assess(loaded),restored=parsePayload(savePayload(loaded));
 const boundary=phase7CorporateTaxProfile('US',1900).bps===0&&phase7CorporateTaxProfile('US',1908,12).bps===0&&phase7CorporateTaxProfile('US',1909).bps===100;
 const charged=next.amount===1000&&next.taxAssessment.sourceId==='IRS_SOI_TABLE_1';
 const clean=!check(restored).length&&acc(company(restored.playerId,restored),'taxExpense')===before+1000;
 const other=phase7CorporateTaxProfile('JP',1908).status==='provisional';
 const forged=structuredClone(restored);forged.worldExpansion.corporateTaxUSPre1909FromSeq=1;let rejects=false;try{parsePayload(savePayload(forged))}catch(e){rejects=e.message.includes('法人税率')}
 return {preserved,zero,boundary,charged,clean,other,rejects};
}""")
        assert len(us_pre1909_tax)==7 and all(us_pre1909_tax.values()),us_pre1909_tax
        print("PASS Phase 7 US pre-1909 federal tax migration: 7/7")
        banking=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Ordinary bank customer'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const root=company(S.playerId,S),rootId=root.id;
 post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',S);
 const bank=initFirm(S,{name:'Ordinary loan bank',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});const bankId=bank.id;
 syncWorldIdentities(S);post(bank,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 executeMADeal(S,rootId,bankId,70,2.5);
 post(bank,{cash:10000},{debt:10000},'銀行借入','financing',S);
 const b0=acc(bank,'cash'),r0=acc(root,'cash'),principal=360000,loan=phase7IssueBankLoan(S,bankId,rootId,principal,12),loanId=loan.id;
 const actual=acc(bank,'cash')===b0-principal&&acc(root,'cash')===r0+principal&&acc(bank,'loanrec')===principal&&-acc(root,'debt')===principal;
 const restricted=phase7RestrictedCash(S,root)>=principal,service=worldServiceActivity(S,'PRD-S06').some(t=>t.ref===loanId&&t.providerId===bankId&&t.principal===principal);
 const snap=JSON.stringify(S);let denied=false;try{phase7IssueBankLoan(S,bankId,rootId,acc(bank,'cash')+1,12)}catch{denied=snap===JSON.stringify(S)}
 const restored=parsePayload(savePayload(S)),saved=restored.worldExpansion.bankLoans[0].remaining===principal&&!check(restored).length;
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 await close();await close();
 const r=S.worldExpansion.bankLoans.find(x=>x.id===loanId),debit=company(rootId,S),credit=company(bankId,S),active=debit.loans.find(x=>x.id===loanId);
 const paid=r.remaining===principal-principal/12&&active.outstanding===r.remaining&&r.payments.some(p=>p.kind==='principal'&&p.amount===principal/12)&&r.interestPaid>0
   &&credit.journals.some(j=>j.acquisitionLoanReturn?.loanId===loanId&&j.acquisitionLoanReturn.cash===10000);
 const ledger=acc(credit,'loanrec')===r.remaining&&-acc(debit,'debt')===r.remaining&&worldBankCreditRisk(S,credit).total===r.remaining;
 const loaded=parsePayload(savePayload(S)),forged=structuredClone(loaded);forged.worldExpansion.bankLoans[0].payments[0].amount++;
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('銀行事業融資')}
 const g=consolidate(S),clean=!check(loaded).length&&!g.errors.length&&g.cf.reconciled;
 return {actual,restricted,service,denied,saved,paid,ledger,tamper,clean};
}""")
        assert len(banking)==9 and all(banking.values()),banking
        print("PASS Phase 7 SPEC-021: nine ordinary bank lending, repayment and integrity checks")
        losses=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Loan impairment audit'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const root=company(S.playerId,S),rootId=root.id;
 post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',S);
 const bank=initFirm(S,{name:'Impairment lender',country:'JP',industry:'service',seedBase:650000,publicOwnership:true}),bankId=bank.id;
 syncWorldIdentities(S);post(bank,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 executeMADeal(S,rootId,bankId,70,2.5);
 const p=360000,r=phase7IssueBankLoan(S,bankId,rootId,p,12),loanId=r.id;
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 await close();
 const debtor=company(rootId,S),lender=company(bankId,S),cash=acc(debtor,'cash');
 post(debtor,{otherExpense:cash},{cash},'支払不能の隔離試験支出','operating',S);
 const current=S.worldExpansion.bankLoans.find(x=>x.id===loanId),before=consolidate(S),bankEquity=financials(lender).equity;
 phase7UpdateBankCreditLosses(S);
 const allowance=current.allowance,after=consolidate(S);
 const loss=allowance===90000&&acc(lender,'bankLoanAllowance')===-allowance&&financials(lender).equity===bankEquity-allowance&&current.remaining===p;
 const ledger=lender.journals.at(-1).dr[0][0]==='otherExpense'&&lender.journals.at(-1).cr[0][0]==='bankLoanAllowance';
 const consolidated=before.bs.assets===after.bs.assets&&before.pl.profit===after.pl.profit&&before.spot.assets===after.spot.assets&&!after.errors.length;
 const risk=worldBankCreditRisk(S,lender).allowance===allowance&&worldBankCreditRisk(S,lender).netExposure===p-allowance;
 const loaded=parsePayload(savePayload(S)),restored=loaded.worldExpansion.bankLoans[0].allowance===allowance&&!check(loaded).length;
 const forged=structuredClone(loaded);forged.worldExpansion.bankLoans[0].lossChanges[0].delta++;
 let tamper=false;try{parsePayload(savePayload(forged))}catch(e){tamper=e.message.includes('銀行貸出損失')}
 post(debtor,{cash:500000000},{otherRevenue:500000000},'返済可能資金の営業収入','operating',S);
 for(const f of S.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
 financeMonthly(S,[]);
 const release=(current.allowance??0)===0&&acc(lender,'bankLoanAllowance')===0&&current.remaining===p-p/12&&current.lossChanges.at(-1).delta===-allowance;
 const receipt=lender.journals.findLast(j=>j.acquisitionLoanReturn?.loanId===loanId);
 const ownPrincipal=receipt?.acquisitionLoanReturn.cash===0&&cashOfJournal(receipt)===p/12
   &&debtor.loans.find(x=>x.id===loanId)?.acquisitionFunding.principal===0;
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {loss,ledger,consolidated,risk,restored,tamper,release,ownPrincipal,clean};
}""")
        assert len(losses)==9 and all(losses.values()),losses
        print("PASS Phase 7 SPEC-054/117: loan impairment, reversal, consolidation, own principal and integrity checks")
        game_url="http://conglomerate.test/index.html"
        page.route(game_url,lambda route:route.fulfill(path=ROOT/"index.html",content_type="text/html; charset=utf-8"))
        page.goto(game_url)
        page.wait_for_function("STORAGE_READY && SAVE_INDEX.backend === 'IndexedDB'")
        ids=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Corporate reservation'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='ma';
 const buyer=company(S.playerId,S),seller=initFirm(S,{name:'Corporate seller',country:'UK',industry:'service',seedBase:650000,publicOwnership:true});
 const target=S.firms.find(f=>f.id!==buyer.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 syncWorldIdentities(S);
 for(const [from,to] of [[buyer,seller],[seller,target]]){
  const required=localFromBase(maQuote(S,from,to,70,2.5).total,from.country,S);
  const capital=required+500000000;
  post(from,{cash:capital},{capital},'検証用資本','financing',S);
  executeMADeal(S,from.id,to.id,70,2.5);
 }
 MA_VIEW.target=target.id;render();
 return {bid:buyer.id,sid:seller.id,tid:target.id};
}""")
        def reserve_corporate():
            page.locator("#maCorpSeller").select_option(ids["sid"])
            page.locator("#maCorpPercent").fill("20")
            page.locator("#maCorpMode").select_option("group")
            page.locator('[data-phase7-ma-reserve="propose-corporate"]').click()
            return page.evaluate("S.worldExpansion.maReservations.at(-1)")
        reservation=reserve_corporate()
        assert reservation["corporate"]["sellerId"]==ids["sid"]
        blocked=page.evaluate("""({bid,sid,tid})=>{
 const buyer=company(bid),before=JSON.stringify(S),amount=phase7AvailableCash(S,buyer)+1;
 const reject=fn=>{try{fn();return false}catch{return true}};
 const duplicate=reject(()=>phase7ProposeCorporateMA(S,bid,tid,sid,20,'group',1));
 const ordinary=reject(()=>post(buyer,{otherExpense:amount},{cash:amount},'予約中の支出','operating',S));
 const forged=structuredClone(S);forged.worldExpansion.maReservations[0].corporate.receiveLocal++;
 return duplicate&&ordinary&&before===JSON.stringify(S)&&reject(()=>parsePayload(savePayload(forged)));
}""",ids)
        assert blocked
        page.wait_for_function("""async id=>{
 const active=await idbRead('meta','active');if(!active)return false;
 const row=await idbRead('snapshots','auto:'+active.slot);
 return parsePayload(row.serialized).worldExpansion.maReservations.some(r=>r.id===id);
}""",arg=reservation["id"],timeout=30_000)
        page.reload()
        page.wait_for_function("STORAGE_READY && SAVE_INDEX.backend === 'IndexedDB'")
        page.evaluate("""async ({bid,tid})=>{await restoreAuto();VIEW_FIRM=bid;PAGE='ma';MA_VIEW.target=tid;render();}""",ids)
        assert page.evaluate("phase7ReservedCash(S,S.playerId)")==reservation["amountLocal"]
        page.evaluate("""id=>post(company(id),{cash:100000000},{otherRevenue:100000000},'対象の評価額変更','operating',S)""",ids["tid"])
        page.locator('[data-phase7-ma-reserve="settle"]').click()
        assert page.evaluate("!phase7ReservedCash(S,S.playerId) && S.equityTransfers.length===0")
        settlement=reserve_corporate()
        before=page.evaluate("""({bid,sid,tid})=>[bid,sid,tid].map(id=>acc(company(id),'cash'))""",ids)
        page.locator('[data-phase7-ma-reserve="settle"]').click()
        corporate_result=page.evaluate("""({bid,sid,tid})=>{
 const recorded=S.equityTransfers.at(-1),target=company(tid),report=consolidate(S);
 return {cash:[bid,sid,tid].map(id=>acc(company(id),'cash')),
   settled:!phase7ReservedCash(S,bid)&&recorded?.seller===sid&&recorded?.target===tid
    &&target.owners.find(o=>o.id===bid)?.econ===.2&&target.owners.find(o=>o.id===sid)?.econ===.5,
   clean:!check(S).length&&!report.errors.length&&!consolidate(parsePayload(savePayload(S))).errors.length};
}""",ids)
        assert corporate_result["settled"] and corporate_result["clean"],corporate_result
        assert corporate_result["cash"]==[before[0]-settlement["amountLocal"],before[1]+settlement["corporate"]["receiveLocal"],before[2]]
        print("PASS Phase 7 SPEC-128: corporate acquisition reservation, stale release, cross-border payment and real IndexedDB reload")
        loan_integrity=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Bank duplicate'}),root=company(s.playerId,s);
 post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 const bank=initFirm(s,{name:'Bank',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});syncWorldIdentities(s);
 post(bank,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 const r=phase7IssueBankLoan(s,bank.id,root.id,360000,12);
 const valid=!check(s).length&&worldBankCreditRisk(s,bank).total===360000;
 const dup=structuredClone(s);company(root.id,dup).loans.push(structuredClone(root.loans.find(l=>l.id===r.id)));
 const duplicate=check(dup).some(e=>e.includes('重複'));
 const wrong=structuredClone(s);company(root.id,wrong).loans.find(l=>l.id===r.id).id='L999999';
 const wrongId=check(wrong).length>0;
 const reject=x=>{try{parsePayload(savePayload(x));return false}catch(e){return true}};
 return {valid,duplicate,wrongId,duplicateSave:reject(dup),wrongIdSave:reject(wrong),restore:!check(parsePayload(savePayload(s))).length};
}""")
        assert len(loan_integrity)==6 and all(loan_integrity.values()),loan_integrity
        print("PASS Phase 7 duplicate loan and contract ID integrity: 6 checks")
        assert not errors,errors
        print("PASS Phase 7 SPEC-126: six paid purchase boundaries, cash, ownership, 5 staged and 7 inherited-scope accounting checks")
        print("PASS Phase 7 SPEC-134: 8 live and restored shareholder registry checks")
        browser.close()

if __name__=="__main__":
    main()
