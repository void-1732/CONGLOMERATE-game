"""Phase 4: international real freight, foreign exchange, title and journals."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

def main(observe_receipts=None):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"])
        page=browser.new_page(offline=True)
        page.on("pageerror",lambda err:print("BROWSER ERROR",err))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        if observe_receipts is not None:
            observe_receipts(page)
        distance_schedule=page.evaluate("""()=>{
 const s=newWorldGame({country:'UK',name:'Distance scheduling'}),w=s.worldExpansion;
 const modeCases=Object.entries(WORLD_INTERNATIONAL_KM_PER_MONTH).map(([mode,rate])=>{
  const p={mode,distanceKm:rate,transitMonths:1};
  return worldInternationalDistanceMonths(p)===1&&worldInternationalDistanceMonths({...p,distanceKm:rate+1})===2
   &&worldInternationalDistanceMonths({...p,distanceKm:2*rate+1})===3
   &&worldInternationalDistanceMonths({...p,transitMonths:4})===4;
 });
 const ids=Object.keys(WORLD_INTERNATIONAL_ROUTE_EVIDENCE);
 const supported=ids.every(id=>{
  const p=worldInternationalProfile(id,s),base=worldInternationalTransitMonths(s,id,s.seq);
  return Number.isSafeInteger(base)&&base>=p.transitMonths&&(p.transfer||
   base>=Math.ceil(p.distanceKm/WORLD_INTERNATIONAL_KM_PER_MONTH[p.mode]));
 });
 const mixedId='JP-US-YOKOHAMA-TRANSFER',p=worldInternationalProfile(mixedId,s),rail=WORLD_DOMESTIC_CORRIDORS[p.transfer.railId];
 const mixed=worldInternationalTransitMonths(s,mixedId,s.seq)>=Math.max(1,Math.ceil(rail.km/400))+
  p.transfer.dwellMonths+worldInternationalTransitMonths(s,p.transfer.seaId,s.seq);
 const dateBefore=ids.map(id=>worldInternationalTransitMonths(s,id,s.seq));
 w.distanceTransitFromSeq=s.seq;
 const legacy=ids.every(id=>worldInternationalTransitMonths(s,id,s.seq-1)===worldInternationalProfile(id,s).transitMonths);
 const prospective=ids.every((id,i)=>worldInternationalTransitMonths(s,id,s.seq)===dateBefore[i]);
 const restored=parsePayload(savePayload(s)),restore=restored.worldExpansion.distanceTransitFromSeq===s.seq&&!check(restored).length;
 const old=structuredClone(s);delete old.worldExpansion.distanceTransitFromSeq;
 const migrated=parsePayload(savePayload(old)),migration=migrated.worldExpansion.distanceTransitFromSeq===old.seq&&!check(migrated).length;
 const bad=structuredClone(s);bad.worldExpansion.distanceTransitFromSeq=s.seq+1;
 let tamper=false;try{parsePayload(savePayload(bad))}catch{tamper=true;}
 return {sea:modeCases[0],rail:modeCases[1],air:modeCases[2],shuttle:modeCases[3],supported:ids.length===53&&supported,mixed,legacy,prospective,restore,migration,tamper};
}""")
        assert len(distance_schedule)==11 and all(distance_schedule.values()),distance_schedule
        print("PASS international distance schedule, modal thresholds, transfer and prospective save compatibility: 11/11",flush=True)
        corridor_queue=page.evaluate("""()=>{
 const s=newWorldGame({country:'UK',name:'Shared corridor queue'}),root=s.playerId,profileId='FR-UK-CHANNEL-1994',profile=WORLD_INTERNATIONAL_CORRIDORS[profileId],w=s.worldExpansion;
 const buyers=[],sellers=[],routes=[],warehouses=[];
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物取得','operating',s);f.stock[id]={q,v};};
 for(let i=0;i<3;i++){
  const b=initFirm(s,{country:'UK',name:'Buyer '+i,seedBase:1900000}),f=initFirm(s,{country:'FR',name:'Seller '+i,seedBase:1900000});
  b.plants[0].siteId='UK-LON';f.plants[0].siteId='FR-PAR';
  for(const x of [b,f]){x.research.tree.done=[...new Set([...x.research.tree.done,'production-1'])];x.auto=false;}
  put(f,'PRD-E15',1,2500);put(f,'PRD-M16',100,1000);put(f,'PRD-R19',20,1000);put(b,'PRD-E20',1,200);
  buyers.push(b);sellers.push(f);
 }
 const date=m=>{s.year=2000;s.month=m;s.monthCommitted=ym(2000,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
 date(1);
 for(let i=0;i<3;i++){
  const f=sellers[i],b=buyers[i];s.playerId=f.id;routes.push(worldInternationalRegisterRoute(s,f.id,profileId));
  s.playerId=b.id;warehouses.push(worldInternationalInstallWarehouse(s,b.id,b.plants[0].id,profileId));
 }
 s.playerId=root;syncWorldIdentities(s);
 const order=(i,q)=>{s.playerId=buyers[i].id;const o=worldInternationalPlaceOrder(s,buyers[i].id,{routeId:routes[i].id,warehouseId:warehouses[i].id,productId:'PRD-R19',quantity:q,unitPriceSeller:100,maxPaymentBuyer:1000000});s.playerId=sellers[i].id;worldInternationalActOrder(s,sellers[i].id,o.id,'approve');s.playerId=root;return o;};
 const a=order(0,6),b=order(1,5),c=order(2,5);
 date(2);worldInternationalResolveOrders(s);
 const [x,y,z]=w.internationalShipments,m=ym(2000,2),base=worldInternationalTransitMonths(s,profileId,x.journals.dispatch);
 if(!z)throw Error(JSON.stringify({orders:[a,b,c],shipments:w.internationalShipments.length,cash:buyers.map(f=>acc(f,'cash'))}));
 const first=x.corridorQueue.slot===m&&x.dueAt===m+base;
 const queued=y.corridorQueue.slot===m+1&&z.corridorQueue.slot===m+1&&y.dueAt===m+base+1&&z.dueAt===y.dueAt;
 const noEarly=w.internationalShipments.every(t=>t.status==='IN_TRANSIT'&&t.journals.terminal===null);
 const intact=[a,b,c].every(o=>o.status==='FILLED')&&worldValidateInternationalLogistics(s)&&!check(s).length;
 const restore=!check(parsePayload(savePayload(s))).length;
 const reject=mutate=>{const bad=structuredClone(s);mutate(bad.worldExpansion.internationalShipments);try{parsePayload(savePayload(bad));return false}catch{return true}};
 const tamper=reject(ts=>ts[1].corridorQueue.slot--)&&reject(ts=>{delete ts[1].corridorQueue})&&reject(ts=>ts[1].dueAt--);
 date(3);worldInternationalReceiveShipments(s);
 const arrival=x.status==='DELIVERED'&&y.status==='IN_TRANSIT'&&z.status==='IN_TRANSIT'&&buyers[0].stock['PRD-R19'].q===6&&!buyers[1].stock['PRD-R19'];
 const snapshot=JSON.stringify(s);worldInternationalReceiveShipments(s);const replay=snapshot===JSON.stringify(s);
 date(4);worldInternationalReceiveShipments(s);
 const settled=y.status==='DELIVERED'&&z.status==='DELIVERED'&&buyers[1].stock['PRD-R19'].q===5&&buyers[2].stock['PRD-R19'].q===5&&sellers.every(f=>acc(f,'worldShipmentStock')===0);
 const final=!check(s).length&&!check(parsePayload(savePayload(s))).length;
 const old=structuredClone(s);delete old.worldExpansion.corridorQueueFromSeq;delete old.worldExpansion.distanceTransitFromSeq;
 for(const t of old.worldExpansion.internationalShipments){delete t.corridorQueue;t.dueAt=t.dispatchedAt+profile.transitMonths;}
 const legacy=!check(parsePayload(savePayload(old))).length;
 const future=worldInternationalCorridorSlot(worldInternationalCorridorQueueIndex(w,m+1),profileId,profile,m+1,1);
 return {first,queued,noEarly,intact,restore,tamper,arrival,replay,settled,final,legacy,futureSlot:future.slot===m+2};
}""")
        assert len(corridor_queue)==12 and all(corridor_queue.values()),corridor_queue
        print("PASS shared international corridor queue, FIFO, due dates, receipt, save: 12/12",flush=True)
        auto_import=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Independent import test'}),root=s.playerId;
 const b=initFirm(s,{country:'UK',name:'UK input buyer',industry:'manufacturing',seedBase:1900000});
 const f=initFirm(s,{country:'FR',name:'France input seller',industry:'manufacturing',seedBase:1900000});
 s.year=2000;s.month=1;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const bp=b.plants[0],sp=f.plants[0];bp.siteId='UK-LON';sp.siteId='FR-PAR';bp.kind='integrated';
 for(const x of [b,f]){x.auto=true;x.research.tree.done=[...new Set([...x.research.tree.done,'production-1','materials-1'])];}
 const put=(x,id,q,v)=>{post(x,{materials:v},{cash:v},'検証用現物取得','operating',s);x.stock[id]={q,v};};
 put(f,'PRD-E15',1,2500);put(f,'PRD-M16',100,1000);put(f,'PRD-R19',50,2500);put(b,'PRD-E20',1,200);
 s.playerId=f.id;const r=worldInternationalRegisterRoute(s,f.id,'FR-UK-CHANNEL-1994');
 s.playerId=b.id;const h=worldInternationalInstallWarehouse(s,b.id,bp.id,'FR-UK-CHANNEL-1994');s.playerId=root;
 bp.worldPlan={productId:'PRD-M12',quantity:10};b.staff.production=Math.max(20,b.staff.production);
 const plans=worldPhase3PlannedInputIndex(s),need=plans.byFirm.get(b.id)?.get('PRD-R19');
 if(!need?.quantity)throw Error('fixture missing input plan');
 const wrong=structuredClone(s),wf=company(f.id,wrong);
 const removed=consume(wf,'PRD-R19',50);post(wf,{otherExpense:removed},{materials:removed},'検証用指定品不足','operating',wrong);
 post(wf,{materials:5000},{cash:5000},'検証用別商品','operating',wrong);wf.stock['PRD-R20']={q:100,v:5000};
 const wrongBefore=JSON.stringify(wrong),exactImport=worldPlanInternationalPurchases(wrong).length===0&&wrongBefore===JSON.stringify(wrong);
 const obs=worldProcurementObservations(s,plans.byFirm.keys()),cash=acc(b,'cash'),stock=f.stock['PRD-R19'].q,seq=s.seq;
 const orders=worldPlanInternationalPurchases(s,[],plans,obs),o=orders[0];
 if(!o)throw Error('no import order '+JSON.stringify({need:need.quantity,budget:worldProcurementBudget(s,b,obs),quote:worldInternationalQuote(s,r,'PRD-R19',1,100,b.id),eligible:[b.auto,f.auto,b.distress,f.distress],sites:[...need.siteQuantities]}));
 const queued=orders.length===1&&o.status==='OPEN'&&o.quantity===Math.min(need.quantity,8)&&o.sellerId===f.id&&o.buyerId===b.id;
 const noPrematureSale=acc(b,'cash')===cash&&f.stock['PRD-R19'].q===stock&&s.seq===seq+1;
 const indexed=obs.pressure.importOrders.get('UK|PRD-R19')===o.quantity&&obs.pressure.exportOrders.get('FR|PRD-R19')===o.quantity;
 const noDuplicate=worldPlanInternationalPurchases(s,[],plans,obs).length===0&&worldPlanInternationalPurchases(s,[],plans).length===0;
 const saved=parsePayload(savePayload(s)),restored=saved.worldExpansion.internationalOrders.some(x=>x.id===o.id);
 const blocked=structuredClone(s);company(b.id,blocked).auto=false;
 const refusal=worldPlanInternationalPurchases(blocked,[]).length===0;
 s.month++;worldInternationalResolveOrders(s);
 const shipment=s.worldExpansion.internationalShipments.find(t=>t.orderId===o.id);
 const dispatched=!!shipment&&o.status==='FILLED'&&shipment.quantity===o.quantity&&f.stock['PRD-R19'].q===stock-o.quantity;
 const clean=!check(s).length&&!consolidate(s).errors.length&&!check(parsePayload(savePayload(s))).length;
 return {exactImport,queued,noPrematureSale,indexed,noDuplicate,restored,refusal,dispatched,clean};
}""")
        assert len(auto_import)==9 and all(auto_import.values()),auto_import
        print("PASS independent international recipe procurement and exact-product refusal: 9/9")
        result=page.evaluate("""() => {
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
          const assets=route.assetValue===2500&&warehouse.assetValue===200
            &&seller.stock['PRD-E15'].q===0&&buyer.stock['PRD-E20'].q===0
            &&worldDomesticAssetBasis(S,seller.id).gross>=2500
            &&worldDomesticAssetBasis(S,buyer.id).gross>=200;
          const early=structuredClone(S);
          early.year=1993;
          const earlyDenied=(()=>{try{
            worldInternationalPlaceOrder(early,buyer.id,{
              routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',
              quantity:1,unitPriceSeller:100,maxPaymentBuyer:10000});return false;
            }catch{return true}})();
          const beforeBuyer=acc(buyer,'cash'),beforeSeller=acc(seller,'cash');
          const order=worldInternationalPlaceOrder(S,buyer.id,{
            routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',
            quantity:10,unitPriceSeller:100,maxPaymentBuyer:100000});
          const queued=order.status==='OPEN'&&order.acceptedQty===0
            &&acc(buyer,'cash')===beforeBuyer&&acc(seller,'cash')===beforeSeller
            &&!S.worldExpansion.internationalShipments.length;
          const savedOrder=parsePayload(savePayload(S)).worldExpansion.internationalOrders[0].id===order.id;
          const pressureBefore=JSON.stringify(S),pendingPressure=worldPhase3MarketPressureIndex(S);
          const importKey=pendingPressure.key(buyer.country,order.productId),exportKey=pendingPressure.key(seller.country,order.productId);
          if(pendingPressure.importOrders.get(importKey)!==10||pendingPressure.exportOrders.get(exportKey)!==10
           ||pendingPressure.orders.has(importKey)||JSON.stringify(S)!==pressureBefore)throw Error('international open demand index');
          const closedTrial=structuredClone(S);worldInternationalActOrder(closedTrial,buyer.id,order.id,'cancel');
          const closedPressure=worldPhase3MarketPressureIndex(closedTrial);
          if(closedPressure.importOrders.has(importKey)||closedPressure.exportOrders.has(exportKey))throw Error('cancelled foreign order remained in demand');
          const catalogFor=(state,firm)=>{
            const marketId=WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY[firm.country]).marketId;
            return worldPhase3CatalogMarket(state,marketId,firm.country).find(row=>row.productId===order.productId);
          };
          const importRow=catalogFor(S,buyer),exportRow=catalogFor(S,seller);
          if(importRow.openImportOrders!==10||exportRow.openExportOrders!==10
           ||importRow.internationalImportQty!==0||exportRow.internationalExportQty!==0
           ||catalogFor(closedTrial,buyer).openImportOrders!==0||catalogFor(closedTrial,seller).openExportOrders!==0)
            throw Error('international catalogue open order segregation');
          const openScore=worldIndependentSectorScores(S,seller.country).resource;
          const closedScore=worldIndependentSectorScores(closedTrial,seller.country).resource;
          if(!(openScore>closedScore))throw Error('international export order not reflected in sector entry');
          const denied=action=>{try{action();return false;}catch{return true;}};
          const retirementBlockedByOrder=denied(()=>worldRetireInternationalAsset(S,seller.id,route.id))
            &&denied(()=>worldRetireInternationalAsset(S,buyer.id,warehouse.id));
          worldInternationalActOrder(S,seller.id,order.id,'approve');
          S.month++;
          worldInternationalResolveOrders(S);
          const cargo=S.worldExpansion.internationalShipments[0];
          const dispatchedPressure=worldPhase3MarketPressureIndex(S);
          if(dispatchedPressure.importOrders.has(importKey)||dispatchedPressure.exportOrders.has(exportKey))throw Error('dispatched foreign order remained in demand');
          console.log('PASS international open order index, cancellation, dispatch and sector feedback');
          const dispatched=order.status==='PARTIAL'&&order.acceptedQty===8
            &&order.result==='REMAINDER_UNFILLED'
            &&cargo?.status==='IN_TRANSIT'&&cargo.quantity===8
            &&cargo.goodsSeller===800&&cargo.bookCost===400
            &&cargo.prepaidSeller===cargo.goodsSeller+cargo.fuelCost
            &&cargo.prepaidBuyer===Math.round(cargo.prepaidSeller*cargo.sellerRate/cargo.buyerRate)
            &&acc(buyer,'worldSupplierAdvances')===cargo.prepaidBuyer
            &&-acc(seller,'worldCustomerAdvances')===cargo.prepaidSeller
            &&seller.stock['PRD-R19'].q===4
            &&!buyer.stock['PRD-R19']
            &&!seller.journals.some(j=>j.text.startsWith('国際貨物の現物検収'));
          const refundDenied=(()=>{try{worldInternationalRefundShipment(S,cargo.id);return false}
            catch{return true}})();
          const inTransitValid=worldValidateInternationalLogistics(S)&&!check(S).length;
          const retirementBlockedInTransit=denied(()=>worldRetireInternationalAsset(S,seller.id,route.id))
            &&denied(()=>worldRetireInternationalAsset(S,buyer.id,warehouse.id));
          const held=structuredClone(S);
          held.month+=2;
          const refund=worldInternationalRefundShipment(held,cargo.id);
          const refunded=refund.status==='REFUNDED'
            &&acc(company(buyer.id,held),'worldSupplierAdvances')===0
            &&acc(company(seller.id,held),'worldCustomerAdvances')===0
            &&!company(buyer.id,held).stock['PRD-R19']
            &&worldValidateInternationalLogistics(held)&&!check(held).length;
          S.month++;
          S.world.FR.fx*=1.2;
          worldMatchLedgerCurrencyRates(S);
          worldInternationalReceiveShipments(S);
          const delivered=cargo.status==='DELIVERED'&&cargo.receivedAt===ym(2000,3)
            &&buyer.stock['PRD-R19'].q===8
            &&buyer.stock['PRD-R19'].v===cargo.totalBuyer
            &&acc(buyer,'worldSupplierAdvances')===0
            &&acc(seller,'worldCustomerAdvances')===0
            &&worldValidateInternationalLogistics(S);
          const closedCost=structuredClone(S);closedCost.month=4;closedCost.monthCommitted=ym(2000,4)-1;applyWorldHistory(closedCost);
          const immutableCost=JSON.stringify(closedCost),landedIndex=worldCatalogLandedInputIndex(closedCost),landedRow=landedIndex.rows.get('UK|PRD-R19');
          const landedCost=worldInternationalBuyerReceiptAccounts(cargo,false).materials;
          const landedExact=landedRow?.quantity===cargo.quantity&&landedRow.amount===landedCost&&landedCost===buyer.stock['PRD-R19'].v;
          const noWrongCountry=!landedIndex.rows.has('FR|PRD-R19')&&!landedIndex.rows.has('JP|PRD-R19');
          const noUnclosed=!worldCatalogLandedInputIndex(S,ym(2000,3)).rows.size;
          const noRefund=!worldCatalogLandedInputIndex(held,ym(2000,3)).rows.size;
          const noOld=!worldCatalogLandedInputIndex(closedCost,ym(2000,2)).rows.size;
          const domesticCostIndex=worldPhase3DomesticReceiptIndex(closedCost);
          const importedStandard=worldCatalogStandardCost(closedCost,'UK','PRD-M12',domesticCostIndex,landedIndex);
          const importOnly=importedStandard.material===Math.ceil(landedCost*2/cargo.quantity)&&importedStandard.parts[0].source==='LANDED_IMPORT';
          const domesticSupplier=initFirm(closedCost,{country:'UK',name:'Independent exact input vendor',industry:'trade',seedBase:500000});
          domesticSupplier.plants[0].siteId='UK-LON';syncPlant(domesticSupplier);syncWorldIdentities(closedCost);
          post(domesticSupplier,{materials:200},{cash:200},'検証用国内現物仕入','operating',closedCost);
          domesticSupplier.stock['PRD-R19']={q:2,v:200};
          // Record a real domestic transaction in the same closed month on a separate clone.
          closedCost.month=3;closedCost.monthCommitted=ym(2000,3)-1;
          const domesticActual=worldLocalPhysicalDelivery(closedCost,domesticSupplier.id,domesticSupplier.plants[0].id,buyer.id,bp.id,'PRD-R19',2,200);
          closedCost.month=4;closedCost.monthCommitted=ym(2000,4)-1;applyWorldHistory(closedCost);
          const both=worldCatalogStandardCost(closedCost,'UK','PRD-M12',worldPhase3DomesticReceiptIndex(closedCost),worldCatalogLandedInputIndex(closedCost));
          const combined=both.material===Math.ceil((landedCost+domesticActual.amount)*2/(cargo.quantity+domesticActual.quantity))&&both.parts[0].source==='DOMESTIC_AND_LANDED_IMPORT';
          const restoredCost=parsePayload(savePayload(closedCost));
          const afterRestore=JSON.stringify(worldCatalogStandardCost(restoredCost,'UK','PRD-M12',worldPhase3DomesticReceiptIndex(restoredCost)))===JSON.stringify(both);
          const costState=JSON.stringify(closedCost),costCatalog=catalogFor(closedCost,buyer);
          const catalogueCost=costCatalog.internationalLandedUnitCost===Math.ceil(landedCost/cargo.quantity)&&costState===JSON.stringify(closedCost);
          const noSubstitution=worldCatalogStandardCost(closedCost,'FR','PRD-M12',worldPhase3DomesticReceiptIndex(closedCost)).total===null;
          const importCostChecks={landedExact,noWrongCountry,noUnclosed,noRefund,noOld,importOnly,combined,afterRestore,catalogueCost,noSubstitution};
          if(!Object.values(importCostChecks).every(Boolean))throw Error('landed input cost '+JSON.stringify(importCostChecks));
          console.log('PASS actual landed input cost and exact domestic/import weighted standard: 10/10');
          const payload=parsePayload(savePayload(S));
          const restored=payload.worldExpansion.internationalShipments[0].status==='DELIVERED'
            &&company(buyer.id,payload).stock['PRD-R19'].q===8
            &&!check(payload).length;
          const damaged=structuredClone(payload);
          damaged.worldExpansion.internationalShipments[0].prepaidBuyer++;
          const tamper=(()=>{try{parsePayload(savePayload(damaged));return false}
            catch{return true}})();
          const ui=worldInternationalTradePanel(buyer,true).includes('Phase 4')
            &&worldInternationalTradePanel(buyer,true).includes(order.id)
            &&worldInternationalTradePanel(buyer,true).includes('暫定関税 2.5%');
          worldDepreciateInfrastructure(S);
          const retirementBefore=(firm,asset)=>({
            ppe:acc(firm,'ppe'),accdep:acc(firm,'accdep'),expense:acc(firm,'otherExpense'),
            cash:acc(firm,'cash'),assetId:asset.id,gross:asset.assetValue,dep:asset.accumulatedDepreciation
          });
          window.beforeInternationalRetirement=[retirementBefore(buyer,warehouse),retirementBefore(seller,route)];
          const wrongOwnerDenied=denied(()=>worldRetireInternationalAsset(S,buyer.id,route.id));
          const outsideGroup=structuredClone(S);
          company(seller.id,outsideGroup).owners=[{id:'PUBLIC',econ:1,vote:1}];
          const outsideBefore=JSON.stringify(outsideGroup);
          const unauthorizedDenied=!controller(outsideGroup,seller.id)
            &&denied(()=>worldRetireInternationalAsset(outsideGroup,seller.id,route.id))
            &&JSON.stringify(outsideGroup)===outsideBefore;
          VIEW_FIRM=buyer.id;PAGE='logisticsHubs';render();
          return {assets,earlyDenied,queued,savedOrder,dispatched,refundDenied,
            inTransitValid,refunded,delivered,restored,tamper,ui,wrongOwnerDenied,unauthorizedDenied,
            retirementBlockedByOrder,retirementBlockedInTransit};
        }""")
        assert all(result.values()),result
        page.locator('#world-international > summary').click()
        retire = page.locator('form[data-world-international="retire"]')
        retire.get_by_role('button', name='国際物流設備を除却').click()
        page.evaluate("""() => {
          VIEW_FIRM=S.worldExpansion.internationalShipments[0].sellerId;
          render();
        }""")
        page.locator('#world-international > summary').click()
        retire.get_by_role('button', name='国際物流設備を除却').click()
        retirement = page.evaluate("""() => {
          const persisted=parsePayload(savePayload(S)),w=persisted.worldExpansion;
          const originals=[...Object.values(w.internationalWarehouses),...Object.values(w.internationalRoutes)];
          const checks=originals.map((asset,i)=>{
            const before=window.beforeInternationalRetirement[i],f=company(asset.ownerCompanyId,persisted);
            return asset.id===before.assetId&&asset.retiredAt===ym(2000,3)&&before.dep>0
              &&acc(f,'ppe')===before.ppe-before.gross&&acc(f,'accdep')===before.accdep+before.dep
              &&acc(f,'otherExpense')===before.expense+before.gross-before.dep&&acc(f,'cash')===before.cash;
          });
          const depot=worldMapWarehouseLedger(persisted).find(row=>row.id===originals[0].id);
          const route=worldMapNetwork(persisted).routes.find(row=>row.id===originals[1].profileId);
          const damaged=structuredClone(persisted);
          Object.values(damaged.worldExpansion.internationalRoutes)[0].retirementJournal++;
          const rejects=action=>{try{action();return false;}catch{return true;}};
          const tamper=rejects(()=>parsePayload(savePayload(damaged)));
          const [oldWarehouse,oldRoute]=originals;
          const buyer=company(oldWarehouse.ownerCompanyId,persisted),seller=company(oldRoute.ownerCompanyId,persisted);
          for(const [firm,product,price] of [[buyer,'PRD-E20',200],[seller,'PRD-E15',2500]]){
            post(firm,{materials:price},{cash:price},'交換用現物取得','operating',persisted);
            firm.stock[product]={q:1,v:price};
          }
          const newRoute=worldInternationalRegisterRoute(persisted,seller.id,oldRoute.profileId);
          const newWarehouse=worldInternationalInstallWarehouse(persisted,buyer.id,oldWarehouse.plantId,oldWarehouse.profileId);
          const reopened=parsePayload(savePayload(persisted));
          return {accounting:checks.every(Boolean),history:w.internationalShipments[0].status==='DELIVERED',
            map:depot.status==='廃止済み'&&depot.available===0&&route.installed===0,
            tamper,secondRetirement:rejects(()=>worldRetireInternationalAsset(persisted,seller.id,oldRoute.id)),
            replacement:newRoute.id!==oldRoute.id&&newWarehouse.id!==oldWarehouse.id
              &&!check(reopened).length&&!consolidate(reopened).errors.length};
        }""")
        assert all(retirement.values()),retirement
        multimodal=page.evaluate("""() => {
          const profiles=Object.entries(WORLD_INTERNATIONAL_CORRIDORS);
          const modes=new Set(profiles.map(([,p])=>p.mode));
          const documentedAdded=['SE-UK-GOTHENBURG-TIMBER','NL-US-ROTTERDAM-PULP',
            'UK-IT-CARDIFF-GENOA-COAL','EG-UK-ALEXANDRIA-COTTON',
            'IN-UK-BOMBAY-COTTON','ZA-UK-CAPE-WOOL'];
          const paths=profiles.length>=33
            &&documentedAdded.every(id=>WORLD_INTERNATIONAL_CORRIDORS[id]
              &&WORLD_INTERNATIONAL_ROUTE_EVIDENCE[id]?.source?.startsWith('https://'))
            &&['road+rail-shuttle','sea','rail','air','rail+sea'].every(m=>modes.has(m))
            &&profiles.every(([,p])=>findSite(p.from)&&findSite(p.to)
              &&findSite(p.from).country!==findSite(p.to).country
              &&p.capacityKg>0&&p.warehouseCapacityKg>0&&p.distanceKm>0
              &&p.fuel&&p.truck&&p.status==='PROVISIONAL');
          S=newWorldGame({country:'UK',name:'Phase 4 ocean test'});
          // Historical exact-amount fixture; new tariff is covered by the monthly freight audit.
          delete S.worldExpansion.freightRateFromSeq;
          const buyer=company(S.playerId),bp=buyer.plants[0];
          const capital=300000,parentJournal=S.seq;
          post(buyer,{investment:capital},{cash:capital},'検証用海外法人の正式設立','investing',S);
          const seller=initFirm(S,{name:'French ocean exporter',country:'FR',seedBase:570000,publicOwnership:false});
          seller.owners=[{id:buyer.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:seller.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'UK'),
            cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'FR')});
          bp.siteId='UK-LIV';seller.plants[0].siteId='FR-MAR';
          buyer.auto=false;seller.auto=false;
          for(const f of [seller,buyer]){
            if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
            for(const m of f.models)f.plans[m.id]=0;
          }
          const put=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物取得','operating',S);
            f.stock[id]={q,v};
          };
          put(seller,'PRD-E18',1,4500);
          put(seller,'PRD-R04',50,500);
          put(seller,'PRD-R19',24,1200);
          put(buyer,'PRD-E20',1,200);
          put(buyer,'PRD-E21',1,300);
          const startsAfterEvidence=worldInternationalRouteAvailable(S,'US-UK-SEA-1900')
            &&!worldInternationalRouteAvailable(S,'FR-UK-SEA-1900');
          S.year=2000;S.month=1;S.monthCommitted=ym(2000,1)-1;
          applyWorldHistory(S);syncWorldIdentities(S);
          let unsupportedWarehouse=false;
          try{worldInternationalInstallWarehouse(S,buyer.id,bp.id,'DE-UK-SEA-1900');}
          catch{unsupportedWarehouse=true;}
          const publicProfileIds=profiles.filter(([id])=>worldInternationalRouteAvailable(S,id)).map(([id])=>id);
          const sourceGate=startsAfterEvidence&&unsupportedWarehouse&&publicProfileIds.length===5
            &&publicProfileIds.every(id=>WORLD_INTERNATIONAL_ROUTE_EVIDENCE[id].source.startsWith('https://'))
            &&!worldInternationalTradePanel(seller,true).includes('FR-UK-AIR-1950')
            &&!worldInternationalTradePanel(buyer,true).includes('DE-UK-SEA-1900');
          const route=worldInternationalRegisterRoute(S,seller.id,'FR-UK-SEA-1900');
          const wh=worldInternationalInstallWarehouse(S,buyer.id,bp.id,'FR-UK-SEA-1900');
          const equipment=route.assetValue===4500&&wh.assetValue===500
            &&seller.stock['PRD-E18'].q===0&&buyer.stock['PRD-E21'].q===0;
          const placed=worldInternationalPlaceOrder(S,buyer.id,{
            routeId:route.id,warehouseId:wh.id,productId:'PRD-R19',
            quantity:12,unitPriceSeller:100,maxPaymentBuyer:100000});
          worldInternationalActOrder(S,seller.id,placed.id,'approve');
          S.month++;
          worldInternationalResolveOrders(S);
          const cargo=S.worldExpansion.internationalShipments.at(-1);
          const customs=cargo?.status==='IN_TRANSIT'&&cargo.quantity===12
            &&cargo.tariffBps===250&&cargo.dutyBuyer>0
            &&cargo.totalBuyer===cargo.prepaidBuyer+cargo.dutyBuyer
            &&acc(buyer,'worldImportDutyPrepaid')===cargo.dutyBuyer
            &&acc(buyer,'worldSupplierAdvances')===cargo.prepaidBuyer
            &&!check(S).length;
          const saved=parsePayload(savePayload(S));
          const retain=worldValidateInternationalLogistics(saved)
            &&saved.worldExpansion.internationalShipments.at(-1).dutyBuyer===cargo.dutyBuyer;
          S.month+=2;
          worldInternationalReceiveShipments(S);
          const delivered=cargo.status==='DELIVERED'
            &&buyer.stock['PRD-R19'].q===12
            &&buyer.stock['PRD-R19'].v===cargo.totalBuyer
            &&acc(buyer,'worldImportDutyPrepaid')===0
            &&!check(S).length;
          const group=consolidate(S),margin=cargo.goodsSeller-cargo.bookCost;
          const retained=group.adjustments.internationalInventoryProfit===baseFromLocal(margin,'FR')
            &&group.spotDeferredInternational===Math.round(margin*balanceFxRate(S,seller))
            &&group.errors.length===0;
          const spent=consume(buyer,'PRD-R19',6);
          post(buyer,{otherExpense:spent},{materials:spent},'国際在庫の部分消費','operating',S);
          const partially=consolidate(S);
          const provenance=partially.adjustments.internationalInventoryProfit===baseFromLocal(margin/2,'FR')
            &&partially.spotDeferredInternational===Math.round(margin/2*balanceFxRate(S,seller))
            &&worldValidateInternationalLogistics(S)&&!check(S).length;
          const changed=structuredClone(S);
          changed.worldExpansion.internationalShipments.at(-1).tariffBps++;
          const tamper=(()=>{try{parsePayload(savePayload(changed));return false}catch{return true}})();
          const rejectsSave=(mutate)=>{
            const modified=structuredClone(S),w=modified.worldExpansion,t=w.internationalShipments[0];
            mutate(w,t);
            try{parsePayload(savePayload(modified));return false;}catch{return true;}
          };
          const blocksChangedFx=rejectsSave((w,t)=>{t.sellerRate*=2;t.buyerRate*=2;});
          const blocksChangedFuel=rejectsSave((w,t)=>{t.fuelRequired++;});
          const blocksMissingShipment=rejectsSave(w=>{w.internationalShipments=[];});
          const blocksWrongCloseMonth=rejectsSave(w=>{w.internationalOrders[0].closedAt++;});
          const blocksFutureEquipment=rejectsSave(w=>{w.internationalRoutes[route.id].installedAt=ym(2001,1);});
          const coalBefore=seller.stock['PRD-R04'].q;
          const sharedFuelDenied=Boolean(worldInternationalQuote(
            S,route,'PRD-R04',coalBefore,100,buyer.id).problem);
          const sharedFuelQuoted=!worldInternationalQuote(
            S,route,'PRD-R04',1,100,buyer.id).problem;
          const coalOrder=worldInternationalPlaceOrder(S,buyer.id,{
            routeId:route.id,warehouseId:wh.id,productId:'PRD-R04',
            quantity:1,unitPriceSeller:100,maxPaymentBuyer:100000});
          worldInternationalActOrder(S,seller.id,coalOrder.id,'approve');
          S.month++;
          worldInternationalResolveOrders(S);
          const coal=S.worldExpansion.internationalShipments.at(-1);
          const sharedFuelDispatched=coal?.orderId===coalOrder.id
            &&coal.status==='IN_TRANSIT'&&coal.quantity===1
            &&coal.fuelRequired>0&&coal.fuelCost>0
            &&seller.stock['PRD-R04'].q===coalBefore-1-coal.fuelRequired
            &&acc(seller,'materials')>=0
            &&worldValidateInternationalLogistics(S)&&!check(S).length;
          return {paths,sourceGate,equipment,customs,retain,delivered,retained,provenance,tamper,
            blocksChangedFx,blocksChangedFuel,blocksMissingShipment,blocksWrongCloseMonth,blocksFutureEquipment,
            sharedFuelDenied,sharedFuelQuoted,sharedFuelDispatched};
        }""")
        assert all(multimodal.values()),multimodal
        browser.close()
    print("PASS Phase 4: cross-border physical assets, partial delivery, FX prepayment, "
          "title, customs, revenue, refund, tamper rejection and restore")

if __name__=="__main__":
    main()
