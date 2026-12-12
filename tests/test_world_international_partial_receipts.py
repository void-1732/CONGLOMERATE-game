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
        for kind in ["delivery","credit-delivery","refund","pending-refund","manual-full"]:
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
  quantity:8,cargoLitres:32,unitPriceSeller:101,maxPaymentBuyer:100000000,paymentDays:kind==='credit-delivery'?90:0,orderDay:15});
 const reserveTrial=quantity=>{
  const state=structuredClone(S),exporter=company(seller.id,state),o=state.worldExpansion.internationalOrders[0];
  const plant=exporter.plants[0];plant.kind='integrated';plant.componentLines=[];
  if(!exporter.research.tree.done.includes('materials-1'))exporter.research.tree.done.push('materials-1');
  worldPlanSave(exporter,plant,'PRD-M12',quantity);
  exporter.auto=true;state.month=2;state.monthCommitted=ym(state.year,state.month)-1;
  worldProcessInternationalOrders(state,[],[o],new Set());
  return {order:o,stock:exporter.stock['PRD-R19'].q,shipments:state.worldExpansion.internationalShipments};
 };
 const reserved=kind==='delivery'?reserveTrial(10):null,spare=kind==='delivery'?reserveTrial(9):null;
 const openCommitment=worldProcurementCommitments(S,[buyer.id]).get(buyer.id);
 worldInternationalActOrder(S,seller.id,order.id,'approve');
 advance();worldInternationalResolveOrders(S);
 let t=S.worldExpansion.internationalShipments[0];if(!t||t.quantity<4)throw Error('cargo fixture '+order.result);
 const id=t.id,read=()=>S.worldExpansion.internationalShipments.find(x=>x.id===id),f=id=>company(id,S);
 const out={},reject=fn=>{try{fn();return false}catch{return true}},refused=fn=>{const snap=JSON.stringify(S);return reject(fn)&&JSON.stringify(S)===snap};
 if(kind==='delivery')out.automaticReserve=reserved.order.status==='REJECTED'&&reserved.stock===20&&!reserved.shipments.length
  &&spare.order.status==='PARTIAL'&&spare.order.sellerDecision==='AI'&&spare.stock===18&&spare.shipments[0]?.quantity===2;
 const clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const accept=q=>worldInternationalAcceptShipment(S,buyer.id,id,q);
 // Trade counts only merchandise receipts, not advances, freight or duties.
 // The statistics are geographical and must not resolve historical cargo owners.
 const trade=()=>{
  const partyAt=phase8InternationalCargoPartyAt;
  try{
   phase8InternationalCargoPartyAt=()=>{throw Error('Trade must not resolve cargo parties');};
   return phase8TradeByJurisdiction(S,ym(1900,1),ym(S.year,S.month));
  }finally{phase8InternationalCargoPartyAt=partyAt;}
 };
 const converted=q=>Number((BigInt(q*t.unitPriceSeller)*BigInt(t.sellerRate)+50000n)/100000n);
 const tradeMatches=(rows,expected)=>rows.reduce((n,r)=>n+r.exports,0)===expected
  &&rows.reduce((n,r)=>n+r.imports,0)===expected;
 const productIndex=()=>worldPhase3InternationalProductIndex(S,ym(S.year,S.month),ym(1900,1));
 const productRows=(idx,code)=>idx.rows.get(idx.key(code,'PRD-R19'));
 out.noTradeBeforeReceipt=trade().length===0&&productIndex().rows.size===0;
 const freightRows=()=>worldServiceActivity(S,'PRD-S03');
 const freightIndex=()=>worldPhase3ServiceMarketIndex(S,ym(S.year,S.month),ym(1900,1));
 out.freightBeforeReceipt=freightRows().length===0&&freightIndex().rows.size===0;
 const dispatchedCommitment=worldProcurementCommitments(S,[buyer.id]).get(buyer.id);
 out.importCommitments=openCommitment.ordered.get(order.productId)===order.quantity&&openCommitment.commitment===order.maxPaymentBuyer
  &&!dispatchedCommitment.ordered.size&&dispatchedCommitment.shipping.get(order.productId)===t.quantity;
 out.early=refused(()=>accept(1));
 while(ym(S.year,S.month)<t.dueAt)advance();
 if(t.credit){
  out.unfunded=refused(()=>accept(1));
  while(ym(S.year,S.month)<t.credit.dueMonth)advance();
  worldInternationalSettleCredit(S);
 }
 const original=structuredClone(t),qty=kind==='manual-full'?t.quantity:3;
 const lot=worldInternationalCargoPortion(t,0,qty);
 const rest=worldInternationalCargoPortion(t,qty,t.quantity);
 out.unauthorized=refused(()=>worldInternationalAcceptShipment(S,seller.id,id,1))&&refused(()=>accept(t.quantity+1));
 out.ui=worldInternationalTradePanel(buyer,true).includes('国際貨物を数量指定で検収');
 S.world.FR.fx*=1.2;worldMatchLedgerCurrencyRates(S);
 accept(qty);
 const partialCommitment=worldProcurementCommitments(S,[buyer.id]).get(buyer.id);
 out.importResidual=(partialCommitment.shipping.get(order.productId)??0)===t.quantity-qty;
 out.partialTrade=tradeMatches(trade(),converted(qty));
 const snap=JSON.stringify(S),idx=productIndex(),ex=productRows(idx,'FR'),im=productRows(idx,'UK');
 const frMarket=WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY.FR).marketId;
 const catalog=worldPhase3CatalogMarket(S,frMarket,'FR',{international:idx}).find(q=>q.productId==='PRD-R19');
 const groups=worldIndustryAggregate(S),pressure=worldPhase3MarketPressureIndex(S),planned=worldPhase3PlannedInputIndex(S);
 const withExports=worldIndependentSectorScores(S,'FR',groups,pressure,planned,idx);
 const withoutExports=worldIndependentSectorScores(S,'FR',groups,pressure,planned,{rows:new Map(),key:idx.key});
 const ukMarket=WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY.UK).marketId;
 const quarterState=structuredClone(S),quarterStart=(Math.floor(ym(S.year,S.month)/3)+1)*3;
 quarterState.year=Math.floor(quarterStart/12);quarterState.month=quarterStart%12+1;
 quarterState.monthCommitted=quarterStart-1;applyWorldHistory(quarterState);syncWorldIdentities(quarterState);
 const imports=worldPhase3ImportQuarterShares(quarterState,ukMarket,'UK'),share=imports.find(r=>r.productId===t.productId);
 const marketPanel=new DOMParser().parseFromString(worldPhase3PreviewForEngine(quarterState,WORLD_MARKET_BY_ID.get(ukMarket),'UK'),'text/html');
 out.importQuarter=worldPhase3ImportQuarterShares(S,ukMarket,'UK').length===0
  &&share?.totalQuantity===qty&&share.fromMonth===quarterStart-3&&share.toMonth===quarterStart-1
  &&share.sellers.length===1&&share.sellers[0].sellerId===seller.id&&share.sellers[0].shareBps===10000
  &&marketPanel.querySelector('[data-import-quarter-shares]')?.textContent.includes(seller.name);
 out.productMarket=ex?.exportQty===qty&&ex.exportBase===converted(qty)&&ex.importQty===0&&im?.importQty===qty&&im.importBase===converted(qty)&&im.exportQty===0&&catalog?.internationalExportQty===qty&&catalog.internationalExportBase===converted(qty)&&snap===JSON.stringify(S);
 out.actualExportEntrySignal=withExports.resource>withoutExports.resource&&V09_INDUSTRIES.filter(k=>k!=='resource').every(k=>withExports[k]===withoutExports[k]);
 if(kind==='delivery'){
  const entryState=structuredClone(S);entryState.year++;entryState.month=1;
  const annual=worldIndependentSectorScores(entryState,'FR'),monthly=worldIndependentSectorScores(entryState,'FR',undefined,undefined,undefined,worldPhase3InternationalProductIndex(entryState));
  out.annualExportSignal=annual.resource>monthly.resource&&V09_INDUSTRIES.filter(k=>k!=='resource').every(k=>annual[k]===monthly[k]);
 }
 out.first=f(buyer.id).stock[t.productId].q===qty&&f(buyer.id).stock[t.productId].v===lot.totalBuyer
  &&acc(f(seller.id),'worldShipmentStock')===rest.bookCost&&acc(f(buyer.id),'worldSupplierAdvances')===rest.prepaidBuyer
  &&-acc(f(seller.id),'worldCustomerAdvances')===rest.prepaidSeller&&acc(f(buyer.id),'worldImportDutyPrepaid')===rest.dutyBuyer
  &&worldInternationalWarehouseReservations(S.worldExpansion,warehouse.id)===rest.loadKg&&clean();
 out.immutable=['quantity','goodsSeller','prepaidSeller','prepaidBuyer','dutyBuyer','sellerRate','buyerRate','bookCost','freightSeller','fuelCost'].every(k=>t[k]===original[k]);
 const lots=worldInternationalReceiptLots(S,t),first=lots[0];
 out.receipt=lots.length===1&&first.id.startsWith('IPR-')&&first.quantity===qty&&first.totalBuyer===lot.totalBuyer
  &&f(buyer.id).stock[t.productId].internationalCostLayers?.[first.id]===worldInternationalMargin(lot);
 const freight=freightRows(),fi=freightIndex(),fr=fi.rows.get(fi.key('FR','PRD-S03'));
 const freightShare=worldPhase3ServiceQuarterShares(quarterState,frMarket,'FR').find(r=>r.productId==='PRD-S03');
 out.freightReceipt=freight.length===1&&freight[0].ref===first.id&&freight[0].providerId===seller.id
  &&freight[0].customerId===buyer.id&&freight[0].quantity===qty&&freight[0].amount===lot.freightSeller&&freight[0].month===first.receivedAt
  &&original.loadKg>original.quantity;
 out.freightMarket=fr?.quantity===qty&&fr.records===1&&fr.providers.get(seller.id)===qty
  &&!fi.rows.has(fi.key('UK','PRD-S03'))
  &&worldPhase3CatalogMarket(S,frMarket,'FR',{services:fi}).find(r=>r.productId==='PRD-S03')?.serviceObservedQuantity===qty;
 out.freightQuarter=freightShare?.totalQuantity===qty&&freightShare.sellers.length===1
  &&freightShare.sellers[0].sellerId===seller.id&&freightShare.sellers[0].shareBps===10000;
 const bad=structuredClone(S);bad.worldExpansion.internationalShipments[0].acceptances[0].quantity++;
 const missing=structuredClone(S);delete missing.worldExpansion.internationalShipments[0].acceptances;
 out.tamper=reject(()=>parsePayload(savePayload(bad)))&&reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));t=read();
 if(kind.endsWith('refund')){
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
  out.terminal=t.status==='DELIVERED'&&f(buyer.id).stock[t.productId].q===original.quantity
   &&f(buyer.id).stock[t.productId].v===original.totalBuyer
   &&['quantity','goodsSeller','bookCost','fuelCost','freightSeller','prepaidSeller','prepaidBuyer','dutyBuyer','totalBuyer'].every(k=>rows.reduce((n,r)=>n+r[k],0)===original[k]);
 }
 const expectedTrade=converted(qty)+(kind.endsWith('refund')||qty===original.quantity?0:converted(original.quantity-qty));
 out.finalTrade=tradeMatches(trade(),expectedTrade);
 const finalIndex=productIndex(),expectedQty=kind.endsWith('refund')?qty:original.quantity;
 const finalCommitment=worldProcurementCommitments(S,[buyer.id]).get(buyer.id);
 out.importTerminal=!finalCommitment.shipping.size&&!finalCommitment.ordered.size;
 out.finalProductMarket=productRows(finalIndex,'FR')?.exportQty===expectedQty&&productRows(finalIndex,'UK')?.importQty===expectedQty&&productRows(finalIndex,'FR')?.exportBase===expectedTrade;
 const finalFreight=freightRows(),expectedFreight=kind.endsWith('refund')?lot.freightSeller:original.freightSeller;
 out.freightTerminal=finalFreight.reduce((n,r)=>n+r.quantity,0)===expectedQty
  &&finalFreight.reduce((n,r)=>n+r.amount,0)===expectedFreight
  &&new Set(finalFreight.map(r=>r.ref)).size===finalFreight.length
  &&finalFreight.every(r=>r.providerId===seller.id&&r.customerId===buyer.id);
 out.closed=acc(f(seller.id),'worldShipmentStock')===0&&acc(f(buyer.id),'worldSupplierAdvances')===0
  &&acc(f(seller.id),'worldCustomerAdvances')===0&&acc(f(buyer.id),'worldImportDutyPrepaid')===0
  &&acc(f(buyer.id),'worldInternationalReceivable')===0&&acc(f(seller.id),'worldInternationalPayable')===0
  &&worldInternationalWarehouseReservations(S.worldExpansion,warehouse.id)===0;
 const before=JSON.stringify(S);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);
 out.replay=before===JSON.stringify(S)&&clean()&&tradeMatches(trade(),expectedTrade);
 return out;
}""",kind)
            assert all(v is True for v in result.values()),(kind,result)
            print("PASS international partial receipt",kind,result)
        assert not errors,errors
        browser.close()

if __name__=="__main__":
    main()
