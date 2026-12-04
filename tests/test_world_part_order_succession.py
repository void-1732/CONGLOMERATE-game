"""Real Chromium: BOM purchase order succession with physical reservation, payment and cancellation."""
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
        for mode in ("ordered-prepaid","transit-unpaid","cancel-prepaid"):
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
 const o=placePartOrder(S,buyer,seller,from,to,key,2,200000,{orderDay:1,paymentDays:mode==='transit-unpaid'?90:0}),id=o.orderId,order=()=>S.partEconomy.orders.find(o=>o.orderId===id),out={};
 const prepaid=mode!=='transit-unpaid';if(!prepaid)dispatchPartOrder(S,o);
 out.before=stock()===initial-2&&acc(buyer,'partSupplierAdvances')===(prepaid?400000:0)&&!check(S).length;
 const original=JSON.stringify(phase8PartOrderTerms(o)),reject=fn=>{try{fn();return false}catch{return true}};
 out.selfGuard=phase8PartOrderBuyerMoves(S,buyer,seller)===null;
 const plan=startGroupMerger(S,rootId,source.id,target.id);
 // Advance legal processing alone so the transit scenario still has undelivered physical cargo.
 const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 for(let i=0;i<plan.duration;i++){advance();processGroupMergers(S,[]);}
 const done=groupMergerPlans(S).find(x=>x.id===plan.id);if(done.status!=='completed')throw Error('merge '+done.issue);
 const m=done.succession;
 out.moves=m.partOrderBuyerMoves.length===1&&JSON.stringify(m.partOrderBuyerMoves[0].terms)===original&&m.partOrderBuyerMoves[0].prepaid===(prepaid?400000:0);
 out.history=phase8PartOrderBuyerAt(S,order(),m.sourceJournal)===source.id&&phase8PartOrderBuyerAt(S,order())===target.id&&order().buyer===source.id&&f(target.id).plants.some(p=>p.id===to.id);
 out.balances=acc(f(source.id),'partSupplierAdvances')===0&&acc(f(target.id),'partSupplierAdvances')===(prepaid?400000:0);
 const missing=structuredClone(S),ma=groupMergerPlans(missing).find(p=>p.id===plan.id).succession;
 delete ma.partOrderBuyerMoves;for(const [fid,j] of [[source.id,ma.sourceJournal],[target.id,ma.targetJournal]])delete company(fid,missing).journals.find(x=>x.id===j).mergerPartOrders;
 out.omission=reject(()=>parsePayload(savePayload(missing)));
 const changed=structuredClone(S);groupMergerPlans(changed).find(p=>p.id===plan.id).succession.partOrderBuyerMoves[0].terms.quantity++;
 out.tamper=reject(()=>parsePayload(savePayload(changed)));
 S=parsePayload(savePayload(S));
 const view=id=>{VIEW_FIRM=id;PAGE='product';PRODUCT_VIEW='design';render();};
 view(target.id);out.ui=document.body.textContent.includes(id)&&document.body.textContent.includes('Buyer successor');
 if(mode==='cancel-prepaid'){
  const before=acc(f(target.id),'cash');partTradeAction('partOrderCancel',id);
  out.terminal=order().state==='CANCELLED'&&order().refund.paidAt!==null&&acc(f(target.id),'cash')===before+400000&&stock()===initial;
 }else{
  if(order().state==='ORDERED')dispatchPartOrder(S,order());
  while(ym(S.year,S.month)<order().arrivalDue)advance();
  acceptPartOrders(S);const e=S.partEconomy.tradeEvents.find(e=>e.orderId===id);
  if(!prepaid){while(ym(S.year,S.month)<e.due)advance();settlePartClaims(S);}
  out.terminal=order().state==='SETTLED'&&e.buyer===target.id&&e.amount===400000&&f(target.id).partOperations.inventoryLots.some(l=>l.lotId===order().lotId&&l.initialQty===2&&l.initialCost===400000);
 }
 out.closed=acc(f(target.id),'partSupplierAdvances')===0&&acc(f(rootId),'partCustomerAdvances')===0&&acc(f(rootId),'partReceivable')===0&&acc(f(target.id),'partPayable')===0;
 const snapshot=JSON.stringify(S);settlePartClaims(S);acceptPartOrders(S);
 out.persist=snapshot===JSON.stringify(S)&&!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return out;
}""", mode)
            assert all(v is True for v in result.values()),(mode,result)
            print("PASS BOM purchase order succession",mode,result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
