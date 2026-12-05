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
 // Actual vehicle demand path: same helper for sales, imports and market UI.
 const vehicle=s=>marketDemandSnapshotV031(s,'JP');
 const v=vehicle(S),basis=worldConsumerDemandBasis(S,'JP'),w=S.world.JP;
 out.vehicleFormula=v.demand===Math.max(0,Math.round(w.demand*(1+w.cycle)*(w.war?.6:1)*basis.employment*Math.sqrt(basis.industry)/Math.sqrt(basis.cpi)/basis.inflation*basis.history.factor));
 out.vehicleFactors=vehicle(copy(w=>w.consumerPriceIndex=(w.consumerPriceIndex??1)*4)).demand<v.demand
   &&vehicle(copy(w=>w.unemployment=.8)).demand<v.demand
   &&vehicle(copy(w=>w.industrial=(w.industrial??1)*4)).demand>v.demand
   &&vehicle(copy(w=>w.inflation=.8)).demand<v.demand;
 out.vehicleHistory=vehicle(alt).demand===Math.max(0,Math.round(w.demand*(1+w.cycle)*(w.war?.6:1)*basis.employment*Math.sqrt(basis.industry)/Math.sqrt(basis.cpi)/basis.inflation));
 out.vehicleSegments=Object.values(v.segments).reduce((n,x)=>n+x,0)===v.demand&&mkDemandV025('JP')===v.demand;
 const legacy=copy((w,s)=>delete s.worldExpansion);
 out.vehicleLegacy=vehicle(legacy).demand===Math.max(0,Math.round(w.demand*(1+w.cycle)*(w.war?.6:1)));
 out.vehicleRestore=JSON.stringify(vehicle(saved))===JSON.stringify(v);
 // Controlled prior GDP frames: exact year-on-year comparison, no lookahead,
 // market isolation, missing-frame fallback, and real quote/allocation inputs.
 const gdpFixture=(current,previous,offset=12)=>copy((w,s)=>{
  s.config.history='alternate';const m=ym(s.year,s.month);
  s.worldExpansion.macroHistory={version:1,frames:[
   {month:m-1-offset,gdp:[['JP',previous],['US',100]]},
   {month:m-1,gdp:[['JP',current],['US',100]]},
   {month:m,gdp:[['JP',1]]}]};
 });
 const grow=gdpFixture(120,100),shrink=gdpFixture(80,100),gap=gdpFixture(120,100,11);
 const g=worldConsumerHistoryEvidence(grow,'JP'),d=worldConsumerHistoryEvidence(shrink,'JP');
 out.simulatedGDP=g.status==='simulated'&&g.latest===120&&g.previous===100&&g.latestMonth===ym(grow.year,grow.month)-1&&Math.abs(g.factor-1.1)<1e-12&&Math.abs(d.factor-.9)<1e-12;
 out.simulatedGDPDemand=vehicle(grow).demand>vehicle(alt).demand&&vehicle(shrink).demand<vehicle(alt).demand
   &&quotes(grow).some((q,i)=>q.available&&q.nationalQuantity>altQuotes[i].nationalQuantity)
   &&quotes(shrink).some((q,i)=>q.available&&q.nationalQuantity<altQuotes[i].nationalQuantity);
 out.simulatedGDPFallback=worldConsumerHistoryFactor(gap,'JP')===1&&worldConsumerHistoryFactor(grow,'US')===1&&worldConsumerHistoryFactor(grow,'DE')===1;
 const histMode=structuredClone(grow);histMode.config.history='historical';
 out.historicalUnchanged=JSON.stringify(worldConsumerHistoryEvidence(histMode,'JP'))===JSON.stringify(evidence);
 const copyOriginal=S;S=grow;out.simulatedGDPPanel=worldPhase3PreviewForEngine(S,market,'JP').includes('確定済みモデルGDP・前年比');S=copyOriginal;

 // Real cash wage proxy: only confirmed year-on-year comparable records.
 const wageFixture=(paid,arrears,cpi=1,pop=100,offset=12)=>copy((w,s)=>{
  s.config.history='alternate';const m=ym(s.year,s.month);
  const frame=(month,p,a,c,n)=>({month,rows:[['JP',null,n],['US',null,100]],
   flows:[['JP',0,0,0,0,0,0,0,c],['US',0,0,0,0,0,0,0,1]],
   labor:[['JP',p,999999,999999,a],['US',1000,0,0,0]]});
  s.worldExpansion.macroHistory={version:1,frames:[frame(m-1-offset,1000,0,1,100),frame(m-1,paid,arrears,cpi,pop),frame(m,0,0,1,100)]};
 });
 const wageUp=wageFixture(1100,100),wageDown=wageFixture(800,0),wagePrice=wageFixture(1200,0,1.2),wagePop=wageFixture(1200,0,1,120);
 const we=s=>worldConsumerWageEvidence(s,'JP');
 out.wageEvidence=we(wageUp).status==='simulated'&&we(wageUp).latest===12&&we(wageUp).previous===10&&Math.abs(we(wageUp).factor-1.05)<1e-12&&Math.abs(we(wageDown).factor-.95)<1e-12;
 out.wageDemand=vehicle(wageUp).demand>vehicle(alt).demand&&vehicle(wageDown).demand<vehicle(alt).demand
  &&quotes(wageUp).some((q,i)=>q.available&&q.nationalQuantity>altQuotes[i].nationalQuantity)
  &&quotes(wageDown).some((q,i)=>q.available&&q.nationalQuantity<altQuotes[i].nationalQuantity);
 out.wageFallback=we(wageFixture(1200,0,1,100,11)).factor===1&&we(wagePrice).factor===1&&we(wagePop).factor===1
  &&worldConsumerWageEvidence(wageUp,'US').factor===1&&worldConsumerWageEvidence(wageUp,'DE').factor===1
  &&we(wageFixture(0,0)).factor===.95&&we(S).factor===1;
 const wh=structuredClone(wageUp);wh.config.history='historical';
 out.wageHistorical=we(wh).factor===1;
 out.wagePanel=worldPhase3PreviewForEngine(wageUp,market,'JP').includes('確定済み実績・前年比、基準通貨換算');
 // No-seller fixture runs the actual allocation entry point, not a second forecast.
 const allocation=structuredClone(S);allocation.firms=[];allocation.marketDeliveryV031=null;
 sellMonthly(allocation,[]);
 const record=allocation.marketAllocationV031.JP;
 out.vehicleAllocation=record.demand===v.demand&&record.unmet===v.demand&&record.delivered===0&&record.initial===0&&record.reassigned===0&&!validateMarketV031(allocation).length;
 out.readOnly=JSON.stringify(S)===before;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro demand inputs",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
