"""SPEC-112. Paid market position, hostile tender, settlement and audit."""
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
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        page.set_default_timeout(6000)
        initial = page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Public tender'});
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='ma';
 const b=current(),t=S.firms.find(f=>f!==b&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
 post(b,{cash:5000000000},{capital:5000000000},'検証用資本','financing',S);
 MA_VIEW.target=t.id;render();
 return {cash:acc(b,'cash'),basis:acc(b,'investment'),targetCash:acc(t,'cash'),id:t.id};
}""")
        assert page.locator("#tenderMax").count() == 0
        page.locator("#maPercent").fill("10")
        page.locator("#maMultiplier").fill("250")
        page.locator('[data-action="maBuy"]').click()
        data = page.evaluate("""id=>{
 const b=current(),t=company(id),initial=acc(b,'cash'),market=S.equityLinks.at(-1),n=t.sharesOutstanding;
 if(market.shareQuantity!==n/10||controller(S,id))throw Error('market');
 const {minimum,available}=phase7TenderBounds(S,b,t);
 if(minimum!==n*.6||available!==n*.9)throw Error('bounds');
 const expectFailure=(fn,pattern)=>{try{fn()}catch(e){if(pattern.test(e.message))return;throw e}throw Error('expected rejection')};
 const noCash=structuredClone(S),poor=company(b.id,noCash);
 post(poor,{otherExpense:initial},{cash:initial},'資金不足','operating',noCash);
 expectFailure(()=>phase7ProposeTender(noCash,b.id,id,minimum,2.5),/自己資金/);
 const under=structuredClone(S);
 const denied=phase7ProposeTender(under,b.id,id,minimum,.75);
 expectFailure(()=>phase7SettleMA(under,b.id,denied.id),/下限/);
 if(phase7ReservedCash(under,b.id)||acc(company(b.id,under),'cash')!==initial||company(id,under).owners.find(x=>x.id===b.id).econ!==.1)throw Error('failed tender unwound market');
 const partial=structuredClone(S),target=company(id,partial);
 const small=target.shareBlocks.filter(h=>h.holding>0).sort((x,y)=>x.holding-y.holding)[0];
 for(const h of target.shareBlocks)h.reserve=h===small?1.5:1;
 const open=phase7ProposeTender(partial,b.id,id,available,1.2);
 const deal=phase7SettleMA(partial,b.id,open.id);
 if(!deal.control||deal.priceBase>=open.totalBase||phase7ReservedCash(partial,b.id)||
  !target.owners.some(o=>o.id==='PUBLIC')||check(parsePayload(savePayload(partial))).length)throw Error('partial tender');
 return {minimum,available,market:market.considerationLocal,cash:initial};
}""", initial["id"])
        assert initial["cash"] - data["cash"] == data["market"]
        page.locator("#tenderFactor").fill("250")
        page.locator('[data-world-tender="quote"]').click()
        assert "応募見込" in page.locator("#tenderResult").inner_text()
        page.locator('[data-world-tender="offer"]').click()
        reserve = page.evaluate("""()=>{
 const r=S.worldExpansion.maReservations.at(-1);
 if(!r?.tender||phase7ReservedCash(S,current().id)!==r.amountLocal)throw Error('reservation');
 const bad=structuredClone(S);bad.worldExpansion.maReservations[0].tender.reference++;
 let rejected=false;
 try{parsePayload(savePayload(bad))}catch{rejected=true}
 if(!rejected)throw Error('reservation tamper');
 const stale=structuredClone(S);
 executeCapitalIssuance(stale,r.targetId,10,1,'bank','ai');
 try{phase7SettleMA(stale,r.buyerId,r.id);throw Error('stale reservation')}catch(e){if(!e.message.includes('株数'))throw e}
 S=parsePayload(savePayload(S));render();
 return r.amountLocal;
}""")
        page.locator('[data-phase7-ma-reserve="settle"]').click()
        result = page.evaluate("""c=>{
 const b=current(),t=company(c.id),l=S.equityLinks.at(-1),deal=S.maDeals[0];
 if(deal.kind!=='public-tender'||!deal.control||!controller(S,c.id)||l.shareQuantity!==c.minimum||
  l.tender.subscriptions.filter(a=>a.accepted>0).length<2||l.tender.subscriptions.some(a=>a.accepted>=a.offered)||
  acc(b,'investment')-c.basis!==c.cash-acc(b,'cash')||acc(t,'cash')!==c.targetCash||
  S.worldExpansion.maReservations.length||!S.maPlans.some(p=>p.target===t.id&&p.buyer===b.id))throw Error('postings or control');
 const copy=parsePayload(savePayload(S));
 const bad=structuredClone(copy);bad.equityLinks.at(-1).tender.subscriptions[0].accepted++;
 let rejected=false;try{parsePayload(savePayload(bad))}catch{rejected=true}
 if(!rejected||check(copy).length||consolidate(copy).errors.length)throw Error('audit');
 return acc(b,'cash');
}""", {**initial, "minimum": data["minimum"]})
        assert result == data["cash"] - reserve
        assert not errors, errors
        browser.close()
        print("PASS hostile public tender, paid market lot, reserve, pro-rata control, rejection, partial uptake, save")


if __name__ == "__main__":
    main()
