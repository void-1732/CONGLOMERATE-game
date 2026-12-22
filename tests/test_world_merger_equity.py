"""SPEC-118/129/137. Real sibling consideration, minority basis and treasury."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
            args=["--no-sandbox"],
        )
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        ids = page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Parent'});
 const p=company(S.playerId,S);
 const firm=(name,industry='service')=>initFirm(S,{name,country:'JP',industry,seedBase:2000000});
 const t=firm('Transferor'),b=firm('Survivor'),h=firm('Outside investor','trade');
 for(const [f,amount] of [[p,5000000000],[b,1000000000],[t,180000000],[h,1000000000]])
  post(f,{cash:amount},{capital:amount},'試験用資本','financing',S);
 syncWorldIdentities(S);ensureMAState(S);
 executeShareBuybackV0271(S,b.id,5,1.5);
 executeMADeal(S,t.id,b.id,1,2.5,'ai');
 executeMADeal(S,h.id,t.id,5,2.5,'ai');
 executeMADeal(S,h.id,t.id,5,2.5,'ai');
 executeMADeal(S,p.id,t.id,70,2.5);
 executeMADeal(S,p.id,b.id,99,2.5);
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateMerger';render();
 const q=phase8MinorityExchangeQuote(S,b,t,p);
 return {p:p.id,b:b.id,t:t.id,h:h.id,shares:q.newShares};
}""")
        button = page.locator(
            f'[data-action="mergeSiblingExchange"][data-source="{ids["t"]}"][data-issuer="{ids["b"]}"]'
        )
        assert button.count() == 1
        assert int(button.get_attribute("data-shares")) == ids["shares"]
        button.click()
        result = page.evaluate("""({p,b,t,h})=>{
 const state=parsePayload(savePayload(S)),plan=state.groupMergerPlans.find(x=>x.fromId===t);
 if(!plan?.exchange)throw Error('Missing minority exchange');
 const q=plan.exchange,preTreasury=company(b,state).treasuryCostLocal,investment=acc(company(t,state),'investment');
 const snapshot=s=>JSON.stringify([s.equityLinks,...[p,b,t,h].map(id=>{
  const f=company(id,s);return [f.shareRegistry,f.ledger,f.journals,f.plants]
 })]);
 const advance=s=>{for(let i=0;i<plan.duration;i++){
  const m=ym(s.year,s.month)+1;s.year=Math.floor(m/12);s.month=m%12+1;s.monthCommitted=m-1;
  applyWorldHistory(s);processGroupMergers(s,[]);
 }};
 const reject=(s,mutate)=>{
  const x=structuredClone(s),a=x.groupMergerPlans.find(z=>z.id===plan.id);
  mutate(x,a);try{parsePayload(savePayload(x));return false}catch{return true}
 };
 const blocked=structuredClone(state);
 company(t,blocked).shareBlocks.find(x=>x.holding>0).reserve=2.6;
 const frozen=snapshot(blocked);advance(blocked);
 const held=blocked.groupMergerPlans.find(x=>x.id===plan.id);
 const completed=structuredClone(state);advance(completed);
 const done=completed.groupMergerPlans.find(x=>x.id===plan.id);
 if(done.status!=='completed')throw Error(done.issue);
 const nb=company(b,completed),nt=company(t,completed),nh=company(h,completed),r=done.exchangeReceipt;
 const stock=nb.shareRegistry,transfer=done.succession.treasuryMove,corp=q.corporateAllocations[0];
 const checkClean=s=>!check(s).length&&!consolidate(s,p).errors.length;
 const cash=s=>[p,b,t,h].reduce((sum,id)=>sum+acc(company(id,s),'cash'),0);
 const rollover=structuredClone(completed);
 for(const id of [b,h]){
  const f=company(id,rollover),old=f.journals.splice(0);
  phase7ArchiveFunding(rollover,f,old);
  post(f,{cash:1},{capital:1},'後続仕訳','financing',rollover);
 }
 const journal=company(b,rollover).phase7FundingArchive.pmiJournals;
 return {
  terms:q.issuerId===b&&q.minorityShares===300000&&corp.id===h&&corp.oldShares===100000&&q.corporateBasis[0].lots.length===2,
  refusal:held.status==='blocked'&&snapshot(blocked)===frozen,
  assets:nt.reorgStatus==='integrated'&&nt.integrationInto===b&&nt.plants.length===0,
  issuer:stock.issued===q.postShares&&controller(completed,b,p)&&stock.owners.find(o=>o.id===h).count===corp.newShares,
  publicLots:q.allocations.every(a=>stock.external.find(o=>o.id===a.id).count===a.newShares),
  treasury:stock.treasury===59500&&stock.owners.reduce((n,o)=>n+o.votes,0)===stock.issued-59500&&
   transfer.quantity===9500&&transfer.cost===investment&&nb.treasuryCostLocal===preTreasury+investment,
  investments:acc(nb,'investment')===r.considerationLocal&&acc(nh,'investment')===acc(company(h,state),'investment'),
  lot:completed.equityLinks.some(l=>l.parentId===b&&l.childId===t&&l.shareQuantity===300000&&l.buyerJournal===r.journal),
  journal:nb.journals.some(j=>j.id===r.journal&&j.amount===r.considerationLocal)&&cash(completed)===cash(state),
  restore:checkClean(parsePayload(savePayload(completed))),
  issuerTamper:reject(state,(x,a)=>a.exchange.issuerId=p),
  sourceTamper:reject(completed,(x,a)=>a.exchangeReceipt.corporateReceipts[0].newShares++),
  treasuryTamper:reject(completed,(x,a)=>a.succession.treasuryMove.quantity++),
  journalTamper:reject(completed,x=>company(b,x).journals.find(j=>j.id===r.journal).amount++),
  archive:journal[transfer.journal]?.mergerTreasury?.quantity===9500&&journal[r.journal]?.amount===r.considerationLocal
 };
}""", ids)
        assert all(result.values()), result
        assert not errors, errors
        browser.close()
        print("PASS sibling exchange, non-voting treasury, corporate lots and rollback", len(result))


if __name__ == "__main__":
    main()
