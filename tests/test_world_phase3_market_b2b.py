"""Phase 3: actual demand-driven AI procurement and regional B2B prices."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"])
        page = browser.new_page()
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        result = page.evaluate("""() => {
          S=newWorldGame({country:'JP',name:'Phase 3 real orders'});
          S.year=1970;S.month=1;S.monthCommitted=ym(1970,1)-1;
          const seller=company(S.playerId),sp=seller.plants[0];
          const buyer=initFirm(S,{name:'Independent rice producer',country:'JP',seedBase:5000000});
          const bp=buyer.plants[0];
          sp.siteId='JP-TOK';bp.siteId='JP-YOK';
          // PRD-C02 requires an assembly site, not the legacy integrated plant.
          bp.kind='assembly';syncPlant(buyer);
          bp.componentLines=[];bp.lastProduced=0;
          for(const f of [seller,buyer]){
            if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
            for(const m of f.models)f.plans[m.id]=0;
          }
          const put=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
            f.stock[id]={q,v};
          };
          put(seller,'PRD-E16',1,1200);
          put(seller,'PRD-E17',1,300);
          put(seller,'PRD-R04',10,50);
          put(seller,'PRD-R23',8,80);
          put(buyer,'PRD-E20',1,120);
          applyWorldHistory(S);syncWorldIdentities(S);
          worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          worldInstallDomesticWarehouse(S,buyer.id,bp.id,'JP-YOKOHAMA-SHINKO');
          worldPlanSave(buyer,bp,'PRD-C02',2);
          buyer.auto=true;
          const recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-C02');
          const production=worldPhase3ConsumerProductionLimit(S,buyer,bp,recipe,2);
          const costPrice=worldPhase3RegionalB2BUnitPrice(S,seller,'PRD-R23','JP-YOK');
          const hot=structuredClone(S);
          hot.world.JP.inflation=.18;
          const highPrice=worldPhase3RegionalB2BUnitPrice(hot,company(seller.id,hot),'PRD-R23','JP-YOK');
          const empty=structuredClone(S);
          empty.world.JP.pop=0;
          const noDemand=worldPhase3ConsumerProductionLimit(empty,company(buyer.id,empty),
            company(buyer.id,empty).plants[0],recipe,2)===0;
          worldPlanDomesticPurchases(empty);
          const noPhantom=noDemand&&empty.worldExpansion.domesticOrders.length===0;
          const initialCash=acc(buyer,'cash');
          const sectorBefore=worldIndependentSectorScores(S,'JP');
          const beforeCatalogState=JSON.stringify(S),beforeCatalog=worldPhase3CatalogMarket(S,'MKT-14');
          const initialRice=beforeCatalog.find(q=>q.productId==='PRD-R23');
          const planIndex=worldPhase3PlannedInputIndex(S),groupKey=buyer.country+'|'+buyer.industry+'|'+worldFirmSizeBucket(buyer);
          const catalogPlan=initialRice.grossInputPlan===4&&initialRice.netInputPlan===4&&initialRice.stockQty===8&&initialRice.openOrders===0
            &&planIndex.groups.get(groupKey)?.get('PRD-R23')===4&&planIndex.byPlant.get(bp.id)===2&&planIndex.byFirm.get(buyer.id)?.get('PRD-R23')?.quantity===4&&beforeCatalogState===JSON.stringify(S);
          const wrongProduct=structuredClone(S),ws=company(seller.id,wrongProduct);
          const originalCost=consume(ws,'PRD-R23',8);post(ws,{otherExpense:originalCost},{materials:originalCost},'検証用指定品不足','operating',wrongProduct);
          post(ws,{materials:800},{cash:800},'検証用別商品','operating',wrongProduct);ws.stock['PRD-R24']={q:80,v:800};
          const wrongBefore=JSON.stringify(wrongProduct);worldPlanDomesticPurchases(wrongProduct);
          const exactDomestic=wrongProduct.worldExpansion.domesticOrders.length===0&&wrongBefore===JSON.stringify(wrongProduct);
          if(!exactDomestic)throw Error('domestic procurement substituted another product');
          worldPlanDomesticPurchases(S,[],planIndex);
          const afterRice=worldPhase3CatalogMarket(S,'MKT-14').find(q=>q.productId==='PRD-R23');
          const separatePlanOrder=afterRice.grossInputPlan===4&&afterRice.netInputPlan===0&&afterRice.openOrders===4&&afterRice.stockQty===8
            &&!worldPhase3NetInputIndex(S).byCity.get(worldPhase3CityProductKey('JP','JP-YOK','PRD-R23'));
          const sectorOrdered=worldIndependentSectorScores(S,'JP');
          const sectorPressure=sectorOrdered.resource>sectorBefore.resource&&['auto','manufacturing','trade','service'].every(k=>sectorOrdered[k]===sectorBefore[k]);
          const order=S.worldExpansion.domesticOrders[0];
          const openIndex=worldProcurementCommitments(S,[buyer.id]).get(buyer.id);
          const indexedOpen=openIndex.ordered.get('PRD-R23')===order.requestedQty&&openIndex.commitment===order.requestedQty*order.unitPrice+order.maxFreight;
          const requested=production===2&&highPrice>costPrice
            &&order?.requestedQty===4&&order.unitPrice===costPrice
            &&order.status==='OPEN'&&order.buyerDecision==='AI'
            &&acc(buyer,'cash')===initialCash&&!S.worldExpansion.domesticShipments.length;
          worldPlanDomesticPurchases(S);
          const once=S.worldExpansion.domesticOrders.length===1;
          const pending=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,1))
            .find(x=>x.productId==='PRD-R23');
          const observed=pending?.requestedQty===4&&pending.pendingQty===4;
          worldActOnDomesticOrder(S,seller.id,order.id,'approve');
          S.month++;
          worldResolveDomesticOrders(S);
          const cargo=S.worldExpansion.domesticShipments[0];
          const transitIndex=worldProcurementCommitments(S,[buyer.id]).get(buyer.id);
          const indexedTransit=transitIndex.commitment===0&&!transitIndex.ordered.size&&transitIndex.shipping.get('PRD-R23')===cargo.quantity;
          const dispatched=cargo?.status==='IN_TRANSIT'&&order.status==='FILLED'
            &&order.acceptedQty===4&&cargo.unitPrice===costPrice
            &&acc(buyer,'worldSupplierAdvances')===cargo.prepaid
            &&!seller.journals.some(j=>j.text.startsWith('国内実物流の到着'));
          S.month++;
          worldReceiveDomesticShipments(S);
          const actual=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,3))
            .find(x=>x.productId==='PRD-R23');
          const delivered=cargo.status==='DELIVERED'
            &&buyer.stock['PRD-R23'].q===4&&buyer.stock['PRD-R23'].v===cargo.prepaid
            &&!acc(buyer,'worldSupplierAdvances')
            &&actual?.deliveredQty===4&&actual.deliveredAmount===4*costPrice
            &&actual.realizedUnitPrice===costPrice;
          const closedCost=structuredClone(S);closedCost.month=4;closedCost.monthCommitted=ym(1970,4)-1;
          const domesticCost=worldPhase3DomesticReceiptIndex(closedCost),domesticRow=domesticCost.rows.get('JP|PRD-R23');
          const recipeCost=worldCatalogStandardCost(closedCost,'JP','PRD-C02',domesticCost);
          const domesticAcquisition=domesticRow?.amount===cargo.amount&&domesticRow.acquisitionAmount===cargo.prepaid&&domesticRow.quantity===cargo.quantity
            &&recipeCost.parts.find(x=>x.key==='PRD-R23')?.cost===Math.ceil(cargo.prepaid*WORLD_SUPPLEMENTAL_BY_ID.get('PRD-C02').inputs.find(x=>x[0]==='PRD-R23')[1]/cargo.quantity);
          const domesticCatalog=worldPhase3CatalogMarket(closedCost,'MKT-14').find(x=>x.productId==='PRD-R23');
          const domesticPriceSeparation=domesticCatalog.domesticRealizedUnitPrice===costPrice&&domesticCatalog.domesticAcquisitionUnitCost===Math.ceil(cargo.prepaid/cargo.quantity);
          const restoredCostState=parsePayload(savePayload(closedCost)),restoredDomestic=worldPhase3DomesticReceiptIndex(restoredCostState).rows.get('JP|PRD-R23');
          const domesticCostRestore=restoredDomestic?.acquisitionAmount===cargo.prepaid;
          if(!domesticAcquisition||!domesticPriceSeparation||!domesticCostRestore)throw Error('domestic acquisition cost regression');
          const directCost=worldDirectServiceQuarterCosts(closedCost),freightRow=directCost.providers.get(directCost.key(seller.id,'PRD-S03'));
          const expectedFreightCost=cargo.fuelBookCost;
          const directFreight=expectedFreightCost===undefined?!freightRow:freightRow?.quantity===cargo.quantity&&freightRow.cost===expectedFreightCost
            &&freightRow.fee===cargo.freightCost&&freightRow.reference===worldCatalogDesiredPrice(expectedFreightCost,cargo.quantity,500)
            &&worldPhase3CatalogMarket(closedCost,'MKT-14').find(r=>r.productId==='PRD-S03').serviceQuarterDirectReference===freightRow.reference;
          if(!directFreight)throw Error('actual freight direct cost regression');
          const currentQuarter=worldPhase3B2BQuarterShares(S,'MKT-14').length===0;
          const quarter=structuredClone(S);quarter.month=4;quarter.monthCommitted=ym(1970,4)-1;
          const quarterSnapshot=JSON.stringify(quarter),shares=worldPhase3B2BQuarterShares(quarter,'MKT-14');
          const share=shares.find(x=>x.productId==='PRD-R23');
          const quarterActual=share?.totalQuantity===4&&share.fromMonth===ym(1970,1)&&share.toMonth===ym(1970,3)
            &&share.sellers.length===1&&share.sellers[0].sellerId===seller.id&&share.sellers[0].shareBps===10000;
          const serviceMarket=worldPhase3CatalogMarket(quarter,'MKT-14').find(x=>x.productId==='PRD-S03');
          const serviceShare=worldPhase3ServiceQuarterShares(quarter,'MKT-14').find(x=>x.productId==='PRD-S03');
          const actualService=serviceMarket?.serviceObservedQuantity===4&&serviceShare?.totalQuantity===4
            &&serviceShare.sellers.length===1&&serviceShare.sellers[0].sellerId===seller.id&&serviceShare.sellers[0].shareBps===10000
            &&worldPhase3ServiceQuarterShares(S,'MKT-14').length===0;
          const serviceIndex=worldPhase3ServiceMarketIndex(quarter,ym(1970,3),ym(1969,4));
          const structure=worldIndustryAggregate(quarter),pressure=worldPhase3MarketPressureIndex(quarter),planned=worldPhase3PlannedInputIndex(quarter),foreign=worldPhase3InternationalProductIndex(quarter);
          const scoreWithService=worldIndependentSectorScores(quarter,'JP',structure,pressure,planned,foreign,serviceIndex);
          const scoreWithoutService=worldIndependentSectorScores(quarter,'JP',structure,pressure,planned,foreign,{rows:new Map(),key:serviceIndex.key});
          const serviceEntry=scoreWithService.service>scoreWithoutService.service&&V09_INDUSTRIES.filter(k=>k!=='service').every(k=>scoreWithService[k]===scoreWithoutService[k]);
          const observedShares=worldPhase3ObservedFirmQuarterShares(quarter),observedFirm=observedShares.get(seller.id);
          const observedQuarter=observedFirm?.share===1&&observedFirm.channels.some(x=>x.channel==='domestic'&&x.productId==='PRD-R23'&&x.shareBps===10000)
            &&observedFirm.channels.some(x=>x.channel==='service'&&x.productId==='PRD-S03'&&x.shareBps===10000)
            &&!worldPhase3ObservedFirmQuarterShares(S).has(seller.id);
          const qBuyer=company(buyer.id,quarter),qSeller=company(seller.id,quarter),qVal=maValuation(quarter,qBuyer);
          const proxy=phase8StrategicInputs(quarter,qBuyer,qSeller,qVal,new Map());
          const observedInput=phase8StrategicInputs(quarter,qBuyer,qSeller,qVal,new Map(),null,observedShares);
          const observedMA=proxy.marketShare===0&&observedInput.marketShare===1&&phase8StrategicScore(observedInput)>phase8StrategicScore(proxy);
          const quarterReadOnly=quarterSnapshot===JSON.stringify(quarter);
          const thirds=worldPhase3ShareBps(['C','B','A'].map(sellerId=>({sellerId,quantity:1})));
          const rounding=thirds.reduce((n,x)=>n+x.shareBps,0)===10000&&thirds.find(x=>x.sellerId==='A').shareBps===3334;
          const large=worldPhase3ShareBps([{sellerId:'A',quantity:Number.MAX_SAFE_INTEGER},{sellerId:'B',quantity:Number.MAX_SAFE_INTEGER}]);
          const exactLarge=large.every(x=>x.shareBps===5000);
          const saved=parsePayload(savePayload(S));
          const restoredQuarter=structuredClone(saved);restoredQuarter.month=4;
          const quarterRestored=JSON.stringify(worldPhase3B2BQuarterShares(restoredQuarter,'MKT-14'))===JSON.stringify(shares)
            &&JSON.stringify(worldPhase3ServiceQuarterShares(restoredQuarter,'MKT-14'))===JSON.stringify(worldPhase3ServiceQuarterShares(quarter,'MKT-14'));
          const restored=JSON.stringify(worldPhase3B2BMarketSnapshot(saved,'MKT-14',ym(1970,3)))
            ===JSON.stringify(worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,3)))
            &&!check(saved).length;
          const corrupted=structuredClone(saved);
          corrupted.worldExpansion.domesticShipments[0].unitPrice++;
          const tamper=(()=>{try{parsePayload(savePayload(corrupted));return false}catch{return true}})();
          const closedIndex=worldProcurementCommitments(S,[buyer.id]).get(buyer.id);
          const indexedClosed=!closedIndex.shipping.size&&!closedIndex.ordered.size&&closedIndex.commitment===0;
          const sectorCleared=worldIndependentSectorScores(S,'JP').resource===worldIndependentSectorScores(S,'JP',worldIndustryAggregate(S),{...worldPhase3MarketPressureIndex(S),orders:new Map()}).resource;
          return {exactDomestic,domesticAcquisition,domesticPriceSeparation,domesticCostRestore,requested,noPhantom,once,observed,dispatched,delivered,restored,tamper,indexedOpen,indexedTransit,indexedClosed,sectorPressure,sectorCleared,currentQuarter,quarterActual,quarterReadOnly,rounding,exactLarge,quarterRestored,catalogPlan,separatePlanOrder,actualService,serviceEntry,observedQuarter,observedMA};
        }""")
        assert all(result.values()), result
        wire_market = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Catalog copper wire market',era:2020});
 const buyer=initFirm(s,{name:'Wire buyer',country:'JP',industry:'manufacturing',seedBase:5000000});
 const seller=initFirm(s,{name:'Copper producer',country:'JP',industry:'manufacturing',seedBase:5000000});
 const bp=buyer.plants[0],sp=seller.plants[0],id='PRD-M05';
 for(const f of [buyer,seller]){
  f.auto=true;post(f,{cash:10000000},{capital:10000000},'検証用資本','financing',s);
  for(const m of f.models)f.plans[m.id]=0;
  const p=f.plants[0];p.siteId='JP-TOK';p.siteCountry='JP';p.kind='integrated';p.componentLines=[];p.lastProduced=0;syncPlant(f);
 }
 const put=(state,f,product,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物購入','operating',state);f.stock[product]={q,v};};
 put(s,buyer,id,1,10);put(s,seller,id,5,50);
 syncWorldIdentities(s);
 setWireProductionPlan(buyer,bp,4,id);setWireProductionPlan(seller,sp,3,id);
 const before=JSON.stringify(s),plans=worldPhase3PlannedInputIndex(s),net=worldPhase3NetInputIndex(s,plans),key=plans.key('JP',id);
 const planned=plans.wireByPlant.get(bp.id)===4&&plans.byFirm.get(buyer.id)?.get(id)?.quantity===4&&plans.byFirm.get(seller.id)?.get(id)?.quantity===3&&plans.planned.get(key)===7;
 const deficit=net.net.get(key)===3&&net.byCity.get(worldPhase3CityProductKey('JP','JP-TOK',id))===3;
 const catalog=worldPhase3CatalogMarket(s,'MKT-14').find(q=>q.productId===id);
 const published=catalog.grossInputPlan===7&&catalog.netInputPlan===3&&catalog.stockQty===6&&JSON.stringify(s)===before;
 const reserves=worldDomesticPlannedInput(s,seller,id)===3&&worldGrossInputReserveIndex(s).quantity(seller,id)===3;
 const legacy=structuredClone(s),lb=company(buyer.id,legacy);
 setWireProductionPlan(lb,lb.plants[0],4,'copper');
 const legacySeparate=!worldPhase3PlannedInputIndex(legacy).wireByPlant.has(bp.id)&&worldDomesticPlannedInput(legacy,lb,id)===0;
 const mixed=structuredClone(s),mb=company(buyer.id,mixed);
 worldPlanSave(mb,mb.plants[0],'PRD-C02',1);
 const mixedGuard=!worldPhase3PlannedInputIndex(mixed).wireByPlant.has(bp.id);
 const manual=structuredClone(s);company(buyer.id,manual).auto=false;
 const manualSafe=!worldPlanSameSitePurchases(manual).some(x=>x.buyerId===buyer.id&&x.productId===id);
 const routed=structuredClone(s),rb=company(buyer.id,routed),rs=company(seller.id,routed);
 rb.plants[0].siteId='JP-YOK';rb.plants[0].siteCountry='JP';
 for(const f of [rb,rs])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 put(routed,rs,'PRD-E16',1,1200);put(routed,rs,'PRD-E17',1,300);put(routed,rs,'PRD-R04',10,50);put(routed,rb,'PRD-E20',1,120);
 applyWorldHistory(routed);syncWorldIdentities(routed);
 worldRegisterDomesticRoute(routed,rs.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 worldInstallDomesticWarehouse(routed,rb.id,rb.plants[0].id,'JP-YOKOHAMA-SHINKO');
 worldPlanDomesticPurchases(routed);
 const order=routed.worldExpansion.domesticOrders.find(o=>o.buyerId===rb.id&&o.productId===id);
 const routedOrder=order?.requestedQty===2&&order.status==='OPEN'&&worldPhase3NetInputIndex(routed).net.get(key)===1;
 if(!routedOrder)throw Error('Wire routed order missing: '+JSON.stringify(order));
 routed.month++;worldResolveDomesticOrders(routed,[]);
 const shipment=routed.worldExpansion.domesticShipments.find(x=>x.orderId===order.id);
 const routedReserve=order.status==='FILLED'&&shipment?.quantity===2&&rs.stock[id].q===3&&worldPhase3NetInputIndex(routed).net.get(key)===1;
 if(!routedReserve)throw Error('Wire routed dispatch failed: '+JSON.stringify(order));
 routed.month++;worldReceiveDomesticShipments(routed,[]);
 const routedReceipt=shipment.status==='DELIVERED'&&rb.stock[id].q===3&&worldPhase3NetInputIndex(routed).net.get(key)===1&&!check(routed).length;
 const received=worldPlanSameSitePurchases(s).filter(x=>x.buyerId===buyer.id&&x.productId===id);
 const settlement=received.length===1&&received[0].quantity===2&&buyer.stock[id].q===3&&seller.stock[id].q===3&&received[0].amount>0;
 const remaining=worldPhase3NetInputIndex(s).net.get(key)===1&&!worldPlanSameSitePurchases(s).some(x=>x.buyerId===buyer.id&&x.productId===id);
 const restored=parsePayload(savePayload(s)),restore=company(buyer.id,restored).stock[id].q===3&&company(seller.id,restored).stock[id].q===3&&!check(restored).length;
 return {planned,deficit,published,reserves,legacySeparate,mixedGuard,manualSafe,routedOrder,routedReserve,routedReceipt,settlement,remaining,restore,accounts:!check(s).length&&!consolidate(s).errors.length};
}""")
        assert all(wire_market.values()),wire_market
        print("PASS catalog wire input demand, protected copper and actual procurement:",len(wire_market),flush=True)
        local_nonmass = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Same-site non-mass trade'}),buyer=initFirm(s,{name:'Local equipment maker',country:'JP',industry:'manufacturing',seedBase:5000000}),seller=initFirm(s,{name:'Local parts maker',country:'JP',industry:'manufacturing',seedBase:5000000});
 const bp=buyer.plants[0],sp=seller.plants[0],id='PRD-M33',recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-E06');
 bp.siteId=sp.siteId='JP-TOK';buyer.auto=seller.auto=true;
 if(!buyer.research.tree.done.includes(recipe.tech))buyer.research.tree.done.push(recipe.tech);
 for(const f of [buyer,seller])for(const model of f.models)f.plans[model.id]=0;
 bp.componentLines=[];syncPlant(buyer);syncPlant(seller);syncWorldIdentities(s);
 worldPlanSave(buyer,bp,recipe.id,1);
 post(seller,{materials:100},{cash:100},'検証用部品在庫','operating',s);seller.stock[id]={q:10,v:100};
 const wrong=structuredClone(s),wrongSeller=company(seller.id,wrong);
 const used=consume(wrongSeller,id,10);post(wrongSeller,{otherExpense:used},{materials:used},'検証用指定品不足','operating',wrong);
 post(wrongSeller,{materials:1000},{cash:1000},'検証用別商品','operating',wrong);wrongSeller.stock['PRD-M34']={q:100,v:1000};
 const wrongBefore=JSON.stringify(wrong),exactLocal=worldPlanSameSitePurchases(wrong).length===0&&wrongBefore===JSON.stringify(wrong);
 const manual=structuredClone(s);company(seller.id,manual).auto=false;
 const manualBefore=JSON.stringify(manual),manualProtected=worldPlanSameSitePurchases(manual).length===0&&manualBefore===JSON.stringify(manual);
 const reserved=structuredClone(s),rs=company(seller.id,reserved),rp=rs.plants[0];
 if(!rs.research.tree.done.includes(recipe.tech))rs.research.tree.done.push(recipe.tech);
 rp.componentLines=[];worldPlanSave(rs,rp,recipe.id,5);
 const reservedBefore=JSON.stringify(reserved),ownReserve=worldPlanSameSitePurchases(reserved).length===0&&reservedBefore===JSON.stringify(reserved);
 const priced=structuredClone(s),ps=company(seller.id,priced),pb=company(buyer.id,priced),store=company(priced.playerId,priced);
 store.plants[0].siteId=bp.siteId;syncWorldIdentities(priced);
 worldLocalPhysicalDelivery(priced,ps.id,ps.plants[0].id,store.id,store.plants[0].id,id,1,100);
 const sameMonth=worldPhase3CatalogMarket(priced,'MKT-14').find(x=>x.productId===id);
 priced.month=2;priced.monthCommitted=ym(priced.year,priced.month)-1;
 const catalog=worldPhase3CatalogMarket(priced,'MKT-14').find(x=>x.productId===id),plain=worldPhase3RegionalB2BUnitPrice(priced,ps,id,bp.siteId);
 const reference=worldPlanSameSitePurchases(priced).find(x=>x.productId===id);
 const feedback=sameMonth.domesticReceiptQty===0&&sameMonth.domesticRealizedUnitPrice===null
  &&catalog.domesticReceiptQty===1&&catalog.domesticRealizedUnitPrice===100
  &&reference?.buyerId===pb.id&&reference.unitPrice===plain+1&&!check(parsePayload(savePayload(priced))).length;
 const bc=acc(buyer,'cash'),sc=acc(seller,'cash'),price=worldPhase3RegionalB2BUnitPrice(s,seller,id,bp.siteId);
 const receipts=worldPlanSameSitePurchases(s),receipt=receipts.find(x=>x.productId===id);
 const actual=receipts.length===1&&receipt?.quantity===2&&receipt.unitPrice===price&&buyer.stock[id].q===2&&seller.stock[id].q===8
  &&bc-acc(buyer,'cash')===receipt.amount&&acc(seller,'cash')-sc===receipt.amount;
 const once=worldPlanSameSitePurchases(s).length===0;
 const monthly=worldPhase3B2BMarketSnapshot(s,'MKT-14').find(x=>x.productId===id);
 const observed=monthly?.deliveredQty===2&&monthly.realizedUnitPrice===price;
 const saved=parsePayload(savePayload(s));saved.month=4;
 const share=worldPhase3B2BQuarterShares(saved,'MKT-14').find(x=>x.productId===id);
 const quarter=share?.totalQuantity===2&&share.sellers.length===1&&share.sellers[0].sellerId===seller.id&&share.sellers[0].shareBps===10000;
 return {exactLocal,manualProtected,ownReserve,actual,once,observed,quarter,feedback,books:!check(s).length};
}""")
        assert all(local_nonmass.values()),local_nonmass
        print("PASS same-site independent non-mass input trade, manual protection and actual receipt shares:",len(local_nonmass),flush=True)
        full_catalog=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'All product market detail'}),before=JSON.stringify(s),rows=worldPhase3CatalogMarket(s,'MKT-14');
 const html=worldPhase3PreviewForEngine(s,WORLD_MARKET_BY_ID.get('MKT-14'),'JP');
 const ids=[...html.matchAll(/data-catalog-product="([^"]+)"/g)].map(m=>m[1]);
 return {all:ids.length===150&&new Set(ids).size===150&&WORLD_PRODUCTS.every(p=>ids.includes(p.id)),
  table:html.includes('data-full-catalog-market'),service:rows.filter(q=>q.category==='service').length===15&&rows.filter(q=>q.category==='service').every(q=>q.stockQty===null&&q.grossInputPlan===null),
  physical:rows.filter(q=>q.category!=='service').length===135&&rows.filter(q=>q.category!=='service').every(q=>Number.isSafeInteger(q.stockQty)),
  readOnly:JSON.stringify(s)===before};
}""")
        assert all(full_catalog.values()),full_catalog
        print("PASS all 150 catalog market rows, service nulls and read-only rendering:",len(full_catalog),flush=True)
        asking_prices=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Quarterly corporate asking prices'}),id='PRD-M05',other='PRD-C01';
 for(const f of s.firms)f.auto=false;
 const f=initFirm(s,{name:'Independent supplier',country:'JP',industry:'manufacturing',seedBase:600000});
 f.plants[0].siteId='JP-TOK';f.auto=true;
 const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用商品仕入','operating',s);f.stock[id]={q,v};};
 put(id,10,1000);syncPlant(f);syncWorldIdentities(s);
 const player=company(s.playerId,s);post(player,{materials:100},{cash:100},'検証用商品仕入','operating',s);player.stock[id]={q:1,v:100};
 const playerQuote=worldPhase3RegionalB2BUnitPrice(s,player,id,'JP-TOK');
 const before=s.seq,cash=acc(f,'cash'),inventory=acc(f,'materials');
 worldRefreshCatalogDesiredPrices(s);
 const r=f.catalogDesiredPrices[id],first=r.price===105&&r.costValue===1000&&r.costQuantity===10&&r.marginBps===500;
 const readonly=s.seq===before&&acc(f,'cash')===cash&&acc(f,'materials')===inventory
  &&worldCatalogCurrentDesiredPrice(s,player,id)===105&&worldCatalogAutonomousDesiredPrice(s,player,id)===null
  &&worldPhase3RegionalB2BUnitPrice(s,player,id,'JP-TOK')===playerQuote;
 const initial=worldPhase3RegionalB2BUnitPrice(s,f,id,'JP-TOK');
 post(f,{materials:100},{cash:100},'検証用商品仕入','operating',s);f.stock[id].q+=10;f.stock[id].v+=100;
 s.month=2;worldRefreshCatalogDesiredPrices(s);
 const fixed=JSON.stringify(f.catalogDesiredPrices[id])===JSON.stringify(r)&&worldCatalogCurrentDesiredPrice(s,f,id)===105;
 const market=worldPhase3RegionalB2BUnitPrice(s,f,id,'JP-TOK')>=105&&initial>=105;
 put(other,2,40);worldRefreshCatalogDesiredPrices(s);
 const newLine=f.catalogDesiredPrices[other].price===21&&f.catalogDesiredPrices[other].month===ym(s.year,s.month);
 const snapshot=JSON.stringify(f.catalogDesiredPrices);worldRefreshCatalogDesiredPrices(s);
 const repeat=JSON.stringify(f.catalogDesiredPrices)===snapshot;
 s.month=4;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const renewed=f.catalogDesiredPrices[id].price===58&&f.catalogDesiredPrices[id].quarter===ym(s.year,4)&&worldCatalogCurrentDesiredPrice(s,f,id)===58;
 const currentFloor=(()=>{post(f,{materials:1000},{cash:1000},'検証用商品仕入','operating',s);f.stock[id].q+=1;f.stock[id].v+=1000;return worldPhase3RegionalB2BUnitPrice(s,f,id,'JP-TOK')>=Math.ceil(f.stock[id].v/f.stock[id].q*1.05)&&f.catalogDesiredPrices[id].price===58;})();
 const save=parsePayload(savePayload(s)),restore=JSON.stringify(company(f.id,save).catalogDesiredPrices)===JSON.stringify(f.catalogDesiredPrices)&&!check(save).length;
 const rejects=mutate=>{const x=structuredClone(s);mutate(company(f.id,x).catalogDesiredPrices[id]);try{parsePayload(savePayload(x));return false}catch(e){return e.message.includes('商品希望価格')}};
 const audit=rejects(r=>r.price++)&&rejects(r=>r.quarter++)&&rejects(r=>r.marginBps++)&&rejects(r=>r.costQuantity=0);
 return {first,readonly,fixed,market,newLine,repeat,renewed,currentFloor,restore,audit};
}""")
        assert len(asking_prices)==10 and all(asking_prices.values()),asking_prices
        print("PASS quarterly catalog corporate asking prices, markup, actual cost floor and save:",len(asking_prices),flush=True)
        manual_catalog = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Manual corporate quarterly catalog prices'}),f=company(s.playerId,s);
 const products=WORLD_PRODUCTS.filter(p=>p.category!=='service');
 const initialCash=acc(f,'cash');
 post(f,{materials:products.length*100},{cash:products.length*100},'検証用全現物品目仕入','operating',s);
 for(const p of products){
  const old=f.stock[p.id]??{q:0,v:0};
  f.stock[p.id]={q:old.q+1,v:old.v+100};
 }
 const before=s.seq,stock=JSON.stringify(f.stock),cash=acc(f,'cash'),materials=acc(f,'materials');
 worldRefreshCatalogDesiredPrices(s);
 const all=products.length===135&&products.every(p=>worldCatalogCurrentDesiredPrice(s,f,p.id)===
  worldCatalogDesiredPrice(f.stock[p.id].v,f.stock[p.id].q,500));
 const service=WORLD_PRODUCTS.filter(p=>p.category==='service').every(p=>!f.catalogDesiredPrices[p.id]);
 const manual=products.every(p=>worldCatalogAutonomousDesiredPrice(s,f,p.id)===null);
 const unchanged=s.seq===before&&JSON.stringify(f.stock)===stock&&acc(f,'cash')===cash&&acc(f,'materials')===materials&&initialCash-cash===products.length*100;
 const id='PRD-M05',first=JSON.stringify(f.catalogDesiredPrices[id]);
 post(f,{materials:1000},{cash:1000},'検証用追加仕入','operating',s);f.stock[id].q++;f.stock[id].v+=1000;
 s.month=2;worldRefreshCatalogDesiredPrices(s);const frozen=JSON.stringify(f.catalogDesiredPrices[id])===first;
 s.month=4;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const renewed=worldCatalogCurrentDesiredPrice(s,f,id)===worldCatalogDesiredPrice(f.stock[id].v,f.stock[id].q,500)
  &&f.catalogDesiredPrices[id].quarter===ym(s.year,4);
 const saved=parsePayload(savePayload(s)),restored=JSON.stringify(company(f.id,saved).catalogDesiredPrices)===JSON.stringify(f.catalogDesiredPrices)&&!check(saved).length;
 return {all,service,manual,unchanged,frozen,renewed,restored};
}""")
        assert len(manual_catalog)==7 and all(manual_catalog.values()),manual_catalog
        print("PASS all 135 physical catalog reference prices for manual firm, quarter, no forced pricing and save:",len(manual_catalog),flush=True)
        cost_policy=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Catalog cost and corporate policy'}),f=company(s.playerId,s);
 for(const x of s.firms)x.auto=false;
 const seller=initFirm(s,{name:'Actual input supplier',country:'JP',industry:'manufacturing',seedBase:5000000});
 seller.plants[0].siteId=f.plants[0].siteId='JP-TOK';syncPlant(seller);syncPlant(f);syncWorldIdentities(s);
 const put=(id,q,v)=>{post(seller,{materials:v},{cash:v},'検証用商品仕入','operating',s);seller.stock[id]={q,v};};
 put('PRD-M03',10,1000);put('PRD-M33',10,500);
 worldLocalPhysicalDelivery(s,seller.id,seller.plants[0].id,f.id,f.plants[0].id,'PRD-M03',2,101);
 worldLocalPhysicalDelivery(s,seller.id,seller.plants[0].id,f.id,f.plants[0].id,'PRD-M33',2,50);
 const q=ym(s.year,s.month),initialCash=acc(f,'cash'),initialStock=JSON.stringify(f.stock),seq=s.seq;
 worldRefreshCatalogDesiredPrices(s);
 const original=f.catalogDesiredPrices['PRD-M03'],noPolicy=original.marginBps===500;
 const rejects=fn=>{try{fn();return false}catch(e){return true}};
 const permission=rejects(()=>worldSetCatalogMarkup(s,seller,1500))&&rejects(()=>worldSetCatalogMarkup(s,f,501));
 const pending=worldSetCatalogMarkup(s,f,1000)===q+3&&worldSetCatalogMarkup(s,f,1500)===q+3
  &&f.catalogMarkupHistory.length===1&&worldCatalogMarkupAt(f,q)===500;
 s.month=2;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);
 const before=JSON.stringify(s),index=worldPhase3DomesticReceiptIndex(s);
 const r=worldCatalogStandardCost(s,'JP','PRD-E06',index),expected=Math.max(1,localFromBase(105*eraCostFactor(s.year),'JP',s));
 const exact=r.material===403&&r.processing===expected&&r.total===403+expected&&r.parts.every(p=>p.source==='DOMESTIC_RECEIPT');
 const unrelated=worldCatalogStandardCost(s,'US','PRD-E06',index).total===null;
 const unknown=worldCatalogStandardCost(s,'JP','PRD-M06',index).total===null;
 const legacy=worldCatalogStandardCost(s,'JP','PRD-M03',index);
 const legacyNode=s.supplyNetwork.nodes.find(n=>n.npc&&n.country==='JP'&&n.type==='steel');
 const legacyExact=legacy.total===localFromBase(supplierPriceBase(s,legacyNode,true)*2,'JP',s)+Math.max(1,localFromBase(12*eraCostFactor(s.year),'JP',s));
 const readonly=JSON.stringify(s)===before;
 worldRefreshCatalogDesiredPrices(s);
 const frozen=JSON.stringify(f.catalogDesiredPrices['PRD-M03'])===JSON.stringify(original);
 s.month=4;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const updated=f.catalogDesiredPrices['PRD-M03'],renewed=updated.marginBps===1500&&updated.price===worldCatalogDesiredPrice(updated.costValue,updated.costQuantity,1500);
 const noAccounting=acc(f,'cash')===initialCash&&JSON.stringify(f.stock)===initialStock&&s.seq===seq;
 const expired=worldCatalogStandardCost(s,'JP','PRD-E06',worldPhase3DomesticReceiptIndex(s)).total===null;
 const tamper=(()=>{const x=structuredClone(s);company(f.id,x).catalogMarkupHistory[0].bps=1600;return rejects(()=>worldValidateCatalogDesiredPrices(x));})();
 const restored=!check(parsePayload(savePayload(s))).length&&JSON.stringify(company(f.id,parsePayload(savePayload(s))).catalogMarkupHistory)===JSON.stringify(f.catalogMarkupHistory);
 return {noPolicy,permission,pending,exact,unrelated,unknown,legacyExact,readonly,frozen,renewed,noAccounting,expired,tamper,restored};
}""")
        assert len(cost_policy)==14 and all(cost_policy.values()),cost_policy
        print("PASS actual-input standard costs, regional isolation, quarterly corporate policy and audited restore:",len(cost_policy),flush=True)
        full_physical_trade=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',era:2020,name:'All physical catalog paid transfer'}),buyer=company(s.playerId,s);
 const seller=initFirm(s,{name:'Test catalog distributor',country:'JP',industry:'trade',seedBase:5000000});
 buyer.plants[0].siteId=seller.plants[0].siteId='JP-TOK';syncPlant(buyer);syncPlant(seller);syncWorldIdentities(s);
 const products=WORLD_PRODUCTS.filter(p=>p.category!=='service'),opening=new Map(),receipts=[];
 // Funded fixture inventory only: the actual trade uses the normal receipt,
 // stock consumption, accounting and legal-company settlement engine.
 for(const p of products){
  const stock=seller.stock[p.id]??={q:0,v:0};
  post(seller,{materials:200},{cash:200},'検証用現物在庫の有償準備','operating',s);stock.q+=2;stock.v+=200;
  opening.set(p.id,{sq:stock.q,sv:stock.v,bq:buyer.stock[p.id]?.q??0,bv:buyer.stock[p.id]?.v??0,cost:worldStockBookPortion(stock,1)});
 }
 const sellerCash=acc(seller,'cash'),buyerCash=acc(buyer,'cash'),saleBefore=acc(seller,'sales'),cogsBefore=acc(seller,'cogs');
 for(const p of products)receipts.push(worldLocalPhysicalDelivery(s,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,p.id,1,150));
 const all=receipts.length===135&&new Set(receipts.map(r=>r.productId)).size===135&&receipts.every(r=>r.quantity===1&&r.amount===150&&r.bookCost===opening.get(r.productId).cost);
 const inventory=receipts.every(r=>{const o=opening.get(r.productId),a=seller.stock[r.productId],b=buyer.stock[r.productId];return a.q===o.sq-1&&a.v===o.sv-r.bookCost&&b.q===o.bq+1&&b.v===o.bv+150});
 const amount=135*150,cost=receipts.reduce((n,r)=>n+r.bookCost,0);
 const cash=acc(seller,'cash')===sellerCash+amount&&acc(buyer,'cash')===buyerCash-amount;
 const accounting=acc(seller,'sales')===saleBefore-amount&&acc(seller,'cogs')===cogsBefore+cost;
 const audit=validateWorldPhysicalDeliveries(s)&&!check(s).length&&!consolidate(s).errors.length;
 const costMonth=structuredClone(s);costMonth.month=2;costMonth.monthCommitted=ym(costMonth.year,2)-1;applyWorldHistory(costMonth);
 const allReceipts=worldPhase3DomesticReceiptIndex(costMonth),allLanded=worldCatalogLandedInputIndex(costMonth);
 const costBefore=JSON.stringify(costMonth),ids=[...WORLD_SUPPLEMENTAL_BY_ID.keys(),WIRE_RECIPE.productId];
 const covered=ids.length===105&&new Set(ids).size===105;
 const exactCosts=ids.every(id=>{
  const recipe=WORLD_SUPPLEMENTAL_BY_ID.get(id),inputs=recipe?.inputs??[[WIRE_RECIPE.inputProductId,WIRE_RECIPE.inputPerUnit]];
  const cost=worldCatalogStandardCost(costMonth,'JP',id,allReceipts,allLanded);
  if(!cost)return false;
  return inputs.every(([key,quantity])=>{
   const part=cost.parts.find(p=>p.key===key);
   if(WORLD_PRODUCT_BY_ID.has(key))return part?.qty===quantity&&part.cost===150*quantity&&part.source==='DOMESTIC_RECEIPT';
   const node=costMonth.supplyNetwork.nodes.find(n=>n.npc&&n.country==='JP'&&n.type===key);
   const expected=node&&costMonth.npcSupplyV033?.markets?.JP?.[key]?localFromBase(supplierPriceBase(costMonth,node,true)*quantity,'JP',costMonth):null;
   return expected===null?cost.missing.includes(key):part?.cost===expected&&part.source==='LEGACY_NPC_QUOTE';
  })&&(cost.missing.length?cost.total===null:cost.total===cost.parts.reduce((n,p)=>n+p.cost,0)+cost.processing);
 });
 const exactMissing=ids.every(id=>{
  const recipe=WORLD_SUPPLEMENTAL_BY_ID.get(id),inputs=recipe?.inputs??[[WIRE_RECIPE.inputProductId,WIRE_RECIPE.inputPerUnit]],input=inputs.find(([key])=>WORLD_PRODUCT_BY_ID.has(key));
  if(!input)return true;
  const reduced={...allReceipts,rows:new Map(allReceipts.rows)};reduced.rows.delete(reduced.key('JP',input[0]));
  const cost=worldCatalogStandardCost(costMonth,'JP',id,reduced,allLanded);
  return cost?.total===null&&cost.missing.includes(input[0])&&!cost.parts.some(p=>p.key===input[0]);
 });
 const costReadonly=costBefore===JSON.stringify(costMonth);
 // Actual second closed month: all 135 paid exact-product receipts are
 // repriced. Assert each recipe's exact input sensitivity, not just one quote.
 const changed=structuredClone(costMonth),cs=company(seller.id,changed),cb=company(buyer.id,changed);
 for(const p of products)worldLocalPhysicalDelivery(changed,cs.id,cs.plants[0].id,cb.id,cb.plants[0].id,p.id,1,250);
 changed.month=3;changed.monthCommitted=ym(changed.year,3)-1;applyWorldHistory(changed);
 const changedReceipts=worldPhase3DomesticReceiptIndex(changed),changedLanded=worldCatalogLandedInputIndex(changed);
 let priceInputs=0;
 const priceSensitive=ids.every(id=>{
  const first=worldCatalogStandardCost(costMonth,'JP',id,allReceipts,allLanded);
  const second=worldCatalogStandardCost(changed,'JP',id,changedReceipts,changedLanded);
  return first.parts.every(p=>{
   if(!WORLD_PRODUCT_BY_ID.has(p.key))return true;
   priceInputs++;return second.parts.find(q=>q.key===p.key)?.cost-p.cost===100*p.qty;
  });
 })&&priceInputs>100;
 const joint1=worldCatalogJointStandardCosts(costMonth,'JP',allReceipts,allLanded);
 const joint2=worldCatalogJointStandardCosts(changed,'JP',changedReceipts,changedLanded);
 const jointSum=(x,n)=>Object.values(x[n]).reduce((a,b)=>a+b,0)===x.batchTotal;
 const jointCost=joint1&&joint2&&joint2.batchTotal-joint1.batchTotal===300
  &&[joint1,joint2].every(x=>jointSum(x,'two')&&jointSum(x,'three')&&x.two.dieselCost===0);
 const jointRows=worldPhase3CatalogMarket(changed,'MKT-14','JP');
 const jointDisplay=['PRD-M15','PRD-M17','PRD-M16'].every((id,i)=>{
  const row=jointRows.find(r=>r.productId===id),key=['gasolineCost','byproductCost','dieselCost'][i];
  return row.jointThreeStandardCost===joint2.three[key]&&row.jointTwoStandardCost===(i===2?null:joint2.two[key]);
 });
 const noCrude={...changedReceipts,rows:new Map(changedReceipts.rows)};noCrude.rows.delete(noCrude.key('JP','PRD-R05'));
 const jointMissing=worldCatalogJointStandardCosts(changed,'JP',noCrude,changedLanded)===null;
 const allocationBoundaries=[0,1,2,3,4,5,100,Number.MAX_SAFE_INTEGER].every(total=>[2,3].every(n=>{
  const a=worldRefineryCostAllocation(total,n);return Object.values(a).reduce((x,y)=>x+y,0)===total&&a.byproductCost===Math.floor(total/n)&&a.dieselCost===(n===3?Math.floor((total-a.byproductCost)/2):0);
 }));
 const repricedBooks=!check(changed).length&&!consolidate(changed).errors.length;
 const wireId=WIRE_RECIPE.productId,legacyKey=WIRE_RECIPE.inputStockKey;
 const legacy=worldCatalogStandardCost(changed,'JP',wireId,changedReceipts,changedLanded,legacyKey);
 const node=changed.supplyNetwork.nodes.find(n=>n.npc&&n.country==='JP'&&n.type===legacyKey);
 const legacyExact=legacy.parts.length===1&&legacy.parts[0].key===legacyKey&&legacy.parts[0].source==='LEGACY_NPC_QUOTE'
  &&legacy.material===localFromBase(supplierPriceBase(changed,node,true)*WIRE_RECIPE.inputPerUnit,'JP',changed)&&legacy.total===legacy.material+legacy.processing;
 const noCopper={...changedReceipts,rows:new Map(changedReceipts.rows)};noCopper.rows.delete(noCopper.key('JP',WIRE_RECIPE.inputProductId));
 const wireExactOnly=worldCatalogStandardCost(changed,'JP',wireId,noCopper,changedLanded).total===null
  &&worldCatalogStandardCost(changed,'JP',wireId,noCopper,changedLanded,legacyKey).total===legacy.total;
 const legacyDisplay=jointRows.filter(r=>r.legacyWireStandardCost!==null).length===1&&jointRows.find(r=>r.productId===wireId).legacyWireStandardCost===legacy.total;
 const invalidWire=()=>{try{worldCatalogStandardCost(changed,'JP',wireId,changedReceipts,changedLanded,'PRD-R02');return false}catch(e){return e.message.includes('銅線原料指定')}};
 const costMatrix={covered,exactCosts,exactMissing,costReadonly,priceSensitive,jointCost,jointDisplay,jointMissing,allocationBoundaries,repricedBooks,legacyExact,wireExactOnly,legacyDisplay,invalidWire:invalidWire()};
 if(!Object.values(costMatrix).every(Boolean))throw Error('all recipe exact cost '+JSON.stringify(costMatrix));
 console.log('PASS all 105 recipes, actual input repricing, joint allocation and explicit legacy wire: 14/14; '+priceInputs+' catalog input sensitivities');
 const month=ym(s.year,s.month);s.month=4;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);
 const quarter=worldPhase3B2BQuarterShares(s,'MKT-14','JP');
 const shares=quarter.length===135&&quarter.every(r=>r.fromMonth===month&&r.totalQuantity===1&&r.sellers.length===1&&r.sellers[0].sellerId===seller.id&&r.sellers[0].shareBps===10000);
 const clean=!check(s).length;
 const restored=!check(parsePayload(savePayload(s))).length;
 return {all,inventory,cash,accounting,audit,shares,clean,restored};
}""")
        assert len(full_physical_trade)==8 and all(full_physical_trade.values()),full_physical_trade
        print("PASS all 135 physical products, actual same-site trades from funded fixture inventory, stock, cash, books, quarterly shares and restore:",len(full_physical_trade),flush=True)
        service_market=page.evaluate("""()=>{
 function inspectService(s,id){
 const records=worldServiceActivity(s,id),dates=records.map(r=>r.month);
 if(!records.length)return false;
 const min=Math.min(...dates),max=Math.max(...dates),before=JSON.stringify(s);
 const a=worldPhase3ServiceMarketIndex(s,max,min),all=[...a.rows.entries()].filter(([k])=>k.endsWith('|'+id)),users=[...a.usage.entries()].filter(([k])=>k.endsWith('|'+id)),external=[...a.external.entries()].filter(([k])=>k.endsWith('|'+id)),fees=[...a.fees.entries()].filter(([k])=>k.endsWith('|'+id));
 const sum=xs=>xs.reduce((n,[,r])=>n+r.quantity,0),known=x=>s.firms.some(f=>f.id===x);
 const expectedProvider=records.filter(r=>known(r.providerId)).reduce((n,r)=>n+r.quantity,0),expectedUsers=records.filter(r=>known(r.customerId)).reduce((n,r)=>n+r.quantity,0),expectedExternal=records.filter(r=>r.providerId===null&&known(r.customerId)).reduce((n,r)=>n+r.quantity,0);
 const priceExcluded=['PRD-S01','PRD-S02','PRD-S03','PRD-S05','PRD-S06','PRD-S09','PRD-S15'].includes(id);
 return sum(all)===expectedProvider&&sum(users)===expectedUsers&&sum(external)===expectedExternal
  &&(priceExcluded?fees.length===0:fees.every(([,r])=>r.feeUnitPrice===Math.round(r.amount/r.quantity)&&r.amount>0))
  &&JSON.stringify(s)===before&&[...worldPhase3ServiceMarketIndex(s,min-1,min-1).rows.keys()].every(k=>!k.endsWith('|'+id));
}
 const results={};
 function subsidiary(s,name){
  const parent=company(s.playerId,s),capital=60000000,payer=s.seq;
  post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',s);
  const f=initFirm(s,{name,country:parent.country,industry:'service',seedBase:600000,publicOwnership:false});
  f.owners=[{id:parent.id,econ:1,vote:1}];
  registerEquityLink(s,{parentId:parent.id,childId:f.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:payer,childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,parent.country,s),cashAcquiredBase:baseFromLocal(acc(f,'cash'),f.country,s)});
  syncWorldIdentities(s);return f;
 }
 const s=newWorldGame({country:'JP',name:'Service actual receipt matrix'}),parent=company(s.playerId,s),provider=subsidiary(s,'Property and bank');
 const bankReceipt=worldOpenBankDeposit(s,parent.id,provider.id,10000);
 results.deposit=inspectService(s,'PRD-S05')&&bankReceipt.principal===10000&&!worldPhase3ServiceMarketIndex(s,ym(s.year,s.month)).fees.size;
 const plant=provider.plants[0];provider.staff.sales=Math.max(provider.staff.sales,5);
 for(const [id,q,fee] of [['PRD-S12',1,23000],['PRD-S14',2,1800]]){
  const t=worldOfferPropertyService(s,parent.id,provider.id,plant.id,id,q,fee);
  worldActOnPropertyService(s,provider.id,t.id,'accept');
 }
 worldSettlePropertyServices(s,[]);
 results.rent=inspectService(s,'PRD-S12');results.hotel=inspectService(s,'PRD-S14');
 const m=ym(s.year,s.month),idx=worldPhase3ServiceMarketIndex(s,m);
 results.rates=idx.fees.get('JP|PRD-S12').feeUnitPrice===23000&&idx.fees.get('JP|PRD-S14').feeUnitPrice===1800;
 s.month=2;s.monthCommitted=m;applyWorldHistory(s);
 results.propertyRestore=!check(parsePayload(savePayload(s))).length;
 s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);
 const rows=worldPhase3CatalogMarket(s,'MKT-14'),rent=rows.find(r=>r.productId==='PRD-S12');
 results.quarter=rent.serviceQuarterFeeUnitPrice===23000&&rent.serviceObservedQuantity===null;
 const prev=JSON.stringify(s),html=worldPhase3PreviewForEngine(s,WORLD_MARKET_BY_ID.get('MKT-14'),'JP');
 results.render=html.includes('data-service-market')&&JSON.stringify(s)===prev;
 for(const [country,routeId,year,month,id] of [['JP','RAIL-JP-TOK-NGO',1970,1,'PRD-S01'],['UK','RAIL-UK-LON-FR-PAR',2000,1,'PRD-S02']]){
  const game=newWorldGame({country,name:'Real passenger services'}),f=company(game.playerId,game),route=WORLD_PASSENGER_ROUTES[routeId],p=f.plants[0];
  game.year=year;game.month=month;game.monthCommitted=ym(year,month)-1;applyWorldHistory(game);
  p.siteId=route.from;const dest={...structuredClone(p),id:'P-SERVICE-PASSENGER-DEST',siteId:route.to,name:'検証用到着拠点'};
  f.plants.push(dest);f.staff.sales=Math.max(f.staff.sales,4);syncPlant(f);syncWorldIdentities(game);
  const a=worldBookPassengerTrip(game,f.id,routeId,p.id,dest.id,1),cancel=worldBookPassengerTrip(game,f.id,routeId,p.id,dest.id,1);
  worldCancelPassengerTrip(game,f.id,cancel.id);
  const empty=!worldServiceActivity(game,id).length;
  worldFinishPassengerTrips(game,[]);
  const w=worldPhase3ServiceMarketIndex(game,ym(year,month));
  results[id]=empty&&a.status==='ARRIVED'&&cancel.status==='REFUNDED'&&inspectService(game,id)&&w.external.get(country+'|'+id)?.quantity===1&&!w.rows.has(country+'|'+id);
  game.month=2;game.monthCommitted=ym(year,1);applyWorldHistory(game);
  try{results[id+'Restore']=!check(parsePayload(savePayload(game))).length}catch(e){results[id+'Restore']=e.message;}
 }
 return results;
}""")
        assert len(service_market)==11 and all(value is True for value in service_market.values()),service_market
        print("PASS five actual service pathways, independent utilization, fees, quarter and restore:",len(service_market),flush=True)
        service_operating_costs=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Service operating cost matrix'}),root=company(s.playerId,s);
 const make=(name)=>{const amount=60000000,payer=s.seq;post(root,{investment:amount},{cash:amount},'検証用の設立','investing',s);
 const f=initFirm(s,{name,country:'JP',industry:'service',seedBase:600000,publicOwnership:false});
 f.owners=[{id:root.id,econ:1,vote:1}];registerEquityLink(s,{parentId:root.id,childId:f.id,ratio:1,kind:'foundation',considerationLocal:amount,buyerJournal:payer,childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(amount,'JP',s),cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP',s)});syncWorldIdentities(s);f.staff.sales=Math.max(f.staff.sales,5);return f;};
 const provider=make('Service allocation'),mixed=make('Mixed income');
 for(const f of [provider,mixed]){
  for(const [id,q,price] of [['PRD-S12',1,20000],['PRD-S14',2,5000]]){
   const t=worldOfferPropertyService(s,root.id,f.id,f.plants[0].id,id,q,price);worldActOnPropertyService(s,f.id,t.id,'accept');
  }
  post(f,{labor:6001},{cash:6001},'検証用サービス労務費','operating',s);
  post(f,{maintenance:2999},{cash:2999},'検証用設備維持費','operating',s);
  post(f,{interestExpense:1000},{cash:1000},'検証用金融費用','financing',s);
 }
 post(mixed,{cash:100},{sales:100},'検証用対象外売上','operating',s);
 worldSettlePropertyServices(s,[]);worldSetCatalogMarkup(s,provider,2000);
 const early=worldServiceQuarterOperatingCosts(s).providers.size===0;
 s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);
 const before=JSON.stringify(s),r=worldServiceQuarterOperatingCosts(s),a=r.providers.get(r.key(provider.id,'PRD-S12')),b=r.providers.get(r.key(provider.id,'PRD-S14'));
 const allocation=a?.cost===6000&&b?.cost===3000&&a.cost+b.cost===9000;
 const price=a?.reference===7200&&b?.reference===1800&&a.policyMarkupBps===2000;
 const market=r.rows.get('JP|PRD-S12'),catalog=worldPhase3CatalogMarket(s,'MKT-14').find(x=>x.productId==='PRD-S12');
 const scope=market?.quantity===1&&market.providerCount===1&&!r.providers.has(r.key(mixed.id,'PRD-S12'))&&catalog.serviceQuarterOperatingReference===6300&&catalog.serviceQuarterOperatingQuantity===1;
 const frozen=(worldSetCatalogMarkup(s,provider,5000),worldServiceQuarterOperatingCosts(s).providers.get(r.key(provider.id,'PRD-S12')).reference===7200);
 const restored=worldServiceQuarterOperatingCosts(parsePayload(savePayload(s))).providers.get(r.key(provider.id,'PRD-S12'))?.reference===7200;
 const copied=JSON.parse(before),f=company(provider.id,copied);f.journals=Array.from({length:10000},()=>({when:ym(s.year,1)}));
 const archived=!worldServiceQuarterOperatingCosts(copied).providers.has(r.key(provider.id,'PRD-S12'));
 const readOnly=JSON.stringify(worldServiceQuarterOperatingCosts(s).providers.get(r.key(provider.id,'PRD-S12')))===JSON.stringify(a);
 const noTariff=s.worldExpansion.propertyContracts.filter(t=>t.providerId===provider.id).reduce((n,t)=>n+t.amount,0)===30000;
 const legacy=!provider.serviceDesiredPrices&&!company(provider.id,parsePayload(savePayload(s))).serviceDesiredPrices;
 worldRefreshCatalogDesiredPrices(s);
 const ledger=worldCurrentServiceDesiredPrice(s,provider,'PRD-S12'),hotel=worldCurrentServiceDesiredPrice(s,provider,'PRD-S14');
 const persisted=ledger?.price===7200&&hotel?.price===1800&&ledger.basis==='OPERATING_ALLOCATION'&&ledger.sourceTo===ym(s.year,4)-1;
 const excluded=!worldCurrentServiceDesiredPrice(s,mixed,'PRD-S12')&&!worldCurrentServiceDesiredPrice(s,provider,'PRD-S08');
 const serialized=parsePayload(savePayload(s)),saveLedger=worldCurrentServiceDesiredPrice(serialized,company(provider.id,serialized),'PRD-S12')?.price===7200&&!check(serialized).length;
 const bad=JSON.parse(JSON.stringify(s));company(provider.id,bad).serviceDesiredPrices['PRD-S12'].price++;
 let tamper=false;try{worldValidateCatalogDesiredPrices(bad)}catch(e){tamper=true;}
 const badBasis=JSON.parse(JSON.stringify(s));company(provider.id,badBasis).serviceDesiredPrices['PRD-S12'].basis='DIRECT_COST';
 let wrongBasis=false;try{worldValidateCatalogDesiredPrices(badBasis)}catch(e){wrongBasis=true;}
 const oldLedger=JSON.stringify(provider.serviceDesiredPrices);
 s.month=5;s.monthCommitted=ym(s.year,5)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const withinQuarter=JSON.stringify(provider.serviceDesiredPrices)===oldLedger&&worldCurrentServiceDesiredPrice(s,provider,'PRD-S12')?.price===7200;
 s.month=7;s.monthCommitted=ym(s.year,7)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const expired=worldCurrentServiceDesiredPrice(s,provider,'PRD-S12')===null&&JSON.stringify(provider.serviceDesiredPrices)===oldLedger;
 return {early,allocation,price,scope,frozen,restored,archived,readOnly,noTariff,legacy,persisted,excluded,saveLedger,tamper,wrongBasis,withinQuarter,expired};
}""")
        assert len(service_operating_costs)==17 and all(service_operating_costs.values()),service_operating_costs
        print("PASS quarterly service operating cost allocation and frozen desired price ledger: 17/17",flush=True)
        independent_property=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',era:2020,name:'Independent property clearing'}),buyer=company(s.playerId,s);
 const p=initFirm(s,{name:'Independent property provider',country:'JP',industry:'service',seedBase:600000});
 p.auto=true;p.staff.sales=3;p.plants[0].siteId='JP-TOK';syncPlant(p);syncWorldIdentities(s);
 const plant=p.plants[0];s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);
 const quarter=ym(s.year,4),bps=worldCatalogMarkupAt(p,quarter);
 // Isolated price-policy fixture: complete prior-quarter cost reference, not a synthetic sale.
 const make=(q,cost,basis='OPERATING_ALLOCATION')=>({quarter,month:quarter,currency:firmCurrency(p,s),basis,sourceFrom:quarter-3,sourceTo:quarter-1,costValue:cost,costQuantity:q,marginBps:bps,price:worldCatalogDesiredPrice(cost,q,bps)});
 p.serviceDesiredPrices={'PRD-S12':make(1,100),'PRD-S14':make(1,100),'PRD-S04':make(1,100),'PRD-S10':make(1,100,'METERED_COST')};
 const quote=worldCatalogAutonomousDesiredPrice(s,p,'PRD-S12'),eligibility=quote===worldCatalogDesiredPrice(100,1,bps)&&!controller(s,p.id);
 const noPartial=worldCatalogAutonomousDesiredPrice(s,p,'PRD-S10')===null;
 const offer=(id,q,fee)=>worldOfferPropertyService(s,buyer.id,p.id,plant.id,id,q,fee);
 const low=offer('PRD-S14',1,quote-1),first=offer('PRD-S12',2,quote),large=offer('PRD-S12',2,quote),last=offer('PRD-S14',1,quote);
 const before=acc(buyer,'cash'),seller=acc(p,'cash'),revenue=acc(p,'serviceRevenue');
 const noPremature=[low,first,large,last].every(x=>x.status==='OFFERED'&&x.amount===0)&&!worldServiceActivity(s,'PRD-S12').length;
 const unauthorized=(()=>{try{worldActOnPropertyService(s,p.id,first.id,'accept');return false}catch{return true}})();
 worldSettlePropertyServices(s,[]);
 const fifo=first.status==='FULFILLED'&&large.status==='EXPIRED'&&last.status==='FULFILLED'&&first.accepted<last.accepted;
 const minimum=low.status==='EXPIRED'&&low.journal===null;
 const cash=acc(buyer,'cash')===before-quote*3&&acc(p,'cash')===seller+quote*3&&acc(p,'serviceRevenue')===revenue-quote*3;
 const actual=worldServiceActivity(s,'PRD-S12').some(x=>x.ref===first.id&&x.quantity===2&&x.amount===quote*2)&&worldServiceActivity(s,'PRD-S14').some(x=>x.ref===last.id&&x.quantity===1);
 const snapshot=JSON.stringify(s);worldSettlePropertyServices(s,[]);const replay=snapshot===JSON.stringify(s);
 s.monthCommitted=quarter;s.month=5;applyWorldHistory(s);syncWorldIdentities(s);
 const frozen=worldCatalogAutonomousDesiredPrice(s,p,'PRD-S12')===quote;
 const restored=parsePayload(savePayload(s)),r=company(p.id,restored);
 const save=worldCatalogAutonomousDesiredPrice(restored,r,'PRD-S12')===quote&&!check(restored).length;
 const manual=(p.auto=false,worldCatalogAutonomousDesiredPrice(s,p,'PRD-S12')===null);p.auto=true;
 s.month=7;s.monthCommitted=ym(s.year,7)-1;applyWorldHistory(s);
 const expiry=worldCatalogAutonomousDesiredPrice(s,p,'PRD-S12')===null;
 return {eligibility,noPartial,noPremature,unauthorized,fifo,minimum,cash,actual,replay,frozen,save,manual,expiry};
}""")
        assert len(independent_property)==13 and all(independent_property.values()),independent_property
        print("PASS independent property FIFO, real cash, quarterly price, no partial tariff and save: 13/13",flush=True)
        launch_property=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',era:2020,name:'Property initial costs'}),buyer=company(s.playerId,s);
 const p=initFirm(s,{name:'New independent property provider',country:'JP',industry:'service',seedBase:600000});
 p.auto=true;p.staff.sales=4;p.plants[0].siteId='JP-TOK';syncPlant(p);syncWorldIdentities(s);
 const plant=p.plants[0],month=ym(s.year,s.month),initial=JSON.stringify(s);
 const rent=worldPropertyPriceReference(s,p,'PRD-S12'),stay=worldPropertyPriceReference(s,p,'PRD-S14');
 const preview=rent?.basis==='LAUNCH_FORECAST'&&stay?.basis==='LAUNCH_FORECAST'&&JSON.stringify(s)===initial;
 const units=rent?.places===4&&rent.costQuantity===6&&stay.costQuantity===Math.floor(stay.places*stay.days/2)&&rent.costValue===stay.costValue;
 const formula=rent.costValue===3*(rent.payroll+rent.depreciation+rent.research)&&rent.price===worldCatalogDesiredPrice(rent.costValue,rent.costQuantity,rent.marginBps);
 const noObserved=!worldCurrentServiceDesiredPrice(s,p,'PRD-S12')&&!worldCurrentQuarterCatalogOperatingPrice(s,p,'PRD-S12')&&!worldServiceActivity(s,'PRD-S12').length;
 const low=worldOfferPropertyService(s,buyer.id,p.id,plant.id,'PRD-S12',1,rent.price-1);
 const first=worldOfferPropertyService(s,buyer.id,p.id,plant.id,'PRD-S12',1,rent.price);
 const second=worldOfferPropertyService(s,buyer.id,p.id,plant.id,'PRD-S14',1,stay.price);
 const locked=p.propertyLaunchPrices['PRD-S12'].price===rent.price&&p.propertyLaunchPrices['PRD-S14'].price===stay.price;
 const staff=p.staff.sales;p.staff.sales=5;const frozen=worldPropertyPriceReference(s,p,'PRD-S12').price===rent.price;p.staff.sales=staff;
 const saved=parsePayload(savePayload(s)),restored=worldPropertyPriceReference(saved,company(p.id,saved),'PRD-S12').price===rent.price&&!check(saved).length;
 const bad=structuredClone(s);company(p.id,bad).propertyLaunchPrices['PRD-S12'].price++;let tamper=false;try{parsePayload(savePayload(bad))}catch(e){tamper=true;}
 const before=acc(buyer,'cash'),cash=acc(p,'cash'),revenue=acc(p,'serviceRevenue');
 worldSettlePropertyServices(s,[]);
 const actual=first.status==='FULFILLED'&&second.status==='FULFILLED'&&low.status==='EXPIRED'&&acc(buyer,'cash')===before-rent.price-stay.price&&acc(p,'cash')===cash+rent.price+stay.price&&acc(p,'serviceRevenue')===revenue-rent.price-stay.price;
 post(p,{labor:1000},{cash:1000},'検証用の実営業給与','operating',s);
 s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);syncWorldIdentities(s);worldRefreshCatalogDesiredPrices(s);
 const observed=worldCurrentQuarterCatalogOperatingPrice(s,p,'PRD-S12'),next=worldPropertyPriceReference(s,p,'PRD-S12');
 const transition=observed?.cost>0&&next?.basis==='OPERATING_REFERENCE'&&next.price===observed.price;
 const old=structuredClone(s);delete company(p.id,old).propertyLaunchPrices;const legacy=!check(parsePayload(savePayload(old))).length;
 const manual=(p.auto=false,worldPropertyPriceReference(s,p,'PRD-S12')===null);p.auto=true;
 const noCapacity=(()=>{const x=structuredClone(s),f=company(p.id,x);f.staff.sales=0;return worldPropertyLaunchEstimate(x,f,'PRD-S12')===null})();
 return {preview,units,formula,noObserved,locked,frozen,restored,tamper,actual,transition,legacy,manual,noCapacity};
}""")
        assert len(launch_property)==13 and all(launch_property.values()),launch_property
        print("PASS independent property initial forecast, real settlement, frozen price, observed quarter transition and save: 13/13",flush=True)
        mixed_catalog_operating=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',era:2020,name:'Mixed catalog realized operating cost'}),root=company(s.playerId,s);
 const amount=60000000,payer=s.seq;
 post(root,{investment:amount},{cash:amount},'検証用の設立','investing',s);
 const f=initFirm(s,{name:'Mixed catalog seller',country:'JP',industry:'service',seedBase:600000,publicOwnership:false});
 f.owners=[{id:root.id,econ:1,vote:1}];registerEquityLink(s,{parentId:root.id,childId:f.id,ratio:1,kind:'foundation',considerationLocal:amount,buyerJournal:payer,childJournal:f.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(amount,'JP',s),cashAcquiredBase:baseFromLocal(acc(f,'cash'),'JP',s)});
 root.plants[0].siteId=f.plants[0].siteId='JP-TOK';syncPlant(root);syncPlant(f);syncWorldIdentities(s);f.staff.sales=Math.max(f.staff.sales,5);
 const ids=WORLD_PRODUCTS.filter(p=>p.category!=='service').map(p=>p.id),receipts=[];
 for(const id of ids){
  post(f,{materials:100},{cash:100},'検証用実物在庫','operating',s);
  const old=f.stock[id]??={q:0,v:0};old.q++;old.v+=100;
  receipts.push(worldLocalPhysicalDelivery(s,f.id,f.plants[0].id,root.id,root.plants[0].id,id,1,150));
 }
 for(const [id,q,price] of [['PRD-S12',1,20000],['PRD-S14',2,5000]]){
  const t=worldOfferPropertyService(s,root.id,f.id,f.plants[0].id,id,q,price);worldActOnPropertyService(s,f.id,t.id,'accept');
 }
 worldSettlePropertyServices(s,[]);
 post(f,{labor:6001},{cash:6001},'検証用労務','operating',s);post(f,{maintenance:2999},{cash:2999},'検証用維持費','operating',s);
 post(f,{interestExpense:123},{cash:123},'検証用金融費用','financing',s);
 worldSetCatalogMarkup(s,f,2000);
 const early=!worldQuarterCatalogOperatingCosts(s).has(f.id);
 s.month=4;s.monthCommitted=ym(s.year,4)-1;applyWorldHistory(s);
 const before=JSON.stringify(s),r=worldQuarterCatalogOperatingCosts(s).get(f.id);
 const coverage=ids.length===135&&Object.keys(r?.rows??{}).length===137&&ids.every(id=>r.rows[id]?.quantity===1);
 const direct=receipts.every(t=>r.rows[t.productId].directCost===t.bookCost)&&r.cogs===receipts.reduce((n,t)=>n+t.bookCost,0);
 const service=r.rows['PRD-S12'].revenue===20000&&r.rows['PRD-S14'].quantity===2&&r.rows['PRD-S12'].directCost===0;
 const recon=r.revenue===50250&&r.overhead===9000&&Object.values(r.rows).reduce((n,x)=>n+x.cost,0)===r.cogs+r.overhead;
 const exact=Object.values(r.rows).every(x=>x.price===worldCatalogDesiredPrice(x.cost,x.quantity,2000));
 const readonly=JSON.stringify(s)===before;
 const rejected=mutate=>{const x=structuredClone(s);mutate(company(f.id,x),x);return !worldQuarterCatalogOperatingCosts(x).has(f.id);};
 const inQuarter=(q,x,dr,cr)=>{x.month=3;post(q,dr,cr,'検証用未照合仕訳','operating',x);x.month=4;};
 const unmatchedRevenue=rejected((q,x)=>inQuarter(q,x,{cash:1},{sales:1}));
 const unmatchedCogs=rejected((q,x)=>inQuarter(q,x,{cogs:1},{cash:1}));
 const archived=rejected(q=>q.journals=Array.from({length:10000},()=>({when:ym(s.year,1)})));
 const old=!f.catalogOperatingPrices;
 worldRefreshCatalogDesiredPrices(s);
 const frozen=JSON.stringify(f.catalogOperatingPrices)===JSON.stringify(r)&&worldCurrentQuarterCatalogOperatingPrice(s,f,'PRD-S12')?.price===r.rows['PRD-S12'].price;
 const saved=parsePayload(savePayload(s)),restored=JSON.stringify(company(f.id,saved).catalogOperatingPrices)===JSON.stringify(r)&&!check(saved).length;
 const serviceCoverage=worldQuarterServicePriceCoverage(s,f),allServices=serviceCoverage.length===15&&serviceCoverage.find(x=>x.id==='PRD-S12')?.price===r.rows['PRD-S12'].price&&serviceCoverage.find(x=>x.id==='PRD-S05')?.price===null;
 const independent=initFirm(s,{name:'Independent operating price fixture',country:'JP',industry:'trade',seedBase:600000});
 independent.auto=true;independent.plants[0].siteId='JP-TOK';syncPlant(independent);syncWorldIdentities(s);
 const id=ids.find(x=>x==='PRD-M33'),source=r.rows[id];
 // Real mixed-firm ledger is copied only for policy gating, not posted as independent sales.
 independent.catalogOperatingPrices=structuredClone(r);
 independent.catalogOperatingPrices.rows[id].price=1000;
 post(independent,{materials:10},{cash:10},'検証用商品仕入','operating',s);independent.stock[id]={q:1,v:10};
 const autoQuote=worldCatalogAutonomousDesiredPrice(s,independent,id)===1000&&worldPhase3RegionalB2BUnitPrice(s,independent,id,'JP-TOK')>=1000;
 independent.auto=false;const manualQuote=worldCatalogAutonomousDesiredPrice(s,independent,id)===null&&worldPhase3RegionalB2BUnitPrice(s,independent,id,'JP-TOK')<1000;
 delete independent.catalogOperatingPrices;
 const fallback=worldCatalogAutonomousDesiredPrice(s,independent,id)===null;
 const controlled=worldCatalogAutonomousDesiredPrice(s,f,id)===null;
 const rejectLedger=mutate=>{const x=structuredClone(s);mutate(company(f.id,x).catalogOperatingPrices);try{worldValidateCatalogDesiredPrices(x);return false}catch(e){return true}};
 const tamper=rejectLedger(x=>x.rows[ids[0]].price++)&&rejectLedger(x=>x.rows[ids[0]].allocatedOverhead++)&&rejectLedger(x=>x.revenue++);
 s.month=5;s.monthCommitted=ym(s.year,5)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const within=JSON.stringify(f.catalogOperatingPrices)===JSON.stringify(r);
 s.month=7;s.monthCommitted=ym(s.year,7)-1;applyWorldHistory(s);worldRefreshCatalogDesiredPrices(s);
 const expired=worldCurrentQuarterCatalogOperatingPrice(s,f,ids[0])===null;
 return {early,coverage,direct,service,recon,exact,readonly,unmatchedRevenue,unmatchedCogs,archived,old,frozen,restored,tamper,within,expired,allServices,autoQuote,manualQuote,fallback,controlled};
}""")
        assert len(mixed_catalog_operating)==21 and all(mixed_catalog_operating.values()),mixed_catalog_operating
        print("PASS mixed 135 physical catalog products, 15-service coverage and autonomous quote: 21/21",flush=True)
        regional_receipts = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Regional actual price feedback'}),id='PRD-M33';
 const make=(name,site)=>{const f=initFirm(s,{name,country:'JP',industry:'manufacturing',seedBase:5000000});
  f.plants[0].siteId=site;syncPlant(f);return f;};
 const tok=make('Tokyo seller','JP-TOK'),osa=make('Osaka seller','JP-OSA'),tb=make('Tokyo buyer','JP-TOK'),ob=make('Osaka buyer','JP-OSA');
 for(const f of [tok,osa]){post(f,{materials:1000},{cash:1000},'検証用地域商品','operating',s);f.stock[id]={q:10,v:1000};}
 syncWorldIdentities(s);
 const a=worldLocalPhysicalDelivery(s,tok.id,tok.plants[0].id,tb.id,tb.plants[0].id,id,1,1000),
  b=worldLocalPhysicalDelivery(s,osa.id,osa.plants[0].id,ob.id,ob.plants[0].id,id,1,100);
 s.month=2;s.monthCommitted=ym(s.year,s.month)-1;
 const snap=JSON.stringify(s),idx=worldPhase3DomesticReceiptIndex(s),p=worldPhase3MarketPressureIndex(s);
 const tr=idx.bySite.get(idx.siteKey('JP','JP-TOK',id)),or=idx.bySite.get(idx.siteKey('JP','JP-OSA',id)),national=idx.rows.get(idx.key('JP',id));
 const direct=site=>worldPhase3RegionalB2BUnitPrice(s,tok,id,site,p);
 const actual=site=>worldPhase3RegionalB2BUnitPrice(s,tok,id,site,p,idx);
 return {exact:tr?.quantity===1&&tr.amount===a.amount&&or?.quantity===1&&or.amount===b.amount,
  national:national?.quantity===2&&national.amount===a.amount+b.amount,
  localHigh:actual('JP-TOK')>direct('JP-TOK'),localLow:actual('JP-OSA')<=direct('JP-OSA'),
  unrelated:actual('JP-YOK')===direct('JP-YOK'),
  readOnly:JSON.stringify(s)===snap,
  priorOnly:!worldPhase3DomesticReceiptIndex(s,ym(s.year,s.month)).bySite.size,
  restored:!check(parsePayload(savePayload(s))).length};
}""")
        assert all(regional_receipts.values()),regional_receipts
        print("PASS actual regional B2B receipt price isolation and save:",len(regional_receipts),flush=True)
        local_currency = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Domestic physical currency boundary'}),id='PRD-M33';
 const make=(name,country,site)=>{const f=initFirm(s,{name,country,industry:'manufacturing',seedBase:5000000});
  f.plants[0].siteId=site;syncPlant(f);return f;};
 const seller=make('Tokyo seller','JP','JP-TOK'),buyer=make('Tokyo buyer','JP','JP-TOK'),foreign=make('Foreign buyer','US','JP-TOK');
 post(seller,{materials:1000},{cash:1000},'検証用現物仕入','operating',s);seller.stock[id]={q:10,v:1000};
 syncWorldIdentities(s);
 const refuse=(a,b,product=id)=>{
  const before=JSON.stringify(s);
  let refused=false;try{worldLocalPhysicalDelivery(s,a.id,a.plants[0].id,b.id,b.plants[0].id,product,1,100)}catch(e){refused=true;}
  return refused&&before===JSON.stringify(s);
 };
 const cross=refuse(seller,foreign),reverse=refuse(foreign,seller),exact=refuse(seller,buyer,'PRD-M34');
 const foreignSite=(()=>{const x=structuredClone(s),a=company(seller.id,x),b=company(buyer.id,x);
  a.plants[0].siteId=b.plants[0].siteId='US-NYC';
  const before=JSON.stringify(x);try{worldLocalPhysicalDelivery(x,a.id,a.plants[0].id,b.id,b.plants[0].id,id,1,100);return false}
  catch(e){return e.message.includes('国際決済')&&JSON.stringify(x)===before}})();
 const cashA=acc(seller,'cash'),cashB=acc(buyer,'cash'),r=worldLocalPhysicalDelivery(s,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,id,1,100);
 const domestic=r.productId===id&&r.quantity===1&&r.amount===100&&acc(seller,'cash')===cashA+100&&acc(buyer,'cash')===cashB-100&&seller.stock[id].q===9&&buyer.stock[id].q===1;
 const restored=!check(parsePayload(savePayload(s))).length;
 return {cross,reverse,exact,foreignSite,domestic,restored};
}""")
        assert len(local_currency)==6 and all(local_currency.values()),local_currency
        print("PASS same-site domestic currency, exact product and atomic refusal:",len(local_currency),flush=True)
        local_mass = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Same-site bulk trade'}),buyer=initFirm(s,{name:'Local mill',country:'JP',seedBase:5000000}),seller=initFirm(s,{name:'Local timber supplier',country:'JP',seedBase:5000000});
 const id='PRD-R19',bp=buyer.plants[0],sp=seller.plants[0];
 for(const f of [buyer,seller]){
  const p=f.plants[0];p.siteId='JP-TOK';p.kind='integrated';p.componentLines=[];
  f.auto=true;if(!f.research.tree.done.includes('materials-1'))f.research.tree.done.push('materials-1');
  syncPlant(f);worldPlanSave(f,p,'PRD-M12',f===buyer?3:2);
 }
 syncWorldIdentities(s);
 post(seller,{materials:100},{cash:100},'検証用原木','operating',s);seller.stock[id]={q:10,v:100};
 post(buyer,{materials:11},{cash:11},'旧在庫の端数簿価','operating',s);buyer.stock[id]={q:0,v:11};
 const remote=structuredClone(s);company(seller.id,remote).plants[0].siteId='JP-YOK';syncWorldIdentities(remote);
 const differentSite=worldPlanSameSitePurchases(remote).length===0;
 const open=structuredClone(s),order={id:'DO-'+open.seq++,status:'OPEN',buyerId:buyer.id,productId:id,requestedQty:6,unitPrice:11,maxFreight:1};
 open.worldExpansion.domesticOrders.push(order);
 const noDuplicate=worldPlanSameSitePurchases(open).length===0;
 const plans=worldPhase3PlannedInputIndex(s),cash=acc(buyer,'cash');
 const observations=worldProcurementObservations(s,plans.byFirm.keys());
 const snapshot=JSON.stringify(s),reserveExact=s.firms.every(f=>WORLD_PRODUCTS.every(p=>observations.grossReserves.quantity(f,p.id)===worldDomesticPlannedInput(s,f,p.id)));
 const reserveProtected=observations.grossReserves.quantity(seller,id)===4&&snapshot===JSON.stringify(s);
 const initialBudget=worldProcurementBudget(s,buyer,observations);
 const receipt=worldPlanSameSitePurchases(s,[],plans,observations)[0];
 const budgetAfter=worldProcurementBudget(s,buyer,observations);
 if(budgetAfter!==initialBudget-receipt.amount)throw Error('Shared actual procurement budget did not debit receipt');
 const after=JSON.stringify(s);
 worldPlanDomesticPurchases(s,[],plans,observations);
 if(worldProcurementBudget(s,buyer,observations)!==budgetAfter)throw Error('A routed purchase reset the settled procurement budget');
 const market=worldPhase3B2BMarketSnapshot(s,'MKT-14').find(x=>x.productId===id);
 const rebuilt=worldPhase3MarketPressureIndex(s),k=rebuilt.key('JP',id),live=observations.pressure;
 const exact=live.supply.get(k)===rebuilt.supply.get(k)&&live.bookValue.get(k)===rebuilt.bookValue.get(k)
  &&[...rebuilt.groups].every(([g,row])=>['supply','bookValue','orders'].every(field=>
   live.groups.get(g)[field].get(id)===row[field].get(id)));
 const groupKey=seller.country+'|'+seller.industry+'|'+worldFirmSizeBucket(seller);
 const value=live.bookValue.get(k)===111-receipt.bookCost+receipt.amount
  &&live.groups.get(groupKey).bookValue.get(id)===rebuilt.groups.get(groupKey).bookValue.get(id);
 return {differentSite,noDuplicate,exact,value,reserveExact,reserveProtected,readOnly:snapshot!==after&&after===JSON.stringify(s),actual:receipt?.sellerId===seller.id&&receipt?.buyerId===buyer.id&&receipt.quantity===6
  &&buyer.stock[id]?.q===6&&seller.stock[id]?.q===4&&cash-acc(buyer,'cash')===receipt.amount,
  booked:market?.deliveredQty===6&&market.deliveredAmount===receipt?.amount&&!check(parsePayload(savePayload(s))).length,
  noFreight:!s.worldExpansion.domesticShipments.length&&!s.worldExpansion.domesticOrders.length};
}""")
        assert all(local_mass.values()),local_mass
        print("PASS same-site mass trade, own production reserve, outstanding orders and accounting:",len(local_mass),flush=True)
        pressure = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Market aggregate audit'}),f=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Aggregate buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 const peer=initFirm(s,{name:'Inactive stock',country:'JP',industry:'manufacturing',seedBase:2000000});
 ensureV09Firm(peer,s);
 const id='PRD-R23',put=(q,n)=>{post(q,{materials:n*10},{cash:n*10},'検証用現物','operating',s);q.stock[id]={q:n,v:n*10};};
 put(f,10);put(buyer,5);put(peer,100);peer.lifecycle.phase='withdrawn';
 const snapshot=JSON.stringify(s),index=worldPhase3MarketPressureIndex(s),key=index.key('JP',id);
 const directSupply=s.firms.reduce((n,q)=>n+(q.country==='JP'&&isActiveCorporateFirm(q)?q.stock[id]?.q??0:0),0);
 const before=index.supply.get(key)===directSupply&&directSupply===15&&JSON.stringify(s)===snapshot;
 const order={status:'OPEN',buyerId:buyer.id,productId:id,requestedQty:20};
 s.worldExpansion.domesticOrders.push(order);index.addOrder(order);
 const inactive={status:'OPEN',buyerId:peer.id,productId:id,requestedQty:100};
 s.worldExpansion.domesticOrders.push(inactive);index.addOrder(inactive);
 const rebuilt=worldPhase3MarketPressureIndex(s);
 const prices=worldPhase3RegionalB2BUnitPrice(s,f,id,'JP-YOK',index)===worldPhase3RegionalB2BUnitPrice(s,f,id,'JP-YOK');
 const unchanged=index.supply.get(key)===15&&index.orders.get(key)===20&&rebuilt.orders.get(key)===20;
 return {before,prices,unchanged,identity:s.firms.includes(peer)&&peer.stock[id].q===100};
}""")
        assert all(pressure.values()), pressure
        destination_pressure=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Destination order price',era:2020}),seller=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Regional buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 const id='PRD-R23';post(seller,{materials:100000},{cash:100000},'検証用在庫','operating',s);seller.stock[id]={q:100,v:100000};
 const idx=worldPhase3MarketPressureIndex(s),price=(site,p)=>worldPhase3RegionalB2BUnitPrice(s,seller,id,site,p);
 const y=price('JP-YOK',idx),n=price('JP-NGO',idx);
 const route={id:'PRESSURE-FIXTURE',toSiteId:'JP-YOK'};
 s.worldExpansion.domesticRoutes[route.id]=route;
 const order={status:'OPEN',buyerId:buyer.id,routeId:route.id,productId:id,requestedQty:400};
 s.worldExpansion.domesticOrders.push(order);idx.addOrder(order);
 const built=worldPhase3MarketPressureIndex(s);
 const isolated=price('JP-YOK',built)>y&&price('JP-NGO',built)===n;
 const incremental=price('JP-YOK',idx)===price('JP-YOK',built)&&price('JP-NGO',idx)===price('JP-NGO',built);
 const exact=built.orders.get(built.key('JP',id))===400&&built.siteOrders.get(built.siteKey('JP','JP-YOK',id))===400;
 order.status='CANCELLED';const closed=worldPhase3MarketPressureIndex(s);
 return {isolated,incremental,exact,release:price('JP-YOK',closed)===y&&price('JP-NGO',closed)===n};
}""")
        assert all(destination_pressure.values()),destination_pressure
        print("PASS destination-specific open-order price pressure and cancellation:",len(destination_pressure),flush=True)
        common_city=page.evaluate("""()=>{
 const s=newWorldGame({country:'FR',name:'Common city market',era:2020}),seller=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Paris buyer',country:'FR',industry:'manufacturing',seedBase:2000000});
 const capital=Math.max(0,1000000-acc(buyer,'cash'));if(capital)post(buyer,{cash:capital},{capital},'検証用資本','financing',s);
 const id='PRD-R23',site='FR-PAR',alias='FR-LE-BOURGET',other='FR-LYO';
 seller.plants[0].siteId=site;buyer.plants[0].siteId=site;syncPlant(seller);syncPlant(buyer);syncWorldIdentities(s);
 post(seller,{materials:100000},{cash:100000},'検証用在庫','operating',s);seller.stock[id]={q:100,v:100000};
 const receipt=worldLocalPhysicalDelivery(s,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,id,1,10000);
 s.month=2;s.monthCommitted=ym(s.year,s.month)-1;
 const receipts=worldPhase3DomesticReceiptIndex(s),p=worldPhase3MarketPressureIndex(s);
 const price=(site,index,actual=null)=>worldPhase3RegionalB2BUnitPrice(s,seller,id,site,index,actual);
 const receiptShared=price(alias,p,receipts)===price(site,p,receipts)&&price(alias,p,receipts)>price(alias,p);
 const receiptIsolated=price(other,p,receipts)===price(other,p);
 const r=receipts.byCity.get(receipts.cityKey('FR',alias,id));
 const exact=r?.quantity===1&&r.amount===receipt.amount&&receipts.bySite.get(receipts.siteKey('FR',site,id))?.quantity===1;
 const baseline=price(alias,p),otherBefore=price(other,p);
 s.worldExpansion.domesticRoutes['CITY-FIXTURE']={toSiteId:site};
 const order={status:'OPEN',buyerId:buyer.id,routeId:'CITY-FIXTURE',productId:id,requestedQty:500};
 s.worldExpansion.domesticOrders.push(order);p.addOrder(order);
 const shared=price(alias,p)===price(site,p)&&price(alias,p)>baseline&&price(other,p)===otherBefore;
 const built=worldPhase3MarketPressureIndex(s),key=built.cityKey('FR',alias,id);
 return {receiptShared,receiptIsolated,exact,shared,incremental:built.cityOrders.get(key)===500&&p.cityOrders.get(key)===500&&price(alias,built)===price(alias,p)};
}""")
        assert all(common_city.values()),common_city
        print("PASS common city actual receipt and open-order price signals:",len(common_city),flush=True)
        hierarchy = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Hierarchical real market audit'}),f=company(s.playerId,s);
 const a=initFirm(s,{name:'Small stock firm',country:'JP',industry:'manufacturing',size:.5,seedBase:2000000});
 const b=initFirm(s,{name:'Large stock firm',country:'JP',industry:'manufacturing',size:2,seedBase:5000000});
 const id='PRD-R23';
 for(const [q,n] of [[a,4],[b,8]]){post(q,{materials:n*10},{cash:n*10},'検証用在庫','operating',s);q.stock[id]={q:n,v:n*10};}
 a.monthly.sales=120;b.monthly.sales=450;
 const snap=JSON.stringify(s),agg=worldIndustryAggregate(s),index=worldPhase3MarketPressureIndex(s);
 const g=agg.JP.groups.manufacturing,small=index.groups.get('JP|manufacturing|small'),large=index.groups.get('JP|manufacturing|large');
 const totals=index.supply.get(index.key('JP',id))===12&&small.supply.get(id)===4&&large.supply.get(id)===8;
 const order={status:'OPEN',buyerId:a.id,productId:id,requestedQty:7};index.addOrder(order);
 const delta=small.orders.get(id)===7&&index.orders.get(index.key('JP',id))===7;
 const revenue=g.small.revenue+g.large.revenue===s.firms.filter(q=>q.country==='JP'&&q.industry==='manufacturing'&&isActiveCorporateFirm(q)).reduce((n,q)=>n+Math.max(0,q.monthly.sales),0);
 const price=worldPhase3RegionalB2BUnitPrice(s,a,id,'JP-YOK',index)>=worldPhase3RegionalB2BUnitPrice(s,a,id,'JP-YOK');
 return {totals,delta,revenue,price,readOnly:JSON.stringify(s)===snap,independent:a.stock[id].q===4&&b.stock[id].q===8};
}""")
        assert all(hierarchy.values()),hierarchy
        print("PASS country/industry/size physical market hierarchy:",len(hierarchy),flush=True)
        succession_pressure = page.evaluate("""()=>{
 // Isolated lineage fixture exercises the real resolver; not a fabricated live save.
 const s=newWorldGame({country:'JP',name:'Market pressure succession audit'});
 const a=initFirm(s,{name:'Original buyer',country:'JP',industry:'manufacturing',size:.5,seedBase:2000000});
 const b=initFirm(s,{name:'Successor buyer',country:'JP',industry:'manufacturing',size:2,seedBase:5000000});
 const id='PRD-R23',o={id:'DO-TEST-PRESSURE',status:'OPEN',buyerId:a.id,productId:id,requestedQty:7};
 s.worldExpansion.domesticOrders.push(o);
 const before=worldPhase3MarketPressureIndex(s);
 const old=before.groups.get('JP|manufacturing|small')?.orders.get(id)===7;
 a.reorgStatus='integrated';
 s.groupMergerPlans=[{status:'completed',fromId:a.id,toId:b.id,succession:{targetJournal:100,logisticsOrderMoves:[{id:o.id,role:'buyer'}]}}];
 const snapshot=JSON.stringify(s),after=worldPhase3MarketPressureIndex(s);
 const next=after.groups.get('JP|manufacturing|large')?.orders.get(id)===7;
 const noOld=!after.groups.get('JP|manufacturing|small')?.orders.get(id);
 return {old,next,noOld,total:after.orders.get(after.key('JP',id))===7,readOnly:JSON.stringify(s)===snapshot};
}""")
        assert all(succession_pressure.values()),succession_pressure
        print("PASS market pressure follows successor legal buyer:",len(succession_pressure),flush=True)
        allocation = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Exact independent demand allocation'});
 const recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-C02'),make=(name,quantity)=>{
  const f=initFirm(s,{name,country:'JP',industry:'manufacturing',seedBase:5000000});
  const p=f.plants[0];p.kind='assembly';p.siteId='JP-YOK';p.capacity=Math.max(p.capacity,quantity);p.componentLines=[];p.wirePlan=0;p.lastProduced=0;f.auto=true;
  if(!f.research.tree.done.includes(recipe.tech))f.research.tree.done.push(recipe.tech);
  worldPlanSave(f,p,recipe.id,quantity);syncPlant(f);return {f,p};
 };
 const a=make('Small producer',3),b=make('Large producer',7),inactive=make('Zero plan',0),manual=make('Manual producer',20);
 manual.f.auto=false;syncWorldIdentities(s);
 const snap=JSON.stringify(s),idx=worldPhase3DemandIndex(s),market=WORLD_MARKET_BY_ID.get('MKT-14'),q=idx.quote(market,recipe.id,'JP'),fallback=q.cities[0].cityId,city=WORLD_SITE_CITIES[a.p.siteId]??fallback;
 const small=idx.allocation('JP',recipe.id,city,fallback,5),zero=idx.allocation('JP',recipe.id,city,fallback,0),large=idx.allocation('JP',recipe.id,city,fallback,100);
 const exact=small.get(a.p.id)===2&&small.get(b.p.id)===3&&[...small.values()].reduce((n,v)=>n+v,0)===5;
 const excluded=!small.has(inactive.p.id)&&!small.has(manual.p.id);
 const bounds=zero.get(a.p.id)===0&&zero.get(b.p.id)===0&&large.get(a.p.id)===3&&large.get(b.p.id)===7;
 const direct=worldPhase3ConsumerProductionLimit(s,a.f,a.p,recipe,3)===worldPhase3ConsumerProductionLimit(s,a.f,a.p,recipe,3,idx)
  &&worldPhase3ConsumerProductionLimit(s,b.f,b.p,recipe,7)===worldPhase3ConsumerProductionLimit(s,b.f,b.p,recipe,7,idx);
 const safe=worldAllocatePlannedDemand([{id:'a',target:Number.MAX_SAFE_INTEGER},{id:'b',target:1}],Number.MAX_SAFE_INTEGER);
 return {exact,excluded,bounds,direct,safe:[...safe.values()].reduce((n,v)=>n+BigInt(v),0n)===BigInt(Number.MAX_SAFE_INTEGER),readOnly:snap===JSON.stringify(s)};
}""")
        assert all(allocation.values()), allocation
        print("PASS exact city demand allocation, inactive/manual exclusions and safe integers:",len(allocation),flush=True)
        demand = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Demand production aggregate'}),f=initFirm(s,{name:'Independent producer',country:'JP',industry:'manufacturing',seedBase:5000000});
 const p=f.plants[0],recipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-C02'),raw='PRD-R23';
 p.kind='assembly';p.siteId='JP-YOK';p.lastProduced=0;p.componentLines=[];p.wirePlan=0;f.staff.production=100;f.auto=true;
 f.research.tree.done.push('production-1');syncPlant(f);syncWorldIdentities(s);
 worldPlanSave(f,p,recipe.id,2);post(f,{materials:40},{cash:40},'検証用現物','operating',s);f.stock[raw]={q:4,v:40};
 const before=JSON.stringify(s),index=worldPhase3DemandIndex(s),direct=worldPhase3ConsumerProductionLimit(s,f,p,recipe,2);
 const exact=direct===2&&worldPhase3ConsumerProductionLimit(s,f,p,recipe,2,index)===direct&&JSON.stringify(s)===before;
 const empty=structuredClone(s),manual=structuredClone(s),learned=structuredClone(s);
 empty.world.JP.pop=0;manual.world.JP.pop=0;company(f.id,manual).auto=false;
 const lf=company(f.id,learned),lp=lf.plants.find(q=>q.id===p.id);
 lf.history=[100,100,100,40,40,40].map((sales,i)=>({date:'1899/'+(i+1),sales,profit:-10,cash:100,equity:100,produced:1}));
 worldPlanSave(lf,lp,recipe.id,4);
 post(lf,{materials:40},{cash:40},'検証用追加現物','operating',learned);lf.stock[raw].q+=4;lf.stock[raw].v+=40;
 const learnedTarget=worldIndependentRecipeTarget(lf,4);
 const learnedExpected=worldPhase3ConsumerProductionLimit(learned,lf,lp,recipe,learnedTarget);
 produceWorldSupplemental(learned,[]);
 const learnedActual=learnedTarget===3&&learnedExpected>0&&lf.stock[recipe.id]?.q===learnedExpected&&lf.stock[raw].q===8-learnedExpected*2&&lp.worldPlan.quantity===4;
 produceWorldSupplemental(empty,[]);produceWorldSupplemental(manual,[]);produceWorldSupplemental(s,[]);
 const e=company(f.id,empty),m=company(f.id,manual);
 return {exact,learnedActual,noDemand:!e.stock[recipe.id]?.q&&e.stock[raw].q===4,
  manual:m.stock[recipe.id]?.q===2&&m.stock[raw].q===0,
  actual:f.stock[recipe.id]?.q===2&&f.stock[raw].q===0,
  books:!check(s).length&&!check(parsePayload(savePayload(s))).length};
}""")
        assert all(demand.values()), demand
        print("PASS aggregated demand limits real independent production, manual plans and books:",len(demand))
        print("PASS transient market aggregate, inactive exclusion and incremental open-order price:",len(pressure))
        ordered = page.evaluate("""()=>{
          S=newWorldGame({country:'JP',name:'Chronological domestic purchase orders'});
          const year=1970,product='PRD-R23';
          const date=month=>{
            S.year=year;S.month=month;S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          };
          date(1);
          const seller=company(S.playerId,S),origin=seller.plants[0];
          const put=(firm,id,q,v)=>{
            post(firm,{materials:v},{cash:v},'検証用現物購入','operating',S);
            firm.stock[id]={q,v};
          };
          const capital=localFromBase(5000000,'JP',S);
          post(seller,{cash:capital*2},{capital:capital*2},'検証用の払込資本','financing',S);
          const buyers=['First buyer','Second buyer'].map(name=>{
            post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
            const buyerJournal=seller.journals.at(-1).id;
            const {seedBase}=worldFoundationCapital(S,seller,'JP',capital);
            const firm=initFirm(S,{name,country:'JP',industry:'manufacturing',seedBase,
              size:.7,strategy:'balanced',publicOwnership:false});
            firm.owners=[{id:seller.id,econ:1,vote:1}];
            registerEquityLink(S,{parentId:seller.id,childId:firm.id,ratio:1,kind:'foundation',
              considerationLocal:capital,buyerJournal,childJournal:firm.journals.find(j=>j.text==='創業資本').id,
              bookEquityBase:baseFromLocal(capital,'JP',S),cashAcquiredBase:baseFromLocal(acc(firm,'cash'),'JP',S)});
            firm.plants[0].siteId='JP-YOK';
            if(!firm.research.tree.done.includes('production-1'))firm.research.tree.done.push('production-1');
            put(firm,'PRD-E20',1,240);syncPlant(firm);
            return firm;
          });
          origin.siteId='JP-TOK';syncPlant(seller);syncWorldIdentities(S);
          if(!seller.research.tree.done.includes('production-1'))seller.research.tree.done.push('production-1');
          for(const [id,q,v] of [['PRD-E16',1,1200],['PRD-E17',1,300],['PRD-R04',10,100],[product,3,30]])
            put(seller,id,q,v);
          const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          const orders=buyers.map((buyer,i)=>{
            const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
            return worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,
              productId:product,quantity:i===0?5:3,unitPrice:i===0?31:62,maxFreight:100000});
          });
          const booked=ym(year,1),closed=ym(year,2);
          const row=(state,month)=>worldPhase3B2BMarketSnapshot(state,'MKT-14',month).find(x=>x.productId===product);
          const noFutureOrders=row(S,booked-1)===undefined;
          const initial=row(S,booked),pending=initial?.requestedQty===8&&initial.pendingQty===8;
          const balances=buyers.map(buyer=>acc(buyer,'cash'));
          const sellerCash=acc(seller,'cash');
          for(const order of [...orders].reverse())worldActOnDomesticOrder(S,seller.id,order.id,'approve');
          date(2);worldResolveDomesticOrders(S);
          const [first,second]=orders,cargo=S.worldExpansion.domesticShipments[0];
          if(!cargo){
            const trial=worldDomesticCargo(S,route.id,seller.id,origin.id,buyers[0].id,buyers[0].plants[0].id,product);
            throw Error(JSON.stringify({orders,problem:trial.problem,
              capacity:trial.problem?null:worldDomesticRemainingCapacity(trial),
              cash:acc(buyers[0],'cash'),materials:acc(seller,'materials'),
              stock:seller.stock[product],coal:seller.stock['PRD-R04'],
              fuel:trial.profile?.fuel,freight:worldFreightCharge(trial.profile,3,seller.country,S),
              quote:trial.problem?null:worldDomesticQuote(trial,3,31,S)}));
          }
          const fifo=first.status==='PARTIAL'&&first.acceptedQty===3&&second.status==='REJECTED'
            &&second.acceptedQty===0&&second.result==='NO_ALLOCATION'&&cargo?.orderId===first.id;
          const remainder=first.requestedQty-first.acceptedQty===2&&first.result==='REMAINDER_UNFILLED';
          const physical=seller.stock[product].q===0&&cargo.quantity===3
            &&acc(seller,'worldShipmentStock')===30&&acc(seller,'cash')-sellerCash===cargo.prepaid
            &&balances[0]-acc(buyers[0],'cash')===cargo.prepaid&&balances[1]===acc(buyers[1],'cash');
          const closedRow=row(S,closed);
          const history=JSON.stringify(row(S,booked))===JSON.stringify(initial)
            &&closedRow?.acceptedQty===3&&closedRow.pendingQty===0&&closedRow.deliveredQty===0;
          const after=JSON.stringify(S);worldResolveDomesticOrders(S);
          const noReplay=JSON.stringify(S)===after;
          date(cargo.dueAt%12+1);worldReceiveDomesticShipments(S);
          const saved=parsePayload(savePayload(S)),buyer=company(buyers[0].id,saved);
          const delivered=cargo.status==='DELIVERED'&&buyer.stock[product].q===3&&buyer.stock[product].v===cargo.prepaid
            &&acc(buyer,'worldSupplierAdvances')===0&&row(saved,cargo.dueAt)?.deliveredAmount===93;
          const restored=JSON.stringify(row(saved,booked))===JSON.stringify(initial)
            &&!check(saved).length&&!consolidate(saved).errors.length;
          date(4);
          const op=worldQuarterCatalogOperatingCosts(S).get(seller.id),r=op?.rows['PRD-S03'];
          const fuelDirect=r?.directOperatingCost===cargo.fuelBookCost&&op.directOperatingCost===cargo.fuelBookCost&&op.overhead>=op.directOperatingCost;
          const exactAllocation=op&&Object.values(op.rows).reduce((n,x)=>n+x.cost,0)===op.cogs+op.overhead;
          const evidence=worldQuarterFreightFuelEvidence(S,cargo,false,seller,ym(year,1),ym(year,4))===cargo.fuelBookCost;
          const outOfPeriod=worldQuarterFreightFuelEvidence(S,cargo,false,seller,ym(year,4),ym(year,7))===0;
          const bad=structuredClone(cargo);bad.fuelBookCost++;
          const wrongEvidence=worldQuarterFreightFuelEvidence(S,bad,false,seller,ym(year,1),ym(year,4))===0;
          worldRefreshCatalogDesiredPrices(S);
          const priceSaved=parsePayload(savePayload(S)),fuelRestored=company(seller.id,priceSaved).catalogOperatingPrices?.rows['PRD-S03']?.directOperatingCost===cargo.fuelBookCost;
          return {noFutureOrders,pending,fifo,remainder,physical,history,noReplay,delivered,restored,fuelDirect,exactAllocation,evidence,outOfPeriod,wrongEvidence,fuelRestored};
        }""")
        assert len(ordered) == 15 and all(ordered.values()), ordered
        print("PASS domestic B2B FIFO, historical pending and direct freight fuel reconciliation: 15/15")
        cross_quarter_fuel=page.evaluate("""()=>{
          S=newWorldGame({country:'JP',name:'Chronological domestic purchase orders'});
          const year=1970,product='PRD-R23';
          const date=month=>{
            S.year=year;S.month=month;S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          };
          date(2);
          const seller=company(S.playerId,S),origin=seller.plants[0];
          const put=(firm,id,q,v)=>{
            post(firm,{materials:v},{cash:v},'検証用現物購入','operating',S);
            firm.stock[id]={q,v};
          };
          const capital=localFromBase(5000000,'JP',S);
          post(seller,{cash:capital*2},{capital:capital*2},'検証用の払込資本','financing',S);
          const buyers=['First buyer','Second buyer'].map(name=>{
            post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
            const buyerJournal=seller.journals.at(-1).id;
            const {seedBase}=worldFoundationCapital(S,seller,'JP',capital);
            const firm=initFirm(S,{name,country:'JP',industry:'manufacturing',seedBase,
              size:.7,strategy:'balanced',publicOwnership:false});
            firm.owners=[{id:seller.id,econ:1,vote:1}];
            registerEquityLink(S,{parentId:seller.id,childId:firm.id,ratio:1,kind:'foundation',
              considerationLocal:capital,buyerJournal,childJournal:firm.journals.find(j=>j.text==='創業資本').id,
              bookEquityBase:baseFromLocal(capital,'JP',S),cashAcquiredBase:baseFromLocal(acc(firm,'cash'),'JP',S)});
            firm.plants[0].siteId='JP-YOK';
            if(!firm.research.tree.done.includes('production-1'))firm.research.tree.done.push('production-1');
            put(firm,'PRD-E20',1,240);syncPlant(firm);
            return firm;
          });
          origin.siteId='JP-TOK';syncPlant(seller);syncWorldIdentities(S);
          if(!seller.research.tree.done.includes('production-1'))seller.research.tree.done.push('production-1');
          for(const [id,q,v] of [['PRD-E16',1,1200],['PRD-E17',1,300],['PRD-R04',10,100],[product,3,30]])
            put(seller,id,q,v);
          const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          const orders=buyers.map((buyer,i)=>{
            const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
            return worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,
              productId:product,quantity:i===0?5:3,unitPrice:i===0?31:62,maxFreight:100000});
          });
          const booked=ym(year,2),closed=ym(year,3);
          const row=(state,month)=>worldPhase3B2BMarketSnapshot(state,'MKT-14',month).find(x=>x.productId===product);
          const noFutureOrders=row(S,booked-1)===undefined;
          const initial=row(S,booked),pending=initial?.requestedQty===8&&initial.pendingQty===8;
          const balances=buyers.map(buyer=>acc(buyer,'cash'));
          const sellerCash=acc(seller,'cash');
          for(const order of [...orders].reverse())worldActOnDomesticOrder(S,seller.id,order.id,'approve');
          date(3);worldResolveDomesticOrders(S);
          const [first,second]=orders,cargo=S.worldExpansion.domesticShipments[0];
          if(!cargo){
            const trial=worldDomesticCargo(S,route.id,seller.id,origin.id,buyers[0].id,buyers[0].plants[0].id,product);
            throw Error(JSON.stringify({orders,problem:trial.problem,
              capacity:trial.problem?null:worldDomesticRemainingCapacity(trial),
              cash:acc(buyers[0],'cash'),materials:acc(seller,'materials'),
              stock:seller.stock[product],coal:seller.stock['PRD-R04'],
              fuel:trial.profile?.fuel,freight:worldFreightCharge(trial.profile,3,seller.country,S),
              quote:trial.problem?null:worldDomesticQuote(trial,3,31,S)}));
          }
          const fifo=first.status==='PARTIAL'&&first.acceptedQty===3&&second.status==='REJECTED'
            &&second.acceptedQty===0&&second.result==='NO_ALLOCATION'&&cargo?.orderId===first.id;
          const remainder=first.requestedQty-first.acceptedQty===2&&first.result==='REMAINDER_UNFILLED';
          const physical=seller.stock[product].q===0&&cargo.quantity===3
            &&acc(seller,'worldShipmentStock')===30&&acc(seller,'cash')-sellerCash===cargo.prepaid
            &&balances[0]-acc(buyers[0],'cash')===cargo.prepaid&&balances[1]===acc(buyers[1],'cash');
          const closedRow=row(S,closed);
          const history=JSON.stringify(row(S,booked))===JSON.stringify(initial)
            &&closedRow?.acceptedQty===3&&closedRow.pendingQty===0&&closedRow.deliveredQty===0;
          const after=JSON.stringify(S);worldResolveDomesticOrders(S);
          const noReplay=JSON.stringify(S)===after;
          const local=initFirm(S,{name:'Local independent buyer',country:'JP',seedBase:5000000});
          local.plants[0].siteId='JP-TOK';syncPlant(local);syncWorldIdentities(S);
          put(seller,product,1,10);
          worldLocalPhysicalDelivery(S,seller.id,origin.id,local.id,local.plants[0].id,product,1,100);
          date(4);
          const pre=worldQuarterCatalogOperatingCosts(S).get(seller.id);
          const deferred=pre?.freightTiming?.closing===cargo.fuelBookCost&&pre.freightTiming.opening===0&&pre.overhead===pre.freightTiming.bookedOverhead-cargo.fuelBookCost;
          worldRefreshCatalogDesiredPrices(S);
          const firstSaved=parsePayload(savePayload(S));
          const firstRestored=JSON.stringify(company(seller.id,firstSaved).catalogOperatingPrices)===JSON.stringify(pre);
          worldReceiveDomesticShipments(S);
          const saved=parsePayload(savePayload(S)),buyer=company(buyers[0].id,saved);
          const delivered=cargo.status==='DELIVERED'&&buyer.stock[product].q===3&&buyer.stock[product].v===cargo.prepaid
            &&acc(buyer,'worldSupplierAdvances')===0&&row(saved,cargo.dueAt)?.deliveredAmount===93;
          const restored=JSON.stringify(row(saved,booked))===JSON.stringify(initial)
            &&!check(saved).length&&!consolidate(saved).errors.length;
          date(7);
          const op=worldQuarterCatalogOperatingCosts(S).get(seller.id),rowS=op?.rows['PRD-S03'];
          const recognized=rowS?.directOperatingCost===cargo.fuelBookCost&&op.freightTiming.opening===cargo.fuelBookCost&&op.freightTiming.closing===0;
          const conservation=op&&pre&&op.overhead+pre.overhead===op.freightTiming.bookedOverhead+pre.freightTiming.bookedOverhead;
          const exactAllocation=op&&Object.values(op.rows).reduce((n,x)=>n+x.cost,0)===op.cogs+op.overhead;
          worldRefreshCatalogDesiredPrices(S);
          const priceSaved=parsePayload(savePayload(S)),fuelRestored=!check(priceSaved).length&&JSON.stringify(company(seller.id,priceSaved).catalogOperatingPrices)===JSON.stringify(op);
          const reject=structuredClone(priceSaved);company(seller.id,reject).catalogOperatingPrices.freightTiming.opening++;
          let tamper=false;try{parsePayload(savePayload(reject))}catch(e){tamper=true;}
          const old=structuredClone(S);delete old.worldExpansion.catalogFreightAccrualFrom;
          delete company(seller.id,old).catalogOperatingPrices;
          const noRetro=worldQuarterCatalogOperatingCosts(old).get(seller.id)?.rows['PRD-S03']?.directOperatingCost===0;
          return {fifo,physical,delivered,restored,deferred,firstRestored,recognized,conservation,exactAllocation,fuelRestored,tamper,noRetro};
        }""")
        assert len(cross_quarter_fuel)==12 and all(cross_quarter_fuel.values()),cross_quarter_fuel
        print("PASS domestic freight quarter bridge: 12/12",flush=True)
        international_quarter_fuel=page.evaluate("""()=>{const kind='delivery';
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
 date(2000,2);
 for(const f of [buyer,seller])post(f,{cash:100000000},{capital:100000000},'検証用資本','financing',S);
 const route=worldInternationalRegisterRoute(S,seller.id,'FR-UK-CHANNEL-1994');
 const warehouse=worldInternationalInstallWarehouse(S,buyer.id,bp.id,'FR-UK-CHANNEL-1994');
 const order=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',
  quantity:8,cargoLitres:32,unitPriceSeller:101,maxPaymentBuyer:100000000,paymentDays:kind==='credit-delivery'?90:0,orderDay:15});

 worldInternationalActOrder(S,seller.id,order.id,'approve');
 advance();worldInternationalResolveOrders(S);
 const t=S.worldExpansion.internationalShipments[0];if(!t||t.quantity<4)throw Error('cargo fixture '+order.result);
 const local=initFirm(S,{name:'French local buyer',country:'FR',seedBase:5000000});
 local.plants[0].siteId='FR-PAR';syncPlant(local);syncWorldIdentities(S);
 const sell=()=>{put(seller,'PRD-R23',1,100);worldLocalPhysicalDelivery(S,seller.id,seller.plants[0].id,local.id,local.plants[0].id,'PRD-R23',1,150);};
 sell();
 date(2000,4);
 const q1=worldQuarterCatalogOperatingCosts(S).get(seller.id);
 const deferred=q1?.freightTiming?.closing===t.fuelCost&&q1.overhead===q1.freightTiming.bookedOverhead-t.fuelCost;
 worldRefreshCatalogDesiredPrices(S);
 const initial=JSON.stringify(company(seller.id,parsePayload(savePayload(S))).catalogOperatingPrices)===JSON.stringify(q1);
 worldInternationalAcceptShipment(S,buyer.id,t.id,3);
 const lot=worldInternationalReceiptLots(S,t)[0],rest=t.fuelCost-lot.fuelCost;
 date(2000,7);
 const q2=worldQuarterCatalogOperatingCosts(S).get(seller.id);
 const partial=q2?.freightTiming?.opening===t.fuelCost&&q2.freightTiming.closing===rest&&q2.rows['PRD-S03'].directOperatingCost===lot.fuelCost;
 worldRefreshCatalogDesiredPrices(S);
 const q2saved=JSON.stringify(company(seller.id,parsePayload(savePayload(S))).catalogOperatingPrices)===JSON.stringify(q2);
 worldInternationalRefundShipment(S,t.id);
 sell();
 date(2000,10);
 const q3=worldQuarterCatalogOperatingCosts(S).get(seller.id);
 const refund=t.status==='REFUNDED'&&q3?.freightTiming?.opening===rest&&q3.freightTiming.closing===0&&!q3.rows['PRD-S03'];
 const conservation=q1&&q2&&q3&&[q1,q2,q3].reduce((n,r)=>n+r.overhead,0)===[q1,q2,q3].reduce((n,r)=>n+r.freightTiming.bookedOverhead,0);
 const exact=[q1,q2,q3].every(r=>Object.values(r.rows).reduce((n,x)=>n+x.cost,0)===r.cogs+r.overhead);
 worldRefreshCatalogDesiredPrices(S);
 const saved=parsePayload(savePayload(S)),restored=!check(saved).length&&!consolidate(saved).errors.length&&JSON.stringify(company(seller.id,saved).catalogOperatingPrices)===JSON.stringify(q3);
 const old=structuredClone(S);delete old.worldExpansion.catalogFreightAccrualFrom;delete company(seller.id,old).catalogOperatingPrices;
 const oldBoundary=worldQuarterCatalogOperatingCosts(old).get(seller.id)?.freightTiming===undefined;
 return {deferred,initial,partial,q2saved,refund,conservation,exact,restored,oldBoundary};
}""")
        assert len(international_quarter_fuel)==9 and all(international_quarter_fuel.values()),international_quarter_fuel
        print("PASS international freight partial receipt and refund quarter bridge: 9/9",flush=True)
        credit = page.evaluate("""async()=>{
          const rows=[];
          for(const kind of ['post','advance','same-month','immediate','unpaid-refund','paid-refund','arrears','mixed','sixty','monthly','deferred-refund','immediate-deferred','split-delivery','split-refund','split-deferred']){
          const year=kind==='monthly'?2020:1970,product='PRD-R23';
          S=newWorldGame({country:'JP',name:'Domestic credit lifecycle',era:kind==='monthly'?2020:1900});
          const date=month=>{
            S.year=year;S.month=month;S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          };
          date(1);
          const seller=company(S.playerId,S),origin=seller.plants[0];
          const put=(firm,id,q,v)=>{
            post(firm,{materials:v},{cash:v},'検証用現物購入','operating',S);
            firm.stock[id]={q,v};
          };
          const capital=localFromBase(5000000,'JP',S);
          post(seller,{cash:capital*2},{capital:capital*2},'検証用の払込資本','financing',S);
          const buyers=['First buyer','Second buyer'].map(name=>{
            post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
            const buyerJournal=seller.journals.at(-1).id;
            const {seedBase}=worldFoundationCapital(S,seller,'JP',capital);
            const firm=initFirm(S,{name,country:'JP',industry:'manufacturing',seedBase,
              size:.7,strategy:'balanced',publicOwnership:false});
            firm.owners=[{id:seller.id,econ:1,vote:1}];
            registerEquityLink(S,{parentId:seller.id,childId:firm.id,ratio:1,kind:'foundation',
              considerationLocal:capital,buyerJournal,childJournal:firm.journals.find(j=>j.text==='創業資本').id,
              bookEquityBase:baseFromLocal(capital,'JP',S),cashAcquiredBase:baseFromLocal(acc(firm,'cash'),'JP',S)});
            firm.plants[0].siteId='JP-YOK';
            if(!firm.research.tree.done.includes('production-1'))firm.research.tree.done.push('production-1');
            put(firm,'PRD-E20',1,240);syncPlant(firm);
            return firm;
          });
          origin.siteId='JP-TOK';syncPlant(seller);syncWorldIdentities(S);
          if(!seller.research.tree.done.includes('production-1'))seller.research.tree.done.push('production-1');
          for(const [id,q,v] of [['PRD-E16',1,1200],['PRD-E17',1,300],['PRD-R04',10,100],[product,3,30]])
            put(seller,id,q,v);
          const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');

          const warehouses=buyers.map(buyer=>worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO'));
          const split=kind.startsWith('split-');
          const days=kind==='immediate'||kind==='immediate-deferred'||split?0:kind==='advance'||kind==='paid-refund'||kind==='deferred-refund'?30:kind==='same-month'?30:kind==='sixty'?60:90;
          const day=kind==='advance'||kind==='paid-refund'||kind==='deferred-refund'?1:15;
          const place=(i,term,d)=>worldPlaceDomesticOrder(S,buyers[i].id,{routeId:route.id,warehouseId:warehouses[i].id,productId:product,quantity:5,unitPrice:31,maxFreight:100000,orderDay:d,paymentDays:term});
          const first=place(0,days,day),second=kind==='mixed'?place(1,0,15):null;
          if(second)worldActOnDomesticOrder(S,seller.id,second.id,'approve');
          worldActOnDomesticOrder(S,seller.id,first.id,'approve');
          const buyer=buyers[0],b0=acc(buyer,'cash'),s0=acc(seller,'cash'),rev=acc(seller,'sales');
          worldResolveDomesticOrders(S);
          const t=S.worldExpansion.domesticShipments[0],amount=t?.prepaid;
          if(!t)throw Error('no credit cargo '+kind+' '+JSON.stringify(first));
          const dispatch=first.status==='PARTIAL'&&first.acceptedQty===3&&(!second||second.status==='REJECTED')&&t.status==='IN_TRANSIT'&&acc(seller,'worldShipmentStock')===30&&acc(seller,'sales')===rev&&(!buyer.stock[product]?.q);
          const initial=acc(buyer,'cash')===b0-(days?0:amount)&&acc(seller,'cash')===s0+(days?0:amount)&&Boolean(t.credit)===Boolean(days);
          const repeat=fn=>{const before=JSON.stringify(S);fn(S);return before===JSON.stringify(S);};
          const noDispatchReplay=repeat(worldResolveDomesticOrders);
          if(split){
            const refuse=(fn)=>{const before=JSON.stringify(S);try{fn();return false}catch{return before===JSON.stringify(S)}};
            const tid=t.id,read=()=>S.worldExpansion.domesticShipments.find(r=>r.id===tid),clean=()=>{
              const saved=parsePayload(savePayload(S)),g=consolidate(saved);
              return !check(saved).length&&!g.errors.length;
            };
            const beforeDue=refuse(()=>worldAcceptDomesticShipment(S,buyer.id,tid,1));
            date(2);
            const invalid=refuse(()=>worldAcceptDomesticShipment(S,buyer.id,tid,0))&&refuse(()=>worldAcceptDomesticShipment(S,buyer.id,tid,4))
              &&refuse(()=>worldAcceptDomesticShipment(S,buyers[1].id,tid,1));
            VIEW_FIRM=buyer.id;
            const panel=document.createElement('div');
            panel.innerHTML=worldDomesticLogisticsPanel(buyer,true);
            document.body.append(panel);
            const form=panel.querySelector('form[data-world-domestic="receipt"]');
            form.querySelector('input[name="quantity"]').value='1';form.requestSubmit();panel.remove();
            const firstAmount=31+Math.round(t.freightCost/3),balance=amount-firstAmount;
            const firstReceipt=t.acceptances?.[0],buyerMoves=phase8CargoBuyerMoves(S,buyer),sellerMoves=phase8CargoSellerMoves(S,seller),
              residualMerge=(buyerMoves===null||buyerMoves.some(m=>m.id===tid&&m.quantity===2&&m.prepaid===balance))&&(sellerMoves===null||sellerMoves.some(m=>m.id===tid&&m.bookCost===20&&m.prepaid===balance));
            const firstPortion=firstReceipt?.quantity===1&&t.status==='IN_TRANSIT'&&t.accounting.terminal===null
              &&buyer.stock[product].q===1&&buyer.stock[product].v===firstAmount&&acc(seller,'worldShipmentStock')===20
              &&acc(buyer,'worldSupplierAdvances')===balance&&acc(seller,'worldCustomerAdvances')===-balance
              &&worldDomesticWarehouseReservations(S.worldExpansion,t.warehouseId)===2
              &&consolidate(S).adjustments.domesticAdvanceEliminated===baseFromLocal(balance,buyer.country,S);
            const partialClean=clean(),bad=structuredClone(S);
            bad.worldExpansion.domesticShipments[0].acceptances[0].quantity=2;
            let tamper=false;try{parsePayload(savePayload(bad));}catch{tamper=true;}
            const observed=worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(year,2)).find(r=>r.productId===product)?.deliveredQty===1
              &&worldServiceActivity(S,'PRD-S03').some(r=>r.ref===firstReceipt.id&&r.quantity===1);
            date(3);
            let completed;
            if(kind==='split-delivery'){
              worldReceiveDomesticShipments(S);
              completed=read().status==='DELIVERED'&&buyer.stock[product].q===3&&buyer.stock[product].v===amount
                &&read().acceptances.length===2&&read().acceptances.at(-1).quantity===2&&acc(seller,'sales')===rev-amount;
            }else{
              if(kind==='split-deferred'){
                const cash=acc(seller,'cash');post(seller,{otherExpense:cash},{cash},'検証用返金資金不足','operating',S);
              }
              worldRefundDomesticShipment(S,tid);
              const deferred=kind==='split-deferred';
              const claim=!deferred||read().status==='REFUND_PENDING'&&acc(buyer,'worldDomesticReceivable')===balance&&acc(seller,'worldDomesticPayable')===-balance&&clean();
              if(deferred){post(seller,{cash:balance},{otherRevenue:balance},'検証用返金資金回復','operating',S);worldSettleDomesticCredit(S);}
              const refundPair=worldDomesticCreditCashPairs(S).at(-1);
              completed=claim&&read().status==='REFUNDED'&&buyer.stock[product].q===1&&buyer.stock[product].v===firstAmount
                &&acc(buyer,'cash')===b0-firstAmount&&acc(seller,'sales')===rev-firstAmount
                &&refundPair.fromCash===-balance&&refundPair.toCash===balance;
            }
            const terminal=acc(seller,'worldShipmentStock')===0&&acc(buyer,'worldSupplierAdvances')===0&&acc(seller,'worldCustomerAdvances')===0
              &&worldDomesticWarehouseReservations(S.worldExpansion,t.warehouseId)===0;
            rows.push({kind,dispatch,initial,noDispatchReplay,beforeDue,invalid,residualMerge,firstPortion,partialClean,tamper,observed,completed,terminal,clean:clean(),noReplay:repeat(worldReceiveDomesticShipments)});
            continue;
          }
          // Direct 1970 fixtures deliberately skip years of monthly snapshots.
          // A missing opening balance must not masquerade as a reconciled CF.
          // The separate 2020 monthly case below requires real committed CF.
          const clean=()=>{
            const saved=parsePayload(savePayload(S)),g=consolidate(saved),issues=check(saved);
            const st=saved.worldExpansion.domesticShipments[0],seller=company(st.sellerId,saved),buyer=company(st.buyerId,saved);
            const advance=st.status==='IN_TRANSIT'&&worldDomesticFunded(st)?st.prepaid:0;
            const debt=(st.status==='DELIVERED'&&!worldDomesticFunded(st)||st.status==='REFUND_PENDING')?st.prepaid:0;
            const pairs=worldDomesticCreditCashPairs(saved);
            const validPairs=pairs.length===(worldDomesticFunded(st)?st.status==='REFUNDED'?2:1:0)
              &&(!worldDomesticFunded(st)||pairs[0].toJournal===(st.credit?.journal??st.accounting.dispatch+2))
              &&pairs.every(p=>cashOfJournal(company(p.seller,saved).journals.find(j=>j.id===p.fromJournal))===p.fromCash
                &&cashOfJournal(company(p.buyer,saved).journals.find(j=>j.id===p.toJournal))===p.toCash&&p.fromCash+p.toCash===0);
            const ok=!issues.length&&!g.errors.length&&validPairs
              &&g.adjustments.domesticAdvanceEliminated===baseFromLocal(advance,buyer.country,saved)
              &&g.adjustments.domesticCreditEliminated===baseFromLocal(debt,seller.country,saved)
              &&g.spot.domesticInternalAdvances===Math.round(advance*balanceFxRate(saved,buyer))
              &&g.spot.domesticInternalCredit===Math.round(debt*balanceFxRate(saved,seller))
              &&(g.cf.openingCash===null?g.cf.unreconciled===null&&!g.cf.reconciled:g.cf.reconciled);
            if(!ok)throw Error('domestic credit audit '+kind+' '+JSON.stringify({issues,errors:g.errors,cf:g.cf,validPairs,advance,debt,adjustments:g.adjustments,spot:g.spot}));
            return ok;
          };
          if(kind==='monthly'){
            const shipmentId=t.id;
            const snapshots=[];
            for(let i=1;i<=4;i++){
              await runMonth();
              const closed=ym(year,i),current=S.worldExpansion.domesticShipments.find(x=>x.id===shipmentId);
              const g=consolidate(S),snapshot=S.consoHistory.find(x=>x.month===closed);
              if(S.monthCommitted!==closed||!snapshot?.cf?.reconciled||!g.cf.reconciled||check(S).length||g.errors.length)
                throw Error('actual domestic monthly close '+i+' '+JSON.stringify({diagnostic:LAST_MONTH_DIAGNOSTIC,cf:g.cf,errors:g.errors}));
              snapshots.push(i===1?current.status==='IN_TRANSIT'&&!worldDomesticFunded(current):
                i<4?current.status==='DELIVERED'&&!worldDomesticFunded(current)&&acc(company(current.sellerId,S),'worldDomesticReceivable')===current.prepaid:
                current.status==='DELIVERED'&&worldDomesticFunded(current)&&acc(company(current.sellerId,S),'worldDomesticReceivable')===0);
            }
            rows.push({kind,dispatch,initial,noDispatchReplay,actualMonthly:snapshots.every(Boolean),restore:!check(parsePayload(savePayload(S))).length});
            continue;
          }
          const startClean=clean();
          const reject=(mutate)=>{const saved=structuredClone(S);mutate(saved,saved.worldExpansion.domesticShipments[0]);try{parsePayload(savePayload(saved));return false}catch{return true}};
          const tamper=days?reject((s,t)=>t.credit.dueDate='1970-12-31')&&reject((s,t)=>delete t.credit):true;
          worldSettleDomesticCredit(S);
          const early=kind==='advance'||kind==='paid-refund'||kind==='deferred-refund';
          const funded=worldDomesticFunded(t);
          const earlyCorrect=funded===(early||!days)&&acc(buyer,'cash')===b0-(funded?amount:0)&&acc(buyer,'worldSupplierAdvances')===(funded?amount:0);
          const protectedMerger=phase8CargoBuyerMoves(S,buyer,seller)===null&&phase8CargoSellerMoves(S,seller,buyer)===null;
          if(kind==='deferred-refund'||kind==='immediate-deferred'){
           const cash=acc(seller,'cash');post(seller,{otherExpense:cash},{cash},'検証用返金資金不足','operating',S);
           date(3);worldRefundDomesticShipment(S,t.id);
           const pending=t.status==='REFUND_PENDING'&&t.refundedAt===null&&acc(seller,'cash')===0&&acc(buyer,'cash')===b0-amount
             &&acc(seller,'worldShipmentStock')===0&&acc(seller,'worldCustomerAdvances')===0&&acc(buyer,'worldSupplierAdvances')===0
             &&acc(seller,'sales')===rev&&-acc(seller,'worldDomesticPayable')===amount&&acc(buyer,'worldDomesticReceivable')===amount;
           const pendingClean=clean(),noPhantom=repeat(worldSettleDomesticCredit),noReceipt=repeat(worldReceiveDomesticShipments);
           const refundTamper=reject((s,t)=>t.refund.cancelledAt=t.dueAt)&&reject((s,t)=>t.refund.journal=t.accounting.terminal)&&reject((s,t)=>delete t.refund);
           const debtMove=(from,to,role)=>phase8DomesticDebtMoves(S,from,to)?.some(m=>m.id===t.id&&m.kind==='refund'&&m.role===role&&m.amount===amount);
           const protectedRefund=phase8CargoBuyerMoves(S,buyer)?.length===0&&phase8CargoSellerMoves(S,seller)?.length===0
             &&phase8DomesticDebtMoves(S,buyer,seller)===null&&phase8DomesticDebtMoves(S,seller,buyer)===null
             &&debtMove(buyer,buyers[1],'buyer')&&debtMove(seller,buyers[1],'seller');
           post(seller,{cash:amount},{otherRevenue:amount},'検証用返金資金回復','operating',S);
           date(4);worldSettleDomesticCredit(S);
           const recovered=t.status==='REFUNDED'&&t.refundedAt===ym(year,4)&&t.refund.cancelledAt===ym(year,3)
             &&acc(seller,'cash')===0&&acc(buyer,'cash')===b0&&acc(seller,'worldDomesticPayable')===0&&acc(buyer,'worldDomesticReceivable')===0
             &&cashOfJournal(seller.journals.find(j=>j.id===t.refund.journal))===-amount
             &&cashOfJournal(buyer.journals.find(j=>j.id===t.refund.journal+1))===amount;
           rows.push({kind,dispatch,initial,noDispatchReplay,startClean,tamper,earlyCorrect,protectedMerger,pending,pendingClean,noPhantom,noReceipt,refundTamper,protectedRefund,recovered,clean:clean(),replay:repeat(worldSettleDomesticCredit)});
           continue;
          }
          if(kind==='paid-refund'||kind==='unpaid-refund'){
           date(3);worldRefundDomesticShipment(S,t.id);
           const refunded=t.status==='REFUNDED'&&acc(seller,'worldShipmentStock')===0&&acc(buyer,'worldSupplierAdvances')===0&&acc(seller,'worldCustomerAdvances')===0&&acc(buyer,'cash')===b0&&acc(seller,'cash')===s0&&acc(seller,'sales')===rev;
           rows.push({kind,dispatch,initial,noDispatchReplay,startClean,tamper,earlyCorrect,protectedMerger,refunded,clean:clean(),replay:repeat(worldSettleDomesticCredit)});
           continue;
          }
          date(2);worldReceiveDomesticShipments(S);
          const delivered=t.status==='DELIVERED'&&buyer.stock[product].q===3&&buyer.stock[product].v===amount&&acc(seller,'worldShipmentStock')===0&&acc(seller,'sales')===rev-worldDomesticSale(t)&&acc(buyer,'worldSupplierAdvances')===0;
          const debt=acc(seller,'worldDomesticReceivable')===(funded?0:amount)&&-acc(buyer,'worldDomesticPayable')===(funded?0:amount);
          const receiptClean=clean(),noReceiptReplay=repeat(worldReceiveDomesticShipments);
          if(kind==='arrears'){
           const cash=acc(buyer,'cash');post(buyer,{otherExpense:cash},{cash},'検証用現金不足','operating',S);
           date(4);worldSettleDomesticCredit(S);
           if(t.credit.paidAt!==null||-acc(buyer,'worldDomesticPayable')!==amount)throw Error('fabricated payment');
           post(buyer,{cash:amount},{otherRevenue:amount},'検証用回収資金','operating',S);
           date(5);
          }else if(days===90)date(4);else if(days===60)date(3);
          worldSettleDomesticCredit(S);
          const settled=worldDomesticFunded(t)&&acc(seller,'worldDomesticReceivable')===0&&acc(buyer,'worldDomesticPayable')===0&&acc(seller,'cash')===s0+amount&&(kind==='arrears'?acc(buyer,'cash')===0:acc(buyer,'cash')===b0-amount);
          const paymentDate=days?(t.credit.paidAt===(early?ym(year,1):kind==='arrears'?ym(year,5):days===90?ym(year,4):days===60?ym(year,3):ym(year,2))):true;
          const paymentTamper=days?reject((s,t)=>t.credit.journal++):true;
          rows.push({kind,dispatch,initial,noDispatchReplay,startClean,tamper,earlyCorrect,protectedMerger,delivered,debt,receiptClean,noReceiptReplay,settled,paymentDate,paymentTamper,clean:clean(),replay:repeat(worldSettleDomesticCredit)});
          }
          return {rows,calendar:worldDomesticOrderTerms(ym(1900,1),31,30).dueDate==='1900-03-02'&&worldDomesticOrderTerms(ym(2000,1),31,30).dueDate==='2000-03-01'&&worldDomesticOrderTerms(ym(1900,12),31,90).dueDate==='1901-03-31'};
        }""")
        assert credit["calendar"] and len(credit["rows"]) == 15 and all(all(v for k,v in row.items() if k!="kind") for row in credit["rows"]),credit
        print("PASS domestic credit: 0/30/60/90 days, mixed FIFO, actual monthly CF, fixed/spot open balance elimination, exact cash legs, overdue, cancellation, deferred refund claims and recovery, calendar and restore")
        print("PASS domestic physical acceptance: UI 1/3 receipt, remaining title and advances, final delivery, residual refund and deferred refund, tamper and replay")
        landed_cost = page.evaluate("""()=>{
          S=newWorldGame({country:'JP',name:'Landed cost comparison'});
          S.year=1970;S.month=1;S.monthCommitted=ym(1970,1)-1;
          applyWorldHistory(S);
          const sellerA=company(S.playerId),sellerB=initFirm(S,{name:'Near origin',country:'JP',seedBase:5000000});
          const buyer=initFirm(S,{name:'AI processor',country:'JP',seedBase:5000000});
          const product='PRD-R23',roadSite='JP-NGO',railSite='JP-YOK';
          const roadPlant=buyer.plants[0],railPlant={...structuredClone(roadPlant),id:'P-TEST-RECEIVER-RAIL'};
          buyer.plants.push(railPlant);
          roadPlant.siteId=roadSite;railPlant.siteId=railSite;
          for(const seller of [sellerA,sellerB])seller.plants[0].siteId='JP-TOK';
          for(const firm of [sellerA,sellerB,buyer]){
            if(!firm.research.tree.done.includes('production-1'))firm.research.tree.done.push('production-1');
            syncPlant(firm);
          }
          for(const plant of [roadPlant,railPlant]){
            plant.kind='assembly';plant.componentLines=[];plant.lastProduced=0;
            worldPlanSave(buyer,plant,'PRD-C02',1);
          }
          syncPlant(buyer);syncWorldIdentities(S);
          const put=(firm,id,q,v)=>{
            post(firm,{materials:v},{cash:v},'検証用現物購入','operating',S);
            firm.stock[id]={q,v};
          };
          put(sellerA,'PRD-E15',1,1000);put(sellerA,'PRD-M16',12,240);put(sellerA,product,10,100);
          put(sellerB,'PRD-E16',1,1200);put(sellerB,'PRD-E17',1,300);
          put(sellerB,'PRD-R04',12,120);put(sellerB,product,10,900);
          put(buyer,'PRD-E20',2,480);
          const road=worldRegisterDomesticRoute(S,sellerA.id,'JP-TOK',roadSite,347,'VERIFIED','JP-TOMEI-TOKYO-KOMAKI');
          const rail=worldRegisterDomesticRoute(S,sellerB.id,'JP-TOK',railSite,29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          worldInstallDomesticWarehouse(S,buyer.id,roadPlant.id,'JP-NAGOYA-SILO');
          worldInstallDomesticWarehouse(S,buyer.id,railPlant.id,'JP-YOKOHAMA-SHINKO');
          buyer.auto=true;
          const quote=(route,seller,plant)=>{
            const cargo=worldDomesticCargo(S,route.id,seller.id,seller.plants[0].id,buyer.id,plant.id,product);
            if(cargo.problem)throw Error(cargo.problem);
            const price=worldPhase3RegionalB2BUnitPrice(S,seller,product,plant.siteId);
            const value=worldDomesticQuote(cargo,4,price,S);
            if(value.problem)throw Error(value.problem);
            return value;
          };
          const roadPrice=quote(road,sellerA,roadPlant),railPrice=quote(rail,sellerB,railPlant);
          const fallback=structuredClone(S),noFuel=company(sellerB.id,fallback);
          const fuelCost=consume(noFuel,'PRD-R04',12);
          post(noFuel,{otherExpense:fuelCost},{materials:fuelCost},'検証用燃料の払出','operating',fallback);
          const limited=structuredClone(S),limitedSeller=company(sellerB.id,limited);
          const stockCost=consume(limitedSeller,product,8);
          post(limitedSeller,{otherExpense:stockCost},{materials:stockCost},'検証用原料の払出','operating',limited);
          // The cheaper automatic rail supplier needs all ten units for its own production.
          const reserved=structuredClone(S),reservedSeller=company(sellerB.id,reserved),reservedPlant=reservedSeller.plants[0];
          reservedSeller.auto=true;reservedPlant.kind='assembly';reservedPlant.componentLines=[];syncPlant(reservedSeller);
          worldPlanSave(reservedSeller,reservedPlant,'PRD-C02',5);
          const ownNeeds=worldDomesticPlannedInput(reserved,reservedSeller,product);
          worldPlanDomesticPurchases(reserved);
          const protectedOrders=reserved.worldExpansion.domesticOrders;
          worldPlanDomesticPurchases(reserved);
          const ownReserve=ownNeeds===10&&protectedOrders.length===1&&protectedOrders[0].routeId===road.id&&protectedOrders[0].requestedQty===2&&reservedSeller.stock[product].q===10;
          // A different buyer's earlier real order must not be promised again to this buyer.
          const held=structuredClone(S),hs=company(sellerB.id,held);
          const other=initFirm(held,{name:'Earlier rail customer',country:'JP',seedBase:5000000});
          other.auto=false;other.plants[0].siteId=railSite;
          if(!other.research.tree.done.includes('production-1'))other.research.tree.done.push('production-1');
          post(other,{materials:240},{cash:240},'検証用倉庫設備','operating',held);other.stock['PRD-E20']={q:1,v:240};
          syncPlant(other);syncWorldIdentities(held);
          worldInstallDomesticWarehouse(held,other.id,other.plants[0].id,'JP-YOKOHAMA-SHINKO');
          const earlier=worldDomesticCargo(held,rail.id,hs.id,hs.plants[0].id,other.id,other.plants[0].id,product);
          const earlierQuote=worldDomesticQuote(earlier,8,railPrice.unitPrice,held);
          if(earlier.problem||earlierQuote.problem)throw Error('earlier order fixture');
          worldQueueDomesticOrder(held,earlier,8,earlierQuote.unitPrice,earlierQuote.freight,'MANUAL');
          // The route has ten nominal units; an earlier eight-unit order
          // and its fuel are not available to a second buyer.
          const bounded=structuredClone(held),bs=company(sellerB.id,bounded),bb=company(buyer.id,bounded);
          post(bs,{materials:900},{cash:900},'検証用追加原料','operating',bounded);bs.stock[product].q+=10;bs.stock[product].v+=900;
          worldPlanSave(bb,bb.plants.find(p=>p.siteId===railSite),'PRD-C02',3);
          const fuelLimited=structuredClone(bounded),fs=company(sellerB.id,fuelLimited);
          const fuelCost2=consume(fs,'PRD-R04',11);post(fs,{otherExpense:fuelCost2},{materials:fuelCost2},'検証用燃料払出','operating',fuelLimited);
          const observed=worldProcurementObservations(fuelLimited,[buyer.id]),fuelReserved=observed.holds.get(fs.id+'|PRD-R04')===worldDomesticFreightUnits(rail,8);
          worldPlanDomesticPurchases(bounded);
          const routeBound=bounded.worldExpansion.domesticOrders.filter(o=>o.routeId===rail.id).reduce((n,o)=>n+o.requestedQty,0)===10;
          const pre=acc(fs,'cash'),stockBefore=JSON.stringify(fs.stock);
          worldPlanDomesticPurchases(fuelLimited);
          const fuelBound=fuelLimited.worldExpansion.domesticOrders.every(o=>o.routeId!==rail.id||o.buyerId!==buyer.id)&&acc(fs,'cash')===pre&&JSON.stringify(fs.stock)===stockBefore;
          const rejected=fuelLimited.worldExpansion.domesticOrders[0];rejected.status='REJECTED';rejected.closedAt=ym(fuelLimited.year,fuelLimited.month);rejected.closedSequence=fuelLimited.seq++;rejected.result='SELLER_DECLINED';
          worldPlanDomesticPurchases(fuelLimited);
          const releasedFuel=fuelLimited.worldExpansion.domesticOrders.some(o=>o.status==='OPEN'&&o.routeId===rail.id&&o.buyerId===buyer.id);
          const pathRestore=!check(parsePayload(savePayload(bounded))).length&&!check(parsePayload(savePayload(fuelLimited))).length;
          const heldCash=acc(hs,'cash'),heldStock=hs.stock[product].q;
          worldPlanDomesticPurchases(held);
          const added=held.worldExpansion.domesticOrders.filter(o=>o.buyerId===buyer.id);
          const priorHold=added.reduce((n,o)=>n+o.requestedQty,0)===4
            &&added.filter(o=>o.routeId===rail.id).reduce((n,o)=>n+o.requestedQty,0)<=2
            &&hs.stock[product].q===heldStock&&acc(hs,'cash')===heldCash;
          const stock=JSON.stringify(buyer.stock),cash=acc(buyer,'cash');
          worldPlanDomesticPurchases(S);worldPlanDomesticPurchases(S);
          worldPlanDomesticPurchases(fallback);worldPlanDomesticPurchases(fallback);worldPlanDomesticPurchases(limited);
          const orders=S.worldExpansion.domesticOrders,backup=fallback.worldExpansion.domesticOrders;
          const costComparison=roadPrice.unitPrice<railPrice.unitPrice&&roadPrice.prepay>railPrice.prepay;
          // The two routes serve DIFFERENT plants, not interchangeable destinations.
          // Choose the cheaper route first but do not send Nagoya's requirement to Yokohama.
          const cheapest=orders.length===2&&orders[0].routeId===rail.id&&orders[0].requestedQty===2
            &&orders[1].routeId===road.id&&orders[1].requestedQty===2
            &&orders[0].requestedQty*orders[0].unitPrice+orders[0].maxFreight<orders[1].requestedQty*orders[1].unitPrice+orders[1].maxFreight;
          const available=backup.length===1&&backup[0].routeId===road.id&&backup[0].requestedQty===2;
          const fb=company(buyer.id,fallback),fp=worldPhase3PlannedInputIndex(fallback);
          const fo=worldProcurementObservations(fallback,fp.byFirm.keys());
          const allocated=worldProcurementSiteNeeds(fb,product,fp.byFirm.get(fb.id).get(product),fo);
          const destinationOutstanding=(allocated.get(roadSite)??0)===0&&allocated.get(railSite)===2;
          // A cancelled real order releases only its destination's obligation.
          backup[0].status='CANCELLED';
          const released=worldProcurementSiteNeeds(fb,product,fp.byFirm.get(fb.id).get(product),worldProcurementObservations(fallback,fp.byFirm.keys()));
          const destinationReleased=released.get(roadSite)===2&&released.get(railSite)===2;
          backup[0].status='OPEN';
          const split=limited.worldExpansion.domesticOrders;
          const residual=split.length===2&&split[0].routeId===rail.id&&split[0].requestedQty===2
            &&split[1].routeId===road.id&&split[1].requestedQty===2;
          const unchanged=JSON.stringify(buyer.stock)===stock&&acc(buyer,'cash')===cash;
          const saved=parsePayload(savePayload(S)),savedFallback=parsePayload(savePayload(fallback));
          const restore=JSON.stringify(saved.worldExpansion.domesticOrders)===JSON.stringify(orders)
            &&JSON.stringify(savedFallback.worldExpansion.domesticOrders)===JSON.stringify(backup)
            &&!check(saved).length&&!check(savedFallback).length;
          return {costComparison,cheapest,available,residual,ownReserve,priorHold,unchanged,restore,destinationOutstanding,destinationReleased,fuelReserved,routeBound,fuelBound,releasedFuel,pathRestore,roadPrice,railPrice};
        }""")
        assert all(landed_cost[name] for name in ("costComparison", "cheapest", "available", "residual", "ownReserve", "priorHold", "unchanged", "restore", "destinationOutstanding", "destinationReleased", "fuelReserved", "routeBound", "fuelBound", "releasedFuel", "pathRestore")), landed_cost
        print("PASS AI B2B landed prices, distinct destination commitments, unavailable fuel, repeat and cancellation")
        direct_upkeep=page.evaluate("""()=>{
          S=newWorldGame({country:'JP',name:'Landed cost comparison'});
          S.year=1970;S.month=1;S.monthCommitted=ym(1970,1)-1;
          applyWorldHistory(S);
          const sellerA=company(S.playerId),sellerB=initFirm(S,{name:'Near origin',country:'JP',seedBase:5000000});
          const buyer=initFirm(S,{name:'AI processor',country:'JP',seedBase:5000000});
          const product='PRD-R23',roadSite='JP-NGO',railSite='JP-YOK';
          const roadPlant=buyer.plants[0],railPlant={...structuredClone(roadPlant),id:'P-TEST-RECEIVER-RAIL'};
          buyer.plants.push(railPlant);
          roadPlant.siteId=roadSite;railPlant.siteId=railSite;
          for(const seller of [sellerA,sellerB])seller.plants[0].siteId='JP-TOK';
          for(const firm of [sellerA,sellerB,buyer]){
            if(!firm.research.tree.done.includes('production-1'))firm.research.tree.done.push('production-1');
            syncPlant(firm);
          }
          for(const plant of [roadPlant,railPlant]){
            plant.kind='assembly';plant.componentLines=[];plant.lastProduced=0;
            worldPlanSave(buyer,plant,'PRD-C02',1);
          }
          syncPlant(buyer);syncWorldIdentities(S);
          const put=(firm,id,q,v)=>{
            post(firm,{materials:v},{cash:v},'検証用現物購入','operating',S);
            firm.stock[id]={q,v};
          };
          put(sellerA,'PRD-E15',1,1000);put(sellerA,'PRD-M16',12,240);put(sellerA,product,10,100);
          put(sellerB,'PRD-E16',1,1200);put(sellerB,'PRD-E17',1,300);
          put(sellerB,'PRD-R04',12,120);put(sellerB,product,10,900);
          put(buyer,'PRD-E20',2,480);
          const road=worldRegisterDomesticRoute(S,sellerA.id,'JP-TOK',roadSite,347,'VERIFIED','JP-TOMEI-TOKYO-KOMAKI');
          const rail=worldRegisterDomesticRoute(S,sellerB.id,'JP-TOK',railSite,29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
          worldInstallDomesticWarehouse(S,buyer.id,roadPlant.id,'JP-NAGOYA-SILO');
          worldInstallDomesticWarehouse(S,buyer.id,railPlant.id,'JP-YOKOHAMA-SHINKO');

const assets=[...Object.values(S.worldExpansion.domesticRoutes),...Object.values(S.worldExpansion.domesticWarehouses)];
const month=ym(S.year,S.month),amounts=assets.map(a=>worldDirectFreightMaintenance(S,a,company(a.ownerCompanyId,S)));
const nominal=assets.length===4&&amounts.every((v,i)=>v===Math.max(1,localFromBase(worldConstructionTerms(S,assets[i].id.split('-')[0],assets[i].profileId).capacity*10,'JP',S)))&&amounts[0]<amounts[1];
// All companies close together. Include paid opening machinery in the
// independent owner totals so a missing or duplicate charge still fails.
const machines=Object.values(S.worldExpansion.manufacturingTools).filter(t=>t.retiredAt==null&&t.installedAt<=month);
const expected=new Map(S.firms.map(f=>[f.id,acc(f,'maintenance')]));
const charges=assets.map((a,i)=>[a,amounts[i],'直接取得物流設備の固定維持費 ']);
for(const tool of machines){
 const f=company(tool.ownerCompanyId,S),plant=f.plants.find(p=>p.id===tool.plantId);
 charges.push([tool,Math.max(1,localFromBase(plant.capacity,f.country,S)),'機械設備の固定維持費 ']);
}
for(const [asset,fee] of charges)expected.set(asset.ownerCompanyId,expected.get(asset.ownerCompanyId)+fee);
worldDepreciateInfrastructure(S);
const booked=charges.every(([asset,fee,memo])=>{
 const matches=company(asset.ownerCompanyId,S).journals.filter(j=>j.text===memo+asset.id&&j.when===month);
 return matches.length===1&&journalAccountFlow(matches[0],'maintenance')===fee;
});
const exact=S.firms.every(f=>acc(f,'maintenance')===expected.get(f.id));
const once=JSON.stringify(S);worldDepreciateInfrastructure(S);
const idempotent=once===JSON.stringify(S);
const fixed=assets.every((a,i)=>worldDirectFreightMaintenance(S,{...a,condition:0},company(a.ownerCompanyId,S))===amounts[i]);
const legacy=worldDirectFreightMaintenance(S,{...assets[0],status:'TEST_FIXTURE'},company(assets[0].ownerCompanyId,S))===0;
const funded=worldDirectFreightMaintenance(S,{...assets[0],constructionReceiptId:'ICR-test'},company(assets[0].ownerCompanyId,S))===0;
const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
return {nominal,booked,exact,idempotent,fixed,legacy,funded,clean};
}""")
        assert len(direct_upkeep)==8 and all(direct_upkeep.values()),direct_upkeep
        print("PASS direct domestic logistics fixed nominal-capacity maintenance:",len(direct_upkeep),flush=True)
        international_upkeep=page.evaluate("""()=>{
          S=newWorldGame({country:'UK',name:'Phase 4 Channel freight'});
          // Historical exact-amount fixture; new tariff is covered by the monthly freight audit.
          delete S.worldExpansion.freightRateFromSeq;
          const buyer=company(S.playerId),bp=buyer.plants[0];
          const capital=300000,parentJournal=S.seq;
          post(buyer,{investment:capital},{cash:capital},'検証用海外法人の正式設立','investing',S);
          const seller=initFirm(S,{name:'France exporter',country:'FR',seedBase:570000,publicOwnership:false});
          seller.owners=[{id:buyer.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:seller.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'UK'),
            cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'FR')});
          const sp=seller.plants[0];
          bp.siteId='UK-LON';sp.siteId='FR-PAR';
          buyer.auto=false;seller.auto=false;
          for(const f of [seller,buyer]){
            if(!f.research.tree.done.includes('production-1'))
              f.research.tree.done.push('production-1');
            for(const m of f.models)f.plans[m.id]=0;
          }
          const put=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物取得','operating',S);
            f.stock[id]={q,v};
          };
          put(seller,'PRD-E15',1,2500);
          put(seller,'PRD-M16',30,300);
          put(seller,'PRD-R19',12,600);
          put(buyer,'PRD-E20',1,200);
          // Found the foreign subsidiary with balanced 1900 books; travel begins after 1994.
          S.year=2000;S.month=1;S.monthCommitted=ym(2000,1)-1;
          applyWorldHistory(S);syncWorldIdentities(S);
          const route=worldInternationalRegisterRoute(S,seller.id,'FR-UK-CHANNEL-1994');
          const warehouse=worldInternationalInstallWarehouse(S,buyer.id,bp.id,'FR-UK-CHANNEL-1994');
const assets=[route,warehouse],month=ym(S.year,S.month),quotes=assets.map(a=>worldDirectFreightMaintenance(S,a,company(a.ownerCompanyId,S)));
const exact=quotes.every((v,i)=>v===Math.max(1,localFromBase(worldConstructionTerms(S,assets[i].id.split('-')[0],assets[i].profileId).capacity*10,company(assets[i].ownerCompanyId,S).country,S)));
worldDepreciateInfrastructure(S);
const booked=assets.every((a,i)=>company(a.ownerCompanyId,S).journals.some(j=>j.text==='直接取得物流設備の固定維持費 '+a.id&&journalAccountFlow(j,'maintenance')===quotes[i]));
const restored=!check(parsePayload(savePayload(S))).length,clean=!check(S).length&&!consolidate(S).errors.length;
worldRetireInternationalAsset(S,seller.id,route.id);
const count=()=>seller.journals.filter(j=>j.text==='直接取得物流設備の固定維持費 '+route.id).length;
const prior=count();S.month++;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);
worldDepreciateInfrastructure(S);
const retired=route.retiredAt===month&&count()===prior;
return {exact,booked,restored,clean,retired};
}""")
        assert len(international_upkeep)==5 and all(international_upkeep.values()),international_upkeep
        print("PASS direct international logistics maintenance and retirement:",len(international_upkeep),flush=True)
        browser.close()
    print("PASS Phase 3: demand-aware AI purchase, regional price, real stock, "
          "dispatch, delivery, accounting and validated save")

if __name__ == "__main__":
    main()
