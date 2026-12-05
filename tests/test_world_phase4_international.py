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
          const denied=action=>{try{action();return false;}catch{return true;}};
          const retirementBlockedByOrder=denied(()=>worldRetireInternationalAsset(S,seller.id,route.id))
            &&denied(()=>worldRetireInternationalAsset(S,buyer.id,warehouse.id));
          worldInternationalActOrder(S,seller.id,order.id,'approve');
          S.month++;
          worldInternationalResolveOrders(S);
          const cargo=S.worldExpansion.internationalShipments[0];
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
          const boundary=structuredClone(S),late=boundary.worldExpansion.internationalShipments[0];
          boundary.config.history='historical';
          const rule=(profile,year,month)=>worldInternationalCustomsRule(boundary,profile,'PRD-R19',ym(year,month),late.journals.dispatch);
          const fr='UK-FR-CHANNEL-1994',gb='FR-UK-CHANNEL-1994';
          const deferred=rule(gb,2021,12);
          const channelBoundaries=!rule(gb,2020,12)&&!rule(fr,2020,12)
            &&rule(fr,2021,1)?.reviewMonths===1&&deferred?.reviewMonths===0
            &&worldInternationalCustomsAtArrival(deferred,ym(2022,1))?.id==='CUSTOMS-GB-CHANNEL-2022'
            &&rule(gb,2022,1)?.reviewMonths===1;
          const sea='FR-UK-SEA-1900',air='UK-FR-AIR-1950';
          const widerBorders=!rule(sea,2020,12)&&rule(sea,2021,1)?.id==='CUSTOMS-GB-EU-2021'
            &&rule(sea,2022,1)?.id==='CUSTOMS-GB-EU-2022'&&rule(air,2021,1)?.id==='CUSTOMS-FR-GB-2021';
          const ireland='IE-UK-DUBLIN-HOLYHEAD-1995',irishDeferred=rule(ireland,2024,1);
          const irelandBorders=!rule(ireland,2020,12)&&rule(ireland,2021,1)?.id==='CUSTOMS-GB-IE-2021'
            &&rule(ireland,2022,1)?.reviewMonths===0&&irishDeferred?.reviewMonths===0
            &&rule(ireland,2024,2)?.id==='CUSTOMS-GB-IE-2024'
            &&worldInternationalCustomsAtArrival(irishDeferred,ym(2024,2))?.reviewMonths===1
            &&worldInternationalCustomsAtArrival(irishDeferred,ym(2024,2))?.id==='CUSTOMS-GB-IE-2024';
          const legacySea=structuredClone(boundary);
          delete legacySea.worldExpansion.euGbCustomsFromSeq;
          const oldBroaderRoute=!worldInternationalCustomsRule(legacySea,sea,'PRD-R19',ym(2022,1),late.journals.dispatch);
          const advanceBoundary=(state,year,month)=>{
            state.year=year;state.month=month;state.monthCommitted=ym(year,month)-1;
            applyWorldHistory(state);syncWorldIdentities(state);
          };
          advanceBoundary(boundary,2022,1);
          const oldBoundary=structuredClone(boundary);
          delete oldBoundary.worldExpansion.channelCustomsFromSeq;
          worldInternationalReceiveShipments(oldBoundary);
          const oldCargo=oldBoundary.worldExpansion.internationalShipments[0];
          const legacyChannel=oldCargo.status==='DELIVERED'&&!oldCargo.customs&&worldValidateInternationalLogistics(oldBoundary);
          const exportJournal=company(seller.id,boundary).journals.find(j=>j.id===late.journals.dispatch);
          const originalJournal=JSON.stringify(exportJournal);
          worldInternationalReceiveShipments(boundary);
          const lateIntake=late.status==='IN_TRANSIT'&&late.customs?.releasedAt===null
            &&late.customs.declarationNumber===worldInternationalDeclarationNumber(late)
            &&late.channelCustomsIntake?.importerId===buyer.id
            &&late.customs.arrivalAt===ym(2022,1)&&JSON.stringify(exportJournal)===originalJournal
            &&!worldInternationalCanReleaseCustoms(boundary,late,buyer.id)
            &&worldValidateInternationalLogistics(boundary);
          const forged=structuredClone(boundary);
          forged.worldExpansion.internationalShipments[0].channelCustomsIntake.importerId=seller.id;
          const invalidIntake=denied(()=>worldValidateInternationalLogistics(forged));
          advanceBoundary(boundary,2022,2);
          worldInternationalReceiveShipments(boundary);
          const lateRelease=late.status==='DELIVERED'&&late.customs.releasedAt===ym(2022,2)
            &&worldValidateInternationalLogistics(boundary);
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
            channelBoundaries,widerBorders,irelandBorders,oldBroaderRoute,legacyChannel,lateIntake,invalidIntake,lateRelease,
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
          const expectedProfileIds=['FR-UK-CHANNEL-1994','FR-UK-SEA-1900','IE-UK-DUBLIN-HOLYHEAD-1995',
            'UK-FR-CHANNEL-1994','UK-FR-SEA-1900','US-UK-SEA-1900'];
          const sourceGate=startsAfterEvidence&&unsupportedWarehouse
            &&JSON.stringify(publicProfileIds.sort())===JSON.stringify(expectedProfileIds)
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
        trade_policy=page.evaluate("""() => {
          S=newWorldGame({country:'UK',name:'Commercial liquidity'});
          S.config.history='historical';S.year=1942;S.month=1;
          S.monthCommitted=ym(1942,1)-1;
          applyWorldHistory(S);syncWorldIdentities(S);
          const trader=initFirm(S,{name:'Independent Japan merchant',country:'JP',industry:'trade',seedBase:850000});
          trader.auto=true;trader.staff.sales=100;trader.marketPresence=['JP'];
          const priorSales=trader.goods.TRADE.q-20;
          const issue=takeFinishedGoods(trader,'TRADE',priorSales);
          postFinishedCost(S,trader,issue.cost,'goods','検証用の在庫調整',issue.batches);
          trader.marketHistory=[{month:ym(1941,12),markets:{JP:{models:{TRADE:{units:priorSales}}}}}];
          const stock=trader.goods.TRADE,originalQuantity=stock.q,payable=acc(trader,'payable');
          const reserve=worldNpcOperatingReserve(S,trader),budget=localFromBase(1800,'JP',S);
          const change=reserve+budget-acc(trader,'cash');
          if(change>0)post(trader,{cash:change},{capital:change},'検証用資本','financing',S);
          if(change<0)post(trader,{otherExpense:-change},{cash:-change},'検証用支出','operating',S);
          worldReplenishTradeGoods(S,trader);
          const cashOnly=stock.q===originalQuantity+2&&acc(trader,'cash')===reserve&&acc(trader,'payable')===payable;
          worldReplenishTradeGoods(S,trader);
          const reserveProtected=stock.q===originalQuantity+2&&acc(trader,'cash')===reserve;
          trader.marketPresence=['US'];
          post(trader,{cash:reserve},{capital:reserve},'検証用資本','financing',S);
          worldReplenishTradeGoods(S,trader);
          const blocksPurchases=stock.q===originalQuantity+2;
          const revenue=acc(trader,'sales');
          sellMonthly(S,[]);
          const blocksSales=stock.q===originalQuantity+2&&acc(trader,'sales')===revenue;
          const war=(from,to,year,month)=>worldHistoricalTradePolicy(S,from,to,ym(year,month));
          const europeanTrade=!war('UK','DE',1939,9)&&war('DE','UK',1939,10)?.holdInTransit
            &&war('UK','DE',1945,5)?.id==='UK-DE-1939-ENEMY-TRADE'&&!war('UK','DE',1945,6);
          const europeanCapital=!worldHistoricalCapitalPolicy(S,'US','IT',ym(1941,6))
            &&worldHistoricalCapitalPolicy(S,'IT','US',ym(1941,7))?.id==='US-EUROPE-1941-FREEZE'
            &&!worldHistoricalTradePolicy(S,'US','IT',ym(1941,7));
          const existingDispatch=structuredClone(S);
          delete existingDispatch.worldExpansion.europeTradeRestrictionsFromSeq;
          const oldEvidence=!worldHistoricalPolicyApplies(existingDispatch,war('UK','DE',1942,1),1);
          S.year=2000;S.month=1;S.monthCommitted=ym(2000,1);
          applyWorldHistory(S);syncWorldIdentities(S);
          sellGoods(S,trader,'TRADE',1,1550,'US',[]);
          worldValidateCommercialExportReceipts(S);
          const receipt=S.worldExpansion.commercialExportReceipts[0],macro=worldMacroInputs(S);
          const booked=Math.round(receipt.goodsSeller*receipt.sellerRate/100000);
          const merchantTrade=macro.JP.goodsExports===booked&&macro.US.goodsImports===booked
            &&macro.JP.trade===booked&&macro.US.trade===-booked;
          worldRecordMacroHistory(S,macro);worldValidateMacroHistory(S);
          const changed=structuredClone(S);
          changed.worldExpansion.macroHistory.frames.at(-1).external.find(row=>row[0]==='JP')[1]++;
          let wrongFlow=false;try{worldValidateMacroHistory(changed);}catch{wrongFlow=true;}
          return {cashOnly,reserveProtected,blocksPurchases,blocksSales,europeanTrade,europeanCapital,oldEvidence,merchantTrade,wrongFlow};
        }""")
        assert all(trade_policy.values()),trade_policy
        dividend_policy=page.evaluate("""() => {
          S=newWorldGame({country:'JP',name:'Dividend remittance policy'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
          document.querySelector('#subName').value='US dividend subsidiary';
          document.querySelector('#subCountry').value='US';
          document.querySelector('#subIndustry').value='service';
          document.querySelector('#subCapital').value='650000';
          createSub();
          const child=S.firms.find(f=>f.name==='US dividend subsidiary');
          if(!child)throw Error('Foreign subsidiary was not created');
          post(child,{cash:1000000},{otherRevenue:1000000},'検証用の配当原資','operating',S);
          const date=(s,y,m)=>{s.year=y;s.month=m;applyWorldHistory(s);syncWorldIdentities(s);};
          date(S,1941,7);
          const before=phase7PayDividend(S,child.id,10000);
          date(S,1941,8);
          const snapshot=JSON.stringify(S);
          let denied=false;
          try {phase7PayDividend(S,child.id,10000);} catch(e) {denied=e.message.includes('配当送金には許可');}
          const atomic=denied&&JSON.stringify(S)===snapshot;
          const alternate=structuredClone(S);alternate.config.history='alternate';
          const paid=phase7PayDividend(alternate,child.id,10000);
          alternate.config.history='historical';
          let rejects=false;
          try {phase7ValidateDividends(alternate);} catch(e) {rejects=e.message.includes('資本取引規制');}
          const legacy=structuredClone(alternate);delete legacy.worldExpansion.dividendCapitalPolicyFromSeq;
          phase7ValidateDividends(legacy);
          date(S,1945,9);
          const after=phase7PayDividend(S,child.id,10000);
          phase7ValidateDividends(S);
          return {before:before.month===ym(1941,7),atomic,rejects,
            after:after.month===ym(1945,9),alternate:paid.month===ym(1941,8),
            legacy:legacy.worldExpansion.dividends.at(-1).id===paid.id};
        }""")
        assert all(dividend_policy.values()),dividend_policy
        print("PASS historical dividend remittance: 6 checks for boundaries, atomic refusal, alternate mode and legacy records")
        agency=page.evaluate("""() => {
          S=newWorldGame({country:'UK',name:'Agency settlement'});
          const maker=company(S.playerId,S),capital=300000,parentJournal=S.seq;
          post(maker,{investment:capital},{cash:capital},'検証用海外法人の正式設立','investing',S);
          const agent=initFirm(S,{name:'France sales agent',country:'FR',industry:'sales',seedBase:570000,publicOwnership:false});
          agent.owners=[{id:maker.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:maker.id,childId:agent.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:agent.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'UK'),
            cashAcquiredBase:baseFromLocal(acc(agent,'cash'),'FR')});
          syncWorldIdentities(S);
          maker.distribution.salesCorporations.FR=agent.id;
          maker.distribution.contracts.FR.channel='subsidiary';
          const turnover=100000,market='FR';
          post(maker,{cash:turnover},{sales:turnover},'検証用の顧客売上','operating',S);
          registerMarketSale(maker,market,maker.models[0].id,3,turnover,S);
          maker._salesNow=turnover;
          settleRegionalSalesAgentsV035(S,[]);
          const receipt=S.worldExpansion.agencyServiceReceipts[0],pair=worldAgencyCashPairs(S)[0];
          worldValidateAgencyServices(S);
          const settled=receipt.turnover===turnover&&receipt.payerAmount===4000
            &&receipt.fee===Math.round(4000*S.world.UK.fx/S.world.FR.fx)
            &&maker._salesNow===96000&&agent._salesNow===receipt.fee;
          const cashLegs=pair.fromJournal===receipt.providerJournal&&pair.toJournal===receipt.payerJournal
            &&pair.fromCash===receipt.fee&&pair.toCash===-receipt.payerAmount;
          const rejected=mutate=>{
            const copy=structuredClone(S);mutate(copy.worldExpansion.agencyServiceReceipts[0]);
            try{worldValidateAgencyServices(copy);return false}catch{return true}
          };
          const rateTamper=rejected(r=>{r.payerFx*=2;}),turnoverTamper=rejected(r=>{r.turnover=999;});
          const old=structuredClone(S),oldReceipt=old.worldExpansion.agencyServiceReceipts[0];
          old.worldExpansion.agencyAccountingFromSeq=old.seq;
          delete oldReceipt.payerFx;delete oldReceipt.providerFx;delete oldReceipt.turnover;
          worldValidateAgencyServices(old);
          const legacyCashLegs=worldAgencyCashPairs(old)[0].fromCash===receipt.fee;
          const national=worldMacroInputs(S),base=Math.round(receipt.payerAmount*receipt.payerFx);
          const serviceFlows=national.FR.serviceExports===base&&national.UK.serviceImports===base
            &&national.FR.trade===base&&national.UK.trade===-base
            &&national.UK.sales===Math.round((turnover-receipt.payerAmount)*receipt.payerFx);
          return {settled,cashLegs,rateTamper,turnoverTamper,legacyCashLegs,serviceFlows};
        }""")
        assert all(agency.values()),agency
        origin=page.evaluate("""()=>{
          S=newWorldGame({country:'UK',name:'TCA mineral origin',era:2020});
          const buyer=company(S.playerId),capital=300000000;
          post(buyer,{cash:capital},{capital:capital},'検証用出資原資','financing',S);
          const pj=S.seq;post(buyer,{investment:capital},{cash:capital},'検証用海外法人設立','investing',S);
          const seller=initFirm(S,{name:'French titled mineral exporter',country:'FR',industry:'resource',seedBase:6500000,publicOwnership:false});
          seller.owners=[{id:buyer.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:pj,
            childJournal:seller.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'UK'),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'FR')});
          const date=(year,month)=>{S.year=year;S.month=month;S.monthCommitted=ym(year,month)-1;applyWorldHistory(S);syncWorldIdentities(S);};
          date(2022,1);
          const sp=seller.plants[0],bp=buyer.plants[0],profile='FR-UK-SEA-1900';
          sp.siteId='FR-MAR';sp.siteCountry='FR';bp.siteId='UK-LIV';bp.siteCountry='UK';
          seller.staff.production=20;seller.staffTarget.production=20;
          for(const f of [seller,buyer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
          syncPlant(seller);syncPlant(buyer);syncWorldIdentities(S);
          const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物取得','operating',S);f.stock[id]={q,v};};
          put(seller,'PRD-E18',1,2500);put(seller,'PRD-R04',10,100);
          put(buyer,'PRD-E20',1,200);put(buyer,'PRD-E21',1,200);
          const route=worldInternationalRegisterRoute(S,seller.id,profile),h=worldInternationalInstallWarehouse(S,buyer.id,bp.id,profile);
          worldPurchaseMiningLand(S,seller.id,'FR-MAR');
          const d=worldClaimKnownDeposit(S,seller.id,sp.id,'FR-MAR'),id=d.productId;
          const q=worldExtractFromDeposit(S,seller.id,sp.id,d.id,2,190);
          if(q!==2)throw Error('mineral fixture extraction '+q);
          const full=worldInternationalQuote(S,route,id,2,1000,buyer.id),partial=worldInternationalQuote(S,route,id,1,1000,buyer.id);
          const ordinary=structuredClone(S),ordinarySeller=company(seller.id,ordinary);
          delete ordinarySeller.stock[id].mineralOrigin;
          const fallback=worldInternationalQuote(ordinary,ordinary.worldExpansion.internationalRoutes[route.id],id,2,1000,buyer.id);
          const mixed=structuredClone(S),mixedSeller=company(seller.id,mixed);
          post(mixedSeller,{materials:190},{cash:190},'検証用別原産地の現物取得','operating',mixed);
          mixedSeller.stock[id].q++;mixedSeller.stock[id].v+=190;
          const mixedQuote=worldInternationalQuote(mixed,mixed.worldExpansion.internationalRoutes[route.id],id,2,1000,buyer.id);
          const terms=full.originClaim?.criterion==='WHOLLY_OBTAINED_MINERAL'&&full.tariffBps===0&&full.dutyBuyer===0
            &&partial.tariffBps===250&&!partial.originClaim&&fallback.tariffBps===250&&!fallback.originClaim
            &&mixedQuote.tariffBps===250&&!mixedQuote.originClaim;
          const order=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:h.id,productId:id,quantity:2,unitPriceSeller:1000,maxPaymentBuyer:1000000,orderDay:1});
          worldInternationalActOrder(S,seller.id,order.id,'approve');worldInternationalResolveOrders(S);
          const cargo=S.worldExpansion.internationalShipments.at(-1);
          const dispatched=cargo?.originClaim?.extractionId===S.worldExpansion.mineralExtractionReceipts.at(-1).id
            &&cargo.customs?.originCountry==='FR'&&cargo.customs.originStatementId===cargo.originClaim.statementId
            &&cargo.dutyBuyer===0&&seller.stock[id].q===0&&!seller.stock[id].mineralOrigin;
          worldValidateMineralOrigins(S);worldValidateInternationalLogistics(S);
          const bad=structuredClone(S);bad.worldExpansion.internationalShipments.at(-1).originClaim.country='UK';
          let rejected=false;try{worldValidateMineralOrigins(bad);}catch(e){rejected=true;}
          date(2022,3);worldInternationalReceiveShipments(S);
          const held=cargo.status==='IN_TRANSIT'&&cargo.customs.arrivalAt===ym(2022,3);
          date(2022,4);worldInternationalReceiveShipments(S);
          const delivered=cargo.status==='DELIVERED'&&buyer.stock[id].q===2&&buyer.stock[id].v===cargo.prepaidBuyer;
          const saved=parsePayload(savePayload(S));worldValidateMineralOrigins(saved);worldValidateInternationalLogistics(saved);
          return {terms,dispatched,rejected,held,delivered,restored:saved.worldExpansion.internationalShipments.at(-1).customs.originCountry==='FR'};
        }""")
        assert all(origin.values()),origin
        browser.close()
    print("PASS Phase 4: cross-border physical assets, partial delivery, FX prepayment, "
          "title, customs, revenue, refund, tamper rejection and restore")

if __name__=="__main__":
    main()
