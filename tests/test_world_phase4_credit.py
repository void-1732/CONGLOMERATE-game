"""Phase 4 accepted dates, prepayments, accrued trade credit and failed deliveries."""
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]


def main(observe_receipts=None):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"],
        )
        page = browser.new_context(offline=True).new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        if observe_receipts is not None:
            observe_receipts(page)
        reserved_credit=page.evaluate("""() => {const results=[];for(const kind of ['dispatch','credit','refund'])for(const boundary of [-1,0,1,2]){
          S=newWorldGame({country:'UK',name:'International credit'});
          const buyer=company(S.playerId),plant=buyer.plants[0],capital=300000,payer=S.seq;
          plant.siteId='UK-LIV';
          post(buyer,{investment:capital},{cash:capital},'国際掛取引検証の設立','investing',S);
          const seller=initFirm(S,{name:'French freight supplier',country:'FR',seedBase:570000,publicOwnership:false});
          seller.owners=[{id:buyer.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:payer,
            childJournal:seller.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(financials(seller).equity,'FR'),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'FR')});
          seller.plants[0].siteId='FR-MAR';
          S.year=2000;S.month=12;S.monthCommitted=ym(2000,12)-1;
          applyWorldHistory(S);syncWorldIdentities(S);
          for(const f of [buyer,seller]){
            f.research.tree.done=[...new Set([...f.research.tree.done,'production-1'])];
            f.auto=false;
          }
          for(const [f,id,q,value] of [[seller,'PRD-E18',1,4500],[seller,'PRD-R04',24,240],
            [seller,'PRD-R19',20,1000],[buyer,'PRD-E20',1,200],[buyer,'PRD-E21',1,300]]){
            post(f,{materials:value},{cash:value},'国際掛取引検証の現物調達','operating',S);
            f.stock[id]={q,v:value};
          }
          const profileId='FR-UK-SEA-1900';
          const route=worldInternationalRegisterRoute(S,seller.id,profileId);
          const wh=worldInternationalInstallWarehouse(S,buyer.id,plant.id,profileId);
          const inputs={routeId:route.id,warehouseId:wh.id,productId:'PRD-R19',
            quantity:2,unitPriceSeller:500,maxPaymentBuyer:100000};

 if(kind==='dispatch'&&boundary===-1){
  for(const [qty,value,take] of [[3,4503599627370493,3],[5,4503599627370494,5],[3,4503599627370494,2],[5,4503599627370496,2],[3,100,1]]){
   const trial=structuredClone(S),f=company(seller.id,trial),r=trial.worldExpansion.internationalRoutes[route.id],product='PRD-R19';
   const old=consume(f,product,f.stock[product].q);
   post(f,{cogs:old},{materials:old},'検証用の在庫払出','operating',trial);
   post(f,{cash:value},{capital:value},'検証用の境界資本','financing',trial);
   post(f,{materials:value},{cash:value},'検証用の境界貨物','operating',trial);
   f.stock[product]={q:qty,v:value};
   const quote=worldInternationalQuote(trial,r,product,take,500,buyer.id,30);
   const expected=Number((2n*BigInt(value)*BigInt(take)+BigInt(qty))/(2n*BigInt(qty)));
   if(quote.problem||quote.bookCost!==expected)throw Error('国際貨物見積簿価 '+JSON.stringify(quote));
   const actual=consume(f,product,take,{});
   const fuel=consume(f,'PRD-R04',quote.fuelRequired,{});
   if(actual!==quote.bookCost||fuel!==quote.fuelCost||f.stock[product].v!==value-expected)
     throw Error('国際貨物・燃料払出と見積の不一致');
  }
 }
 const o=worldInternationalPlaceOrder(S,buyer.id,{...inputs,quantity:1,paymentDays:kind==='credit'?30:0});
 worldInternationalActOrder(S,seller.id,o.id,'approve');S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;
 let t=null;
 if(kind!=='dispatch'){worldInternationalResolveOrders(S);t=S.worldExpansion.internationalShipments[0];if(!t)throw Error('fixture dispatch');}
 if(kind==='refund'){plant.paused=true;syncPlant(buyer);S.month=5;S.monthCommitted=ym(S.year,S.month)-1;}
 const actor=kind==='refund'?seller:buyer;
 const fee=kind==='dispatch'?worldInternationalQuote(S,route,'PRD-R19',1,500,buyer.id,0).totalBuyer:kind==='credit'?t.totalBuyer:t.prepaidSeller;
 const target=S.firms.find(f=>f.id!==actor.id&&f.id!==seller.id&&f.id!==buyer.id&&f.country===actor.country),q=maQuote(S,actor,target,1,1),reserved=localFromBase(q.total,actor.country,S),available=boundary===-1?0:boundary===0?fee-1:fee*boundary;
 const spend=acc(actor,'cash')-reserved-available;if(spend<0||!Number.isSafeInteger(spend))throw Error('fixture cash '+spend);post(actor,{otherExpense:spend},{cash:spend},'検証用資金制限','operating',S);phase7ProposeMA(S,actor.id,target.id,1,1);
 const before=JSON.stringify(S),bCash=acc(buyer,'cash'),sCash=acc(seller,'cash'),qty=seller.stock['PRD-R19'].q,fuel=seller.stock['PRD-R04'].q,reserve=JSON.stringify(S.worldExpansion.maReservations);
 let error=null;try{if(kind==='dispatch'){worldInternationalResolveOrders(S);t=S.worldExpansion.internationalShipments[0]}else if(kind==='credit')worldInternationalSettleCredit(S);else worldInternationalRefundShipment(S,t.id)}catch(e){error=e.message}
 const expected=available>=fee;
 const checks={noError:!error,reserve:reserve===JSON.stringify(S.worldExpansion.maReservations)};
 if(kind==='dispatch'){Object.assign(checks,{order:o.status===(expected?'FILLED':'REJECTED'),cash:bCash-acc(buyer,'cash')===(expected?fee:0)&&acc(seller,'cash')-sCash===(expected?t?.prepaidSeller:0),stock:seller.stock['PRD-R19'].q===qty-(expected?1:0)&&seller.stock['PRD-R04'].q===fuel-(expected?t?.fuelRequired:0),receipt:!!t===expected})}
 else if(kind==='credit'){Object.assign(checks,{paid:(t.credit.paidAt!==null)===expected,unchanged:expected||before===JSON.stringify(S),cash:bCash-acc(buyer,'cash')===(expected?fee:0)&&acc(seller,'cash')-sCash===(expected?t.prepaidSeller:0)})}
 else {Object.assign(checks,{status:t.status===(expected?'REFUNDED':'REFUND_PENDING'),cash:sCash-acc(seller,'cash')===(expected?fee:0)&&acc(buyer,'cash')-bCash===(expected?t.prepaidBuyer:0),liability:acc(seller,'worldInternationalPayable')===(expected?0:-fee),receivable:acc(buyer,'worldInternationalReceivable')===(expected?0:t.prepaidBuyer)});
  if(!expected&&!error){const pending=JSON.stringify(S);worldInternationalSettleCredit(S);checks.noPrematureRefund=pending===JSON.stringify(S);
   phase7CancelMA(S,actor.id,S.worldExpansion.maReservations[0].id);worldInternationalSettleCredit(S);checks.retry=t.status==='REFUNDED'&&acc(seller,'worldInternationalPayable')===0&&acc(buyer,'worldInternationalReceivable')===0;}
 }
 checks.accounting=!check(S).length&&!consolidate(S).errors.length;
 try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length}catch{checks.restored=false}
 results.push({kind,boundary,fee,error,checks});
 }return results;}""")
        assert len(reserved_credit)==12 and all(all(row["checks"].values()) for row in reserved_credit),reserved_credit
        print("PASS international full/partial-lot exact quote: 5 actual quote and consumption boundaries")
        print("PASS international trade reserved cash: 12 dispatch/credit/refund boundaries, deferred claims, repayment and JSON restore")
        partial = page.evaluate("""()=>{
          S=newWorldGame({country:'UK',name:'International partial fulfillment'});
          const buyer=company(S.playerId),capital=localFromBase(1200000,'UK',S),buyerJournal=S.seq;
          post(buyer,{investment:capital},{cash:capital},'検証用海外法人への払込','investing',S);
          const {seedBase}=worldFoundationCapital(S,buyer,'US',capital);
          const seller=initFirm(S,{name:'US freight supplier',country:'US',industry:'manufacturing',
            seedBase,publicOwnership:false});
          seller.owners=[{id:buyer.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal,childJournal:seller.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'UK',S),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'US',S)});
          const source=seller.plants[0],target=buyer.plants[0],product='PRD-R19',profile='US-UK-SEA-1900';
          source.siteId='US-NEWORLEANS';target.siteId='UK-LIV';
          for(const firm of [seller,buyer]){
            firm.research.tree.done=[...new Set([...firm.research.tree.done,'production-1'])];
            syncPlant(firm);
          }
          syncWorldIdentities(S);
          for(const [firm,id,q,v] of [[seller,'PRD-E18',1,4500],[seller,'PRD-R04',24,240],
              [seller,product,30,1500],[buyer,'PRD-E20',1,200],[buyer,'PRD-E21',1,300]]){
            post(firm,{materials:v},{cash:v},'検証用現物購入','operating',S);
            firm.stock[id]={q,v};
          }
          const route=worldInternationalRegisterRoute(S,seller.id,profile);
          const warehouse=worldInternationalInstallWarehouse(S,buyer.id,target.id,profile);
          const order=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,
            productId:product,quantity:50,unitPriceSeller:500,maxPaymentBuyer:1000000});
          worldInternationalActOrder(S,seller.id,order.id,'approve');
          const cash=acc(buyer,'cash');
          S.month=2;S.monthCommitted=ym(S.year,S.month)-1;
          worldInternationalResolveOrders(S);
          const cargo=S.worldExpansion.internationalShipments[0];
          if(!cargo)throw Error('Partial dispatch missing: '+order.result);
          const accepted=order.status==='PARTIAL'&&order.acceptedQty===30&&cargo.quantity===30&&cargo.orderId===order.id;
          const stockLimit=seller.stock[product].q===0&&acc(seller,'worldShipmentStock')===1500
            &&worldInternationalWarehouseReservations(S.worldExpansion,warehouse.id)===30;
          const remainder=order.quantity-order.acceptedQty===20&&order.result==='REMAINDER_UNFILLED';
          const paid=cash-acc(buyer,'cash')===cargo.totalBuyer&&acc(buyer,'worldSupplierAdvances')===cargo.prepaidBuyer;
          const after=JSON.stringify(S);worldInternationalResolveOrders(S);
          const once=JSON.stringify(S)===after&&S.worldExpansion.internationalShipments.length===1;
          S.month=cargo.dueAt%12+1;S.monthCommitted=cargo.dueAt-1;
          worldInternationalReceiveShipments(S);
          const delivered=cargo.status==='DELIVERED'&&buyer.stock[product].q===30
            &&acc(seller,'worldShipmentStock')===0&&acc(buyer,'worldSupplierAdvances')===0;
          const saved=parsePayload(savePayload(S));
          const audit=!check(saved).length&&!consolidate(saved).errors.length
            &&saved.worldExpansion.internationalOrders[0].acceptedQty===30;
          return {accepted,stockLimit,remainder,paid,once,delivered,audit};
        }""")
        assert len(partial) == 7 and all(partial.values()), partial
        print("PASS international 50/30/20 partial acceptance, inventory, payment and JSON restore")
        tool_basis = page.evaluate("""()=>{
          S=newWorldGame({era:2020,country:'UK',name:'Imported steel manufacturing tool basis'});
          const buyer=company(S.playerId),plant=buyer.plants[0],capital=localFromBase(1200000,'UK',S),buyerJournal=S.seq;
          post(buyer,{investment:capital},{cash:capital},'検証用海外法人への払込','investing',S);
          const {seedBase}=worldFoundationCapital(S,buyer,'FR',capital);
          const seller=initFirm(S,{name:'French steel supplier',country:'FR',industry:'manufacturing',seedBase,publicOwnership:false});
          seller.owners=[{id:buyer.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal,
            childJournal:seller.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'UK',S),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'FR',S)});
          plant.siteId='UK-LIV';seller.plants[0].siteId='FR-MAR';plant.kind='integrated';
          for(const f of [buyer,seller]){f.auto=false;f.research.tree.done=[...new Set([...f.research.tree.done,'production-1','energy-1'])];syncPlant(f);}
          syncWorldIdentities(S);buyer.staff.production=300;plant.componentLines=[];plant.lastProduced=0;
          const buy=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);const st=f.stock[id]??={q:0,v:0};st.q+=q;st.v+=v;};
          for(const [f,id,q,v] of [[seller,'PRD-E18',1,4500],[seller,'PRD-R04',24,240],[seller,'PRD-M03',4,100],
            [buyer,'PRD-E20',1,200],[buyer,'PRD-E21',1,300],[buyer,'PRD-M20',2,100],[buyer,'PRD-E04',1,300],[buyer,'PRD-R04',1,19]])buy(f,id,q,v);
          const profile='FR-UK-SEA-1900',route=worldInternationalRegisterRoute(S,seller.id,profile),wh=worldInternationalInstallWarehouse(S,buyer.id,plant.id,profile);
          const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:wh.id,productId:'PRD-M03',quantity:4,unitPriceSeller:1000,maxPaymentBuyer:1000000,orderDay:1});
          worldInternationalActOrder(S,seller.id,o.id,'approve');worldInternationalResolveOrders(S);
          const cargo=S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id);if(!cargo)throw Error('steel shipment '+o.result);
          S.year=Math.floor(cargo.dueAt/12);S.month=cargo.dueAt%12+1;S.monthCommitted=cargo.dueAt-1;worldInternationalReceiveShipments(S);
          const imported=buyer.stock['PRD-M03'],margin=worldInternationalMargin(cargo);
          if(cargo.status!=='DELIVERED'||imported.internationalCostLayers?.[cargo.id]!==margin||margin<=0)throw Error('steel receipt layer');
          worldInstallGenerator(S,buyer.id,plant.id);worldGeneratePower(S,buyer.id,plant.id,1);worldPlanSave(buyer,plant,'PRD-E09',1);produceWorldSupplemental(S,[]);
          const stock=buyer.stock['PRD-E09'];if(stock?.q!==1||stock.internationalCostLayers?.[cargo.id]!==margin)throw Error('equipment production layer '+JSON.stringify(stock));
          const holdings=s=>worldInternationalCostHoldings(s).filter(h=>h.owner===buyer.id).reduce((n,h)=>n+(h.layers[cargo.id]??0),0);
          const retainedBefore=holdings(S),assetValue=stock.v,tool=worldInstallManufacturingTool(S,buyer.id,plant.id,'PRD-E09');
          const install=retainedBefore===margin&&holdings(S)===margin&&tool.internationalCostLayers?.[cargo.id]===margin&&tool.assetValue===assetValue;
          const expense=worldDepreciateAsset(S,tool,buyer,ym(S.year,S.month),'検証用設備償却'),expected=margin-worldRoundCostPortion(margin,expense,assetValue);
          const depreciation=expense>0&&holdings(S)===expected&&tool.internationalCostLayers?.[cargo.id]===expected;
          const once=JSON.stringify(S);worldDepreciateAsset(S,tool,buyer,ym(S.year,S.month),'検証用設備償却');const replay=once===JSON.stringify(S);
          const saved=parsePayload(savePayload(S)),clean=!check(saved).length&&!consolidate(saved).errors.length&&holdings(saved)===expected;
          const bad=structuredClone(S);bad.worldExpansion.manufacturingTools[tool.id].internationalCostLayers[cargo.id]=margin+1;
          let tamper=false;try{parsePayload(savePayload(bad))}catch(e){tamper=true}
          worldRetireManufacturingTool(S,buyer.id,tool.id);
          const retired=holdings(S)===0&&!check(parsePayload(savePayload(S))).length;
          return {install,depreciation,replay,clean,tamper,retired};
        }""")
        assert all(tool_basis.values()), tool_basis
        print("PASS imported steel actual cargo to manufacturing tool: retained international profit, depreciation, retirement, tamper and restore")
        result = page.evaluate("""() => {
          S=newWorldGame({country:'UK',name:'International credit'});
          const buyer=company(S.playerId),plant=buyer.plants[0],capital=300000,payer=S.seq;
          plant.siteId='UK-LIV';
          post(buyer,{investment:capital},{cash:capital},'国際掛取引検証の設立','investing',S);
          const seller=initFirm(S,{name:'French freight supplier',country:'FR',seedBase:570000,publicOwnership:false});
          seller.owners=[{id:buyer.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:payer,
            childJournal:seller.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(financials(seller).equity,'FR'),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'FR')});
          seller.plants[0].siteId='FR-MAR';
          S.year=2000;S.month=12;S.monthCommitted=ym(2000,12)-1;
          applyWorldHistory(S);syncWorldIdentities(S);
          for(const f of [buyer,seller]){
            f.research.tree.done=[...new Set([...f.research.tree.done,'production-1'])];
            f.auto=false;
          }
          for(const [f,id,q,value] of [[seller,'PRD-E18',1,4500],[seller,'PRD-R04',24,240],
            [seller,'PRD-R19',20,1000],[buyer,'PRD-E20',1,200],[buyer,'PRD-E21',1,300]]){
            post(f,{materials:value},{cash:value},'国際掛取引検証の現物調達','operating',S);
            f.stock[id]={q,v:value};
          }
          const profileId='FR-UK-SEA-1900';
          const route=worldInternationalRegisterRoute(S,seller.id,profileId);
          const wh=worldInternationalInstallWarehouse(S,buyer.id,plant.id,profileId);
          const inputs={routeId:route.id,warehouseId:wh.id,productId:'PRD-R19',
            quantity:2,unitPriceSeller:500,maxPaymentBuyer:100000};
          const rejects=fn=>{try{fn();return false;}catch{return true;}};
          const controls=worldInternationalTradePanel(buyer,true);
          const paymentOptions=[0,30,60,90].every(d=>controls.includes('<option value="'+d+'">'))
            &&rejects(()=>worldInternationalPlaceOrder(S,buyer.id,{...inputs,paymentDays:31}));
          const first=worldInternationalPlaceOrder(S,buyer.id,{...inputs,paymentDays:30});
          const second=worldInternationalPlaceOrder(S,buyer.id,{...inputs,paymentDays:60});
          const third=worldInternationalPlaceOrder(S,buyer.id,{...inputs,paymentDays:90});
          for(const o of [first,second,third])worldInternationalActOrder(S,seller.id,o.id,'approve');
          const before={buyer:acc(buyer,'cash'),seller:acc(seller,'cash')};
          S.year=2001;S.month=1;
          worldInternationalResolveOrders(S);
          const [a,b,c]=S.worldExpansion.internationalShipments;
          const dates=a.credit.dueDate==='2001-01-31'&&b.credit.dueDate==='2001-03-02'&&c.credit.dueDate==='2001-04-01'
            &&worldInternationalCreditDeadline(ym(2000,2),30).dueDate==='2000-03-02'
            &&worldInternationalCreditDeadline(ym(1900,2),30).dueDate==='1900-03-03';
          const noDispatchCash=acc(buyer,'cash')===before.buyer&&acc(seller,'cash')===before.seller
            &&acc(seller,'worldShipmentStock')===a.bookCost+b.bookCost+c.bookCost
            &&!acc(buyer,'worldSupplierAdvances')&&!acc(seller,'sales')&&!check(S).length;
          const pending=parsePayload(savePayload(S));
          const creditSave=pending.worldExpansion.internationalShipments.every(t=>t.credit.paidAt===null);
          worldInternationalSettleCredit(S);
          const advance=a.credit.paidAt===ym(2001,1)&&b.credit.paidAt===null&&c.credit.paidAt===null
            &&acc(buyer,'worldSupplierAdvances')===a.prepaidBuyer
            &&acc(seller,'worldCustomerAdvances')===-a.prepaidSeller
            &&acc(buyer,'worldImportDutyPrepaid')===a.dutyBuyer
            &&!acc(seller,'sales')&&!check(S).length;
          const held=parsePayload(savePayload(S));
          const saveAdvance=held.worldExpansion.internationalShipments[0].credit.journal===a.credit.journal;
          S.month=2;
          worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);
          const early=a.status==='IN_TRANSIT'&&b.credit.paidAt===null&&c.credit.paidAt===null;
          S.month=3;
          const heldRate=b.buyerRate;
          S.world.UK.fx*=1.25;
          worldMatchLedgerCurrencyRates(S);
          worldInternationalReceiveShipments(S);
          const claims=b.status==='DELIVERED'&&c.status==='DELIVERED'&&b.credit.paidAt===null
            &&acc(buyer,'worldSupplierAdvances')===0&&acc(seller,'worldShipmentStock')===0
            &&acc(seller,'worldInternationalReceivable')===b.prepaidSeller+c.prepaidSeller
            &&acc(buyer,'worldInternationalPayable')===-(b.prepaidBuyer+c.prepaidBuyer)
            &&acc(buyer,'worldInternationalDutyPayable')===-(b.dutyBuyer+c.dutyBuyer)
            &&-acc(seller,'sales')===worldInternationalSale(a)+worldInternationalSale(b)+worldInternationalSale(c)&&!check(S).length;
          const retirementWhileUnpaid=rejects(()=>worldRetireInternationalAsset(S,seller.id,route.id))
            &&rejects(()=>worldRetireInternationalAsset(S,buyer.id,wh.id));
          const grouped=consolidate(S);
          const elimination=grouped.adjustments.internationalCreditEliminated===baseFromLocal(b.prepaidSeller+c.prepaidSeller,'FR')
            &&grouped.spot.internationalInternalCredit===Math.round(b.prepaidSeller*balanceFxRate(S,seller))
               +Math.round(c.prepaidSeller*balanceFxRate(S,seller))
            &&!grouped.errors.length;
          const broke=structuredClone(S),poor=company(buyer.id,broke);
          post(poor,{ppe:acc(poor,'cash')},{cash:acc(poor,'cash')},'資金不足の検証','investing',broke);
          worldInternationalSettleCredit(broke);
          const retry=broke.worldExpansion.internationalShipments[1].credit.paidAt===null
            &&acc(poor,'cash')===0&&!check(broke).length;
          const accrued=parsePayload(savePayload(S));
          const amended=structuredClone(accrued);
          amended.worldExpansion.internationalShipments[1].credit.dueDate='2001-02-01';
          const blocksTamper=rejects(()=>parsePayload(savePayload(amended)));
          worldInternationalSettleCredit(S);
          const fixedCurrency=b.credit.paidAt===ym(2001,3)&&b.credit.buyerFx!==heldRate&&b.buyerRate===heldRate;
          const debit=b.totalBuyer;
          const once=buyer.journals.find(j=>j.id===b.credit.journal)?.amount===debit;
          const afterPayment=acc(buyer,'cash');
          worldInternationalSettleCredit(S);
          const noDuplicate=acc(buyer,'cash')===afterPayment&&c.credit.paidAt===null;
          S.month=4;worldInternationalSettleCredit(S);
          const paidAll=c.credit.paidAt===ym(2001,4)&&acc(seller,'worldInternationalReceivable')===0
            &&acc(buyer,'worldInternationalPayable')===0&&acc(buyer,'worldInternationalDutyPayable')===0;
          const final=parsePayload(savePayload(S));
          const terminal=!check(final).length&&worldInternationalCashPairs(final).length===3
            &&worldInternationalCashPairs(final).every(t=>Number.isSafeInteger(t.fromCash)&&Number.isSafeInteger(t.toCash));
          const paidLoss=worldInternationalPlaceOrder(S,buyer.id,{...inputs,paymentDays:30});
          const unpaidLoss=worldInternationalPlaceOrder(S,buyer.id,{...inputs,paymentDays:90});
          worldInternationalActOrder(S,seller.id,paidLoss.id,'approve');
          worldInternationalActOrder(S,seller.id,unpaidLoss.id,'approve');
          S.month=5;worldInternationalResolveOrders(S);worldInternationalSettleCredit(S);
          const [prepaidMissing,unpaidMissing]=S.worldExpansion.internationalShipments.slice(-2);
          plant.paused=true;syncPlant(buyer);
          S.month=7;worldInternationalReceiveShipments(S);
          S.month=8;
          const beforeRefundSeller=acc(seller,'cash'),beforeRefundBuyer=acc(buyer,'cash');
          worldInternationalRefundShipment(S,unpaidMissing.id);
          const unfundedLoss=unpaidMissing.status==='REFUNDED'&&unpaidMissing.credit.paidAt===null
            &&acc(seller,'cash')===beforeRefundSeller&&acc(buyer,'cash')===beforeRefundBuyer;
          post(seller,{ppe:beforeRefundSeller},{cash:beforeRefundSeller},'返金資金不足の検証','investing',S);
          S.world.FR.fx*=1.15;
          worldMatchLedgerCurrencyRates(S);
          worldInternationalRefundShipment(S,prepaidMissing.id);
          const dueRefund=prepaidMissing.status==='REFUND_PENDING'&&prepaidMissing.refundedAt===null
            &&acc(seller,'cash')===0&&acc(buyer,'cash')===beforeRefundBuyer
            &&acc(seller,'worldShipmentStock')===0&&acc(buyer,'worldSupplierAdvances')===0
            &&acc(seller,'worldInternationalPayable')===-prepaidMissing.prepaidSeller
            &&acc(buyer,'worldInternationalReceivable')===prepaidMissing.prepaidBuyer;
          worldInternationalSettleCredit(S);
          const refundNotForged=prepaidMissing.status==='REFUND_PENDING'
            &&worldInternationalCashPairs(S).length===4&&!check(parsePayload(savePayload(S))).length;
          S.month=9;
          const recovered=prepaidMissing.prepaidSeller;
          post(seller,{cash:recovered},{ppe:recovered},'検証用現金回収','investing',S);
          worldInternationalSettleCredit(S);
          const prepaidRepaid=prepaidMissing.status==='REFUNDED'&&prepaidMissing.refundedAt===ym(2001,9)
            &&prepaidMissing.refund.confirmedAt===ym(2001,8)&&acc(seller,'cash')===0
            &&acc(buyer,'cash')===beforeRefundBuyer+prepaidMissing.prepaidBuyer
            &&acc(seller,'worldInternationalPayable')===0&&acc(buyer,'worldInternationalReceivable')===0;
          const settledRefund=S.worldExpansion.internationalShipments.at(-2);
          const invalidConfirmation=structuredClone(S);
          invalidConfirmation.worldExpansion.internationalShipments.at(-2).refund.confirmedAt--;
          const refundsRestored=!check(parsePayload(savePayload(S))).length
            &&settledRefund.refund.journal>settledRefund.journals.terminal
            &&worldInternationalCashPairs(S).length===5
            &&rejects(()=>parsePayload(savePayload(invalidConfirmation)))
            &&rejects(()=>worldInternationalRefundShipment(S,prepaidMissing.id));
          return {paymentOptions,dates,noDispatchCash,creditSave,advance,saveAdvance,early,claims,
            retirementWhileUnpaid,elimination,retry,blocksTamper,fixedCurrency,once,noDuplicate,paidAll,terminal,
            fundedAndLost:prepaidMissing.credit.paidAt===ym(2001,5),unfundedLoss,dueRefund,refundNotForged,
            prepaidRepaid,refundsRestored};
        }""")
        assert all(result.values()), result
        reserved_remittance=page.evaluate("""() => {
const out=[];
for(const stage of ['send','release'])for(const boundary of [-1,0,1,2]){
 S=newWorldGame({country:'UK',name:'Bank remittance reserved cash'});VIEW_FIRM=S.playerId;
 S.year=1913;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 const buyer=company(S.playerId,S),destination=buyer.plants[0],capital=300000,payer=S.seq;
 destination.siteId='UK-LON';post(buyer,{investment:capital},{cash:capital},'検証用設立','investing',S);
 const seller=initFirm(S,{name:'Wellington wool exporter',country:'NZ',industry:'manufacturing',seedBase:650000,publicOwnership:false});
 seller.owners=[{id:buyer.id,econ:1,vote:1}];
 registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:payer,childJournal:seller.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(financials(seller).equity,'NZ'),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'NZ')});
 const port=seller.plants[0];port.siteId='NZ-WLG';
 for(const f of [buyer,seller]){f.auto=false;f.research.tree.done=[...new Set([...f.research.tree.done,'production-1'])];}
 for(const [firm,id,value] of [[seller,'PRD-E18',2400],[buyer,'PRD-E20',700],[buyer,'PRD-E21',900]]){post(firm,{materials:value},{cash:value},'検証用有償設備','operating',S);firm.stock[id]={q:1,v:value};}
 syncWorldIdentities(S);
 worldBuyRegionalSupply(S,seller.id,port.id,'NZ-WLG-WOOL',10);worldBuyRegionalSupply(S,seller.id,port.id,'NZ-WLG-BUNKER-COAL',35);
 const profile='NZ-UK-WELLINGTON-WOOL',route=worldInternationalRegisterRoute(S,seller.id,profile),warehouse=worldInternationalInstallWarehouse(S,buyer.id,destination.id,profile);
 const order=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R21',quantity:10,cargoLitres:24,unitPriceSeller:12,maxPaymentBuyer:100000,paymentDays:30});
 worldInternationalActOrder(S,seller.id,order.id,'approve');
 function advance(m){S.month=m;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);}
 advance(2);worldInternationalResolveOrders(S);const cargo=S.worldExpansion.internationalShipments[0],bank=cargo.credit.remittance;
 advance(3);if(stage==='release'){worldInternationalSettleCredit(S);if(bank.sentAt===null)throw Error('fixture did not fund');advance(4);}
 const fee=stage==='send'?cargo.totalBuyer:cargo.dutyBuyer;
 if(!(fee>0))throw Error('zero duty fixture');
 const target=S.firms.find(f=>f.id!==buyer.id&&f.id!==seller.id&&f.country===buyer.country),q=maQuote(S,buyer,target,1,1),reserved=localFromBase(q.total,buyer.country,S),available=boundary===-1?0:boundary===0?fee-1:fee*boundary;
 const spend=acc(buyer,'cash')-reserved-available;if(spend<0)throw Error('fixture cash');post(buyer,{otherExpense:spend},{cash:spend},'検証用資金制限','operating',S);phase7ProposeMA(S,buyer.id,target.id,1,1);
 const before=JSON.stringify(S),bCash=acc(buyer,'cash'),sCash=acc(seller,'cash'),reserve=JSON.stringify(S.worldExpansion.maReservations),expected=available>=fee;
 let error=null;try{worldInternationalSettleCredit(S)}catch(e){error=e.message}
 const checks={noError:!error,unchanged:expected||before===JSON.stringify(S),reserve:reserve===JSON.stringify(S.worldExpansion.maReservations),ledger:!check(S).length&&!consolidate(S).errors.length};
 if(stage==='send'){Object.assign(checks,{sent:(bank.sentAt!==null)===expected,unpaid:cargo.credit.paidAt===null,cash:bCash-acc(buyer,'cash')===(expected?bank.principal:0)&&acc(seller,'cash')===sCash,escrow:acc(buyer,'worldBankRemittance')===(expected?bank.principal:0)})}
 else{Object.assign(checks,{paid:(cargo.credit.paidAt!==null)===expected,cash:bCash-acc(buyer,'cash')===(expected?fee:0)&&acc(seller,'cash')-sCash===(expected?cargo.prepaidSeller:0),escrow:acc(buyer,'worldBankRemittance')===(expected?0:bank.principal),advance:acc(buyer,'worldSupplierAdvances')===(expected?cargo.prepaidBuyer:0)})}
 try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length&&JSON.stringify(saved.worldExpansion.maReservations)===reserve}catch{checks.restored=false}
 out.push({stage,boundary,fee,error,checks});
}return out;}""")
        assert len(reserved_remittance)==8 and all(all(row["checks"].values()) for row in reserved_remittance),reserved_remittance
        print("PASS international bank remittance: 8 principal/tariff reserved cash boundaries and JSON restore")
        partial_bank=page.evaluate("""() => {
const out=[];
for(const kind of ['delivery','mixed','cancel-before-send','cancel-after-send']){
 S=newWorldGame({country:'UK',name:'Bank remittance reserved cash'});VIEW_FIRM=S.playerId;
 S.year=1913;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 const buyer=company(S.playerId,S),destination=buyer.plants[0],capital=300000,payer=S.seq;
 destination.siteId='UK-LON';post(buyer,{investment:capital},{cash:capital},'検証用設立','investing',S);
 const seller=initFirm(S,{name:'Wellington wool exporter',country:'NZ',industry:'manufacturing',seedBase:650000,publicOwnership:false});
 seller.owners=[{id:buyer.id,econ:1,vote:1}];
 registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:payer,childJournal:seller.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(financials(seller).equity,'NZ'),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),'NZ')});
 const port=seller.plants[0];port.siteId='NZ-WLG';
 for(const f of [buyer,seller]){f.auto=false;f.research.tree.done=[...new Set([...f.research.tree.done,'production-1'])];}
 for(const [firm,id,value] of [[seller,'PRD-E18',2400],[buyer,'PRD-E20',700],[buyer,'PRD-E21',900]]){post(firm,{materials:value},{cash:value},'検証用有償設備','operating',S);firm.stock[id]={q:1,v:value};}
 syncWorldIdentities(S);
 worldBuyRegionalSupply(S,seller.id,port.id,'NZ-WLG-WOOL',10);worldBuyRegionalSupply(S,seller.id,port.id,'NZ-WLG-BUNKER-COAL',35);
 const profile='NZ-UK-WELLINGTON-WOOL',route=worldInternationalRegisterRoute(S,seller.id,profile),warehouse=worldInternationalInstallWarehouse(S,buyer.id,destination.id,profile);
 const order=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R21',quantity:10,cargoLitres:24,unitPriceSeller:12,maxPaymentBuyer:100000,paymentDays:90,orderDay:1});
 worldInternationalActOrder(S,seller.id,order.id,'approve');
 function advance(m){S.month=m;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);}
 advance(2);worldInternationalResolveOrders(S);const cargo=S.worldExpansion.internationalShipments[0],bank=cargo.credit.remittance;

 const at=m=>{S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const reject=fn=>{const before=JSON.stringify(S);try{fn();return false}catch{return JSON.stringify(S)===before}};
 const b0=acc(buyer,'cash'),s0=acc(seller,'cash');
 const first=worldInternationalCargoPortion(cargo,0,3),rest=worldInternationalCargoPortion(cargo,3,cargo.quantity),due=cargo.credit.dueDate;
 const early=reject(()=>worldInternationalAcceptShipment(S,buyer.id,cargo.id,1));
 at(cargo.dueAt);worldInternationalAcceptShipment(S,buyer.id,cargo.id,3);
 const debt=acc(seller,'worldInternationalReceivable')===first.prepaidSeller&&acc(buyer,'worldInternationalPayable')===-first.prepaidBuyer&&clean();
 if(kind==='delivery')worldInternationalReceiveShipments(S);
 if(kind==='cancel-before-send'){at(Math.max(cargo.dueAt+1,cargo.credit.dueMonth));worldInternationalRefundShipment(S,cargo.id);}
 at(Math.max(ym(S.year,S.month),cargo.credit.dueMonth));worldInternationalSettleCredit(S);
 const deposit=kind==='cancel-before-send'?first.prepaidBuyer:cargo.prepaidBuyer;
 const sent=bank.sentAt!==null&&acc(buyer,'worldBankRemittance')===deposit&&acc(seller,'cash')===s0&&clean();
 if(kind==='cancel-after-send'){at(Math.max(cargo.dueAt+1,ym(S.year,S.month)));worldInternationalRefundShipment(S,cargo.id);}
 const held=clean();at(Math.max(ym(S.year,S.month),bank.sentAt+1));worldInternationalSettleCredit(S);
 const cancelled=kind.startsWith('cancel'),expected=cancelled?first:cargo;
 const paid=bank.returnedAt===null&&cargo.credit.paidAt!==null&&cargo.credit.dueDate===due
  &&bank.principal===cargo.prepaidBuyer&&acc(buyer,'worldBankRemittance')===0&&acc(seller,'cash')===s0+expected.prepaidSeller
  &&acc(buyer,'cash')===b0-expected.totalBuyer&&clean();
 if(kind==='mixed')worldInternationalReceiveShipments(S);
 const terminal=cargo.status===(cancelled?'REFUNDED':'DELIVERED')&&buyer.stock[cargo.productId].q===(cancelled?3:cargo.quantity)
  &&!acc(seller,'worldShipmentStock')&&!acc(buyer,'worldSupplierAdvances')&&!acc(seller,'worldInternationalReceivable')&&!acc(buyer,'worldInternationalPayable')&&!acc(buyer,'worldInternationalDutyPayable')&&clean();
 const bad=structuredClone(S);bad.worldExpansion.internationalShipments[0].credit.remittance.principal++;let tamper=false;
 try{parsePayload(savePayload(bad))}catch{tamper=true}
 const before=JSON.stringify(S);worldInternationalSettleCredit(S);worldInternationalReceiveShipments(S);
 out.push({kind,checks:{early,debt,sent,held,paid,terminal,tamper,replay:before===JSON.stringify(S)}});
}return out;}""")
        assert len(partial_bank)==4 and all(all(row["checks"].values()) for row in partial_bank),partial_bank
        for row in partial_bank:
            print("PASS unpaid bank partial receipt",row)
        assert not errors, errors
        browser.close()
    print("PASS Phase 4: calendar and leap years, international credit, advances, inventory, foreign cash, restore")


if __name__ == "__main__":
    main()
