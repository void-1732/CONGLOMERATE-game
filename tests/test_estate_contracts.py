"""Real estate contract closeout on company withdrawal, including delayed refunds."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        page.set_content((Path(__file__).resolve().parents[1] / "index.html").read_text())
        page.wait_for_function("STORAGE_READY")
        proof = page.evaluate("""()=>{
 const results=[];
 for(const mode of ['domestic','international','power','domesticCredit','internationalCredit','custody','matured']){
  const credit=mode.endsWith('Credit'),foreign=mode.startsWith('international'),power=mode==='power',country=foreign?'UK':'JP';
  const s=S=newWorldGame({country,name:'Receiving party'}),w=s.worldExpansion,root=s.playerId;
  const b=credit?initFirm(s,{country,name:'Debtor',seedBase:1900000}):company(root,s);
  const f=initFirm(s,{country:foreign?'FR':'JP',name:'Estate seller',seedBase:1900000});
  const p=f.plants[0],q=b.plants[0];p.siteId=foreign?'FR-MAR':'JP-TOK';q.siteId=foreign?'UK-LIV':'JP-YOK';
  const date=m=>{s.year=2001;s.month=m;s.monthCommitted=ym(s.year,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
  date(1);ensureV09Firm(f,s);ensureV09Firm(b,s);ensureMAState(s);
  for(const firm of [b,f]){
   firm.auto=false;firm.research.tree.done=[...new Set([...firm.research.tree.done,'production-1','energy-1'])];
  }
  const add=(firm,key,n,v)=>{post(firm,{materials:v},{cash:v},'契約試験現物','operating',s);firm.stock[key]={q:n,v}};
  add(f,'PRD-R04',24,240);
  const exit=()=>{f.lifecycle.phase='withdrawn';f.lifecycle.exited=ym(s.year,s.month);phase7StopLiquidationPlants(s,f);};
  const verify=mutate=>{
   const restored=parsePayload(savePayload(s));
   if(check(restored).length||consolidate(restored).errors.length)throw Error(mode+' balance');
   mutate(restored);let rejected=false;
   try{parsePayload(savePayload(restored))}catch{rejected=true}
   if(!rejected)throw Error(mode+' forged settlement');
  };
  if(mode==='custody'||mode==='matured'){
   p.siteId=q.siteId;syncWorldIdentities(s);add(f,'PRD-E20',1,200);add(b,'PRD-R19',4,120);
   s.playerId=f.id;
   const depot=worldInstallDomesticWarehouse(s,f.id,p.id,'JP-YOKOHAMA-SHINKO');
   s.playerId=root;f.auto=true;
   const t=worldStartStorageService(s,b.id,q.id,depot.id,'PRD-R19',3,2,10000);
   const before=acc(f,'cash'),matured=mode==='matured';
   if(matured)date(3);
   exit();phase7CloseWithdrawnContracts(s,f);
   worldFinishStorageServices(s);worldFinishStorageServices(s);
   if(acc(f,'cash')!==before+(matured?60000:0)||acc(b,'worldStoredStock')||t.closedAt===null||
      b.stock['PRD-R19'].q!==4||b.stock['PRD-R19'].v!==120||Boolean(t.cancelledBy)===matured||
      worldDomesticWarehouseReservations(w,depot.id))throw Error(mode+' custody');
   verify(x=>x.worldExpansion.storageServices[0].cancelledBy=b.id);
  }else if(power){
   add(f,'PRD-E04',1,300);add(b,'PRD-M06',6,120);add(b,'PRD-E29',1,150);
   s.playerId=f.id;worldInstallGenerator(s,f.id,p.id);worldSetGridPlan(s,f.id,p.id,'fuel',5);
   s.playerId=b.id;
   const c=worldOfferPowerSupply(s,b.id,{sellerId:f.id,sourcePlantId:p.id,targetPlantId:q.id,requestKwh:40,unitPriceBase:3});
   s.playerId=f.id;const line=worldAcceptPowerSupply(s,f.id,c.id);s.playerId=b.id;
   worldGeneratePower(s,f.id,p.id,5);
   worldTransferPower(s,b.id,p.id,q.id,40,true);
   const saved=JSON.stringify(w.powerTransfers),book=acc(b,'ppe'),cash=acc(f,'cash');
   exit();phase7CloseWithdrawnContracts(s,f);
   let denied=false;try{worldSetGridPlan(s,b.id,q.id,'request',10)}catch{denied=true}
   if(!denied||line.monthlyRequestKwh||c.status!=='TERMINATED'||c.termination.request!==40||
     cash!==acc(f,'cash')||book!==acc(b,'ppe')||JSON.stringify(w.powerTransfers)!==saved||phase7CloseWithdrawnContracts(s,f))
    throw Error('accepted power contract');
   verify(x=>x.worldExpansion.powerSupplyContracts[0].termination.seq--);
  }else{
   add(f,'PRD-R19',20,1000);add(b,'PRD-E20',1,200);
   if(foreign){add(f,'PRD-E18',1,4500);add(b,'PRD-E21',1,300);}
   else{add(f,'PRD-E16',1,1200);add(f,'PRD-E17',1,300);}
   const profile=foreign?'FR-UK-SEA-1900':'JP-SHIMBASHI-YOKOHAMA';
   s.playerId=f.id;
   const route=foreign?worldInternationalRegisterRoute(s,f.id,profile):worldRegisterDomesticRoute(s,f.id,'JP-TOK','JP-YOK',29,'VERIFIED',profile);
   s.playerId=b.id;
   const wh=foreign?worldInternationalInstallWarehouse(s,b.id,q.id,profile):worldInstallDomesticWarehouse(s,b.id,q.id,'JP-YOKOHAMA-SHINKO');
   const order={routeId:route.id,warehouseId:wh.id,productId:'PRD-R19',quantity:2};
   const o=foreign?worldInternationalPlaceOrder(s,b.id,{...order,unitPriceSeller:500,maxPaymentBuyer:100000,paymentDays:credit?30:0}):
    worldPlaceDomesticOrder(s,b.id,{...order,unitPrice:100,maxFreight:1000000,orderDay:1,paymentDays:credit?30:0});
   s.playerId=f.id;(foreign?worldInternationalActOrder:worldActOnDomesticOrder)(s,f.id,o.id,'approve');s.playerId=b.id;
   s.playerId=root;date(2);worldResolvePhysicalOrders(s);
   const t=(foreign?w.internationalShipments:w.domesticShipments)[0],before=acc(b,'cash');
   if(credit){
    date(6);
    (foreign?worldInternationalReceiveShipments:worldReceiveDomesticShipments)(s);
    if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error(mode+' credit delivery');
    const sellerCash=acc(f,'cash'),owed=foreign?t.prepaidSeller:t.prepaid;
    b.lifecycle.phase='withdrawn';b.lifecycle.exited=ym(s.year,s.month);phase7StopLiquidationPlants(s,b);
    processBankruptcyLiquidations(s,[]);
    const e=s.bankruptcyLiquidations.find(e=>e.firmId===b.id);
    if(t.credit.paidAt!==ym(s.year,s.month)||acc(f,'cash')-sellerCash!==owed||
       !e.creditorPayments.some(r=>r.shipment===t.id&&r.journal===t.credit.journal))throw Error(mode+' cash');
    verify(x=>x.bankruptcyLiquidations.find(e=>e.firmId===b.id).creditorPayments.find(r=>r.shipment).amount++);
    results.push(mode);continue;
   }
   const fee=foreign?t.prepaidSeller:t.prepaid,returned=foreign?t.prepaidBuyer:t.prepaid;
   const amount=acc(f,'cash');post(f,{otherExpense:amount},{cash:amount},'資金枯渇','operating',s);
   exit();phase7CloseWithdrawnContracts(s,f);
   if(t.status!=='IN_TRANSIT')throw Error(mode+' early refund');
   date(10);phase7CloseWithdrawnContracts(s,f);
   if(t.status!=='REFUND_PENDING'||acc(b,'cash')!==before||acc(f,'worldShipmentStock'))throw Error(mode+' no pending');
   post(f,{cash:fee},{capital:fee},'清算資金','financing',s);
   processBankruptcyLiquidations(s,[]);processBankruptcyLiquidations(s,[]);
   const e=s.bankruptcyLiquidations.find(e=>e.firmId===f.id);
   // A qualified local operator may buy the released route in this close.
   // Verify both cash postings independently of the refund and estate totals.
   const sales=[...(e.logisticsSales??[]).map(id=>w.domesticAssetTransfers.find(r=>r.id===id)),...(e.internationalSales??[])];
   const proceeds=sales.reduce((total,r)=>{
    const price=r.net??r.price,buyer=company(r.toCompanyId??r.buyerId,s);
    const sold=f.journals.find(j=>j.id===r.sellerJournal),bought=buyer.journals.find(j=>j.id===r.buyerJournal);
    if((r.assetId??r.previous)!==route.id||price!==route.assetValue-(route.accumulatedDepreciation??0)||
       journalAccountFlow(sold,'cash')!==price||journalAccountFlow(bought,'cash')!==-price)throw Error(mode+' route settlement');
    return total+price;
   },0);
   if(sales.length>1||e.proceedsLocal!==proceeds||t.status!=='REFUNDED'||acc(b,'cash')!==before+returned||acc(f,'cash')!==proceeds||e.repaidLocal!==fee||
     e.creditorPayments[0].shipment!==t.id)throw Error(mode+' payment '+JSON.stringify(e));
   verify(x=>x.bankruptcyLiquidations.find(e=>e.firmId===f.id).creditorPayments[0].receipt++);
  }
  results.push(mode);
 }
 return results;
}""")
        assert proof == ["domestic", "international", "power", "domesticCredit", "internationalCredit", "custody", "matured"], proof
        print("PASS estate termination, prior energy receipt, shipment deadlines, claims, repayment and save integrity", proof)
        browser.close()


if __name__ == "__main__":
    main()
