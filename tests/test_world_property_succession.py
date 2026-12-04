"""Exact Chromium regression for open property-contract legal succession."""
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
        result=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Property succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
 const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const at=m=>{S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const advance=()=>at(ym(S.year,S.month)+1);at(ym(2000,1));
 const make=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const provider=make('Property provider'),client=make('Property client'),pn=make('Provider successor'),cn=make('Client successor');
 const firms=[provider,client,pn,cn];syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
 for(const id of [root,...firms].map(v=>v.id)){const f=company(id,S);post(f,{cash:10000000},{capital:10000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;for(const m of f.models)f.plans[m.id]=0;}
 const f=id=>company(id,S),deny=fn=>{try{fn();return false}catch{return true}},out={};
 const closeMonth=async()=>{const prev=S.monthCommitted;await runMonth();if(S.monthCommitted!==prev+1)throw Error('fixture close '+JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await closeMonth();
 const p1=startGroupMerger(S,root.id,provider.id,pn.id),p2=startGroupMerger(S,root.id,client.id,cn.id);
 const duration=Math.max(p1.duration,p2.duration);
 if(p1.duration!==p2.duration)throw Error('fixture durations differ');
 for(let i=1;i<duration;i++)await closeMonth();
 const plant=f(provider.id).plants[0];if(worldPropertyCapacity(S,f(provider.id),plant)<worldPropertyDays(ym(S.year,S.month))+3)throw Error('capacity fixture');
 const offer=(product,q=1,price=100)=>worldOfferPropertyService(S,client.id,provider.id,plant.id,product,q,price);
 const accepted=offer('PRD-S12'),pending=offer('PRD-S14',2),cancelled=offer('PRD-S14'),historical=offer('PRD-S14'),unpaid=offer('PRD-S14',1,Number.MAX_SAFE_INTEGER);
 worldActOnPropertyService(S,provider.id,accepted.id,'accept');
 worldActOnPropertyService(S,provider.id,unpaid.id,'accept');
 worldActOnPropertyService(S,client.id,historical.id,'cancel');
 const ids=[accepted,pending,cancelled,historical,unpaid].map(t=>t.id);
 const rows=()=>ids.map(id=>S.worldExpansion.propertyContracts.find(t=>t.id===id));
 out.selfGuard=phase8PropertyMoves(S,f(provider.id),f(client.id))===null&&phase8PropertyMoves(S,f(client.id),f(provider.id))===null;
 const tampered=structuredClone(S);tampered.worldExpansion.propertyContracts[0].quantity=0;
 out.preGuard=phase8PropertyMoves(tampered,company(provider.id,tampered),company(pn.id,tampered))===null;
 // Explicit pre-merger funding: 20 million JPY in minor units, sufficient for
 // wages and the service charges; avoid relying on pre-close seed balances.
 post(f(client.id),{cash:2000000000},{capital:2000000000},'試験用決済資本','financing',S);
 const cashBefore=acc(f(client.id),'cash')+acc(f(cn.id),'cash');
 const old=JSON.stringify(rows().map(t=>[t.clientId,t.providerId,t.plantId,t.quantity,t.unitFee,t.accepted]));
 processGroupMergers(S,[]);
 const done=[p1,p2].map(p=>groupMergerPlans(S).find(q=>q.id===p.id));
 if(done.some(p=>p.status!=='completed'))throw Error('merge '+JSON.stringify(done.map(p=>p.issue)));
 out.cashSuccession=acc(f(cn.id),'cash')===cashBefore&&acc(f(client.id),'cash')===0&&phase7AvailableCash(S,f(cn.id))>100000000;
 out.moves=done.every(p=>p.succession.propertyMoves.length===4&&!p.succession.propertyMoves.some(m=>m.id===historical.id));
 out.termSnapshots=done.every(p=>p.succession.propertyMoves.every(m=>m.terms?.quantity===rows().find(t=>t.id===m.id).quantity&&m.terms?.unitFee===rows().find(t=>t.id===m.id).unitFee&&m.terms.accepted===(m.id===accepted.id||m.id===unpaid.id?rows().find(t=>t.id===m.id).accepted:null)));
 out.terms=JSON.stringify(rows().map(t=>[t.clientId,t.providerId,t.plantId,t.quantity,t.unitFee,t.accepted]))===old;
 out.parties=rows().filter(t=>t.status!=='CANCELLED').every(t=>phase8PropertyPartyAt(S,t,'provider')===pn.id&&phase8PropertyPartyAt(S,t,'client')===cn.id);
 out.historical=phase8PropertyPartyAt(S,rows()[3],'provider',rows()[3].terminalSequence)===provider.id;
 const snapshot=JSON.stringify(S);
 out.oldDenied=deny(()=>worldActOnPropertyService(S,provider.id,pending.id,'accept'))&&deny(()=>worldActOnPropertyService(S,client.id,cancelled.id,'cancel'))&&snapshot===JSON.stringify(S);
 worldActOnPropertyService(S,pn.id,pending.id,'accept');
 worldActOnPropertyService(S,cn.id,cancelled.id,'cancel');
 out.authority=rows()[0].acceptedBy===provider.id&&rows()[1].acceptedBy===pn.id&&rows()[2].cancelledBy===cn.id&&rows()[3].cancelledBy===client.id;
 const badTerms=structuredClone(S);badTerms.worldExpansion.propertyContracts.find(t=>t.id===pending.id).unitFee++;
 out.changedTermsDenied=deny(()=>parsePayload(savePayload(badTerms)));
 const badActor=structuredClone(S);badActor.worldExpansion.propertyContracts.find(t=>t.id===pending.id).acceptedBy=provider.id;
 out.changedActorDenied=deny(()=>parsePayload(savePayload(badActor)));
 const bad=structuredClone(S),plan=groupMergerPlans(bad).find(p=>p.id===p1.id);
 plan.succession.propertyMoves.pop();
 for(const [id,seq] of [[provider.id,plan.succession.sourceJournal],[pn.id,plan.succession.targetJournal]])company(id,bad).journals.find(j=>j.id===seq).mergerPropertyContracts.pop();
 out.missingDenied=deny(()=>parsePayload(savePayload(bad)));
 const corrupt=structuredClone(S);corrupt.worldExpansion.propertyContracts.find(t=>t.id===cancelled.id).terminalSequence=1;
 out.badTerminal=deny(()=>parsePayload(savePayload(corrupt)));
 S=parsePayload(savePayload(S));out.roundtrip=!check(S).length&&!consolidate(S).errors.length;
 const before={capacity:worldPropertyCapacity(S,f(pn.id),f(pn.id).plants.find(p=>p.id===plant.id)),staff:f(pn.id).staff.sales,cash:phase7AvailableCash(S,f(cn.id)),month:S.monthCommitted,cf:consolidate(S).cf};
 const month=S.monthCommitted;await runMonth();
 if(S.monthCommitted!==month+1)throw Error('close '+JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const [a,b,c,h,u]=rows();
 out.settle=a.status==='FULFILLED'&&b.status==='FULFILLED'&&c.status==='CANCELLED'&&h.status==='CANCELLED'&&u.status==='UNFULFILLED';
 out.journals=[a,b].every(t=>Number.isSafeInteger(t.journal)&&t.amount===t.quantity*t.unitFee&&f(cn.id).journals.some(j=>j.id===t.journal)&&f(pn.id).journals.some(j=>j.id===t.journal+1)&&!f(client.id).journals.some(j=>j.id===t.journal));
 out.nonPhysical=[a,b].every(t=>S.firms.every(f=>!f.stock[t.productId]&&!f.goods[t.productId]));
 const pairs=worldPropertyCashPairs(S).filter(t=>[a.journal,b.journal].includes(t.toJournal));
 out.cashPairs=pairs.length===2&&pairs.every(t=>t.seller===pn.id&&t.buyer===cn.id)&&pairs.reduce((sum,t)=>sum+t.fee,0)===300;
 out.clean=!check(S).length&&!consolidate(S).errors.length&&consolidate(S).cf.reconciled;
 const final=JSON.stringify(S);worldSettlePropertyServices(S,[]);out.replay=final===JSON.stringify(S);
 const recurring=worldOfferPropertyService(S,cn.id,pn.id,plant.id,'PRD-S12',1,100,3);
 worldActOnPropertyService(S,pn.id,recurring.id,'accept');
 const lease=()=>S.worldExpansion.propertyContracts.find(t=>t.id===recurring.id);
 await closeMonth();
 out.firstLeasePeriod=lease().status==='ACCEPTED'&&lease().periods.length===1&&lease().periods[0].amount===100;
 await closeMonth();
 const bill=worldServiceActivity(S,'PRD-S12').filter(t=>t.contractId===recurring.id);
 out.secondLeasePeriod=lease().periods.length===2&&bill.length===2&&bill[1].month===bill[0].month+1;
 const alteredLease=structuredClone(S);
 alteredLease.worldExpansion.propertyContracts.find(t=>t.id===recurring.id).leaseMonths=4;
 out.changedLeaseTermsDenied=deny(()=>parsePayload(savePayload(alteredLease)));
 worldActOnPropertyService(S,cn.id,recurring.id,'cancel');
 await closeMonth();
 out.cancelledLease=lease().status==='CANCELLED'&&lease().periods.length===2
  &&worldPropertyCashPairs(S).filter(t=>lease().periods.some(p=>p.journal===t.toJournal)).length===2;
 out.leaseRestore=!check(parsePayload(savePayload(S))).length&&consolidate(S).cf.reconciled;
 out.diagnostic={before,after:{rows:rows().map(t=>({status:t.status,journal:t.journal,amount:t.amount,month:t.month})),staff:f(pn.id).staff.sales,plant:f(pn.id).plants.find(p=>p.id===plant.id),cash:phase7AvailableCash(S,f(cn.id)),errors:check(S),consoErrors:consolidate(S).errors,cf:consolidate(S).cf,events:S.lastReport?.events}};
 return out;
}""")
        print('DIAGNOSTIC',result.pop('diagnostic'),flush=True)
        assert all(v is True for v in result.values()),result
        print("PASS property contract legal succession, original terms, denied old actors/self-deals/tampering, settlement and restore",result)
        assert not errors,errors
        browser.close()

if __name__=="__main__":
    main()
