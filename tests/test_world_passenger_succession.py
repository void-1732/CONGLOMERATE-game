"""Real Chromium: legal transfer of booked rail trips and prepaid fares."""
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
 S=newWorldGame({country:'JP',name:'Rail prepayment succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;VIEW_FIRM=S.playerId;
 S.year=2000;S.month=1;S.monthCommitted=ym(2000,1)-1;applyWorldHistory(S);syncWorldIdentities(S);
 const root=company(S.playerId,S),make=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=make('Rail source'),target=make('Rail successor'),f=id=>company(id,S),deny=fn=>{try{fn();return false}catch{return true}},out={};
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const id of [source.id,target.id])executeMADeal(S,root.id,id,100,2.5);
 for(const id of [root.id,source.id,target.id]){const c=f(id);post(c,{cash:2000000000},{capital:2000000000},'試験用資本','financing',S);c.auto=false;c.delegate.mode='manual';c.rnd.budgetBase=0;for(const m of c.models)c.plans[m.id]=0;}
 const p=f(source.id).plants[0],q={...structuredClone(p),id:'P-RAIL-SUCCESSION-NGO',name:'名古屋拠点',siteId:'JP-NGO',siteCountry:'JP',assetTracked:0};
 f(source.id).plants.push(q);syncPlant(f(source.id));syncWorldIdentities(S);
 const close=async()=>{const month=S.monthCommitted;await runMonth();if(S.monthCommitted!==month+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 await close();
 const plan=startGroupMerger(S,root.id,source.id,target.id);
 for(let i=1;i<plan.duration;i++)await close();
 const book=n=>worldBookPassengerTrip(S,source.id,'RAIL-JP-TOK-NGO',p.id,q.id,n);
 const arrive=book(2),refund=book(1),historical=book(1),capacity=book(2);
 worldCancelPassengerTrip(S,source.id,historical.id);
 const ids=[arrive,refund,historical,capacity].map(t=>t.id),rows=()=>ids.map(id=>S.worldExpansion.passengerTrips.find(t=>t.id===id));
 const total=rows().filter(t=>t.status==='BOOKED').reduce((n,t)=>n+t.fare,0),original=JSON.stringify(rows().map(phase8PassengerTerms));
 const corrupt=structuredClone(S);corrupt.worldExpansion.passengerTrips.find(t=>t.id===arrive.id).fare++;
 out.preGuard=phase8PassengerMoves(corrupt,company(source.id,corrupt),company(target.id,corrupt))===null;
 processGroupMergers(S,[]);
 const done=groupMergerPlans(S).find(v=>v.id===plan.id);if(done.status!=='completed')throw Error('merge '+done.issue);
 out.transfer=acc(f(source.id),'worldTravelAdvance')===0&&acc(f(target.id),'worldTravelAdvance')===total&&done.succession.passengerMoves.length===3;
 out.terms=JSON.stringify(rows().map(phase8PassengerTerms))===original;
 out.history=phase8PassengerFirmAt(S,rows()[2],rows()[2].finishJournal)===source.id;
 out.newOwner=rows().filter(t=>t.status==='BOOKED').every(t=>phase8PassengerFirmAt(S,t)===target.id);
 const snapshot=JSON.stringify(S);out.oldDenied=deny(()=>worldCancelPassengerTrip(S,source.id,refund.id))&&snapshot===JSON.stringify(S);
 out.capacity=worldPassengerAvailability(S.worldExpansion,f(target.id),'RAIL-JP-TOK-NGO',ym(S.year,S.month),S)===1;
 const before=acc(f(target.id),'cash');worldCancelPassengerTrip(S,target.id,refund.id);
 out.refund=acc(f(target.id),'cash')===before+refund.fare&&acc(f(target.id),'worldTravelAdvance')===total-refund.fare;
 const bad=structuredClone(S),bp=groupMergerPlans(bad).find(v=>v.id===plan.id);
 bp.succession.passengerMoves.pop();
 for(const [id,j] of [[source.id,bp.succession.sourceJournal],[target.id,bp.succession.targetJournal]])company(id,bad).journals.find(x=>x.id===j).mergerPassengerTrips.pop();
 out.omittedDenied=deny(()=>parsePayload(savePayload(bad)));
 const changed=structuredClone(S);changed.worldExpansion.passengerTrips.find(t=>t.id===arrive.id).fromPlantId=q.id;
 out.tamper=deny(()=>parsePayload(savePayload(changed)));
 S=parsePayload(savePayload(S));out.restore=!check(S).length;
 await close();
 const [a,b,h,c]=rows();
 out.arrived=a.status==='ARRIVED'&&c.status==='ARRIVED'&&b.status==='REFUNDED'&&h.status==='REFUNDED'&&acc(f(target.id),'worldTravelAdvance')===0;
 out.journals=[a,b,c].every(t=>Number.isSafeInteger(t.finishJournal)&&f(target.id).journals.some(j=>j.id===t.finishJournal)&&!f(source.id).journals.some(j=>j.id===t.finishJournal));
 out.activity=worldServiceActivity(S,'PRD-S01').filter(t=>[a.id,c.id].includes(t.ref)).length===2&&worldServiceActivity(S,'PRD-S01').filter(t=>[a.id,c.id].includes(t.ref)).every(t=>t.customerId===target.id);
 out.clean=!check(S).length&&!consolidate(S).errors.length&&consolidate(S).cf.reconciled;
 const final=JSON.stringify(S);worldFinishPassengerTrips(S,[]);out.replay=final===JSON.stringify(S);
 return out;
}""")
        assert all(v is True for v in result.values()),result
        assert not errors,errors
        print("PASS rail trip prepaid fare succession, authority, capacity, refund, arrival, restore",result)
        browser.close()
if __name__=="__main__":
    main()
