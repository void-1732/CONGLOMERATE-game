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
          worldPlanDomesticPurchases(S);
          const order=S.worldExpansion.domesticOrders[0];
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
          const saved=parsePayload(savePayload(S));
          const restored=JSON.stringify(worldPhase3B2BMarketSnapshot(saved,'MKT-14',ym(1970,3)))
            ===JSON.stringify(worldPhase3B2BMarketSnapshot(S,'MKT-14',ym(1970,3)))
            &&!check(saved).length;
          const corrupted=structuredClone(saved);
          corrupted.worldExpansion.domesticShipments[0].unitPrice++;
          const tamper=(()=>{try{parsePayload(savePayload(corrupted));return false}catch{return true}})();
          return {requested,noPhantom,once,observed,dispatched,delivered,restored,tamper};
        }""")
        assert all(result.values()), result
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
          return {noFutureOrders,pending,fifo,remainder,physical,history,noReplay,delivered,restored};
        }""")
        assert len(ordered) == 9 and all(ordered.values()), ordered
        print("PASS domestic B2B FIFO, 5/3/2 partial fulfillment and historical pending quantities")
        browser.close()
    print("PASS Phase 3: demand-aware AI purchase, regional price, real stock, "
          "dispatch, delivery, accounting and validated save")

if __name__ == "__main__":
    main()
