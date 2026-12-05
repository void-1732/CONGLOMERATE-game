"""Targeted customs fiscal actuals using cargo cash journals."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),args=["--no-sandbox"])
        page=browser.new_page(offline=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        for kind in ["unpaid-mixed","prepaid-refund"]:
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

 
 const unpaid=kind.startsWith('unpaid-'),duty=t.dutyBuyer;
 if(duty<=0)throw Error('positive duty fixture required');
 const macro=()=>worldMacroInputs(S).UK;
 const buyerJournal=()=>f(buyer.id).journals;
 const fx=j=>j.fxAtPost??worldReferenceFx('UK',S);
 const value=(n,j)=>Math.round(n*fx(j));
 const dispatch=buyerJournal().find(j=>j.id===t.journals.dispatch+2);
 out.dispatch=macro().customsPaid===(unpaid?0:value(duty,dispatch))&&macro().customsReturned===0;
 while(ym(S.year,S.month)<t.dueAt)advance();
 const lot=worldInternationalCargoPortion(t,0,3),rest=worldInternationalCargoPortion(t,3,t.quantity);
 accept(3);
 out.receipt=macro().customsPaid===0&&macro().customsReturned===0;
 if(unpaid){
  while(ym(S.year,S.month)<t.credit.dueMonth)advance();
  worldInternationalSettleCredit(S);
  const j=buyerJournal().find(j=>j.id===t.credit.journal);
  out.settled=macro().customsPaid===value(duty,j)&&macro().customsReturned===0;
 }else{
  while(ym(S.year,S.month)<=t.dueAt)advance();
  worldInternationalRefundShipment(S,id);
  out.refund=macro().customsPaid===0&&macro().customsReturned===0&&rest.dutyBuyer>0;
 }
 const input=worldMacroInputs(S),copy=structuredClone(S);worldRecordMacroHistory(copy,input);copy.monthCommitted=ym(copy.year,copy.month);
 const frame=copy.worldExpansion.macroHistory.frames.at(-1),row=frame.fiscal.find(r=>r[0]==='UK');
 out.history=worldValidateMacroHistory(copy)&&row[5]===input.UK.customsPaid&&row[6]===input.UK.customsReturned&&row[4]===row[1]+row[5]-row[6]-row[2]-row[3];
 out.panel=worldMacroHistoryPanel(copy,'UK').includes('関税納付');
 const bad=structuredClone(copy);bad.worldExpansion.macroHistory.frames.at(-1).fiscal.find(r=>r[0]==='UK')[5]++;
 out.tamper=reject(()=>worldValidateMacroHistory(bad));
 for(const r of frame.fiscal){r[4]=r[1]-r[2]-r[3];r.length=5;}
 out.legacy=worldValidateMacroHistory(copy);
 out.clean=clean();
 return out;
}""",kind)
            assert all(result.values()),(kind,result)
            print("PASS macro customs fiscal",kind,result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
