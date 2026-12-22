"""Domestic buyer consent, seller decisions, FIFO, partial allocation and persistence."""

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
        shared_queue=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Shared domestic rail queue'}),w=s.worldExpansion,root=s.playerId;
 s.year=1970;s.month=1;s.monthCommitted=ym(1970,1)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const routeId='JP-SHIMBASHI-YOKOHAMA',routes=[],warehouses=[],buyers=[],sellers=[];
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証用有償現物','operating',s);f.stock[id]={q,v};};
 for(let i=0;i<3;i++){
  const b=initFirm(s,{country:'JP',name:'Buyer '+i,seedBase:1900000}),f=initFirm(s,{country:'JP',name:'Seller '+i,seedBase:1900000});
  b.plants[0].siteId='JP-YOK';f.plants[0].siteId='JP-TOK';
  for(const p of [b,f]){p.auto=false;p.research.tree.done=[...new Set([...p.research.tree.done,'production-1'])];}
  put(f,'PRD-E16',1,1200);put(f,'PRD-E17',1,300);put(f,'PRD-R04',20,100);put(f,'PRD-R19',20,100);put(b,'PRD-E20',1,200);
  buyers.push(b);sellers.push(f);
 }
 syncWorldIdentities(s);
 for(let i=0;i<3;i++){
  s.playerId=sellers[i].id;routes.push(worldRegisterDomesticRoute(s,sellers[i].id,'JP-TOK','JP-YOK',29,'VERIFIED',routeId));
  s.playerId=buyers[i].id;warehouses.push(worldInstallDomesticWarehouse(s,buyers[i].id,buyers[i].plants[0].id,'JP-YOKOHAMA-SHINKO'));
 }
 s.playerId=root;syncWorldIdentities(s);
 const place=(i,q)=>{s.playerId=buyers[i].id;const o=worldPlaceDomesticOrder(s,buyers[i].id,{routeId:routes[i].id,warehouseId:warehouses[i].id,productId:'PRD-R19',quantity:q,unitPrice:100,maxFreight:1000000});s.playerId=sellers[i].id;worldActOnDomesticOrder(s,sellers[i].id,o.id,'approve');s.playerId=root;return o;};
 const orders=[place(0,6),place(1,5),place(2,5)];
 const date=m=>{s.month=m;s.monthCommitted=ym(1970,m)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 date(2);worldResolvePhysicalOrders(s);
 const [x,y,z]=w.domesticShipments,m=ym(1970,2);
 if(!z)throw Error(JSON.stringify(orders));
 const first=x.corridorQueue.slot===m&&x.dueAt===m+1;
 const queued=y.corridorQueue.slot===m+1&&z.corridorQueue.slot===m+1&&y.dueAt===m+2&&z.dueAt===m+2;
 const orderFifo=[x,y,z].every((t,i)=>t.orderId===orders[i].id&&orders[i].status==='FILLED');
 const prepaid=buyers.every((b,i)=>acc(b,'worldSupplierAdvances')===[x,y,z][i].prepaid)&&sellers.every((f,i)=>acc(f,'worldShipmentStock')===[x,y,z][i].bookCost);
 const restore=!check(parsePayload(savePayload(s))).length;
 const reject=fn=>{const bad=structuredClone(s);fn(bad.worldExpansion.domesticShipments);try{parsePayload(savePayload(bad));return false}catch{return true}};
 const tamper=reject(ts=>ts[1].corridorQueue.slot--)&&reject(ts=>{delete ts[1].corridorQueue})&&reject(ts=>ts[1].dueAt--)&&reject(ts=>ts.reverse());
 const future=worldDomesticCorridorSlot(worldDomesticCorridorIndex(w,m+1),routeId,WORLD_DOMESTIC_CORRIDORS[routeId],m+1,1)?.slot===m+2;
 date(3);worldReceiveDomesticShipments(s);const arrival=x.status==='DELIVERED'&&y.status==='IN_TRANSIT'&&z.status==='IN_TRANSIT'&&buyers[0].stock['PRD-R19'].q===6&&!buyers[1].stock['PRD-R19'];
 const before=JSON.stringify(s);worldReceiveDomesticShipments(s);const replay=before===JSON.stringify(s);
 const noPrematureInvestment=worldInfrastructureRoutePressure(s,'DR',ym(1970,4)).length===0;
 date(4);worldReceiveDomesticShipments(s);const final=y.status==='DELIVERED'&&z.status==='DELIVERED'&&buyers[1].stock['PRD-R19'].q===5&&buyers[2].stock['PRD-R19'].q===5&&buyers.every(b=>acc(b,'worldSupplierAdvances')===0)&&sellers.every(f=>acc(f,'worldShipmentStock')===0);
 const saved=!check(parsePayload(savePayload(s))).length&&!consolidate(s).errors.length;
 const pressure=worldInfrastructureRoutePressure(s,'DR',ym(1970,5));
 const filledQueueInvestment=pressure.length===2&&pressure.every(r=>r.profileId===routeId&&[sellers[1].id,sellers[2].id].includes(r.buyerId));
 const old=structuredClone(s);delete old.worldExpansion.domesticCorridorQueueFromSeq;for(const t of old.worldExpansion.domesticShipments){delete t.corridorQueue;t.dueAt=t.dispatchedAt+1;}
 const legacy=!check(parsePayload(savePayload(old))).length;
 return {first,queued,orderFifo,prepaid,restore,tamper,future,arrival,replay,final,saved,legacy,noPrematureInvestment,filledQueueInvestment};
}""")
        assert len(shared_queue)==14 and all(shared_queue.values()),shared_queue
        print("PASS shared domestic rail corridor FIFO, settlement, save, tamper and paid congestion investment evidence: 14/14",flush=True)
        page.evaluate("""() => {
          S=newWorldGame({country:'JP',name:'Phase 2-H'});
          // Historical exact-amount fixture; new tariff is covered by the monthly freight audit.
          delete S.worldExpansion.freightRateFromSeq;
          const buyer=company(S.playerId);
          S.year=1970;S.month=1;S.monthCommitted=ym(1970,1)-1;
          const seller=initFirm(S,{name:'Independent Rail',country:'JP',seedBase:5000000});
          const manual=initFirm(S,{name:'Transferable Rail',country:'JP',seedBase:5000000});
          manual.auto=false;
          buyer.auto=false;
          for(const f of [buyer,seller,manual]){
            if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
            for(const model of f.models)f.plans[model.id]=0;
          }
          const put=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
            f.stock[id]={q,v};
          };
          for(const f of [seller,manual]){
            f.plants[0].siteId='JP-TOK';
            put(f,'PRD-E16',1,1200);
            put(f,'PRD-E17',1,300);
            put(f,'PRD-R04',10,50);
            put(f,'PRD-R19',8,80);
          }
          const receiver=buyer.plants[0];
          receiver.siteId='JP-YOK';
          const receiver2={...structuredClone(receiver),id:'P-H-2',name:'第二受入倉庫'};
          buyer.plants.push(receiver2);
          syncPlant(buyer);
          put(buyer,'PRD-E20',2,240);
          applyWorldHistory(S);syncWorldIdentities(S);
          const warehouse=plant=>worldInstallDomesticWarehouse(S,buyer.id,plant.id,'JP-YOKOHAMA-SHINKO');
          const route=f=>worldRegisterDomesticRoute(S,f.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          window.fixture={buyerId:buyer.id,sellerId:seller.id,manualId:manual.id,
            warehouse1:warehouse(receiver).id,warehouse2:warehouse(receiver2).id,
            routeId:route(seller).id,manualRouteId:route(manual).id};
          saveAuto=async()=>true;
          requestOperationSaveV037=()=>true;
          VIEW_FIRM=buyer.id;PAGE='product';render();
          document.getElementById('content').innerHTML=worldDomesticLogisticsPanel(buyer,true);
          document.getElementById('world-domestic').open=true;
        }""")
        form = page.locator('form[data-world-domestic="order"]')
        first_choice = page.evaluate(
            "() => [fixture.routeId,fixture.warehouse1,'PRD-R19'].join('|')"
        )
        form.locator('select[name="request"]').select_option(first_choice)
        form.locator('[name="quantity"]').fill("5")
        form.locator('[name="price"]').fill("16")
        form.locator('[name="freight"]').fill("6")
        form.locator('[name="orderDay"]').fill("2")
        form.locator('[name="paymentDays"]').select_option("30")
        form.get_by_role("button", name="購入を申し込む").click()
        result = page.evaluate("""async () => {
          const {buyerId,sellerId,manualId,warehouse1,warehouse2,routeId,manualRouteId}=fixture;
          const buyer=company(buyerId),seller=company(sellerId);
          const orders=S.worldExpansion.domesticOrders,first=orders[0];
          const buy=(id,w,qty,price=16,cap=6)=>worldPlaceDomesticOrder(S,buyerId,{
            routeId:id,warehouseId:w,productId:'PRD-R19',quantity:qty,unitPrice:price,maxFreight:cap
          });
          const denied=fn=>{try{fn();return false;}catch{return true;}};
          const badCap=buy(routeId,warehouse1,1,16,1),lowPrice=buy(routeId,warehouse1,1,1,6);
          const second=buy(routeId,warehouse2,5),noConsent=buy(manualRouteId,warehouse1,1),
            cancellation=buy(routeId,warehouse2,2);
          const authority=denied(()=>worldActOnDomesticOrder(S,buyerId,first.id,'approve'))
            &&denied(()=>worldActOnDomesticOrder(S,sellerId,first.id,'approve'))
            &&denied(()=>worldPlaceDomesticOrder(S,sellerId,{
              routeId,warehouseId:warehouse1,productId:'PRD-R19',quantity:1,unitPrice:10,maxFreight:6
            }));
          worldActOnDomesticOrder(S,buyerId,cancellation.id,'cancel');
          const noPrematurePayments=first.requestedQty===5&&first.status==='OPEN'
            &&acc(buyer,'worldSupplierAdvances')===0&&seller.stock['PRD-R19'].q===8
            &&S.worldExpansion.domesticShipments.length===0;
          const initialMarket=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,1))
            .find(r=>r.productId==='PRD-R19');
          const marketOrders=initialMarket.requestedQty===15&&initialMarket.pendingQty===13
            &&initialMarket.acceptedQty===0&&initialMarket.deliveredQty===0;
          const pendingRoundTrip=JSON.stringify(parsePayload(savePayload(S)).worldExpansion.domesticOrders[0])===JSON.stringify(first)
            &&first.paymentTerms.placedDate==='1970-01-02'&&first.paymentTerms.dueDate==='1970-02-01';
          const reversed=structuredClone(S);reversed.worldExpansion.domesticOrders.reverse();
          const reordered=denied(()=>parsePayload(savePayload(reversed)));
          // The UI now creates a versioned order: dispatch on the order
          // month, receipt next month, actual cash only at the dated deadline.
          // Keep the pre-v1 historical fixture below unchanged as an explicit
          // old-save compatibility case, rather than expecting new UI orders
          // to reproduce the old payment-gated dispatch behavior.
          const legacySnapshot=structuredClone(S),bCash=acc(buyer,'cash'),sCash=acc(seller,'cash');
          const audit=()=>!check(S).length&&!consolidate(S).errors.length;
          await runMonth();
          const firstCargo=S.worldExpansion.domesticShipments[0];
          const januaryMarket=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,1)).find(r=>r.productId==='PRD-R19');
          const uiDispatch=S.monthCommitted===ym(1970,1)&&S.worldExpansion.domesticShipments.length===1
            &&firstCargo?.orderId===first.id&&firstCargo.quantity===5&&firstCargo.status==='IN_TRANSIT'&&firstCargo.credit?.paidAt===null
            &&firstCargo.credit.dueDate==='1970-02-01'&&januaryMarket.acceptedQty===5&&januaryMarket.deliveredQty===0
            &&acc(company(buyerId),'worldSupplierAdvances')===0&&acc(company(sellerId),'worldCustomerAdvances')===0
            &&acc(company(sellerId),'worldShipmentStock')===50&&audit();
          // Cash movement is identified by the shipment's exact journal
          // pair, not total monthly cash (taxes and payroll also run).
          await runMonth();
          const febFirst=S.worldExpansion.domesticShipments.find(t=>t.orderId===first.id),
            febSecond=S.worldExpansion.domesticShipments.find(t=>t.orderId===second.id);
          const febMarket=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,2)).find(r=>r.productId==='PRD-R19');
          const payment=worldDomesticCreditCashPairs(S).find(p=>p.fromJournal===febFirst?.credit?.journal+1);
          const uiSettlement=S.monthCommitted===ym(1970,2)&&febFirst?.status==='DELIVERED'&&febFirst.quantity===5
            &&febFirst.credit.paidAt===ym(1970,2)&&febSecond?.status==='IN_TRANSIT'&&febSecond.quantity===3
            &&febFirst.prepaid+febSecond.prepaid===138&&acc(company(buyerId),'worldSupplierAdvances')===febSecond.prepaid
            &&-acc(company(sellerId),'worldCustomerAdvances')===febSecond.prepaid
            &&acc(company(sellerId),'worldDomesticReceivable')===0&&acc(company(buyerId),'worldDomesticPayable')===0
            &&febMarket.acceptedQty===3&&febMarket.deliveredQty===5&&febMarket.deliveredAmount===80
            &&payment?.fromCash===febFirst.prepaid&&payment?.toCash===-febFirst.prepaid
            &&cashOfJournal(company(sellerId).journals.find(j=>j.id===payment.fromJournal))===payment.fromCash
            &&cashOfJournal(company(buyerId).journals.find(j=>j.id===payment.toJournal))===payment.toCash&&audit();
          await runMonth();
          const marMarket=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,3)).find(r=>r.productId==='PRD-R19');
          const uiReceipt=S.monthCommitted===ym(1970,3)&&marMarket.deliveredQty===3&&marMarket.deliveredAmount===48
            &&company(buyerId).stock['PRD-R19'].q===8&&company(buyerId).stock['PRD-R19'].v===138
            &&!acc(company(buyerId),'worldSupplierAdvances')&&!check(parsePayload(savePayload(S))).length&&audit();
          if(!uiDispatch||!uiSettlement||!uiReceipt)throw Error('new domestic UI calendar '+JSON.stringify({uiDispatch,uiSettlement,uiReceipt,firstCargo,febFirst,febSecond,jan:januaryMarket,feb:febMarket,mar:marMarket}));
          S=legacySnapshot;
          delete S.worldExpansion.domesticOrders[0].settlementVersion;
          await runMonth();
          const holdsUntilNext=S.month===2&&S.worldExpansion.domesticShipments.length===0;
          await runMonth();
          const acceptedMarket=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,2))
            .find(r=>r.productId==='PRD-R19');
          const marketAllocation=acceptedMarket.acceptedQty===8&&acceptedMarket.deliveredQty===0;
          const settled=S.worldExpansion.domesticOrders;
          const by=id=>settled.find(o=>o.id===id);
          const sent=S.worldExpansion.domesticShipments;
          const domesticRevenue=f=>f.journals.filter(j=>j.text.startsWith('国内実物流の到着'))
            .reduce((total,j)=>total+j.cr.filter(([a])=>a==='sales').reduce((sum,[,n])=>sum+n,0),0);
          const fifo=S.month===3&&sent.length===2&&sent.every(t=>t.status==='IN_TRANSIT')
            &&by(first.id).status==='FILLED'&&by(first.id).acceptedQty===5
            &&by(second.id).status==='PARTIAL'&&by(second.id).acceptedQty===3
            &&by(first.id).sellerDecision==='AI'&&by(second.id).sellerDecision==='AI'
            &&sent[0].orderId===first.id&&sent[1].orderId===second.id
            &&company(sellerId).stock['PRD-R19'].q===0&&!domesticRevenue(company(sellerId));
          const rejected=by(noConsent.id).result==='NO_CONSENT'
            &&by(cancellation.id).result==='BUYER_CANCELLED'&&by(badCap.id).result==='NO_ALLOCATION'
            &&by(lowPrice.id).result==='NO_ALLOCATION';
          const total=sent.reduce((v,t)=>v+t.prepaid,0);
          const funds=total===138&&acc(company(buyerId),'worldSupplierAdvances')===total
            &&-acc(company(sellerId),'worldCustomerAdvances')===total;
          const badLink=structuredClone(S);badLink.worldExpansion.domesticOrders[0].shipmentId='DS-0';
          const protectedLink=denied(()=>parsePayload(savePayload(badLink)));
          await runMonth();
          const deliveredMarket=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,3))
            .find(r=>r.productId==='PRD-R19');
          const marketDelivery=deliveredMarket.deliveredQty===8&&deliveredMarket.deliveredAmount===128
            &&deliveredMarket.realizedUnitPrice===16;
          const restored=parsePayload(savePayload(S));
          const auditIssue=structuredClone(restored),audited=auditIssue.worldExpansion.domesticShipments[0];
          const auditedJournal=company(audited.sellerId,auditIssue).journals.find(j=>j.id===audited.accounting.terminal);
          auditedJournal.cr.find(([name])=>name==='sales')[1]++;
          const alteredPosting=denied(()=>parsePayload(savePayload(auditIssue)));
          const delivered=restored.month===4&&restored.worldExpansion.domesticShipments.every(t=>t.status==='DELIVERED')
            &&company(buyerId,restored).stock['PRD-R19'].q===8
            &&company(buyerId,restored).stock['PRD-R19'].v===138
            &&domesticRevenue(company(sellerId,restored))===128
            &&!acc(company(buyerId,restored),'worldSupplierAdvances')&&!check(restored).length;
          const manualFixture=structuredClone(restored);
          const manualBuyer=company(buyerId,manualFixture),manualSeller=company(manualId,manualFixture);
          manualSeller.owners=[{id:manualBuyer.id,econ:1,vote:1}];
          // Restoring a legacy save activates SPEC-157 for subsequent dispatches.
          // 29 km × 1 kg × 0.15 JPY/kg-km = 435 minor units.
          const expectedFreight=435;
          const m=worldPlaceDomesticOrder(manualFixture,buyerId,{
            routeId:manualRouteId,warehouseId:warehouse1,productId:'PRD-R19',quantity:1,unitPrice:16,maxFreight:expectedFreight
          });
          worldActOnDomesticOrder(manualFixture,manualId,m.id,'approve');
          manualFixture.month++;
          worldResolveDomesticOrders(manualFixture);
          const manualConsent=m.sellerDecision==='MANUAL'&&m.status==='FILLED'
            &&worldValidateDomesticLogistics(manualFixture);
          const failed=manualFixture.worldExpansion.domesticShipments.find(t=>t.orderId===m.id);
          if(!failed)throw Error('SPEC-157 manual order did not dispatch: '+m.result);
          const restoredNewFreight=failed.freightCost===expectedFreight
            &&failed.fuelBookCost===5&&failed.prepaid===16+expectedFreight
            &&manualFixture.worldExpansion.freightRateFromSeq===restored.seq;
          const buyerBeforeRefund=acc(manualBuyer,'cash');
          manualFixture.month+=2;
          worldRefundDomesticShipment(manualFixture,failed.id);
          const refundProof=failed.status==='REFUNDED'&&failed.accounting.terminal>failed.accounting.dispatch+4
            &&acc(manualBuyer,'cash')===buyerBeforeRefund+failed.prepaid
            &&acc(manualBuyer,'worldSupplierAdvances')===0&&acc(manualSeller,'worldShipmentStock')===0
            &&worldValidateDomesticLogistics(manualFixture);
          const spoofed=structuredClone(manualFixture);
          spoofed.worldExpansion.domesticShipments.find(t=>t.id===failed.id).accounting.terminal++;
          const alteredRefund=denied(()=>worldValidateDomesticLogistics(spoofed));
          return {uiDispatch,uiSettlement,uiReceipt,marketOrders,marketAllocation,marketDelivery,authority,noPrematurePayments,pendingRoundTrip,reordered,holdsUntilNext,fifo,
            rejected,funds,protectedLink,delivered,manualConsent,restoredNewFreight,alteredPosting,refundProof,alteredRefund};
        }""")
        assert all(result.values()), result
        calendar = page.evaluate("""async () => {
          const dates=[[1900,1,31,30,'1900-03-02'],[2000,1,30,30,'2000-02-29'],
            [1999,12,31,30,'2000-01-30'],[2000,2,29,0,'2000-02-29']];
          const boundaries=dates.every(([y,m,d,days,expected])=>worldDomesticOrderTerms(ym(y,m),d,days).dueDate===expected);
          const rejected=fn=>{try{fn();return false;}catch{return true;}};
          const invalid=rejected(()=>worldDomesticOrderTerms(ym(1900,2),29,30))
            &&rejected(()=>worldDomesticOrderTerms(ym(2000,2),29,45));
          const {buyerId,manualId,warehouse1,manualRouteId}=fixture;
          const buyer=company(buyerId);
          const date=(year,month)=>{S.year=year;S.month=month;S.monthCommitted=ym(year,month)-1;applyWorldHistory(S);syncWorldIdentities(S);};
          date(1999,12);
          post(buyer,{cash:1000000000},{capital:1000000000},'試験用増資','financing',S);
          executeMADeal(S,buyerId,manualId,100,2.5,'player');
          const place=(quantity,paymentDays)=>worldPlaceDomesticOrder(S,buyerId,{
            routeId:manualRouteId,warehouseId:warehouse1,productId:'PRD-R19',quantity,unitPrice:16,maxFreight:100000,
            orderDay:31,paymentDays
          });
          const late=place(10,60),early=place(2,0);
          worldActOnDomesticOrder(S,manualId,late.id,'approve');
          worldActOnDomesticOrder(S,manualId,early.id,'approve');
          const orders=()=>S.worldExpansion.domesticOrders;
          const order=id=>orders().find(o=>o.id===id);
          const shipment=id=>S.worldExpansion.domesticShipments.find(t=>t.orderId===id);
          const advance=()=>acc(company(buyerId),'worldSupplierAdvances');
          const close=async(month)=>{
            await runMonth();
            if(S.monthCommitted!==month)throw Error('月末処理が確定しません: '+LAST_MONTH_DIAGNOSTIC?.message);
          };
          const before=advance(),legacy=structuredClone(S);
          const wh=S.worldExpansion.domesticWarehouses[warehouse1],rt=S.worldExpansion.domesticRoutes[manualRouteId];
          const expected=Math.min(8,Math.floor(8*wh.condition/100),Math.floor(rt.capacityQty*rt.condition/100),company(manualId).stock['PRD-R19'].q);
          if(expected!==7)throw Error('Expected worn warehouse capacity 7: '+JSON.stringify({expected,wh,rt}));
          await close(ym(1999,12));
          const accepted=order(late.id),cargo=shipment(late.id);
          const sameMonth=accepted.closedAt===ym(1999,12)&&accepted.status==='PARTIAL'&&accepted.acceptedQty===expected
            &&order(early.id).status==='REJECTED'&&order(early.id).result==='NO_ALLOCATION'
            &&cargo?.quantity===expected&&cargo.dispatchedAt===ym(1999,12)&&cargo.credit?.dueDate==='2000-02-29'
            &&cargo.credit.paidAt===null&&advance()===before;
          await close(ym(2000,1));
          const claim=shipment(late.id);
          const beforeDue=claim.status==='DELIVERED'&&claim.credit.paidAt===null&&advance()===before
            &&acc(company(manualId),'worldDomesticReceivable')===claim.prepaid
            &&-acc(company(buyerId),'worldDomesticPayable')===claim.prepaid;
          await close(ym(2000,2));
          const t=shipment(late.id),filled=order(late.id);
          const partial=filled.status==='PARTIAL'&&filled.acceptedQty===expected&&filled.paymentTerms.dueDate==='2000-02-29'
            &&t.quantity===expected&&t.credit.paidAt===ym(2000,2)&&advance()===before
            &&acc(company(manualId),'worldDomesticReceivable')===0&&acc(company(buyerId),'worldDomesticPayable')===0;
          const balances=consolidate(S).cf.reconciled&&!check(S).length;
          const saved=parsePayload(savePayload(S));
          const restored=JSON.stringify(saved.worldExpansion.domesticOrders.find(o=>o.id===late.id))===JSON.stringify(filled);
          const bad=structuredClone(saved),original=bad.worldExpansion.domesticOrders.find(o=>o.id===late.id);
          original.paymentTerms=worldDomesticOrderTerms(original.placedAt,30,60);
          const tamper=rejected(()=>parsePayload(savePayload(bad)));
          await close(ym(2000,3));worldReceiveDomesticShipments(S);
          const received=shipment(late.id).status==='DELIVERED'&&advance()===before&&worldValidateDomesticLogistics(S)
            &&JSON.stringify(parsePayload(savePayload(S)).worldExpansion.domesticOrders.find(o=>o.id===late.id).paymentTerms)===JSON.stringify(late.paymentTerms);
          // The old serialized format (before settlementVersion) retains
          // historical payment-month dispatch and original dated memo audit.
          S=legacy;for(const o of S.worldExpansion.domesticOrders.filter(o=>[late.id,early.id].includes(o.id)))delete o.settlementVersion;
          await close(ym(1999,12));
          const legacyImmediate=order(early.id).status==='FILLED'&&order(late.id).status==='OPEN'&&advance()>before;
          await close(ym(2000,1));
          const legacyWaiting=order(late.id).status==='OPEN'&&advance()===before;
          await close(ym(2000,2));
          const legacyCargo=shipment(late.id);
          const legacyPartial=order(late.id).status==='PARTIAL'&&order(late.id).acceptedQty===6&&legacyCargo.quantity===6
            &&legacyCargo.dispatchedAt===ym(2000,2)&&advance()===legacyCargo.prepaid;
          const legacyBalances=consolidate(S).cf.reconciled&&!check(S).length;
          const oldSave=parsePayload(savePayload(S)),oldOrder=oldSave.worldExpansion.domesticOrders.find(o=>o.id===late.id);
          oldOrder.paymentTerms=worldDomesticOrderTerms(oldOrder.placedAt,30,60);
          const legacyTamper=rejected(()=>parsePayload(savePayload(oldSave)));
          await close(ym(2000,3));worldReceiveDomesticShipments(S);
          const legacyReceived=shipment(late.id).status==='DELIVERED'&&advance()===before&&worldValidateDomesticLogistics(S);
          return {boundaries,invalid,sameMonth,beforeDue,partial,balances,restored,tamper,received,legacyImmediate,legacyWaiting,legacyPartial,legacyBalances,legacyTamper,legacyReceived};
        }""")
        assert all(calendar.values()), calendar
        print("PASS SPEC-109 domestic calendar: actual new order-day FIFO, post-receipt payment, old-format advances, leap years, original date, partial fulfillment, accounting and JSON restore")
        assert not errors, errors
        browser.close()
    print("PASS Phases 2-H/2-J: independent consent, FIFO partial allocation, delivery/refund journal audit and save")


if __name__ == "__main__":
    main()
