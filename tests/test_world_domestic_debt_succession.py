"""Real Chromium: completed domestic delivery and deferred refund debt succession."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"), args=["--no-sandbox"])
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((ROOT / "index.html").as_uri(), wait_until="load")
        page.wait_for_function("STORAGE_READY")
        for kind in ["sale", "refund"]:
            result = page.evaluate("""async kind=>{
 const out={},reject=fn=>{try{fn();return false}catch{return true}};
 S=newWorldGame({country:'JP',name:'Domestic debt succession'});saveAuto=async()=>true;VIEW_FIRM=S.playerId;
 const root=company(S.playerId,S),add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const seller=add('Carrier'),buyer=add('Receiver'),nextSeller=add('Successor carrier'),nextBuyer=add('Successor receiver');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,buyer,nextSeller,nextBuyer])executeMADeal(S,root.id,f.id,100,2.5);
 const date=(y,m)=>{S.year=y;S.month=m;S.monthCommitted=ym(y,m)-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const advance=()=>date(S.month===12?S.year+1:S.year,S.month===12?1:S.month+1);
 date(2001,1);
 for(const f of [root,seller,buyer,nextSeller,nextBuyer]){
  post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
 }
 buyer.plants[0].siteId='JP-YOK';syncPlant(buyer);syncWorldIdentities(S);
 for(const f of [seller,buyer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v;};
 put(seller,'PRD-E16',1,1200);put(seller,'PRD-E17',1,300);put(seller,'PRD-R04',8,40);put(seller,'PRD-R19',10,100);put(buyer,'PRD-E20',1,120);
 const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const order=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:3,unitPrice:10,maxFreight:1000000,orderDay:1,paymentDays:kind==='sale'?90:0});
 worldActOnDomesticOrder(S,seller.id,order.id,'approve');
 worldResolveDomesticOrders(S,[]);
 let t=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);
 if(!t){advance();worldResolveDomesticOrders(S,[]);t=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);}
 if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch fixture '+order.result);
 const tid=t.id,read=()=>S.worldExpansion.domesticShipments.find(t=>t.id===tid),f=id=>company(id,S);
 out.inTransitCreditSafe=kind!=='sale'||(phase8CargoSellerMoves(S,f(seller.id),f(nextSeller.id))?.some(m=>m.id===tid&&m.prepaid===0&&m.bookCost===t.bookCost)
  &&phase8CargoBuyerMoves(S,f(buyer.id),f(nextBuyer.id))?.some(m=>m.id===tid&&m.prepaid===0&&m.quantity===t.quantity)
  &&phase8CargoSellerMoves(S,f(seller.id),f(buyer.id))===null&&phase8CargoBuyerMoves(S,f(buyer.id),f(seller.id))===null);
 if(kind==='sale'){
  while(ym(S.year,S.month)<t.dueAt)advance();
  worldReceiveDomesticShipments(S);
  if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error('credit fixture');
 }else{
  f(buyer.id).plants[0].paused=true;syncPlant(f(buyer.id));
  while(ym(S.year,S.month)<=t.dueAt)advance();
  const payer=f(seller.id),cash=acc(payer,'cash');
  if(cash>0)post(payer,{ppe:cash},{cash},'返金資金不足の検証','investing',S);
  worldRefundDomesticShipment(S,tid);
  if(t.status!=='REFUND_PENDING')throw Error('refund fixture');
  f(buyer.id).plants[0].paused=false;syncPlant(f(buyer.id));
 }
 const creditor=kind==='sale'?seller.id:buyer.id,debtor=kind==='sale'?buyer.id:seller.id;
 const targetCreditor=kind==='sale'?nextSeller.id:nextBuyer.id,targetDebtor=kind==='sale'?nextBuyer.id:nextSeller.id;
 const value=t.prepaid,terminal=t.accounting.terminal;
 out.initial=acc(f(creditor),'worldDomesticReceivable')===value&&acc(f(debtor),'worldDomesticPayable')===-value&&worldValidateDomesticLogistics(S);
 const old=JSON.stringify(t);
 out.noSelf=phase8DomesticDebtMoves(S,f(creditor),f(debtor))===null&&reject(()=>startGroupMerger(S,root.id,creditor,debtor));
 out.candidate=phase8DomesticDebtMoves(S,f(creditor),f(targetCreditor))?.some(x=>x.id===tid&&x.amount===value&&x.kind===kind)
  &&phase8DomesticDebtMoves(S,f(debtor),f(targetDebtor))?.some(x=>x.id===tid&&x.amount===value&&x.kind===kind);
 const merge=(source,target)=>{
  const plan=startGroupMerger(S,root.id,source,target);
  for(let n=0;n<plan.duration;n++){processGroupMergers(S,[]);advance();}
  const completed=groupMergerPlans(S).find(p=>p.id===plan.id);
  if(completed.status!=='completed')throw Error('merger blocked: '+completed.issue);
  return completed.id;
 };
 const first=merge(creditor,targetCreditor),second=merge(debtor,targetDebtor);
 out.immutable=JSON.stringify(read())===old&&phase8CargoSellerAt(S,read(),terminal)===seller.id&&phase8CargoBuyerAt(S,read(),terminal)===buyer.id;
 out.balances=acc(f(creditor),'worldDomesticReceivable')===0&&acc(f(debtor),'worldDomesticPayable')===0&&acc(f(targetCreditor),'worldDomesticReceivable')===value&&acc(f(targetDebtor),'worldDomesticPayable')===-value;
 out.assets=S.worldExpansion.domesticRoutes[route.id].ownerCompanyId===nextSeller.id&&S.worldExpansion.domesticWarehouses[warehouse.id].ownerCompanyId===nextBuyer.id;
 const bad=structuredClone(S),bp=groupMergerPlans(bad).find(p=>p.id===first);bp.succession.domesticDebtMoves[0].amount++;
 out.tamper=reject(()=>parsePayload(savePayload(bad)));
 const missing=structuredClone(S),mp=groupMergerPlans(missing).find(p=>p.id===second);delete mp.succession.domesticDebtMoves;delete company(targetDebtor,missing).journals.find(j=>j.id===mp.succession.targetJournal).mergerDomesticDebt;
 out.missing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));out.restored=!check(S).length&&!consolidate(S).errors.length;
 const current=read();
 if(kind==='sale'&&ym(S.year,S.month)<current.credit.dueMonth)while(ym(S.year,S.month)<current.credit.dueMonth)advance();
 const beforeCredit=acc(f(targetCreditor),'cash'),beforeDebit=acc(f(targetDebtor),'cash');
 worldSettleDomesticCredit(S);
 const settled=read(),journal=kind==='sale'?settled.credit.journal:settled.refund.journal;
 out.settlement=kind==='sale'?settled.status==='DELIVERED'&&settled.credit.paidAt!==null:settled.status==='REFUNDED';
 out.cash=acc(f(targetCreditor),'cash')===beforeCredit+value&&acc(f(targetDebtor),'cash')===beforeDebit-value&&acc(f(targetCreditor),'worldDomesticReceivable')===0&&acc(f(targetDebtor),'worldDomesticPayable')===0;
 out.history=phase8DomesticDebtPartyAt(S,settled,'seller',journal)===nextSeller.id&&phase8DomesticDebtPartyAt(S,settled,'buyer',journal)===nextBuyer.id&&settled.accounting.terminal===terminal;
 const pairs=worldDomesticCreditCashPairs(S),paymentPair=pairs.find(x=>x.fromJournal===(kind==='sale'?journal+1:settled.accounting.dispatch+3));
 const refundPair=pairs.find(x=>x.fromJournal===journal&&x.toJournal===journal+1);
 out.cashPair=!!paymentPair&&paymentPair.seller===(kind==='sale'?nextSeller.id:seller.id)
   &&paymentPair.buyer===(kind==='sale'?nextBuyer.id:buyer.id)&&paymentPair.fromCash===value&&paymentPair.toCash===-value
   &&(kind==='sale'||!!refundPair&&refundPair.seller===nextSeller.id&&refundPair.buyer===nextBuyer.id&&refundPair.fromCash===-value&&refundPair.toCash===value);
 const replay=JSON.stringify(S);worldSettleDomesticCredit(S);out.once=replay===JSON.stringify(S);
 out.clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 // Date jumps above intentionally have no committed prior CF snapshot.
 // Establish an actual close, then require the next real period to reconcile.
 const m=S.monthCommitted;await runMonth();
 const firstClose=consolidate(S);
 out.firstMonth=S.monthCommitted===m+1&&!LAST_MONTH_DIAGNOSTIC&&!check(S).length&&!firstClose.errors.length
   &&firstClose.cf.openingCash===null&&firstClose.cf.internalCashLegs>=1;
 const m2=S.monthCommitted;await runMonth();
 const cc=consolidate(S);
 out.month=S.monthCommitted===m2+1&&!LAST_MONTH_DIAGNOSTIC&&!check(S).length&&!cc.errors.length
   &&cc.cf.openingCash===firstClose.cf.closingCash&&cc.cf.reconciled&&cc.cf.unreconciled===0;
 out.detail=out.firstMonth&&out.month?true:{before:m,after:S.monthCommitted,diagnostic:LAST_MONTH_DIAGNOSTIC,errors:check(S),consolidation:cc.errors,firstCF:firstClose.cf,cf:cc.cf};
 return out;
}""", kind)
            assert all(v is True for v in result.values()), (kind, result)
            print("PASS domestic terminal debt succession", kind, result)
        for kind in ["unpaid", "paid", "between", "refund"]:
            result = page.evaluate("""async kind=>{
 const out={},reject=fn=>{try{fn();return false}catch{return true}};
 S=newWorldGame({country:'JP',name:'Domestic in-transit credit succession'});saveAuto=async()=>true;VIEW_FIRM=S.playerId;
 const root=company(S.playerId,S),add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const seller=add('Original carrier'),buyer=add('Original receiver'),nextSeller=add('Successor carrier'),nextBuyer=add('Successor receiver');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,buyer,nextSeller,nextBuyer])executeMADeal(S,root.id,f.id,100,2.5);
 const date=(y,m)=>{S.year=y;S.month=m;S.monthCommitted=ym(y,m)-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const advance=()=>date(S.month===12?S.year+1:S.year,S.month===12?1:S.month+1);
 date(2001,1);
 for(const f of [root,seller,buyer,nextSeller,nextBuyer]){
  post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
 }
 buyer.plants[0].siteId='JP-YOK';syncPlant(buyer);syncWorldIdentities(S);
 for(const f of [seller,buyer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v;};
 put(seller,'PRD-E16',1,1200);put(seller,'PRD-E17',1,300);put(seller,'PRD-R04',8,40);put(seller,'PRD-R19',10,100);put(buyer,'PRD-E20',1,120);
 const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const order=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:3,unitPrice:10,maxFreight:1000000,orderDay:1,paymentDays:kind==='paid'?30:90});
 worldActOnDomesticOrder(S,seller.id,order.id,'approve');worldResolveDomesticOrders(S,[]);
 let t=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);
 if(!t){advance();worldResolveDomesticOrders(S,[]);t=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);}
 if(!t||t.status!=='IN_TRANSIT'||!t.credit)throw Error('in-transit credit fixture');
 const tid=t.id,f=id=>company(id,S),read=()=>S.worldExpansion.domesticShipments.find(x=>x.id===tid);
 const amount=t.prepaid,book=t.bookCost,terms=JSON.stringify(order.paymentTerms),originalDispatch=t.accounting.dispatch;
 const settle=()=>{while(ym(S.year,S.month)<read().credit.dueMonth)advance();worldSettleDomesticCredit(S);};
 if(kind==='paid')settle();
 const initialAdvance=kind==='paid'?amount:0;
 out.initial=worldDomesticFunded(t)===(kind==='paid')&&acc(f(seller.id),'worldShipmentStock')===book
  &&acc(f(buyer.id),'worldSupplierAdvances')===initialAdvance&&acc(f(seller.id),'worldCustomerAdvances')===-initialAdvance;
 out.noSelf=phase8CargoSellerMoves(S,f(seller.id),f(buyer.id))===null&&phase8CargoBuyerMoves(S,f(buyer.id),f(seller.id))===null
  &&reject(()=>startGroupMerger(S,root.id,seller.id,buyer.id))&&reject(()=>startGroupMerger(S,root.id,buyer.id,seller.id));
 const merge=(source,target)=>{
  const plan=startGroupMerger(S,root.id,source,target);
  for(let n=0;n<plan.duration;n++){processGroupMergers(S,[]);advance();}
  const done=groupMergerPlans(S).find(p=>p.id===plan.id);
  if(done.status!=='completed')throw Error('in-transit merger blocked: '+done.issue);
  return done;
 };
 const first=merge(buyer.id,nextBuyer.id);
 out.first=first.succession.cargoBuyerMoves?.some(m=>m.id===tid&&m.prepaid===initialAdvance&&m.quantity===3)
  &&acc(f(buyer.id),'worldSupplierAdvances')===0&&acc(f(nextBuyer.id),'worldSupplierAdvances')===initialAdvance;
 if(kind==='between')settle();
 const sellerAdvance=(kind==='paid'||kind==='between')?amount:0;
 const second=merge(seller.id,nextSeller.id);
 out.second=second.succession.cargoSellerMoves?.some(m=>m.id===tid&&m.prepaid===sellerAdvance&&m.bookCost===book)
  &&acc(f(seller.id),'worldShipmentStock')===0&&acc(f(nextSeller.id),'worldShipmentStock')===book
  &&acc(f(seller.id),'worldCustomerAdvances')===0&&acc(f(nextSeller.id),'worldCustomerAdvances')===-sellerAdvance;
 out.history=read().accounting.dispatch===originalDispatch&&read().accounting.terminal===null&&read().sellerId===seller.id&&read().buyerId===buyer.id
  &&JSON.stringify(S.worldExpansion.domesticOrders.find(o=>o.id===order.id).paymentTerms)===terms;
 out.assets=S.worldExpansion.domesticRoutes[route.id].ownerCompanyId===nextSeller.id&&S.worldExpansion.domesticWarehouses[warehouse.id].ownerCompanyId===nextBuyer.id;
 const bad=structuredClone(S),p=groupMergerPlans(bad).find(p=>p.id===first.id),row=p.succession.cargoBuyerMoves.find(m=>m.id===tid);
 row.prepaid++;company(nextBuyer.id,bad).journals.find(j=>j.id===p.succession.targetJournal).mergerCargoBuyerContracts.find(m=>m.id===tid).prepaid++;
 out.tamper=reject(()=>parsePayload(savePayload(bad)));
 S=parsePayload(savePayload(S));out.restore=!check(S).length&&!consolidate(S).errors.length;
 while(ym(S.year,S.month)<read().dueAt)advance();
 if(kind==='refund'){
  settle();while(ym(S.year,S.month)<=read().dueAt)advance();
  const sf=f(nextSeller.id),cash=acc(sf,'cash');
  if(cash>0)post(sf,{ppe:cash},{cash},'返金資金不足の検証','investing',S);
  worldRefundDomesticShipment(S,tid);
  out.terminal=read().status==='REFUND_PENDING'&&acc(sf,'worldDomesticPayable')===-amount&&acc(f(nextBuyer.id),'worldDomesticReceivable')===amount;
  post(sf,{cash:amount},{otherRevenue:amount},'返金資金回復','operating',S);worldSettleDomesticCredit(S);
  out.settled=read().status==='REFUNDED'&&acc(sf,'worldDomesticPayable')===0&&acc(f(nextBuyer.id),'worldDomesticReceivable')===0;
 }else{
  worldReceiveDomesticShipments(S);
  out.terminal=read().status==='DELIVERED'&&acc(f(nextSeller.id),'worldShipmentStock')===0&&f(nextBuyer.id).stock['PRD-R19'].q===3
   &&acc(f(nextSeller.id),'worldDomesticReceivable')===(sellerAdvance?0:amount)&&acc(f(nextBuyer.id),'worldDomesticPayable')===(sellerAdvance?0:-amount);
  settle();out.settled=worldDomesticFunded(read())&&acc(f(nextSeller.id),'worldDomesticReceivable')===0&&acc(f(nextBuyer.id),'worldDomesticPayable')===0;
 }
 const pair=worldDomesticCreditCashPairs(S).find(x=>x.toJournal===read().credit.journal);
 out.payment=pair?.seller===(kind==='paid'||kind==='between'?seller.id:nextSeller.id)&&pair?.buyer===(kind==='paid'?buyer.id:nextBuyer.id)
  &&pair?.fromCash===amount&&pair?.toCash===-amount;
 const before=JSON.stringify(S);worldSettleDomesticCredit(S);worldReceiveDomesticShipments(S);
 out.replay=JSON.stringify(S)===before;
 out.final=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return out;
}""", kind)
            assert all(v is True for v in result.values()), (kind, result)
            print("PASS domestic in-transit credit succession", kind, result)
        assert not errors, errors
        browser.close()

if __name__ == "__main__":
    main()
