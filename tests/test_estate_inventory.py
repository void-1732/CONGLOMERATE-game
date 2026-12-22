"""Exercise actual cross-border + local receipts, estate sale, resale, and restore."""
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv('CHROMIUM_EXECUTABLE') or shutil.which('chromium'),
            args=['--no-sandbox'])
        page = browser.new_page()
        page.set_content((Path(__file__).resolve().parents[1] / 'index.html').read_text())
        page.wait_for_function('STORAGE_READY')
        result = page.evaluate("""()=>{
 S=newWorldGame({era:2020,country:'UK',name:'Estate inventory'});
 const setup=(name,country,industry='manufacturing')=>{
  const f=initFirm(S,{name,country,industry,seedBase:300000000});
  ensureV09Firm(f,S);ensureCompetitionPolicy(f,S);
  f.plants[0].siteId=country==='UK'?'UK-LIV':'FR-MAR';
  f.research.tree.done=[...new Set([...f.research.tree.done,'production-1','energy-1'])];
  syncPlant(f);return f;
 };
 const supplier=company(S.playerId),capital=localFromBase(1200000,'UK',S),buyerJournal=S.seq;
 supplier.plants[0].siteId='UK-LIV';
 supplier.research.tree.done=[...new Set([...supplier.research.tree.done,'production-1','energy-1'])];
 post(supplier,{investment:capital},{cash:capital},'検証用海外法人への払込','investing',S);
 const {seedBase}=worldFoundationCapital(S,supplier,'FR',capital);
 const shipper=initFirm(S,{name:'French supplier',country:'FR',industry:'manufacturing',seedBase,publicOwnership:false});
 shipper.owners=[{id:supplier.id,econ:1,vote:1}];
 registerEquityLink(S,{parentId:supplier.id,childId:shipper.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal,
  childJournal:shipper.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'UK',S),cashAcquiredBase:baseFromLocal(acc(shipper,'cash'),'FR',S)});
 shipper.plants[0].siteId='FR-MAR';
 shipper.research.tree.done=[...new Set([...shipper.research.tree.done,'production-1','energy-1'])];
 syncPlant(shipper);syncPlant(supplier);
 const
  firm=setup('Estate','UK'),buyer=setup('Factory','UK'),merchant=setup('Merchant','UK','trade');
 for(const f of S.firms)f.auto=f===buyer||f===merchant;
 syncWorldIdentities(S);
 for(const [f,id,q,v] of [[shipper,'PRD-E18',1,4500],[shipper,'PRD-R04',24,240],[shipper,'PRD-M03',4,100],
  [supplier,'PRD-E20',1,200],[supplier,'PRD-E21',1,300]]){
  post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
  const st=f.stock[id]??={q:0,v:0};st.q+=q;st.v+=v;
 }
 const profile='FR-UK-SEA-1900',route=worldInternationalRegisterRoute(S,shipper.id,profile);
 const wh=worldInternationalInstallWarehouse(S,supplier.id,supplier.plants[0].id,profile);
 const o=worldInternationalPlaceOrder(S,supplier.id,{routeId:route.id,warehouseId:wh.id,productId:'PRD-M03',quantity:4,unitPriceSeller:1000,maxPaymentBuyer:1000000,orderDay:1});
 worldInternationalActOrder(S,shipper.id,o.id,'approve');worldInternationalResolveOrders(S);
 const cargo=S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id);
 if(!cargo)throw Error(o.result);
 S.year=Math.floor(cargo.dueAt/12);S.month=cargo.dueAt%12+1;S.monthCommitted=cargo.dueAt-1;
 worldInternationalReceiveShipments(S);
 if((supplier.stock["PRD-M03"]?.q??0)<4||acc(firm,"cash")<12000)throw Error(JSON.stringify([supplier.stock["PRD-M03"],cargo.status,acc(firm,"cash")]));
 const key='PRD-M03',local=worldLocalPhysicalDelivery(S,supplier.id,supplier.plants[0].id,firm.id,firm.plants[0].id,key,4,3000);
 const origin=cargo.id+'|'+local.id,importMargin=firm.stock[key].internationalCostLayers[origin],
  localMargin=firm.stock[key].domesticCostLayers[local.id];
 worldPlanSave(buyer,buyer.plants[0],'PRD-E09',1);
 const model=firm.models[0].id;
 firm.goods[model]={q:7,v:14000};post(firm,{goods:14000},{cash:14000},'検証用完成品','operating',S);
 firm.lifecycle.phase='withdrawn';firm.lifecycle.exited=ym(S.year,S.month);
 const c0=acc(firm,'cash'),b0=acc(buyer,'cash'),m0=acc(merchant,'cash');
 // A partly stocked bidder receives only its uncovered units. The mathematical
 // remainder stays in the estate, even when the buyer takes the final odd cent.
 const trial=structuredClone(S),receiver=company(buyer.id,trial),owner=company(firm.id,trial);
 receiver.stock[key]={q:2,v:100};post(receiver,{materials:100},{cash:100},'検証用追加材料','operating',trial);
 processBankruptcyLiquidations(trial,[]);
 const half=trial.bankruptcyLiquidations.find(x=>x.firmId===firm.id).stockSales.find(x=>x.key===key);
 const original=owner.stock[key],received=receiver.stock[key];
 const partial=half.quantity===2&&half.cost===6000&&half.price===4800&&original.q===2&&original.v===6000&&
  received.q===4&&received.v===4900&&received.domesticCostLayers[half.id]===-1200&&
  received.internationalCostLayers[origin+'|'+half.id]+original.internationalCostLayers[origin]===importMargin&&
  received.domesticCostLayers[local.id+'|'+half.id]+original.domesticCostLayers[local.id]===localMargin;
 const blocked=structuredClone(S);
 for(const id of [merchant.id,buyer.id])company(id,blocked).plants[0].paused=true;
 processBankruptcyLiquidations(blocked,[]);
 const noSale=acc(company(firm.id,blocked),'cash')===c0;
 processBankruptcyLiquidations(S,[]);
 const e=S.bankruptcyLiquidations.find(x=>x.firmId===firm.id);
 if(e.stockSales?.length!==2)throw Error(JSON.stringify(e));
 const [g,t]=e.stockSales,stock=buyer.stock[key];
 const actual=acc(firm,'cash')===c0+20800&&acc(merchant,'cash')===m0-11200&&acc(buyer,'cash')===b0-9600&&e.proceedsLocal===20800;
 const layers=importMargin&&localMargin&&stock.internationalCostLayers[origin+'|'+t.id]===importMargin&&
  stock.domesticCostLayers[local.id+'|'+t.id]===localMargin&&stock.domesticCostLayers[t.id]===-2400&&
  !firm.stock[key].domesticCostLayers&&!firm.stock[key].internationalCostLayers&&stock.q===4&&stock.v===9600;
 const goods=firm.goods[model].q===0&&g.cost===14000&&merchant.goods[g.buyerKey].q===7&&merchant.goods[g.buyerKey].v===11200;
 const verify=state=>{const errors=[...check(state),...consolidate(state).errors];if(errors.length)throw Error(errors.join('/'));};
 verify(S);verify(parsePayload(savePayload(trial)));
 const restored=parsePayload(savePayload(S));verify(restored);
 const reject=mutate=>{const x=structuredClone(S);mutate(x,x.bankruptcyLiquidations.find(v=>v.firmId===firm.id));
  try{parsePayload(savePayload(x));return false;}catch{return true;}};
 const tamper=reject((x,z)=>z.stockSales[0].buyerKey='TRADE')&&reject((x,z)=>z.stockSales.pop())&&
  reject(x=>company(buyer.id,x).stock[key].internationalCostLayers[origin+'|'+t.id]++);
 const m=company(merchant.id,restored);
 m._salesNow=m._unitsNow=0;
 const sold=worldClearLegacyGoodsMarket(restored,'UK').some(r=>r.productId===g.buyerKey&&r.quantity===7);
 verify(restored);
 return {partial,noSale,actual,layers,goods,tamper,resale:sold&&m.goods[g.buyerKey].q===0&&m.goods[g.buyerKey].v===0};
}""")
        assert all(result.values()), result
        print('PASS estate inventory:', result)
        parts = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Estate BOM'});
 const root=company(s.playerId,s);
 const firm=name=>{
  const f=initFirm(s,{name,country:'JP',industry:'auto',seedBase:3000000});
  ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);f.plants[0].siteId='JP-TOK';syncPlant(f);return f;
 };
 const ai=firm('Assembler'),f=firm('Reseller');
 post(root,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);
 syncWorldIdentities(s);executeMADeal(s,root.id,f.id,100,2.5);
 const tick=()=>{nextMonthDate(s);s.monthCommitted=ym(s.year,s.month)-1;};
 const clean=state=>{
  const errors=[...check(state),...consolidate(state).errors];
  if(errors.length)throw Error(errors.join('/'));
  parsePayload(savePayload(state));
 };
 const p=ai.plants[0],model=ai.models[0];
 ai.staff.production=110;ai.staff.designEngineers=10;ai.auto=true;
 for(const family of ['engine','transmission','chassis','body','electronics']){
  const values={...PART_FAMILIES[family].defaults};if(family==='engine')values.cost=7500;
  submitPartProject(s,ai,{family,name:family,values,parent:null,output:null});
  const project=ai.partOperations.engineering.projects.at(-1);
  project.status='APPROVED';project.budget=project.estimate;
 }
 for(let i=0;i<3;i++){processEngineering(s,ai);tick();}
 const specs=s.partEconomy.specs.filter(x=>x.ownerFirmId===ai.id);
 const bom={id:'BOM-'+s.partEconomy.nextSerial++,name:'BOM',approvedAt:ym(s.year,s.month),
  lines:Object.fromEntries(specs.map(x=>[x.family,partKey(x)]))};
 ai.partOperations.designBoms=[bom];
 ai.partOperations.approvedModels=[{modelId:model.id,bomId:bom.id,plantId:p.id}];
 model.componentMode='detailed';ai.plans[model.id]=18;
 ai.competitive.annualCapexBudgetBase=100000000;ai.competitive.reserveBase=0;
 const key=bom.lines.engine,spec=partRecord(s,key),review=reviewLineInvestment(s,ai,p,spec,null,true);
 if(review.reason)throw Error(review.reason);
 const job=proposeLineJob(s,ai,p,review.kind,review.lineId,key,review.delta,'ai',review);
 startIndependentLineJob(s,ai,job,[]);
 for(let i=0;i<4;i++){tick();advanceComponentLines(s,[]);}
 for(const type of SUPPLY_TYPES){
  post(ai,{materials:2000},{cash:2000},'検証用資材','operating',s);
  const st=ai.stock[type]??={q:0,v:0};st.q+=200;st.v+=2000;
 }
 produceBomParts(s);
 const available=ai.partOperations.inventoryLots.reduce((n,l)=>n+l.quantity,0);
 if(available<7)throw Error(JSON.stringify(ai.partOperations.productionPlans));
 const bid=externalPartUnitPrice(s,ai,spec)*2;
 const place=q=>placePartOrder(s,f,ai,p,f.plants[0],key,q,bid,{orderDay:1,paymentDays:0});
 const received=place(4);dispatchPartOrder(s,received);
 while(ym(s.year,s.month)<received.arrivalDue)tick();
 acceptPartOrders(s);
 const first=place(1),second=place(1);dispatchPartOrder(s,second);
 const cash=acc(f,'cash'),counter=acc(ai,'cash'),baseQty=available-4;
 ai.plans[model.id]=baseQty+2;
 f.lifecycle.phase='withdrawn';f.lifecycle.exited=ym(s.year,s.month);
 processBankruptcyLiquidations(s,[]);
 const e=s.bankruptcyLiquidations.find(x=>x.firmId===f.id);
 if(!e?.partSales?.length)throw Error(JSON.stringify([e,independentLineMarket(s,ai,spec)]));
 const sale=s.partEconomy.orders.find(x=>x.orderId===e.partSales[0]);
 const value=partOrderValue(sale),retained=f.partOperations.inventoryLots.find(l=>l.lotId===received.lotId),
  acquired=ai.partOperations.inventoryLots.find(l=>l.lotId===sale.lotId);
 const refund=[first,second].every(x=>x.state==='CANCELLED'&&x.refund.paidAt===e.startedMonth)&&
  received.state==='SETTLED'&&!acc(ai,'componentTransit')&&!acc(f,'partSupplierAdvances')&&!acc(ai,'partCustomerAdvances');
 const paid=acc(f,'cash')===cash+bid*2+value&&acc(ai,'cash')===counter-bid*2-value&&value===2*externalPartUnitPrice(s,ai,spec);
 const lineage=sale.inputs[0].id===retained.lotId&&retained.quantity===2&&retained.cost===bid*2&&
  acquired.origin.orderId===sale.orderId&&acquired.quantity===2&&acquired.cost===value&&e.remainingStockLots>0;
 clean(s);
 const reject=fn=>{const copy=structuredClone(s);fn(copy);try{parsePayload(savePayload(copy));return false;}catch{return true;}};
 const tamper=reject(x=>x.partEconomy.orders.at(-1).estateSite='JP-YOK')&&
  reject(x=>x.bankruptcyLiquidations.find(z=>z.firmId===f.id).partSales.pop())&&
  reject(x=>x.partEconomy.orders.at(-1).inputs[0].cost++);
 const snapshot=JSON.stringify(s.partEconomy.orders);
 processBankruptcyLiquidations(s,[]);
 const stable=JSON.stringify(s.partEconomy.orders)===snapshot&&e.partSales.length===1;
 return {refund,paid,lineage,tamper,stable};
}""")
        assert all(parts.values()), parts
        print('PASS estate component order refunds, sale, lot provenance and save:', parts)
        browser.close()


if __name__ == '__main__':
    main()
