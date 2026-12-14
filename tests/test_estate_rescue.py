"""Paid rescue of a distressed firm through the holdings page and a real close."""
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
        case = page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Sponsor'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateHoldings';
 const b=current(), f=S.firms.find(x=>x!==b&&x.country==='JP'&&x.owners.every(o=>o.id==='PUBLIC')&&x.plants.length);
 post(b,{cash:1000000000},{capital:1000000000},'検証資本','financing',S);
 post(f,{labor:acc(f,'cash')+100000},{wagesDue:acc(f,'cash')+100000},'未払賃金','operating',S);
 f.distress={stage:3,months:4};
 post(f,{labor:acc(f,'cash')-1000},{cash:acc(f,'cash')-1000},'賃金支払','operating',S);
 competitorEvolution(S,[]);
 processBankruptcyLiquidations(S,[]);
 const q=phase7RescueQuote(S,b.id,f.id);
 if(q.capital<=0||q.price<=0||f.plant.capacity!==0)throw Error('invalid quote');
 const blocked=structuredClone(S),poor=company(b.id,blocked);
 post(poor,{labor:acc(poor,'cash')},{cash:acc(poor,'cash')},'資金不足','operating',blocked);
 const before=JSON.stringify(blocked);
 let failed=false;
 try{phase7RescueEstate(blocked,b.id,f.id)}catch(e){failed=e.message.includes('自己資金')}
 if(!failed||before!==JSON.stringify(blocked))throw Error('failed rescue mutated input');
 render();
 return {id:f.id,total:q.total,price:q.price,cash:acc(b,'cash'),basis:acc(b,'investment'),plant:f.plants[0].id};
}""")
        page.locator(f'[data-action="estateRescue"][data-id="{case["id"]}"]').click(timeout=5000)
        result = page.evaluate("""async c=>{
 const f=company(c.id),b=company(S.playerId);
 const e=S.bankruptcyLiquidations.find(x=>x.firmId===c.id);
 if(!e.rescue){phase7RescueEstate(S,b.id,f.id);throw Error('rescue not executed')}
 if(!isDirectWhollyOwnedChild(b,f)||!isActiveCorporateFirm(f)||!f.plant.capacity||!f.staff.production||
    !f.plants.some(p=>p.id===c.plant)||acc(f,'wagesDue')||acc(b,'cash')!==c.cash-c.total||
    acc(b,'investment')!==c.basis+c.total||check(S).length)throw Error('transfer '+check(S));
 const bad=structuredClone(S);
 bad.bankruptcyLiquidations.find(x=>x.firmId===c.id).rescue.capital++;
 let rejected=false;
 try{parsePayload(savePayload(bad))}catch{rejected=true}
 if(!rejected)throw Error('forged rescue');
 S=parsePayload(savePayload(S));
 const n=S.monthCommitted;
 await runMonth();
 if(S.monthCommitted!==n+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 return [isActiveCorporateFirm(company(c.id)),controller(S,c.id),check(S)];
}""", case)
        assert result == [True, True, []], result
        mixed = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Mixed estate'}),buyer=company(s.playerId,s);
 const [f,a,b]=s.firms.filter(x=>x!==buyer&&x.country==='JP'&&x.owners.every(o=>o.id==='PUBLIC')&&x.plants.length);
 for(const x of [buyer,a,b])post(x,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);
 for(const x of [buyer,a,b])executeMADeal(s,x.id,f.id,10,2.5);
 f.distress={stage:3,months:4};
 post(f,{labor:acc(f,'cash')+100000},{wagesDue:acc(f,'cash')+100000},'未払賃金','operating',s);
 post(f,{labor:acc(f,'cash')-1000},{cash:acc(f,'cash')-1000},'賃金支払','operating',s);
 competitorEvolution(s,[]);
 const q=phase7RescueQuote(s,buyer.id,f.id);
 const bad=structuredClone(s);
 bad.equityLinks=bad.equityLinks.filter(l=>l.parentId!==b.id||l.childId!==f.id);
 const raw=JSON.stringify(bad);
 let blocked=false;
 try{phase7RescueEstate(bad,buyer.id,f.id)}catch(e){blocked=e.message.includes('取得原価')}
 if(!blocked||JSON.stringify(bad)!==raw)throw Error('late seller failure not atomic');
 const next=phase7RescueEstate(s,buyer.id,f.id);
 const restored=parsePayload(savePayload(next));
 const r=restored.bankruptcyLiquidations.find(e=>e.firmId===f.id).rescue;
 const cash=x=>acc(company(x.id,restored),'cash')-acc(x,'cash');
 if(!isDirectWhollyOwnedChild(company(buyer.id,restored),company(f.id,restored))||
   cash(buyer)!==-q.total||r.blocks.length!==3||r.blocks.reduce((n,x)=>n+x.shares,0)!==f.sharesOutstanding*.90||
   [a,b].some(seller=>cash(seller)!==q.offers.find(o=>o.sellerId===seller.id).amount)||
   check(restored).length||consolidate(restored).errors.length)throw Error('mixed consideration mismatch');
 r.blocks[1].shares++;
 try{parsePayload(savePayload(restored))}catch{return true}
 return false;
}""")
        assert mixed
        assert not errors, errors
        browser.close()
        print("PASS rescue purchase, working capital, debt discharge, hiring, audit, restore and close")


if __name__ == "__main__":
    main()
