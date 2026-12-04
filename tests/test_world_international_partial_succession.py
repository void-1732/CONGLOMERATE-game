"""Chromium: simultaneous succession of accepted unpaid international debt and residual cargo."""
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
        for kind in ["delivery","midpay","cancel","bank-delivery","bank-midpay","bank-cancel","bank-cancel-net"]:
            result=page.evaluate("""kind=>{
 S=newWorldGame({country:'UK',name:'International partial succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
 const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const at=m=>{S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const bankCase=kind.startsWith('bank-'),netCase=kind==='bank-cancel-net',cancel=kind.includes('cancel'),midpay=kind.endsWith('midpay'),delivery=kind.endsWith('delivery');
 const advance=()=>at(ym(S.year,S.month)+1);at(ym(bankCase?1913:2000,1));
 const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
 const origin=bankCase?'NZ':'FR',seller=make('Exporter',origin),buyer=make('Importer','UK'),sn=make('Exporter successor',origin),bn=make('Importer successor','UK');
 const firms=[seller,buyer,sn,bn];syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
 for(const f of [root,...firms]){const c=localFromBase(10000000,f.country,S);post(f,{cash:c},{capital:c},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
 seller.plants[0].siteId=bankCase?'NZ-WLG':'FR-PAR';seller.plants[0].siteCountry=origin;buyer.plants[0].siteId='UK-LON';buyer.plants[0].siteCountry='UK';syncWorldIdentities(S);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用調達','operating',S);const old=f.stock[id]??{q:0,v:0};f.stock[id]={q:old.q+q,v:old.v+v};};
 if(bankCase){put(seller,'PRD-E18',1,2400);put(seller,'PRD-R04',100,1200);put(seller,'PRD-R21',20,1003);put(buyer,'PRD-E20',1,700);put(buyer,'PRD-E21',1,900);}
 else{put(seller,'PRD-E15',1,2500);put(seller,'PRD-M16',100,1200);put(seller,'PRD-R19',20,1003);put(buyer,'PRD-E20',1,200);}
 const profile=bankCase?'NZ-UK-WELLINGTON-WOOL':'FR-UK-CHANNEL-1994',r=worldInternationalRegisterRoute(S,seller.id,profile),h=worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile);
 const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:r.id,warehouseId:h.id,productId:bankCase?'PRD-R21':'PRD-R19',quantity:8,cargoLitres:8,unitPriceSeller:101,maxPaymentBuyer:100000000,paymentDays:90,orderDay:15});
 worldInternationalActOrder(S,seller.id,o.id,'approve');advance();worldInternationalResolveOrders(S);
 const cargo=()=>S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id),f=id=>company(id,S);
 let t=cargo();if(!t||t.quantity!==8)throw Error('cargo '+o.result);
 at(t.dueAt);const out={},deny=fn=>{try{fn();return false}catch{return true}},clean=()=>!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 worldInternationalAcceptShipment(S,buyer.id,t.id,3);
 const first=worldInternationalCargoPortion(t,0,3),rest=worldInternationalRemainingCargo(t),row=JSON.stringify(t.acceptances[0]),due=t.credit.dueDate;
 if(bankCase){at(Math.max(ym(S.year,S.month),t.credit.dueMonth));worldInternationalSettleCredit(S);out.escrowSent=t.credit.remittance.sentAt!==null&&acc(buyer,'worldBankRemittance')===t.prepaidBuyer;}
 out.initial=!worldInternationalAdvanceFunded(t)&&clean();
 const es={worldShipmentStock:rest.bookCost,worldInternationalReceivable:first.prepaidSeller},eb={worldInternationalPayable:-first.prepaidBuyer,...(first.dutyBuyer?{worldInternationalDutyPayable:-first.dutyBuyer}:{}),...(bankCase?{worldBankRemittance:t.prepaidBuyer}:{})};
 const exact=(a,b)=>Object.keys(a).length===Object.keys(b).length&&Object.entries(b).every(([k,v])=>a[k]===v);
 out.proposal=exact(phase8InternationalCargoMoves(S,seller,sn).find(x=>x.id===t.id).accounts,es)&&exact(phase8InternationalCargoMoves(S,buyer,bn).find(x=>x.id===t.id).accounts,eb);
 const altered=structuredClone(S);altered.worldExpansion.internationalShipments[0].acceptances[0].sellerJournal++;
 const snap=JSON.stringify(altered);
 out.preGuard=phase8InternationalCargoMoves(altered,company(seller.id,altered),company(sn.id,altered))===null&&deny(()=>startGroupMerger(altered,root.id,seller.id,sn.id))&&snap===JSON.stringify(altered);
 const plans=[startGroupMerger(S,root.id,seller.id,sn.id),startGroupMerger(S,root.id,buyer.id,bn.id)];
 for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
 const done=plans.map(p=>groupMergerPlans(S).find(q=>q.id===p.id));
 if(done.some(p=>p.status!=='completed'))throw Error('merge '+JSON.stringify(done.map(p=>p.issue)));
 t=cargo();out.moved=Object.entries(es).every(([k,v])=>acc(f(sn.id),k)===v&&!acc(f(seller.id),k))&&Object.entries(eb).every(([k,v])=>acc(f(bn.id),k)===v&&!acc(f(buyer.id),k))
  &&f(bn.id).stock[t.productId].q===3&&worldInternationalWarehouseReservations(S.worldExpansion,h.id)===rest.loadKg&&clean();
 out.history=JSON.stringify(t.acceptances[0])===row&&phase8InternationalCargoPartyAt(S,t,'seller',t.acceptances[0].sellerJournal)===seller.id&&phase8InternationalCargoPartyAt(S,t,'buyer',t.acceptances[0].buyerJournal)===buyer.id;
 const bad=structuredClone(S),p=groupMergerPlans(bad).find(q=>q.id===done[0].id),j=company(sn.id,bad).journals.find(j=>j.id===p.succession.targetJournal);
 p.succession.internationalCargoMoves[0].accounts.worldInternationalReceivable++;j.mergerInternationalCargo[0].accounts.worldInternationalReceivable++;
 out.tamper=deny(()=>parsePayload(savePayload(bad)));
 S=parsePayload(savePayload(S));t=cargo();const before=JSON.stringify(S);out.oldRefused=deny(()=>worldInternationalAcceptShipment(S,buyer.id,t.id,1))&&before===JSON.stringify(S);
 if(delivery)worldInternationalReceiveShipments(S);
 if(cancel){while(ym(S.year,S.month)<=t.dueAt)advance();worldInternationalRefundShipment(S,t.id);}
 while(ym(S.year,S.month)<Math.max(t.credit.dueMonth,bankCase?t.credit.remittance.sentAt+1:0))advance();
 if(netCase){const b=f(bn.id),money=acc(b,'cash');if(money)post(b,{otherExpense:money},{cash:money},'検証用資金不足','operating',S);}
 const cashB=acc(f(bn.id),'cash'),cashS=acc(f(sn.id),'cash');worldInternationalSettleCredit(S);
 const paid=cancel?first:t,pair=worldInternationalCashPairs(S).at(-1);
 const debit=paid.totalBuyer-(bankCase?t.prepaidBuyer:0);
 out.payment=acc(f(bn.id),'cash')===cashB-debit&&acc(f(sn.id),'cash')===cashS+paid.prepaidSeller&&(bankCase?!acc(f(bn.id),'worldBankRemittance'):pair.seller===sn.id&&pair.buyer===bn.id)&&t.credit.dueDate===due&&clean();
 if(midpay){out.advance=acc(f(bn.id),'worldSupplierAdvances')===rest.prepaidBuyer&&acc(f(sn.id),'worldCustomerAdvances')===-rest.prepaidSeller;worldInternationalReceiveShipments(S);}
 out.terminal=t.status===(cancel?'REFUNDED':'DELIVERED')&&f(bn.id).stock[t.productId].q===(cancel?3:8)&&!worldInternationalShipmentOutstanding(t)&&!acc(f(sn.id),'worldShipmentStock')&&!acc(f(bn.id),'worldSupplierAdvances')&&!acc(f(sn.id),'worldInternationalReceivable')&&!acc(f(bn.id),'worldInternationalPayable')&&!acc(f(bn.id),'worldInternationalDutyPayable')&&clean();
 const final=JSON.stringify(S);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);out.replay=JSON.stringify(S)===final;
 return out;
}""",kind)
            assert all(v is True for v in result.values()),(kind,result)
            print("PASS international unpaid partial succession",kind,result)
        assert not errors,errors
        browser.close()

if __name__=="__main__":
    main()
