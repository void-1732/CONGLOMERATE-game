"""Real Chromium: in-transit domestic credit and terminal debt succession."""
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
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        for kind in ["sale", "refund", "transit-receipt", "transit-advance", "transit-cancel", "partial-delivery", "partial-refund", "partial-credit-delivery", "partial-credit-refund", "insured-delivery", "insured-refund", "insured-low-refund", "unpaid-delivery", "unpaid-midpay", "unpaid-cancel", "unpaid-merge-delivery", "unpaid-merge-midpay", "unpaid-merge-cancel", "unpaid-merge-insured-cancel"]:
            result = page.evaluate("""async kind=>{
 const out={},reject=fn=>{try{fn();return false}catch{return true}};
 S=newWorldGame({country:'JP',name:'Domestic debt succession'});saveAuto=async()=>true;VIEW_FIRM=S.playerId;
 const root=company(S.playerId,S),add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const seller=add('Carrier'),buyer=add('Receiver'),nextSeller=add('Successor carrier'),nextBuyer=add('Successor receiver');
 const insurer=kind==='unpaid-merge-insured-cancel'?add('Independent insurer'):null;
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,buyer,nextSeller,nextBuyer,...(insurer?[insurer]:[])])executeMADeal(S,root.id,f.id,100,2.5);
 const date=(y,m)=>{S.year=y;S.month=m;S.monthCommitted=ym(y,m)-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const advance=()=>date(S.month===12?S.year+1:S.year,S.month===12?1:S.month+1);
 date(2001,1);
 for(const f of [root,seller,buyer,nextSeller,nextBuyer,...(insurer?[insurer]:[])]){
  post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
 }
 buyer.plants[0].siteId='JP-YOK';syncPlant(buyer);syncWorldIdentities(S);
 for(const f of [seller,buyer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v;};
 put(seller,'PRD-E16',1,1200);put(seller,'PRD-E17',1,300);put(seller,'PRD-R04',8,40);put(seller,'PRD-R19',10,100);put(buyer,'PRD-E20',1,120);
 const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const order=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:3,unitPrice:10,maxFreight:1000000,orderDay:1,paymentDays:kind.startsWith('partial-credit-')?30:kind==='refund'||kind.startsWith('partial-')||kind.startsWith('insured-')?0:90});
 worldActOnDomesticOrder(S,seller.id,order.id,'approve');
 worldResolveDomesticOrders(S,[]);
 let t=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);
 if(!t){advance();worldResolveDomesticOrders(S,[]);t=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);}
 if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch fixture '+order.result);
 const tid=t.id,read=()=>S.worldExpansion.domesticShipments.find(t=>t.id===tid),f=id=>company(id,S);
 const merge=(source,target)=>{
  const plan=startGroupMerger(S,root.id,source,target);
  for(let n=0;n<plan.duration;n++){processGroupMergers(S,[]);advance();}
  const completed=groupMergerPlans(S).find(p=>p.id===plan.id);
  if(completed.status!=='completed')throw Error('merger blocked: '+completed.issue);
  return completed.id;
 };
 if(kind.startsWith('unpaid-')){
  const clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
  const policy=insurer?worldBuyCargoInsurance(S,seller.id,insurer.id,tid,t.bookCost,1):null;
  while(ym(S.year,S.month)<t.dueAt)advance();
  const originalDue=t.credit.dueDate;
  worldAcceptDomesticShipment(S,buyer.id,tid,1);
  const first=worldDomesticCargoPortion(t,0,1),rest=worldDomesticRemainingCargo(t);
  out.initial=!worldDomesticFunded(t)&&acc(seller,'worldDomesticReceivable')===first.prepaid&&acc(buyer,'worldDomesticPayable')===-first.prepaid
    &&acc(seller,'worldShipmentStock')===rest.bookCost&&acc(buyer,'worldSupplierAdvances')===0&&clean();
  let sid=seller.id,bid=buyer.id;
  const mergeCase=kind.startsWith('unpaid-merge-'),cancel=kind.endsWith('-cancel'),midpay=kind.endsWith('-midpay');
  if(mergeCase){
   const firstReceipt=structuredClone(t.acceptances[0]),same=fn=>{const snap=JSON.stringify(S);return reject(fn)&&snap===JSON.stringify(S)};
   out.self= same(()=>startGroupMerger(S,root.id,seller.id,buyer.id))&&same(()=>startGroupMerger(S,root.id,buyer.id,seller.id));
   const debt=(id,to)=>phase8DomesticDebtMoves(S,f(id),f(to))?.find(x=>x.id===tid);
   out.proposed=debt(sid,nextSeller.id)?.amount===first.prepaid&&debt(bid,nextBuyer.id)?.amount===first.prepaid;
   const p1=merge(bid,nextBuyer.id),p2=merge(sid,nextSeller.id);
   t=read();bid=nextBuyer.id;sid=nextSeller.id;
   out.succession=acc(f(seller.id),'worldDomesticReceivable')===0&&acc(f(buyer.id),'worldDomesticPayable')===0
    &&acc(f(sid),'worldDomesticReceivable')===first.prepaid&&acc(f(bid),'worldDomesticPayable')===-first.prepaid
    &&acc(f(sid),'worldShipmentStock')===rest.bookCost&&acc(f(bid),'worldSupplierAdvances')===0
    &&worldDomesticWarehouseReservations(S.worldExpansion,warehouse.id)===rest.quantity&&clean();
   out.history=JSON.stringify(t.acceptances[0])===JSON.stringify(firstReceipt)
    &&phase8CargoSellerAt(S,t,firstReceipt.costReceipt.sellerJournal)===seller.id
    &&phase8CargoBuyerAt(S,t,firstReceipt.costReceipt.buyerJournal)===buyer.id
    &&phase8DomesticDebtPartyAt(S,t,'seller')===sid&&phase8DomesticDebtPartyAt(S,t,'buyer')===bid;
   const altered=structuredClone(S),a=groupMergerPlans(altered).find(p=>p.id===p2).succession;
   a.domesticDebtMoves[0].amount++;company(sid,altered).journals.find(j=>j.id===a.targetJournal).mergerDomesticDebt[0].amount++;
   const lost=structuredClone(S),b=groupMergerPlans(lost).find(p=>p.id===p1).succession;
   delete b.domesticDebtMoves;delete company(bid,lost).journals.find(j=>j.id===b.targetJournal).mergerDomesticDebt;
   out.debtTamper=reject(()=>parsePayload(savePayload(altered)))&&reject(()=>parsePayload(savePayload(lost)));
   out.oldRefused=same(()=>worldAcceptDomesticShipment(S,buyer.id,tid,1));
  }
  const bad=structuredClone(S);bad.worldExpansion.domesticShipments.find(x=>x.id===tid).acceptances[0].quantity++;
  out.tamper=reject(()=>parsePayload(savePayload(bad)));
  S=parsePayload(savePayload(S));t=read();
  if(!cancel&&!midpay)worldReceiveDomesticShipments(S);
  if(cancel){while(ym(S.year,S.month)<=t.dueAt)advance();worldRefundDomesticShipment(S,tid);}
  while(ym(S.year,S.month)<t.credit.dueMonth)advance();
  const cash=acc(f(bid),'cash'),expected=cancel?first.prepaid:t.prepaid;
  worldSettleDomesticCredit(S);
  const pair=worldDomesticCreditCashPairs(S)[0];
  out.payment=worldDomesticFunded(t)&&acc(f(bid),'cash')===cash-expected&&acc(f(bid),'worldDomesticPayable')===0
   &&acc(f(sid),'worldDomesticReceivable')===0&&pair?.fromCash===expected&&pair.seller===sid&&pair.buyer===bid&&clean();
  if(midpay){
   out.advance=acc(f(bid),'worldSupplierAdvances')===rest.prepaid&&acc(f(sid),'worldCustomerAdvances')===-rest.prepaid;
   worldReceiveDomesticShipments(S);
  }
  out.terminal=t.status===(cancel?'REFUNDED':'DELIVERED')&&f(bid).stock[t.productId].q===(cancel?1:3)
    &&t.credit.dueDate===originalDue&&acc(f(sid),'worldShipmentStock')===0&&acc(f(bid),'worldSupplierAdvances')===0;
  if(policy){
   const p=S.worldExpansion.cargoInsurance.find(x=>x.id===policy.id);
   out.insurance=p.payout===rest.bookCost&&phase8InsuranceClientAt(S,p,p.closeJournal)===sid
    &&acc(f(sid),'worldInsurancePrepaid')===0&&acc(f(insurer.id),'worldInsuranceReserve')===0;
  }
  const snapshot=JSON.stringify(S);worldSettleDomesticCredit(S);worldReceiveDomesticShipments(S);
  out.replay=snapshot===JSON.stringify(S)&&clean();
  return out;
 }
 if(kind.startsWith('insured-')){
  const clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
  const coverage=kind==='insured-low-refund'?1:t.bookCost;
  const policy=worldBuyCargoInsurance(S,seller.id,nextSeller.id,tid,coverage,1);
  while(ym(S.year,S.month)<t.dueAt)advance();
  const before=JSON.stringify(S);
  out.over=reject(()=>worldAcceptDomesticShipment(S,buyer.id,tid,4))&&before===JSON.stringify(S);
  worldAcceptDomesticShipment(S,buyer.id,tid,1);
  const remaining=worldDomesticRemainingCargo(t);
  out.pending=policy.closedAt===null&&policy.payout===0&&acc(nextSeller,'worldInsuranceReserve')===coverage&&clean();
  S=parsePayload(savePayload(S));t=read();
  const p=S.worldExpansion.cargoInsurance.find(x=>x.id===policy.id);
  if(kind==='insured-delivery')worldReceiveDomesticShipments(S);
  else{while(ym(S.year,S.month)<=t.dueAt)advance();worldRefundDomesticShipment(S,tid);}
  const expected=kind==='insured-delivery'?0:Math.min(coverage,remaining.bookCost);
  out.payout=p.payout===expected&&p.closedAt!==null&&acc(f(nextSeller.id),'worldInsuranceReserve')===0
   &&acc(f(seller.id),'worldInsurancePrepaid')===0&&acc(f(nextSeller.id),'worldInsuranceUnearned')===0;
  out.goods=f(buyer.id).stock[t.productId].q===(kind==='insured-delivery'?3:1)&&acc(f(seller.id),'worldShipmentStock')===0;
  out.journals=expected===0||f(seller.id).journals.some(j=>j.id===p.closeJournal+3&&j.dr.some(([k,v])=>k==='cash'&&v===expected));
  out.release=coverage===expected||f(nextSeller.id).journals.some(j=>j.id===p.closeJournal+(expected?4:2)&&j.dr.some(([k,v])=>k==='cash'&&v===coverage-expected));
  const bad=structuredClone(S);bad.worldExpansion.cargoInsurance.find(x=>x.id===p.id).payout++;
  out.tamper=reject(()=>parsePayload(savePayload(bad)));
  const snapshot=JSON.stringify(S);worldReceiveDomesticShipments(S);worldSettleDomesticCredit(S);worldFinishCargoInsurance(S,t);
  out.replay=snapshot===JSON.stringify(S)&&clean();
  return out;
 }
 if(kind.startsWith('partial-')){
  const clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
  const refused=fn=>{const before=JSON.stringify(S);return reject(fn)&&before===JSON.stringify(S)};
  while(ym(S.year,S.month)<t.dueAt)advance();
  const credit=kind.startsWith('partial-credit-'),originalDue=t.credit?.dueDate;
  if(credit){
   out.overRefused=refused(()=>worldAcceptDomesticShipment(S,buyer.id,tid,4));
   while(ym(S.year,S.month)<t.credit.dueMonth)advance();
   worldSettleDomesticCredit(S);
   const payment=worldDomesticCreditCashPairs(S)[0];
   out.funded=worldDomesticFunded(t)&&payment?.seller===seller.id&&payment.buyer===buyer.id&&payment.fromCash===t.prepaid&&payment.toCash===-t.prepaid;
  }
  worldAcceptDomesticShipment(S,buyer.id,tid,1);
  if(credit){
   const invalid=structuredClone(S),cargo=invalid.worldExpansion.domesticShipments.find(x=>x.id===tid);
   cargo.credit.journal=cargo.acceptances[0].costReceipt.sellerJournal;
   out.latePaymentRefused=reject(()=>parsePayload(savePayload(invalid)));
  }
  const receipt=structuredClone(t.acceptances[0]),first=worldDomesticCargoPortion(t,0,1),rest=worldDomesticRemainingCargo(t);
  const move=rows=>rows?.find(m=>m.id===tid);
  out.partial=clean()&&rest.quantity===2&&f(buyer.id).stock[t.productId].q===1;
  out.noSelf=reject(()=>startGroupMerger(S,root.id,buyer.id,seller.id))&&reject(()=>startGroupMerger(S,root.id,seller.id,buyer.id));
  out.candidate=move(phase8CargoBuyerMoves(S,buyer,nextBuyer))?.prepaid===rest.prepaid
   &&move(phase8CargoBuyerMoves(S,buyer,nextBuyer))?.quantity===2
   &&move(phase8CargoSellerMoves(S,seller,nextSeller))?.bookCost===rest.bookCost
   &&move(phase8CargoSellerMoves(S,seller,nextSeller))?.prepaid===rest.prepaid;
  const buyPlan=merge(buyer.id,nextBuyer.id),sellPlan=merge(seller.id,nextSeller.id);
  t=read();
  out.moved=acc(f(buyer.id),'worldSupplierAdvances')===0&&acc(f(seller.id),'worldShipmentStock')===0
   &&acc(f(nextBuyer.id),'worldSupplierAdvances')===rest.prepaid&&acc(f(nextSeller.id),'worldCustomerAdvances')===-rest.prepaid
   &&acc(f(nextSeller.id),'worldShipmentStock')===rest.bookCost&&f(nextBuyer.id).stock[t.productId].q===1
   &&worldDomesticWarehouseReservations(S.worldExpansion,warehouse.id)===2&&clean();
  out.oldParty=phase8CargoBuyerAt(S,t,receipt.costReceipt.buyerJournal)===buyer.id
   &&phase8CargoSellerAt(S,t,receipt.costReceipt.sellerJournal)===seller.id
   &&JSON.stringify(t.acceptances[0])===JSON.stringify(receipt);
  const bad=structuredClone(S),p=groupMergerPlans(bad).find(x=>x.id===buyPlan);
  p.succession.cargoBuyerMoves[0].quantity=3;
  company(nextBuyer.id,bad).journals.find(j=>j.id===p.succession.targetJournal).mergerCargoBuyerContracts[0].quantity=3;
  out.tamper=reject(()=>parsePayload(savePayload(bad)));
  const wrong=structuredClone(S),q=groupMergerPlans(wrong).find(x=>x.id===sellPlan);
  q.succession.cargoSellerMoves[0].bookCost=t.bookCost;
  company(nextSeller.id,wrong).journals.find(j=>j.id===q.succession.targetJournal).mergerCargoSellerContracts[0].bookCost=t.bookCost;
  out.wrongBasis=reject(()=>parsePayload(savePayload(wrong)));
  S=parsePayload(savePayload(S));t=read();
  out.oldRefused=refused(()=>worldAcceptDomesticShipment(S,buyer.id,tid,1))&&refused(()=>worldAcceptDomesticShipment(S,nextBuyer.id,tid,3));
  if(kind.endsWith('-delivery')){
   worldAcceptDomesticShipment(S,nextBuyer.id,tid,1);
   worldReceiveDomesticShipments(S);
   const lots=worldDomesticReceiptLots(S,t);
   out.terminal=t.status==='DELIVERED'&&lots.length===3&&lots[0].buyerId===buyer.id&&lots.slice(1).every(l=>l.buyerId===nextBuyer.id&&l.sellerId===nextSeller.id)
    &&f(nextBuyer.id).stock[t.productId].q===3&&f(nextBuyer.id).stock[t.productId].v===t.prepaid;
  }else{
   while(ym(S.year,S.month)<=t.dueAt)advance();
   worldRefundDomesticShipment(S,tid);
   const pair=worldDomesticCreditCashPairs(S).at(-1);
   out.terminal=t.status==='REFUNDED'&&pair.seller===nextSeller.id&&pair.buyer===nextBuyer.id&&pair.fromCash===-rest.prepaid
    &&f(nextBuyer.id).stock[t.productId].q===1&&f(nextBuyer.id).stock[t.productId].v===first.prepaid;
  }
  if(credit){
   const pairs=worldDomesticCreditCashPairs(S),paid=pairs[0];
   out.deadline=t.credit.dueDate===originalDue&&t.credit.dueDate===order.paymentTerms.dueDate&&paid?.seller===seller.id&&paid.buyer===buyer.id
    &&paid.fromCash===t.prepaid&&paid.toCash===-t.prepaid&&pairs.length===(kind.endsWith('-delivery')?1:2);
  }
  const before=JSON.stringify(S);worldReceiveDomesticShipments(S);worldSettleDomesticCredit(S);
  out.clean=clean()&&before===JSON.stringify(S)&&acc(f(nextSeller.id),'worldShipmentStock')===0
   &&acc(f(nextBuyer.id),'worldSupplierAdvances')===0&&acc(f(nextSeller.id),'worldCustomerAdvances')===0;
  return out;
 }
 if(kind.startsWith('transit-')){
  const original=JSON.stringify(t),value=t.prepaid,move=(moves)=>moves?.find(m=>m.id===tid);
  const clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
  out.noSelf=reject(()=>startGroupMerger(S,root.id,seller.id,buyer.id))&&reject(()=>startGroupMerger(S,root.id,buyer.id,seller.id));
  out.candidate=move(phase8CargoBuyerMoves(S,buyer,nextBuyer))?.prepaid===0
   &&move(phase8CargoSellerMoves(S,seller,nextSeller))?.prepaid===0;
  const buyPlan=merge(buyer.id,nextBuyer.id);
  t=read();
  out.unfunded=JSON.stringify(t)===original&&acc(f(nextBuyer.id),'worldSupplierAdvances')===0
   &&acc(f(nextBuyer.id),'worldDomesticPayable')===0&&worldDomesticWarehouseReservations(S.worldExpansion,warehouse.id)===3&&clean();
  if(kind==='transit-advance'){
   while(ym(S.year,S.month)<t.credit.dueMonth)advance();
   worldSettleDomesticCredit(S);
   out.originalAdvance=worldDomesticFunded(t)&&acc(f(nextBuyer.id),'worldSupplierAdvances')===value&&acc(f(seller.id),'worldCustomerAdvances')===-value;
  }
  const sellPlan=merge(seller.id,nextSeller.id),funded=kind==='transit-advance';
  out.moved=acc(f(seller.id),'worldShipmentStock')===0&&acc(f(nextSeller.id),'worldShipmentStock')===t.bookCost
   &&acc(f(nextSeller.id),'worldCustomerAdvances')===(funded?-value:0)&&acc(f(nextSeller.id),'worldDomesticReceivable')===0
   &&phase8CargoSellerAt(S,t)===nextSeller.id&&phase8CargoBuyerAt(S,t)===nextBuyer.id&&clean();
  const save=structuredClone(S),changed=groupMergerPlans(save).find(p=>p.id===buyPlan),
   changedJournal=company(nextBuyer.id,save).journals.find(j=>j.id===changed.succession.targetJournal);
  changed.succession.cargoBuyerMoves[0].prepaid=value;changedJournal.mergerCargoBuyerContracts[0].prepaid=value;
  out.tamper=reject(()=>parsePayload(savePayload(save)));
  const missing=structuredClone(S),lost=groupMergerPlans(missing).find(p=>p.id===sellPlan);
  delete lost.succession.cargoSellerMoves;
  delete company(nextSeller.id,missing).journals.find(j=>j.id===lost.succession.targetJournal).mergerCargoSellerContracts;
  out.missing=reject(()=>parsePayload(savePayload(missing)));
  S=parsePayload(savePayload(S));t=read();
  while(ym(S.year,S.month)<=t.dueAt)advance();
  if(kind==='transit-cancel'){
   worldRefundDomesticShipment(S,tid);
   out.cancelled=t.status==='REFUNDED'&&t.credit.paidAt===null&&acc(f(nextSeller.id),'worldShipmentStock')===0
    &&!f(nextBuyer.id).stock[t.productId]?.q&&worldDomesticCreditCashPairs(S).length===0;
  }else{
   worldReceiveDomesticShipments(S);
   out.received=t.status==='DELIVERED'&&f(nextBuyer.id).stock[t.productId]?.q===3&&acc(f(nextSeller.id),'worldShipmentStock')===0
    &&acc(f(nextSeller.id),'worldDomesticReceivable')===(funded?0:value)&&-acc(f(nextBuyer.id),'worldDomesticPayable')===(funded?0:value);
   while(ym(S.year,S.month)<t.credit.dueMonth)advance();
   worldSettleDomesticCredit(S);
   const pair=worldDomesticCreditCashPairs(S)[0];
   out.settled=pair?.seller===(funded?seller.id:nextSeller.id)&&pair.buyer===nextBuyer.id&&pair.fromCash===value&&pair.toCash===-value
    &&acc(f(nextSeller.id),'worldDomesticReceivable')===0&&acc(f(nextBuyer.id),'worldDomesticPayable')===0&&worldDomesticFunded(t);
  }
  const replay=JSON.stringify(S);worldSettleDomesticCredit(S);worldReceiveDomesticShipments(S);
  out.clean=clean()&&JSON.stringify(S)===replay&&t.credit.dueDate===order.paymentTerms.dueDate;
  return out;
 }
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
            print("PASS domestic credit succession", kind, result)
        assert not errors, errors
        browser.close()

if __name__ == "__main__":
    main()
