"""Phase 3: fixed-city market demand without phantom sales or inventory."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"])
        page=browser.new_page()
        errors=[]
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        result=page.evaluate("""() => {
          S=newWorldGame({country:'JP',name:'Phase 3 market acceptance'});
          const before=JSON.stringify(S);
          const consumer=WORLD_PRODUCTS.filter(p=>p.category==='consumer');
          const opened=WORLD_MARKETS.filter(m=>S.worldExpansion.openMarkets[m.id]!==null
            &&WORLD_ENGINE_BY_MARKET[m.id]&&S.world[WORLD_ENGINE_BY_MARKET[m.id]]);
          const quotes=opened.flatMap(m=>consumer.map(p=>worldPhase3ConsumerQuote(S,m.id,p.id)));
          const fixed=WORLD_MARKETS.every(m=>{
            const shares=worldPhase3CityShares(m);
            return shares.length===m.cities.length
              &&shares.reduce((n,c)=>n+c.shareBps,0)===10000
              &&shares.every((c,i)=>c.cityId===m.cities[i].id&&c.shareBps>0);
          });
          const conserved=quotes.every(q=>q.cities.reduce((n,c)=>n+c.quantity,0)===q.nationalQuantity
            &&q.cities.reduce((n,c)=>n+c.shareBps,0)===10000
            &&q.cities.every(c=>Number.isSafeInteger(c.quantity)&&c.quantity>=0
              &&Number.isSafeInteger(c.referencePrice)&&c.referencePrice>=0));
          const stable=quotes.every(q=>JSON.stringify(q)===
            JSON.stringify(worldPhase3ConsumerQuote(S,q.marketId,q.productId)));
          const benelux=WORLD_MARKET_BY_ID.get('MKT-08');
          const belgium=worldPhase3ConsumerQuoteForEngine(S,benelux,'PRD-C01','BE');
          const netherlands=worldPhase3ConsumerQuote(S,'MKT-08','PRD-C01');
          const jurisdictionDemand=belgium.country==='BE'&&belgium.cities.length===1
            &&belgium.cities[0].cityId==='CITY-08-03'
            &&belgium.cities[0].quantity===belgium.nationalQuantity
            &&netherlands.country==='NL'
            &&netherlands.cities.map(c=>c.cityId).join(',')==='CITY-08-01,CITY-08-02';
          const initialMarketIds=new Set(worldInitialEngineCountries(WORLD_MARKET_REGISTRY_VERSION)
            .map(code=>WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY[code]).marketId));
          const japan=worldPhase3ConsumerQuote(S,'MKT-14','PRD-C01');
          const years=worldPhase3ConsumerQuote(S,'MKT-14','PRD-C29');
          const tiny=worldPhase3AllocateQuantity(7,WORLD_MARKET_BY_ID.get('MKT-14'));
          const closed=(()=>{try{worldPhase3ConsumerQuote(S,'MKT-11','PRD-C01');return false}
            catch(e){return e.message.includes('未開放')}})();
          const service=(()=>{try{worldPhase3ConsumerQuote(S,'MKT-14','PRD-S08');return false}
            catch(e){return e.message.includes('商品ID')}})();
          const panel=worldMarketPanel(S);
          const preview=panel.includes('data-phase3-market="MKT-14"')
            &&panel.includes('国別消費需要')&&!panel.includes('data-phase3-market="MKT-11"');
          const compositePreview=WORLD_MARKETS.every(m=>{
            const codes=S.worldExpansion.openMarkets[m.id]!==null?worldMarketEngineCodes(S,m):[];
            return codes.every(code=>panel.includes('data-phase3-market="'+m.id+'" data-phase3-country="'+code+'"'));
          })&&panel.includes('data-phase3-market="MKT-08" data-phase3-country="BE"')
            &&panel.includes('data-phase3-market="MKT-08" data-phase3-country="NL"');
          // Isolated read-only aggregation fixture: distinguish currencies/jurisdictions.
          const fixture=structuredClone(S);
          const month=ym(fixture.year,fixture.month);
          fixture.firms.push({id:'fixture-be-a',country:'BE'},{id:'fixture-be-b',country:'BE'},
            {id:'fixture-nl-a',country:'NL'},{id:'fixture-nl-b',country:'NL'});
          fixture.worldExpansion.domesticOrders=[
            {sellerId:'fixture-be-a',buyerId:'fixture-be-b',productId:'PRD-R23',placedAt:month,requestedQty:7,status:'OPEN'},
            {sellerId:'fixture-nl-a',buyerId:'fixture-nl-b',productId:'PRD-R23',placedAt:month,requestedQty:11,status:'OPEN'}];
          const be=worldPhase3B2BMarketSnapshot(fixture,'MKT-08',month,'BE');
          const nl=worldPhase3B2BMarketSnapshot(fixture,'MKT-08',month,'NL');
          const separateB2B=be.length===1&&be[0].requestedQty===7&&nl.length===1&&nl[0].requestedQty===11
            &&JSON.stringify(nl)===JSON.stringify(worldPhase3B2BMarketSnapshot(fixture,'MKT-08',month));
          const wrongCountry=(()=>{try{worldPhase3B2BMarketSnapshot(fixture,'MKT-08',month,'JP');return false}catch{return true}})();
          const untouched=JSON.stringify(S)===before;
          const saved=parsePayload(savePayload(S));
          const restored=JSON.stringify(worldPhase3ConsumerQuote(saved,'MKT-14','PRD-C01'))
            ===JSON.stringify(japan)&&!check(saved).length;
          const copy=structuredClone(S);
          copy.world.JP.wealth*=1.2;
          const wealth=worldPhase3ConsumerQuote(copy,'MKT-14','PRD-C01').nationalQuantity>japan.nationalQuantity;
          const industrialCopy=structuredClone(S);industrialCopy.world.JP.industrial=1.5;
          const industryDemand=worldPhase3ConsumerQuote(industrialCopy,'MKT-14','PRD-C01').nationalQuantity>japan.nationalQuantity;
          const priceCopy=structuredClone(S);priceCopy.world.JP.consumerPriceIndex=2;
          const priceQuote=worldPhase3ConsumerQuote(priceCopy,'MKT-14','PRD-C01');
          const priceLevel=priceQuote.referencePrice>japan.referencePrice&&priceQuote.nationalQuantity<japan.nationalQuantity;
          copy.world.JP.inflation=.15;
          const prices=worldPhase3ConsumerQuote(copy,'MKT-14','PRD-C01').referencePrice>japan.referencePrice;
          return {markets:WORLD_MARKETS.length===40&&opened.some(m=>m.id==='MKT-27')
                    &&opened.some(m=>m.id==='MKT-28')&&opened.some(m=>m.id==='MKT-29')
                    &&opened.some(m=>m.id==='MKT-30')&&opened.some(m=>m.id==='MKT-31')
                    &&opened.some(m=>m.id==='MKT-32')
                    &&opened.length===initialMarketIds.size
                    &&opened.every(m=>Object.entries(WORLD_ENGINE_TERRITORY).some(([code,territoryId])=>
                      WORLD_TERRITORIES.get(territoryId)?.marketId===m.id
                      &&worldInitialEngineCountries(WORLD_MARKET_REGISTRY_VERSION).includes(code))),
            products:consumer.length===30,fixed,conserved,stable,jurisdictionDemand,
            available:japan.nationalQuantity>0&&japan.referencePrice>0,
            era:!years.available&&years.nationalQuantity===0&&years.referencePrice===0,
            tiny:tiny.map(c=>c.quantity).join(',')==='3,2,1,1',
            closed,service,preview,compositePreview,separateB2B,wrongCountry,untouched,restored,wealth,prices,industryDemand,priceLevel};
        }""")
        assert all(result.values()),result
        technology_trend=page.evaluate("""() => {
          const s=newWorldGame({country:'JP',name:'Independent phone technology trends'});
          const market='MKT-14',basic='PRD-C28',smart='PRD-C29',tech='electronics-7';
          const quote=(id,marketId=market)=>worldPhase3ConsumerQuote(s,marketId,id);
          const beforeEra=!quote(smart).available&&!quote(smart).technologyTrend;
          s.year=2020;s.month=1;s.monthCommitted=ym(2020,1)-1;
          applyWorldHistory(s);syncWorldIdentities(s);
          const oldBasic=quote(basic),oldSmart=quote(smart),foreign=quote(smart,'MKT-01');
          const firm=company(s.playerId,s);
          if(!firm.research.tree.done.includes(tech))firm.research.tree.done.push(tech);
          if(!firm.researchRights.includes(tech))firm.researchRights.push(tech);
          const newBasic=quote(basic),newSmart=quote(smart);
          const independent=(q,id)=>q.nationalQuantity===Math.round(
            worldConsumerBaseQuantity(s,'JP',WORLD_SUPPLEMENTAL_BY_ID.get(id))*q.technologyTrend.demandFactorBps/10000);
          const demandMoves=newBasic.nationalQuantity<oldBasic.nationalQuantity
            &&newSmart.nationalQuantity>oldSmart.nationalQuantity
            &&newSmart.technologyTrend.adopters===oldSmart.technologyTrend.adopters+1
            &&independent(newBasic,basic)&&independent(newSmart,smart)
            &&newBasic.nationalQuantity>0&&!newBasic.substitution&&!newSmart.substitution;
          const cities=[newBasic,newSmart].every(q=>q.cities.reduce((n,c)=>n+c.quantity,0)===q.nationalQuantity)
            &&JSON.stringify(newSmart.cities.map(c=>c.shareBps))===JSON.stringify(oldSmart.cities.map(c=>c.shareBps));
          const local=JSON.stringify(quote(smart,'MKT-01'))===JSON.stringify(foreign);
          const showsAdoption=worldPhase3PreviewForEngine(s,WORLD_MARKET_BY_ID.get(market),'JP').includes('国内メーカーの対応技術保有');
          return {beforeEra,demandMoves,cities,local,showsAdoption};
        }""")
        assert all(technology_trend.values()),technology_trend
        integer_boundaries=page.evaluate("""()=>{const s=newWorldGame({country:'JP',name:'SPEC102 audit'});let count=0,fail=[],extremeCount=0,extremeFail=[];const exact=(qty,area)=>{const shares=worldPhase3CityShares(area),n=BigInt(qty),a=shares.map((x,i)=>({i,q:n*BigInt(x.shareBps)/10000n,r:n*BigInt(x.shareBps)%10000n}));const remaining=Number(n-a.reduce((v,x)=>v+x.q,0n));for(const x of [...a].sort((x,y)=>x.r===y.r?x.i-y.i:x.r>y.r?-1:1).slice(0,remaining))x.q++;return a.map(x=>Number(x.q))};
for(const year of [1900,1925,1970,2020]){s.year=year;s.month=1;applyWorldHistory(s);syncWorldIdentities(s);for(const market of WORLD_MARKETS){if(s.worldExpansion.openMarkets[market.id]==null)continue;for(const country of worldMarketEngineCodes(s,market)){const area=worldEngineMarketArea(s,market,country);for(const qty of [0,1,2,7,9999,10000,10001,123456789,Number.MAX_SAFE_INTEGER-1,Number.MAX_SAFE_INTEGER]){const isExtreme=qty>1000000000000;let ok,error=null;try{const a=worldPhase3AllocateQuantity(qty,area),e=exact(qty,area);ok=JSON.stringify(a.map(x=>x.quantity))===JSON.stringify(e)&&a.reduce((n,x)=>n+x.quantity,0)===qty&&a.every(x=>Number.isSafeInteger(x.quantity)&&x.quantity>=0)}catch(e){ok=false;error=e.message}if(isExtreme){extremeCount++;if(!ok)extremeFail.push({year,country,qty,error})}else{count++;if(!ok)fail.push({year,country,qty,error})}}}}}return {count,fail,extremeCount,extremeFails:extremeFail.length,example:extremeFail.slice(0,8)};}""")
        assert integer_boundaries["count"]>=1000 and integer_boundaries["extremeCount"]>=300,integer_boundaries
        assert not integer_boundaries["fail"] and not integer_boundaries["extremeFails"],integer_boundaries
        print("PASS SPEC-102 exact integer city allocation across four historical snapshots and safe-integer boundaries",integer_boundaries["count"]+integer_boundaries["extremeCount"])
        assert not errors,errors
        browser.close()
    print("PASS Phase 3 demand: 40 fixed city shares, 30 consumer goods, "
          "era locks, conservation, prices, save, no phantom revenue or inventory")

if __name__=="__main__":
    main()
