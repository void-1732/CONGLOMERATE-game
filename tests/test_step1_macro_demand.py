"""SPEC-161 existing demand response, all products, operational quote and source evidence."""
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
 S=newWorldGame({country:'JP',era:2020,name:'Macro demand'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
 const out={},before=JSON.stringify(S),market=WORLD_MARKET_BY_ID.get('MKT-14');
 const ids=WORLD_PRODUCTS.filter(p=>p.category==='consumer').map(p=>p.id);
 const quotes=s=>ids.map(id=>worldPhase3ConsumerQuoteForEngine(s,market,id,'JP'));
 const base=quotes(S),copy=fn=>{const x=structuredClone(S);fn(x.world.JP,x);return x;};
 const wealth=quotes(copy(w=>w.wealth*=1.5)),industry=quotes(copy(w=>w.industrial=(w.industrial??1)*2)),price=quotes(copy(w=>w.consumerPriceIndex=(w.consumerPriceIndex??1)*2));
 const comparison=(rows,dir)=>base.every((q,i)=>!q.available||dir*(rows[i].nationalQuantity-q.nationalQuantity)>=0)&&base.some((q,i)=>q.available&&dir*(rows[i].nationalQuantity-q.nationalQuantity)>0);
 out.allProducts=ids.length===30&&base.every(q=>q.cities.reduce((n,c)=>n+c.quantity,0)===q.nationalQuantity&&(!q.available?q.baseNationalQuantity===0:q.baseNationalQuantity>=0));
 out.income= comparison(wealth,1);out.output= comparison(industry,1);out.cpi=comparison(price,-1)&&base.every((q,i)=>!q.available||price[i].referencePrice>=q.referencePrice);
 const evidence=worldConsumerHistoryEvidence(S,'JP'),latest=worldReferenceGdp('JP',2019),previous=worldReferenceGdp('JP',2018);
 out.historical=evidence.status==='observed'&&evidence.latest===latest&&evidence.previous===previous&&evidence.latestYear===2019&&evidence.factor===1+.5*clamp(latest/previous-1,-.2,.2);
 const alt=copy((w,s)=>s.config.history='alternate'),altQuotes=quotes(alt);
 out.alternate=worldConsumerHistoryEvidence(alt,'JP').factor===1&&base.every((q,i)=>!q.available||Math.abs(q.baseNationalQuantity-Math.round(altQuotes[i].baseNationalQuantity*evidence.factor))<=1);
 const early=copy((w,s)=>s.year=1900);
 out.missing=worldConsumerHistoryEvidence(early,'JP').status==='missing'&&worldConsumerHistoryFactor(early,'JP')===1;
 const available=base.find(q=>q.available&&q.nationalQuantity>0),firm=S.firms.find(f=>f.country==='JP'),city=available.cities[0];
 out.retail=JSON.stringify(worldNpcRetailQuote(S,firm,{cityId:city.cityId},available.productId,new Map()))===JSON.stringify(city);
 const panel=worldPhase3PreviewForEngine(S,market,'JP');
 out.panel=panel.includes('data-consumer-demand-basis')&&panel.includes('全30消費財の需要内訳')&&ids.every(id=>panel.includes('data-consumer-product="'+id+'"'));
 const saved=parsePayload(savePayload(S));out.restore=JSON.stringify(quotes(saved))===JSON.stringify(base)&&!check(saved).length;
 out.readOnly=JSON.stringify(S)===before;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro demand inputs",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
