"""Real Chromium: funded international split receipts, booked FX, duty, provenance and residual refunds."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),args=["--no-sandbox"])
        page=browser.new_page(offline=True)
        errors=[]
        page.on("pageerror",lambda err:errors.append(str(err)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        for kind in ["delivery","credit-delivery","refund","pending-refund","manual-full","unpaid-delivery","unpaid-mixed","unpaid-cancel"]:
            result=page.evaluate("""kind=>{
 S=newWorldGame({country:'UK',name:'International partial receipts'});saveAuto=async()=>true;VIEW_FIRM=S.playerId;
 const buyer=company(S.playerId),bp=buyer.plants[0],capital=300000,parentJournal=S.seq;
 post(buyer,{investment:capital},{cash:capital},'検証用海外法人の正式設立','investing',S);
 const seller=initFirm(S,{name:'France exporter',country:'FR',seedBase:570000,publicOwnership:false});
 seller.owners=[{id:buyer.id,econ:1,vote:1}];
 registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',considerationLocal:capital,
  buyerJournal:parentJournal,childJournal:seller.journals.find(j=>j.text==='創業資本').id,
  bookEquityBase:baseFromLocal(capital,'UK'),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'FR')});
 bp.siteId='UK-LON';seller.plants[0].siteId='FR-PAR';buyer.auto=false;seller.auto=false;
 for(const f of [buyer,seller]){f.delegate.mode='manual';if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物取得','operating',S);f.stock[id]={q,v};};
 put(seller,'PRD-E15',1,2500);put(seller,'PRD-M16',100,1200);put(seller,'PRD-R19',20,1003);put(buyer,'PRD-E20',1,200);
 const date=(y,m)=>{S.year=y;S.month=m;S.monthCommitted=ym(y,m)-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const advance=()=>date(S.month===12?S.year+1:S.year,S.month===12?1:S.month+1);
 date(2000,1);
 for(const f of [buyer,seller])post(f,{cash:100000000},{capital:100000000},'検証用資本','financing',S);
 const route=worldInternationalRegisterRoute(S,seller.id,'FR-UK-CHANNEL-1994');
 const warehouse=worldInternationalInstallWarehouse(S,buyer.id,bp.id,'FR-UK-CHANNEL-1994');
 const order=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',
  quantity:8,cargoLitres:8,unitPriceSeller:101,maxPaymentBuyer:100000000,paymentDays:kind==='credit-delivery'||kind.startsWith('unpaid-')?90:0,orderDay:15});
 worldInternationalActOrder(S,seller.id,order.id,'approve');
 advance();worldInternationalResolveOrders(S);
 let t=S.worldExpansion.internationalShipments[0];if(!t||t.quantity<4)throw Error('cargo fixture '+order.result);
 const id=t.id,read=()=>S.worldExpansion.internationalShipments.find(x=>x.id===id),f=id=>company(id,S);
 const out={},reject=fn=>{try{fn();return false}catch{return true}},refused=fn=>{const snap=JSON.stringify(S);return reject(fn)&&JSON.stringify(S)===snap};
 const clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const accept=q=>worldInternationalAcceptShipment(S,buyer.id,id,q);
 out.early=refused(()=>accept(1));
 const freightMacroMatches=()=>{
  const month=ym(S.year,S.month),m=worldMacroInputs(S),rows=worldInternationalReceiptLots(S,read()).filter(r=>r.receivedAt===month);
  const value=(r,k)=>Number((BigInt(r[k])*BigInt(r.sellerRate)+50000n)/100000n);
  const goods=rows.reduce((n,r)=>n+value(r,'goodsSeller'),0),freight=rows.reduce((n,r)=>n+value(r,'freightSeller'),0);
  return m.FR.goodsExports===goods&&m.UK.goodsImports===goods&&m.FR.serviceExports===freight&&m.UK.serviceImports===freight&&m.FR.trade===goods+freight&&m.UK.trade===-(goods+freight);
 };
 out.noPrematureMacroFreight=freightMacroMatches();
 while(ym(S.year,S.month)<t.dueAt)advance();
 if(t.credit&&!kind.startsWith('unpaid-')){
  while(ym(S.year,S.month)<t.credit.dueMonth)advance();
  worldInternationalSettleCredit(S);
 }
 const unpaid=kind.startsWith('unpaid-');
 const original=structuredClone(t),qty=kind==='manual-full'?t.quantity:3;
 const lot=worldInternationalCargoPortion(t,0,qty);
 const rest=worldInternationalCargoPortion(t,qty,t.quantity);
 out.unauthorized=refused(()=>worldInternationalAcceptShipment(S,seller.id,id,1))&&refused(()=>accept(t.quantity+1));
 out.ui=worldInternationalTradePanel(buyer,true).includes('国際貨物を数量指定で検収');
 S.world.FR.fx*=1.2;worldMatchLedgerCurrencyRates(S);
 accept(qty);
 out.first=f(buyer.id).stock[t.productId].q===qty&&f(buyer.id).stock[t.productId].v===lot.totalBuyer
  &&acc(f(seller.id),'worldShipmentStock')===rest.bookCost&&acc(f(buyer.id),'worldSupplierAdvances')===(unpaid?0:rest.prepaidBuyer)
  &&-acc(f(seller.id),'worldCustomerAdvances')===(unpaid?0:rest.prepaidSeller)&&acc(f(buyer.id),'worldImportDutyPrepaid')===(unpaid?0:rest.dutyBuyer)
  &&acc(f(seller.id),'worldInternationalReceivable')===(unpaid?lot.prepaidSeller:0)
  &&-acc(f(buyer.id),'worldInternationalPayable')===(unpaid?lot.prepaidBuyer:0)
  &&-acc(f(buyer.id),'worldInternationalDutyPayable')===(unpaid?lot.dutyBuyer:0)
  &&worldInternationalWarehouseReservations(S.worldExpansion,warehouse.id)===rest.loadKg&&clean();
 out.immutable=['quantity','goodsSeller','prepaidSeller','prepaidBuyer','dutyBuyer','sellerRate','buyerRate','bookCost','freightSeller','fuelCost'].every(k=>t[k]===original[k]);
 out.acceptedMacroFreight=lot.freightSeller>0&&freightMacroMatches();
 const lots=worldInternationalReceiptLots(S,t),first=lots[0];
 out.receipt=lots.length===1&&first.id.startsWith('IPR-')&&first.quantity===qty&&first.totalBuyer===lot.totalBuyer
  &&f(buyer.id).stock[t.productId].internationalCostLayers?.[first.id]===worldInternationalMargin(lot);
 const bad=structuredClone(S);bad.worldExpansion.internationalShipments[0].acceptances[0].quantity++;
 const missing=structuredClone(S);delete missing.worldExpansion.internationalShipments[0].acceptances;
 out.tamper=reject(()=>parsePayload(savePayload(bad)))&&reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));t=read();
 out.restoredMacroFreight=freightMacroMatches();
 if(kind==='unpaid-mixed'){
  while(ym(S.year,S.month)<t.credit.dueMonth)advance();
  worldInternationalSettleCredit(S);
  out.mixed=acc(f(seller.id),'worldInternationalReceivable')===0&&-acc(f(buyer.id),'worldInternationalPayable')===0
   &&-acc(f(buyer.id),'worldInternationalDutyPayable')===0&&acc(f(buyer.id),'worldSupplierAdvances')===rest.prepaidBuyer&&clean();
 }
 if(kind==='unpaid-cancel'){
  while(ym(S.year,S.month)<=t.dueAt)advance();
  worldInternationalRefundShipment(S,id);
  out.cancel=t.status==='REFUNDED'&&worldInternationalShipmentOutstanding(t)&&clean();
  while(ym(S.year,S.month)<t.credit.dueMonth)advance();
  const b=f(buyer.id),c=f(seller.id),cashB=acc(b,'cash'),cashS=acc(c,'cash');
  worldInternationalSettleCredit(S);
  out.terminal=acc(b,'cash')===cashB-lot.totalBuyer&&acc(c,'cash')===cashS+lot.prepaidSeller
   &&f(buyer.id).stock[t.productId].q===qty&&!worldInternationalShipmentOutstanding(t)&&worldInternationalCashPairs(S).at(-1).fromCash===lot.prepaidSeller&&clean();
 }else if(kind.endsWith('refund')){
  while(ym(S.year,S.month)<=t.dueAt)advance();
  if(kind==='pending-refund'){
   const o=f(seller.id),cash=acc(o,'cash');if(cash)post(o,{ppe:cash},{cash:cash},'検証用資金不足','investing',S);
  }
  worldInternationalRefundShipment(S,id);
  if(kind==='pending-refund'){
   out.pending=t.status==='REFUND_PENDING'&&acc(f(buyer.id),'worldInternationalReceivable')===rest.prepaidBuyer
    &&-acc(f(seller.id),'worldInternationalPayable')===rest.prepaidSeller&&clean();
   post(f(seller.id),{cash:rest.prepaidSeller},{capital:rest.prepaidSeller},'検証用再資本','financing',S);
   worldInternationalSettleCredit(S);
  }
  const pairs=worldInternationalCashPairs(S);
  out.terminal=t.status==='REFUNDED'&&f(buyer.id).stock[t.productId].q===qty
   &&f(buyer.id).stock[t.productId].v===lot.totalBuyer&&pairs.at(-1)?.fromCash===-rest.prepaidSeller&&pairs.at(-1)?.toCash===rest.prepaidBuyer;
 }else{
  worldInternationalReceiveShipments(S);
  const rows=worldInternationalReceiptLots(S,t);
  if(kind==='unpaid-delivery'){
   out.fullUnpaid=acc(f(seller.id),'worldInternationalReceivable')===original.prepaidSeller&&clean();
   while(ym(S.year,S.month)<t.credit.dueMonth)advance();
   worldInternationalSettleCredit(S);
  }
  out.terminal=t.status==='DELIVERED'&&f(buyer.id).stock[t.productId].q===original.quantity
   &&f(buyer.id).stock[t.productId].v===original.totalBuyer
   &&['quantity','goodsSeller','bookCost','fuelCost','freightSeller','prepaidSeller','prepaidBuyer','dutyBuyer','totalBuyer'].every(k=>rows.reduce((n,r)=>n+r[k],0)===original[k]);
 }
 out.closed=acc(f(seller.id),'worldShipmentStock')===0&&acc(f(buyer.id),'worldSupplierAdvances')===0
  &&acc(f(seller.id),'worldCustomerAdvances')===0&&acc(f(buyer.id),'worldImportDutyPrepaid')===0
  &&acc(f(buyer.id),'worldInternationalReceivable')===0&&acc(f(seller.id),'worldInternationalPayable')===0
  &&acc(f(seller.id),'worldInternationalReceivable')===0&&acc(f(buyer.id),'worldInternationalPayable')===0&&acc(f(buyer.id),'worldInternationalDutyPayable')===0
  &&worldInternationalWarehouseReservations(S.worldExpansion,warehouse.id)===0;
 out.terminalMacroFreight=freightMacroMatches();
 const before=JSON.stringify(S);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);
 out.replay=before===JSON.stringify(S)&&clean();
 return out;
}""",kind)
            assert all(v is True for v in result.values()),(kind,result)
            print("PASS international partial receipt",kind,result)
        assert not errors,errors
        browser.close()

if __name__=="__main__":
    main()
