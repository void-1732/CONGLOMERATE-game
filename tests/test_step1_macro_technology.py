"""SPEC-085/087: owned technology and product-local retail ceiling; isolated physical-stock fixture."""
from pathlib import Path
import os, shutil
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
        result=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',era:2020,name:'Phone demand'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
 const A='PRD-C28',B='PRD-C29',tech=WORLD_SUPPLEMENTAL_BY_ID.get(B).tech,market=WORLD_MARKET_BY_ID.get('MKT-14');
 const q=(s,id,code='JP',m=market)=>worldPhase3ConsumerQuoteForEngine(s,m,id,code);
 const f=company(S.playerId,S),out={};
 const eligible=S.firms.filter(g=>g.country==='JP'&&isActiveCorporateFirm(g)&&['auto','manufacturing'].includes(g.industry)&&g.plants.some(p=>['assembly','integrated'].includes(p.kind)&&worldDomesticSiteActive(p,p.siteId)));
 if(!eligible.includes(f))throw Error('player manufacturing fixture unavailable');
 for(const g of eligible){g.research.tree.done=g.research.tree.done.filter(t=>t!==tech);g.researchRights=g.researchRights.filter(t=>t!==tech);}
 const before=q(S,A),old=q(S,B);
 f.research.tree.done.push(tech);
 out.researchAlone=q(S,B).technologyTrend.adopters===old.technologyTrend.adopters;
 f.researchRights.push(tech);
 const after=q(S,A),smart=q(S,B);
 out.adoption=smart.technologyTrend.adopters===old.technologyTrend.adopters+1&&after.nationalQuantity<before.nationalQuantity&&smart.nationalQuantity>old.nationalQuantity;
 out.independent=[after,smart].every(v=>v.nationalQuantity===Math.round(v.baseNationalQuantity*v.technologyTrend.demandFactorBps/10000)&&v.cities.reduce((n,c)=>n+c.quantity,0)===v.nationalQuantity);
 const paused=structuredClone(S),pf=company(paused.playerId,paused);
 for(const p of pf.plants)p.paused=true;
 out.paused=q(paused,B).technologyTrend.adopters===old.technologyTrend.adopters&&q(paused,B).technologyTrend.manufacturers===smart.technologyTrend.manufacturers-1;
 const early=structuredClone(S);early.year=1900;
 out.era=!q(early,B).available&&!q(early,B).technologyTrend;
 // Fixtures explicitly seed real inventory and balanced accounting, then use
 // the unmocked controlled-company retail policy, consumption and journal path.
 S.world.JP.pop=1;
 for(const g of S.firms)if(g!==f)g.auto=false;
 f.staff.sales=100000;
 const loc=worldRetailOperatingSites(S,f)[0];if(!loc)throw Error('retail site unavailable');
 const demand=(s,id)=>q(s,id).cities.find(c=>c.cityId===loc.cityId);
 const a=demand(S,A),b=demand(S,B);
 if(!(a.quantity>1&&b.quantity>1&&a.quantity+b.quantity<100000))throw Error('invalid bounded demand fixture '+JSON.stringify([a,b]));
 const seed=(s,id,n)=>{const g=company(s.playerId,s),st=g.stock[id]??={q:0,v:0};st.q+=n;st.v+=n;worldCreditSiteStock(st,loc.siteId,n,n);post(g,{materials:n},{cash:n},'Test physical stock '+id,'operating',s);};
 const run=(n)=>{const s=structuredClone(S),g=company(s.playerId,s);if(n)seed(s,A,n);seed(s,B,b.quantity+2);
 worldSaveRetailPolicy(s,g,loc.siteId,A,a.quantity+2,1);
 worldSaveRetailPolicy(s,g,loc.siteId,B,b.quantity+2,1);
 worldSettleNpcRetailSales(s,[]);worldValidateCatalogRetail(s);return s;};
 const empty=run(0),full=run(a.quantity+2);
 const rows=(s,id)=>s.worldExpansion.catalogRetailReceipts.filter(t=>t.firmId===f.id&&t.productId===id);
 const sum=(s,id)=>rows(s,id).reduce((n,t)=>n+t.quantity,0);
 out.stockout=sum(empty,A)===0&&sum(full,A)===a.quantity&&sum(empty,B)===b.quantity&&sum(full,B)===b.quantity;
 out.stockRetained=company(empty.playerId,empty).stock[B].q>=2;
 const replay=structuredClone(S),rf=company(replay.playerId,replay);
 seed(replay,B,b.quantity+2);worldSaveRetailPolicy(replay,rf,loc.siteId,B,1,1);worldSettleNpcRetailSales(replay,[]);
 const first=rows(replay,B)[0];if(!first)throw Error('initial retail receipt missing');
 replay.world.JP.wealth*=2;
 const changed=demand(replay,B);
 worldSaveRetailPolicy(replay,rf,loc.siteId,B,b.quantity+2,1);worldSettleNpcRetailSales(replay,[]);worldValidateCatalogRetail(replay);
 out.requote=changed.quantity!==b.quantity&&sum(replay,B)===b.quantity&&rows(replay,B).length===2&&rows(replay,B).every(t=>t.marketDemand===first.marketDemand&&t.referencePrice===first.referencePrice);
 const count=rows(replay,B).length;worldSettleNpcRetailSales(replay,[]);worldValidateCatalogRetail(replay);
 out.replay=rows(replay,B).length===count;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro technology and retail isolation",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
