"""Real Chromium: BOM accepted lots, unpaid debt and seller-side succession."""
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
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        for mode in ("accepted-unpaid","seller-ordered-prepaid","seller-transit-unpaid","seller-cancel-prepaid"):
            result=page.evaluate("""async(mode)=>{
 S=newWorldGame({country:'JP',name:'BOM order succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;VIEW_FIRM=S.playerId;
 const rootId=S.playerId,make=name=>initFirm(S,{name,country:'JP',industry:'auto',seedBase:650000,publicOwnership:true}),source=make('Order buyer'),target=make('Buyer successor'),f=id=>company(id,S);
 syncWorldIdentities(S);ensureMAState(S);post(f(rootId),{cash:50000000000},{capital:50000000000},'検証用資本','financing',S);
 for(const id of [source.id,target.id])executeMADeal(S,rootId,id,100,2.5);
 for(const id of [rootId,source.id,target.id]){const c=f(id);post(c,{cash:2000000000},{capital:2000000000},'検証用資本','financing',S);c.auto=false;c.delegate.mode='manual';c.rnd.budgetBase=0;for(const m of c.models)c.plans[m.id]=0;}
 const owner=f(rootId);owner.staff.designEngineers=12;owner.staffTarget.designEngineers=12;owner.staff.production=100;owner.staffTarget.production=100;
 submitPartProject(S,owner,{family:'engine',name:'Order test engine',values:{...PART_FAMILIES.engine.defaults},parent:null,output:null});
 const project=owner.partOperations.engineering.projects.at(-1);project.status='APPROVED';project.budget=project.estimate;
 const close=async()=>{const month=S.monthCommitted;await runMonth();if(S.monthCommitted!==month+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let i=0;i<4&&!S.partEconomy.specs.length;i++)await close();
 const spec=S.partEconomy.specs.find(x=>x.ownerFirmId===rootId);if(!spec)throw Error('design fixture');
 const key=partKey(spec),plant=f(rootId).plants[0],job=proposeLineJob(S,f(rootId),plant,'ADD_LINE','',key,8);approveLineJob(S,f(rootId),job);
 for(let i=0;i<job.duration+1;i++)await close();
 const a=f(rootId),p=a.plants[0],line=p.componentLines.find(l=>l.specKey===key);
 a.partOperations.productionPlans.push({plantId:p.id,lineId:line.lineId,quantity:8,destinationId:null});
 for(const type of SUPPLY_TYPES){post(a,{materials:2000},{cash:2000},'検証用資材','operating',S);const stock=a.stock[type]??={q:0,v:0};stock.q+=200;stock.v+=2000;}
 await close();
 const seller=f(rootId),from=seller.plants[0],buyer=f(source.id),to=buyer.plants[0],stock=()=>bomPlantLots(f(rootId),from.id,key).reduce((n,l)=>n+l.quantity,0),initial=stock();
 if(initial<2)throw Error('physical lot fixture '+initial);
 const accepted=mode==='accepted-unpaid',resale=!accepted;
 const o=placePartOrder(S,buyer,seller,from,to,key,2,200000,{orderDay:1,paymentDays:accepted?90:0});
 dispatchPartOrder(S,o);
 const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 while(ym(S.year,S.month)<o.arrivalDue)advance();
 acceptPartOrders(S);
 const e=S.partEconomy.tradeEvents.find(e=>e.orderId===o.orderId),originalLot=o.lotId,initialCost=e.amount;
 const out={},reject=fn=>{try{fn();return false}catch{return true}};
 out.accepted=f(source.id).partOperations.inventoryLots.some(l=>l.lotId===originalLot&&l.quantity===2&&l.cost===initialCost);
 let sale=null;
 if(resale){
  sale=placePartOrder(S,f(rootId),f(source.id),f(source.id).plants[0],f(rootId).plants[0],key,1,300000,{orderDay:1,paymentDays:mode==='seller-transit-unpaid'?90:0});
  if(mode==='seller-transit-unpaid')dispatchPartOrder(S,sale);
 }
 out.selfGuard=accepted?phase8PartDebtMoves(S,f(source.id),f(rootId))===null:phase8PartOrderSellerMoves(S,f(source.id),f(rootId))===null;
 const plan=startGroupMerger(S,rootId,source.id,target.id);
 for(let i=0;i<plan.duration;i++){advance();processGroupMergers(S,[]);}
 const done=groupMergerPlans(S).find(x=>x.id===plan.id);if(done.status!=='completed')throw Error('merge '+done.issue);
 const a=done.succession,move=a.partLotMoves.find(m=>m.id===originalLot),newLot=f(target.id).partOperations.inventoryLots.find(l=>l.lotId===move.targetLotId);
 out.inventory=move.quantity===(resale?1:2)&&move.cost===(resale?initialCost/2:initialCost)&&newLot.initialQty===move.quantity&&newLot.initialCost===move.cost&&f(source.id).partOperations.inventoryLots.find(l=>l.lotId===originalLot).quantity===0;
 const bad=structuredClone(S);groupMergerPlans(bad).find(p=>p.id===plan.id).succession.partLotMoves[0].cost++;
 out.tampered=reject(()=>parsePayload(savePayload(bad)));
 const saleId=sale?.orderId;
 if(accepted){
  out.debt=a.partDebtMoves.length===1&&phase8PartDebtPartyAt(S,e,'event','buyer')===target.id&&e.buyer===source.id&&acc(f(target.id),'partPayable')===-initialCost;
  const bad=structuredClone(S);groupMergerPlans(bad).find(p=>p.id===plan.id).succession.partDebtMoves[0].amount++;
  out.debtTamper=reject(()=>parsePayload(savePayload(bad)));
 }else{
  out.seller=a.partOrderSellerMoves.length===1&&phase8PartOrderSellerAt(S,sale,a.sourceJournal)===source.id&&phase8PartOrderSellerAt(S,sale)===target.id&&sale.seller===source.id;
  const bad=structuredClone(S);groupMergerPlans(bad).find(p=>p.id===plan.id).succession.partOrderSellerMoves[0].terms.quantity++;
  out.sellerTamper=reject(()=>parsePayload(savePayload(bad)));
 }
 S=parsePayload(savePayload(S));
 if(accepted){
  const claim=S.partEconomy.tradeEvents.find(x=>x.eventId===e.eventId);
  while(ym(S.year,S.month)<claim.due)advance();
  settlePartClaims(S);
  out.settled=!!claim.settlement&&acc(f(target.id),'partPayable')===0&&acc(f(rootId),'partReceivable')===0;
 }else{
  const live=S.partEconomy.orders.find(x=>x.orderId===saleId);
  if(mode==='seller-cancel-prepaid'){
   cancelPartOrder(S,live);
   out.settled=live.state==='CANCELLED'&&live.refund.paidAt!==null&&f(target.id).partOperations.inventoryLots.some(l=>l.lotId===live.returnedLot&&l.quantity===1);
  }else{
   if(live.state==='ORDERED')dispatchPartOrder(S,live);
   while(ym(S.year,S.month)<live.arrivalDue)advance();
   acceptPartOrders(S);
   const claim=S.partEconomy.tradeEvents.find(x=>x.orderId===saleId);
   while(ym(S.year,S.month)<claim.due)advance();
   settlePartClaims(S);
   out.settled=live.state==='SETTLED'&&claim.seller===target.id&&acc(f(target.id),'componentTransit')===0&&acc(f(target.id),'partCustomerAdvances')===0;
  }
 }
 const snapshot=JSON.stringify(S);settlePartClaims(S);acceptPartOrders(S);
 out.persist=snapshot===JSON.stringify(S)&&!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return out;
}""", mode)
            assert all(v is True for v in result.values()),(mode,result)
            print("PASS BOM accepted inventory, debt and seller succession",mode,result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
