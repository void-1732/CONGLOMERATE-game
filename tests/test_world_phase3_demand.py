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
          window.phase3RetailRender=render;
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
          const wageCopy=structuredClone(S);wageCopy.world.JP.wage*=1.5;
          const wageDemand=worldPhase3ConsumerQuote(wageCopy,'MKT-14','PRD-C01').nationalQuantity>japan.nationalQuantity;
          if(!wageDemand)throw Error('Wage increase must increase consumer demand');
          const industrialCopy=structuredClone(S);industrialCopy.world.JP.industrial=1.5;
          const industryDemand=worldPhase3ConsumerQuote(industrialCopy,'MKT-14','PRD-C01').nationalQuantity>japan.nationalQuantity;
          const priceCopy=structuredClone(S);priceCopy.world.JP.consumerPriceIndex=2;
          const priceQuote=worldPhase3ConsumerQuote(priceCopy,'MKT-14','PRD-C01');
          const priceLevel=priceQuote.referencePrice>japan.referencePrice&&priceQuote.nationalQuantity<japan.nationalQuantity;
          const gdpQuote=worldPhase3ConsumerQuote(industrialCopy,'MKT-14','PRD-C01');
          const gdpConsistent=Math.abs(japan.gdpOutputIndex-worldMacroObservation('JP',S.world.JP,null)[8])<.000001
            &&gdpQuote.gdpOutputIndex>japan.gdpOutputIndex&&gdpQuote.nationalQuantity>japan.nationalQuantity;
          const catalog=worldPhase3CatalogMarket(S,'MKT-14'),catalogComplete=catalog.length===150&&new Set(catalog.map(q=>q.productId)).size===150
            &&catalog.filter(q=>q.category==='service').every(q=>q.stockQty===null&&q.grossInputPlan===null&&q.openOrders===null)
            &&catalog.find(q=>q.productId==='PRD-C01').householdForecast===japan.nationalQuantity;
          const catalogRestore=JSON.stringify(catalog)===JSON.stringify(worldPhase3CatalogMarket(saved,'MKT-14'));
          const serviceNoFabrication=catalog.filter(q=>q.category==='service').every(q=>q.serviceObservedQuantity===null&&q.serviceUnit===worldServiceTerms(q.productId).unit);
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
            closed,service,preview,compositePreview,separateB2B,wrongCountry,untouched,restored,wealth,prices,industryDemand,priceLevel,wageDemand,gdpConsistent,catalogComplete,catalogRestore,serviceNoFabrication};
        }""")
        assert all(result.values()),result
        dated_demand=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Dated household demand',era:2020}),code='JP',market=WORLD_MARKET_BY_ID.get('MKT-14');
 const f=s.firms.find(q=>q.country===code&&isActiveCorporateFirm(q)&&['auto','manufacturing'].includes(q.industry));
 const recipes=WORLD_SUPPLEMENTAL_RECIPES.filter(r=>WORLD_PRODUCT_BY_ID.get(r.id)?.category==='consumer'&&Math.max(r.year,TECH_BY_ID[r.tech].year)<=s.year);
 const a=recipes[0],b=recipes.find(r=>r.tech!==a.tech);
 if(!f||!a||!b)throw Error('missing independent product technology fixture');
 for(const p of s.firms)if(p.country===code){p.research??={};p.research.completed=(p.research.completed??[]).filter(r=>r.techId!==a.tech);}
 const base=worldPhase3ConsumerQuoteForEngine(s,market,a.id,code),other=worldPhase3ConsumerQuoteForEngine(s,market,b.id,code);
 if(!f.research.tree.done.includes(a.tech))f.research.tree.done.push(a.tech);
 f.research.completed.push({techId:a.tech,month:ym(s.year,s.month)-1});
 const recent=worldPhase3ConsumerQuoteForEngine(s,market,a.id,code);
 f.research.completed.at(-1).month=ym(s.year,s.month)-12;
 const snap=JSON.stringify(s),idx=worldConsumerDemandAdoptionIndex(s),after=worldPhase3ConsumerQuoteForEngine(s,market,a.id,code,idx);
 const unchanged=worldPhase3ConsumerQuoteForEngine(s,market,b.id,code,idx);
 return {lag:recent.developmentWeight===base.developmentWeight,adoption:after.developmentWeight>base.developmentWeight,
  demand:after.nationalQuantity>base.nationalQuantity,price:after.referencePrice===base.referencePrice,
  noSubstitution:JSON.stringify(other)===JSON.stringify(unchanged),
  exactCities:after.cities.reduce((n,r)=>n+r.quantity,0)===after.nationalQuantity,
  direct:JSON.stringify(after)===JSON.stringify(worldPhase3ConsumerQuoteForEngine(s,market,a.id,code)),
  readOnly:JSON.stringify(s)===snap};
}""")
        assert all(dated_demand.values()),dated_demand
        print("PASS actual dated household demand and observed technology adoption:",len(dated_demand),flush=True)
        generations=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Generation adoption',era:2020}),market=WORLD_MARKET_BY_ID.get('MKT-14');
 const producers=s.firms.filter(f=>f.country==='JP'&&isActiveCorporateFirm(f)&&['manufacturing','auto'].includes(f.industry));
 const f=producers[0],month=ym(s.year,s.month);
 const quote=(id,state=s)=>worldPhase3ConsumerQuoteForEngine(state,market,id,'JP');
 const foreign=()=>worldConsumerDemandAdoptionIndex(s).weight('US',WORLD_SUPPLEMENTAL_BY_ID.get('PRD-C28'));
 const phone=quote('PRD-C28'),smart=quote('PRD-C29'),radio=quote('PRD-C22'),bread=quote('PRD-C01'),us=foreign();
 const research=(techId,age)=>{
  if(!f.research.tree.done.includes(techId))f.research.tree.done.push(techId);
  f.research.completed.push({techId,month:month-age});
 };
 research('electronics-7',11);
 const lag=phone.developmentWeight===quote('PRD-C28').developmentWeight;
 f.research.completed.at(-1).month--;
 const legacy=quote('PRD-C28'),modern=quote('PRD-C29'),first=quote('PRD-C22');
 research('electronics-5',12);research('electronics-4',12);
 const once=first.developmentWeight===quote('PRD-C22').developmentWeight;
 const restored=parsePayload(savePayload(s)),html=worldPhase3PreviewForEngine(s,market,'JP');
 const historical=[1900,1920,1945,1995,2020,2030].every(year=>Object.keys(s.world).every(c=>{
  const a=worldReferenceGdp(c,year),b=worldReferenceGdp(c,year-1);
  return worldDemandHistoryWeight(c,year)===(a>0&&b>0?Math.max(.95,Math.min(1.05,Math.sqrt(a/b))):1);
 }));
 const original=worldDemandHistoryWeight;
 let neutral;
 try{worldDemandHistoryWeight=()=>1;neutral=quote('PRD-C01')}finally{worldDemandHistoryWeight=original}
 return {historical,calibration:bread.historyWeight!==1&&Math.abs(neutral.nationalQuantity*bread.historyWeight-bread.nationalQuantity)<=1,
  lag,once,decline:legacy.nationalQuantity<phone.nationalQuantity&&first.nationalQuantity<radio.nationalQuantity,
   growth:modern.nationalQuantity>smart.nationalQuantity,local:foreign()===us,
   independent:JSON.stringify(bread)===JSON.stringify(quote('PRD-C01')),
   share:Math.abs(phone.developmentWeight-legacy.developmentWeight-.1/producers.length)<1e-9,
   generation:!worldConsumerElectronicsCohorts(1990).has('electronics-7'),
   display:html.includes('data-technology-demand')&&html.includes('スマートフォン'),
   replay:JSON.stringify(quote('PRD-C28',restored))===JSON.stringify(quote('PRD-C28'))};
}""")
        assert all(generations.values()),generations
        print("PASS observed domestic technology cohorts and independent product demand", generations)
        independent_catalog=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Autonomous catalog output',era:2020}),code='JP';
 // This fixture verifies direct household settlement. Separate existing merchant
 // fixtures verify wholesale/retail chains; unrelated AI must not buy this lot.
 for(const f of s.firms)if(!f.player)f.auto=false;
 const make=(name,kind)=>{const f=initFirm(s,{name,country:code,industry:'manufacturing',seedBase:5000000}),p=f.plants[0];
  p.siteId='JP-TOK';p.kind=kind;p.lastProduced=0;p.componentLines=[];
  f.staff.production=40;f.staff.sales=10;f.marketPresence=[code];
  for(const id of ['production-1','materials-1'])if(!f.research.tree.done.includes(id))f.research.tree.done.push(id);
  syncPlant(f);return f;};
 const a=make('Auto retail producer','assembly'),b=make('Auto material producer','integrated'),buyer=make('Existing input buyer','assembly'),
  manual=make('Manual zero plan','assembly'),disabled=make('Disabled AI','assembly');
 const stock=(f,id,q)=>{post(f,{materials:q},{cash:q},'検証用実原料','operating',s);f.stock[id]={q,v:q};};
 stock(a,'PRD-R23',6);stock(b,'PRD-R20',8);stock(manual,'PRD-R23',6);stock(disabled,'PRD-R23',6);
 worldPlanSave(buyer,buyer.plants[0],'PRD-C09',2);worldPlanSave(manual,manual.plants[0],'PRD-C02',0);disabled.auto=false;
 syncWorldIdentities(s);
 const player=company(s.playerId,s),playerPlan=JSON.stringify(player.plants.map(p=>p.worldPlan)),aCash=acc(a,'cash'),bCash=acc(b,'cash');
 // Evaluate independent clones before the actual production and sale below:
 // remote stock, an impossible local production plan and an ineligible manual
 // supplier must not suppress a reachable producer. Real local supply must.
 const supplyCase=mode=>{
  const t=structuredClone(s),f=initFirm(t,{name:'Competing supply '+mode,country:code,industry:'manufacturing',seedBase:5000000}),p=f.plants[0];
  p.siteId=mode==='remote-stock'?'JP-OSA':'JP-TOK';p.kind='integrated';p.lastProduced=0;p.componentLines=[];
  f.auto=mode!=='manual-plan';f.staff.production=40;f.staff.sales=0;
  for(const id of ['production-1','materials-1'])if(!f.research.tree.done.includes(id))f.research.tree.done.push(id);
  syncPlant(f);
  const put=(id,q)=>{post(f,{materials:q},{cash:q},'検証用競合供給','operating',t);f.stock[id]={q,v:q};};
  if(mode==='remote-stock'||mode==='local-stock'||mode==='unaffordable-stock'){
   if(mode==='unaffordable-stock'){
    post(f,{cash:100000000},{capital:100000000},'検証用資本','financing',t);
    post(f,{materials:40000000},{cash:40000000},'検証用高額在庫','operating',t);f.stock['PRD-M36']={q:4,v:40000000};
   }else put('PRD-M36',4);
  }
  else{
   worldPlanSave(f,p,'PRD-M36',4);
   if(mode!=='blocked-plan')put('PRD-R20',8);
  }
  syncWorldIdentities(t);
  const row=worldPlanIndependentCatalogOutput(t,[]).find(r=>r.firmId===b.id&&r.productId==='PRD-M36');
  return row?.quantity??0;
 };
 const reachableStock=supplyCase('local-stock')===0,remoteStock=supplyCase('remote-stock')===4,
  unaffordableStock=supplyCase('unaffordable-stock')===4,
  blockedPlan=supplyCase('blocked-plan')===4,manualPlan=supplyCase('manual-plan')===4,
  readyPlan=supplyCase('ready-plan')===0;
 // A real multi-site buyer has two material requirements, not one at the
 // alphabetically first plant. A seller's pooled stock must cover only four
 // units across both sites, leaving four units for independent production.
 const multi=structuredClone(s),mb=company(buyer.id,multi),first=mb.plants[0];
 const second={...structuredClone(first),id:'P-MULTISITE-BUY-'+multi.seq++,siteId:'JP-OSA'};
 mb.plants.push(second);mb.staff.production=100;syncPlant(mb);
 const peer=initFirm(multi,{name:'Osaka material producer',country:code,industry:'manufacturing',seedBase:5000000}),pp=peer.plants[0];
 pp.kind='integrated';pp.siteId='JP-OSA';pp.lastProduced=0;pp.componentLines=[];peer.staff.production=40;peer.staff.sales=0;
 if(!peer.research.tree.done.includes('materials-1'))peer.research.tree.done.push('materials-1');
 post(peer,{materials:8},{cash:8},'検証用大阪原料','operating',multi);peer.stock['PRD-R20']={q:8,v:8};syncPlant(peer);
 const pool=initFirm(multi,{name:'Two site pooled stock',country:code,industry:'manufacturing',seedBase:5000000}),poolPlant=pool.plants[0];
 poolPlant.siteId='JP-TOK';poolPlant.lastProduced=0;pool.staff.sales=0;
 pool.plants.push({...structuredClone(poolPlant),id:'P-MULTISITE-SELL-'+multi.seq++,siteId:'JP-OSA'});
 post(pool,{materials:4},{cash:4},'検証用共有現物','operating',multi);pool.stock['PRD-M36']={q:4,v:4};
 syncPlant(pool);syncWorldIdentities(multi);
 const inputIndex=worldPhase3PlannedInputIndex(multi),need=inputIndex.byFirm.get(mb.id)?.get('PRD-M36');
 const separateSites=need?.quantity===8&&need.siteQuantities.get('JP-TOK')===4&&need.siteQuantities.get('JP-OSA')===4;
 // In a separate real settlement, only the Tokyo part of the buyer's
 // requirements is reachable. Eight pooled units must not all be purchased
 // at Tokyo merely because the buyer also operates an Osaka plant.
 const direct=structuredClone(multi),dp=company(pool.id,direct),db=company(mb.id,direct);
 dp.plants=dp.plants.filter(p=>p.siteId==='JP-TOK');syncPlant(dp);
 post(dp,{materials:4},{cash:4},'検証用東京在庫追加','operating',direct);dp.stock['PRD-M36']={q:8,v:8};
 syncWorldIdentities(direct);
 const directPlans=worldPhase3PlannedInputIndex(direct),directObs=worldProcurementObservations(direct,directPlans.byFirm.keys());
 const directReceipts=worldPlanSameSitePurchases(direct,[],directPlans,directObs).filter(r=>r.buyerId===db.id&&r.productId==='PRD-M36');
 const directSites=worldProcurementSiteNeeds(db,'PRD-M36',directPlans.byFirm.get(db.id).get('PRD-M36'),directObs);
 const actualSiteLimit=directReceipts.reduce((n,r)=>n+r.quantity,0)===4&&directReceipts.every(r=>r.siteId==='JP-TOK')
  &&db.stock['PRD-M36']?.q===4&&dp.stock['PRD-M36'].q===4&&directSites.get('JP-OSA')===4&&directSites.get('JP-TOK')===0;
 const forecast=worldPlanIndependentCatalogOutput(multi,[]).filter(x=>x.productId==='PRD-M36'&&[b.id,peer.id].includes(x.firmId));
 const singlePool=forecast.length===2&&forecast.reduce((n,x)=>n+x.quantity,0)===4&&forecast.every(x=>x.quantity===2);
 const forecastOnly=pool.stock['PRD-M36'].q===4&&!company(b.id,multi).stock['PRD-M36']&&!peer.stock['PRD-M36'];
 const plans=worldPlanIndependentCatalogOutput(s,[]),retail=plans.find(r=>r.firmId===a.id),material=plans.find(r=>r.firmId===b.id);
 const planned=retail?.productId==='PRD-C02'&&retail.quantity===3&&material?.productId==='PRD-M36'&&material.quantity===4;
 const protectedPlans=manual.plants[0].worldPlan.quantity===0&&!disabled.plants[0].worldPlan&&JSON.stringify(player.plants.map(p=>p.worldPlan))===playerPlan
  &&buyer.plants[0].worldPlan.productId==='PRD-C09'&&buyer.plants[0].worldPlan.quantity===2;
 const noSynthetic=acc(a,'cash')===aCash&&acc(b,'cash')===bCash&&!a.stock['PRD-C02']&&!b.stock['PRD-M36'];
 const repeat=worldPlanIndependentCatalogOutput(s,[]).every(r=>r.firmId!==a.id&&r.firmId!==b.id);
 produceWorldSupplemental(s,[]);
 const made=a.stock['PRD-C02']?.q===3&&b.stock['PRD-M36']?.q===4&&a.stock['PRD-R23'].q===0&&b.stock['PRD-R20'].q===0;
 const beforeSeller=acc(b,'cash'),beforeBuyer=acc(buyer,'cash'),beforeBuyerMaterials=acc(buyer,'materials'),beforeSellerCost=b.stock['PRD-M36'].v;
 const receipts=worldPlanSameSitePurchases(s,[]),receipt=receipts.find(r=>r.sellerId===b.id&&r.buyerId===buyer.id&&r.productId==='PRD-M36');
 const b2b=receipt?.quantity===4&&buyer.stock['PRD-M36']?.q===4&&b.stock['PRD-M36']?.q===0
  &&receipt.bookCost===beforeSellerCost&&acc(buyer,'cash')===beforeBuyer-receipt.amount
  &&acc(buyer,'materials')===beforeBuyerMaterials+receipt.amount
  &&acc(b,'cash')===beforeSeller+receipt.amount-receipts.filter(r=>r.buyerId===b.id).reduce((n,r)=>n+r.amount,0);
 const beforeSale={cash:acc(a,'cash'),materials:acc(a,'materials'),sales:acc(a,'sales'),cogs:acc(a,'cogs'),q:a.stock['PRD-C02'].q,v:a.stock['PRD-C02'].v};
 worldClearHouseholdMarkets(s,[]);
 const sale=(s.worldExpansion.householdSales??[]).find(r=>r.sellerId===a.id&&r.productId==='PRD-C02');
 const settled=sale?.quantity===3&&beforeSale.q===3&&a.stock['PRD-C02'].q===0&&a.stock['PRD-C02'].v===0
  &&sale.bookCost===beforeSale.v&&acc(a,'cash')===beforeSale.cash+sale.quantity*sale.unitPrice
  &&acc(a,'sales')===beforeSale.sales-sale.quantity*sale.unitPrice
  &&acc(a,'materials')===beforeSale.materials-sale.bookCost&&acc(a,'cogs')===beforeSale.cogs+sale.bookCost;
 return {planned,protectedPlans,noSynthetic,repeat,made,b2b,settled,reachableStock,remoteStock,unaffordableStock,blockedPlan,manualPlan,readyPlan,separateSites,singlePool,forecastOnly,actualSiteLimit,restore:!check(parsePayload(savePayload(s))).length};
}""")
        assert all(independent_catalog.values()),independent_catalog
        print("PASS autonomous idle catalog production, exact same-site input sale and household settlement:",len(independent_catalog),flush=True)
        funded_offer_pool=page.evaluate("""()=>{
 const make=(id,sellerId,cityKey,price,availableStock,target)=>({id,firmKey:sellerId+'|product',sellerId,cityKey,price,availableStock,cityDemand:4,target});
 const offers=[make('a','A','one',10,4,4),make('b','B','two',10,4,4)];
 const demand=new Map([['one',[{buyerId:'buyer',missing:4,budget:50}]],['two',[{buyerId:'buyer',missing:4,budget:50}]]]);
 const before=JSON.stringify([...demand]),fund=()=>worldFundCatalogOfferAllocation(offers,demand,worldAllocateHouseholdOffers(offers));
 const result=fund(),repeated=fund();
 const multi=([...result.values()].reduce((n,q)=>n+q,0)===5),atomic=before===JSON.stringify([...demand]);
 const separate=new Map([['one',[{buyerId:'X',missing:4,budget:40}]],['two',[{buyerId:'Y',missing:4,budget:40}]]]);
 const full=worldFundCatalogOfferAllocation(offers,separate,worldAllocateHouseholdOffers(offers));
 const own=new Map([['one',[{buyerId:'A',missing:4,budget:40}]]]);
 const self=worldFundCatalogOfferAllocation([offers[0]],own,worldAllocateHouseholdOffers([offers[0]]));
 return {multi,atomic,deterministic:JSON.stringify([...result])===JSON.stringify([...repeated]),
  full:full.get('one')===4&&full.get('two')===4,self:self.size===0};
}""")
        assert all(funded_offer_pool.values()),funded_offer_pool
        print("PASS shared legal buyer budget and self-trade exclusion across multiple offers:",len(funded_offer_pool),flush=True)
        household_flow=page.evaluate("""()=>{
 const make=(id,f,c,target,availableStock,cityDemand)=>({id,firmKey:f,cityKey:c,target,availableStock,cityDemand});
 // A can sell in both cities; B can sell only in X. The first proportional
 // pass strands stock and demand; an alternating path must reroute A to Y.
 const offers=[make('AX','A','X',4,4,4),make('AY','A','Y',4,4,4),make('BX','B','X',4,4,4)];
 const before=JSON.stringify(offers),a=worldAllocateHouseholdOffers(offers);
 const isolated=worldAllocateHouseholdOffers([make('one','P1','X1',3,3,3),make('two','P2','X2',2,2,5)]);
 const capped=worldAllocateHouseholdOffers([make('c1','C','Z',1,10,10),make('c2','D','Z',2,10,10)]);
 const fair=worldAllocateHouseholdOffers([make('f1','E','Q',4,4,4),make('f2','F','Q',4,4,4)]);
 const sum=(rows,map)=>rows.reduce((n,r)=>n+(map.get(r.id)??0),0);
 return {full:sum(offers,a)===8,reroute:a.get('AX')===0&&a.get('AY')===4&&a.get('BX')===4,
  bounds:offers.every(o=>a.get(o.id)>=0&&a.get(o.id)<=o.target),
  isolated:isolated.get('one')===3&&isolated.get('two')===2,capped:capped.get('c1')===1&&capped.get('c2')===2,
  fair:fair.get('f1')===2&&fair.get('f2')===2,readOnly:JSON.stringify(offers)===before,
  deterministic:JSON.stringify([...a])===JSON.stringify([...worldAllocateHouseholdOffers(offers)])};
}""")
        assert all(household_flow.values()),household_flow
        print("PASS household residual city clearing and exact inventory allocation:",len(household_flow),flush=True)
        paid_power_quote=page.evaluate("""()=>{
 const s=newWorldGame({era:2020,country:'JP',name:'Paid catalog power quote'}),f=company(s.playerId,s),p=f.plants[0];
 p.kind='integrated';p.lastProduced=0;p.componentLines=[];syncPlant(f);
 if(!f.research.tree.done.includes('energy-1'))f.research.tree.done.push('energy-1');
 const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用実物仕入','operating',s);const st=f.stock[id]??={q:0,v:0};st.q+=q;st.v+=v;};
 put('PRD-E04',1,300);worldInstallGenerator(s,f.id,p.id);
 const recipe=WORLD_SUPPLEMENTAL_RECIPES.find(r=>r.powerKwh>0);
 const stopped=worldCatalogPaidPowerQuote(s,p,recipe).capacity===0;
 put('PRD-R04',10,100);worldGeneratePower(s,f.id,p.id,10);
 const b=s.worldExpansion.powerAllocations[p.id],snap=JSON.stringify(s),q=worldCatalogPaidPowerQuote(s,p,recipe);
 const expected=Math.floor(worldPowerAvailable(s,p.id)/recipe.powerKwh);
 const conservative=q.unitCost>=0&&q.unitCost*expected>=worldFuelCostForDraw(b,100,expected*recipe.powerKwh);
 const readOnly=JSON.stringify(s)===snap;
 const clone=structuredClone(s);clone.worldExpansion.powerAllocations[p.id].source='TEST_FIXTURE';
 const fixtureExcluded=worldCatalogPaidPowerQuote(clone,p,recipe).capacity===0;
 return {stopped,available:q.capacity===expected&&expected>0,conservative,readOnly,fixtureExcluded,restore:!check(parsePayload(savePayload(s))).length};
}""")
        assert all(paid_power_quote.values()),paid_power_quote
        print("PASS catalog planning actual paid electricity, outage and fixture exclusion:",len(paid_power_quote),flush=True)
        retail=page.evaluate("""async()=>{
 const s=newWorldGame({country:'JP',name:'Household retail'}),id='PRD-C02',cityId=WORLD_SITE_CITIES['JP-TOK'];
 const player=company(s.playerId,s),quote=()=>worldPhase3ConsumerQuote(s,'MKT-14',id);
 s.world.JP.pop=.25;
 const city=quote().cities.find(c=>c.cityId===cityId),quantity=city.quantity+4;
 const maker=name=>initFirm(s,{name,country:'JP',industry:'manufacturing',seedBase:5000000});
 const a=maker('Retail A'),b=maker('Retail B'),manual=maker('Manual stock'),expensive=maker('Costlier stock');
 const stock=(f,price=1)=>{
  const plant=f.plants[0];plant.siteId='JP-TOK';plant.kind='assembly';plant.componentLines=[];
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  f.staff.sales=10;f.marketPresence=['JP'];f.auto=true;
  const units=Math.min(plant.capacity,quantity);
  worldPlanSave(f,plant,id,units);syncPlant(f);
  post(f,{materials:units*price},{cash:units*price},'検証用消費財在庫','operating',s);
  f.stock[id]={q:units,v:units*price};
 };
 for(const f of [a,b,manual,player])stock(f);
 stock(expensive,city.referencePrice+1);manual.auto=false;
 syncWorldIdentities(s);
 const opening=Object.fromEntries([a,b,manual,player,expensive].map(f=>[f.id,{cash:acc(f,'cash'),stock:f.stock[id].q,materials:acc(f,'materials')}]));
 const reserve=structuredClone(s),held=company(a.id,reserve);
 // Exercise the cross-path reservation using the same open-order shape as the freight ledgers.
 reserve.worldExpansion.internationalOrders.push({id:'IO-'+reserve.seq++,sellerId:a.id,buyerId:b.id,productId:id,quantity:held.stock[id].q,status:'OPEN'});
 worldClearHouseholdMarkets(reserve,[]);
 const protects=held.stock[id].q===opening[a.id].stock&&(reserve.worldExpansion.householdSales??[]).every(r=>r.sellerId!==a.id);
 const empty=structuredClone(s);empty.world.JP.pop=0;worldClearHouseholdMarkets(empty,[]);
 const zeroDemand=!(empty.worldExpansion.householdSales??[]).some(r=>r.code==='JP');
 const monthly=structuredClone(s);S=monthly;VIEW_FIRM=monthly.playerId;render=()=>{};saveAuto=async()=>true;
 const before=monthly.monthCommitted;await runMonth();
 const normalEntry=S.monthCommitted===before+1&&(S.worldExpansion.householdSales??[]).some(r=>r.productId===id);
 worldClearHouseholdMarkets(s,[]);
 // Opening merchants can sell other products in the same month. Test
 // Tokyo's target item independently and reconcile every JP sale below.
 const receipts=s.worldExpansion.householdSales??[];
 const sales=receipts.filter(r=>r.code==='JP'&&r.productId===id&&r.cityId===cityId);
 const sum=sales.reduce((n,r)=>n+r.quantity,0);
 const conserved=city.quantity>=2&&sales.length===2&&sum===city.quantity&&sales.every(r=>r.productId===id&&r.cityId===cityId&&r.unitPrice===city.referencePrice);
 const accounted=sales.every(r=>{
  const f=company(r.sellerId,s),prev=opening[f.id];
  return prev.stock-f.stock[id].q===r.quantity&&acc(f,'cash')-prev.cash===r.quantity*r.unitPrice
   &&prev.materials-acc(f,'materials')===r.bookCost&&r.bookCost===r.quantity&&f._salesNow===r.quantity*r.unitPrice;
 });
 const macro=worldMacroInputs(s).JP.sales===receipts.filter(r=>r.code==='JP').reduce((n,r)=>n+r.quantity*r.unitPrice,0);
 const excluded=[manual,player,expensive].every(f=>f.stock[id].q===opening[f.id].stock&&acc(f,'cash')===opening[f.id].cash);
 const unchanged=JSON.stringify(s);worldClearHouseholdMarkets(s,[]);const once=JSON.stringify(s)===unchanged;
 const saved=parsePayload(savePayload(s));saved.month=4;saved.monthCommitted=ym(saved.year,4)-1;applyWorldHistory(saved);syncWorldIdentities(saved);
 const rows=worldHouseholdMarketIndex(saved,ym(saved.year,3),ym(saved.year,1)).get('JP').get(id);
 const dom=new DOMParser().parseFromString(worldMarketPanel(saved),'text/html');
 const quarter=rows.quantity===sum&&worldPhase3ShareBps([...rows.sellers].map(([sellerId,quantity])=>({sellerId,quantity}))).reduce((n,x)=>n+x.shareBps,0)===10000
  &&dom.querySelector('[data-phase3-country="JP"] [data-household-quarter]')?.textContent.includes(a.name);
 const restored=JSON.stringify(saved.worldExpansion.householdSales)===JSON.stringify(receipts)&&!check(saved).length;
 const without=structuredClone(saved);delete without.worldExpansion.householdSales;
 const observedScores=worldIndependentSectorScores(saved,'JP'),noSalesScores=worldIndependentSectorScores(without,'JP');
 const sectorResponse=observedScores.manufacturing>noSalesScores.manufacturing&&observedScores.trade>noSalesScores.trade
  &&['auto','resource','service'].every(k=>observedScores[k]===noSalesScores[k]);
 const forged=structuredClone(saved);forged.worldExpansion.householdSales.find(r=>r.journal===sales[0].journal).quantity++;
 let rejected=false;try{parsePayload(savePayload(forged))}catch(e){rejected=e.message.includes('家計向け販売');}
 const missing=structuredClone(saved);delete missing.worldExpansion.householdSales;
 let rejectedDeletion=false;try{parsePayload(savePayload(missing))}catch(e){rejectedDeletion=e.message.includes('家計向け販売の証憑');}
 // Reverse provenance must survive simultaneous deletion of the receipt and the seller marker.
 const rejectEvidence=x=>{try{parsePayload(savePayload(x));return false}catch(e){return e.message.includes('家計向け販売の証憑')}};
 const all=structuredClone(saved);delete all.worldExpansion.householdSales;
 for(const f of all.firms)delete f.householdRetailFirstJournal;
 const rejectedBoth=rejectEvidence(all);
 const one=structuredClone(saved),victim=sales[0].sellerId;
 one.worldExpansion.householdSales=one.worldExpansion.householdSales.filter(r=>r.sellerId!==victim);
 delete company(victim,one).householdRetailFirstJournal;
 const rejectedOne=rejectEvidence(one);
 const duplicate=structuredClone(saved),journal=company(victim,duplicate).journals.find(j=>j.id===sales[0].journal);
 company(manual.id,duplicate).journals.push(structuredClone(journal));
 let rejectedWrongOwner=false;
 try{worldValidateHouseholdSales(duplicate)}catch(e){rejectedWrongOwner=e.message.includes('家計向け販売の証憑')}
 return {protects,zeroDemand,normalEntry,conserved,accounted,macro,excluded,once,quarter,restored,sectorResponse,rejected,rejectedDeletion,rejectedBoth,rejectedOne,rejectedWrongOwner};
}""")
        assert all(retail.values()),retail
        print("PASS actual household retail, city conservation, B2B hold, real close, books and save:",len(retail),flush=True)
        page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Player retail opt-in'});VIEW_FIRM=S.playerId;PAGE='facilityProduction';
 render=window.phase3RetailRender;
 const f=company(S.playerId,S),p=f.plants[0];p.siteId='JP-TOK';p.kind='assembly';p.componentLines=[];
 for(const id of Object.keys(f.plans))f.plans[id]=0;
 if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 f.staff.production=40;f.staff.sales=10;f.marketPresence=['JP'];
 post(f,{materials:6},{cash:6},'検証用原料在庫','operating',S);f.stock['PRD-R23']={q:6,v:6};
 syncPlant(f);syncWorldIdentities(S);render();
}""")
        outlet=page.locator("[data-world-production]").first
        outlet.locator('select').first.select_option('PRD-C02')
        outlet.get_by_label('月間生産目標').fill('3')
        outlet.get_by_label('廃棄上限（月間・製品単位）').fill('1')
        outlet.get_by_label('家計向けに販売（消費財のみ）').check()
        outlet.get_by_role('button',name='商品生産計画を保存').click()
        assert outlet.get_by_label('家計向けに販売（消費財のみ）').is_checked()
        assert outlet.get_by_label('廃棄上限（月間・製品単位）').input_value()=='1'
        player_sale=page.evaluate("""async()=>{
 const id=S.playerId,f=company(id,S),saved=parsePayload(savePayload(S));
 const enabled=company(id,saved).plants[0].worldPlan.householdRetail;
 const old=S.monthCommitted;render=()=>{};await runMonth();
 const records=S.worldExpansion.householdSales??[],receipt=records.find(r=>r.sellerId===id&&r.productId==='PRD-C02');
 const close=S.monthCommitted===old+1&&!LAST_MONTH_DIAGNOSTIC;
 const firm=company(id,S),sold=receipt?.quantity===3&&firm.stock['PRD-C02']?.q===0&&firm.stock['PRD-R23']?.q===0;
 const quote=worldPhase3CatalogMarket(S,'MKT-14').find(x=>x.productId==='PRD-C02');
 return {enabled,close,sold,actual:quote.householdForecast>0&&quote.householdSoldQty===3&&!check(S).length};
}""")
        assert all(player_sale.values()),player_sale
        print("PASS opt-in via factory UI, real manufacturing, household settlement and shared catalog:",len(player_sale),flush=True)
        merchant_id=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Retail trade subsidiary'});render=window.phase3RetailRender;
 const parent=company(S.playerId,S),capital=60000000,payer=S.seq;
 post(parent,{investment:capital},{cash:capital},'検証用商社設立','investing',S);
 const merchant=initFirm(S,{name:'City retailer',country:'JP',industry:'trade',seedBase:600000,publicOwnership:false});
 merchant.owners=[{id:parent.id,econ:1,vote:1}];
 registerEquityLink(S,{parentId:parent.id,childId:merchant.id,ratio:1,kind:'foundation',
  considerationLocal:capital,buyerJournal:payer,childJournal:merchant.journals.find(j=>j.text==='創業資本').id,
  bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(merchant,'cash'),'JP')});
 const supplier=initFirm(S,{name:'Wholesale supplier',country:'JP',industry:'manufacturing',seedBase:2000000}),id='PRD-C02';
 for(const f of [merchant,supplier])f.plants[0].siteId='JP-TOK';
 merchant.auto=false;merchant.staff.sales=10;merchant.marketPresence=['JP'];
 post(supplier,{materials:6},{cash:6},'検証用消費財','operating',S);supplier.stock[id]={q:6,v:6};
 syncWorldIdentities(S);ensureMAState(S);
 worldLocalPhysicalDelivery(S,supplier.id,supplier.plants[0].id,merchant.id,merchant.plants[0].id,id,6,2);
 VIEW_FIRM=merchant.id;PAGE='facilityProduction';render();
 return merchant.id;
}""")
        merchant=page.locator('[data-household-outlet]').first
        merchant.get_by_label('商品').select_option('PRD-C02')
        merchant.get_by_label('月間販売上限').fill('4')
        merchant.get_by_role('button',name='販売計画を保存').click()
        assert merchant.get_by_label('月間販売上限').input_value()=='4'
        resale=page.evaluate("""async(id)=>{
 const f=company(id,S),plan=f.plants[0].householdOutlet,saved=parsePayload(savePayload(S));
 // Force the old abstract stock below its reorder point; world-mode controlled merchants must not buy it automatically.
 f.staff.sales=Math.max(f.staff.sales,Math.ceil((f.goods.TRADE?.q??0)/3)+1);
 const legacyTrial=structuredClone(S),legacyMerchant=company(id,legacyTrial),legacyQty=legacyMerchant.goods.TRADE?.q??0,legacyPurchases=legacyMerchant.journals.filter(j=>j.text==='商品仕入').length;
 laborAndPlant(legacyTrial,[],'trade');
 const manualTrade=(legacyMerchant.goods.TRADE?.q??0)===legacyQty&&legacyMerchant.journals.filter(j=>j.text==='商品仕入').length===legacyPurchases;
 const enabled=company(id,saved).plants[0].householdOutlet.quantity===4&&plan.productId==='PRD-C02'&&!f.plants[0].worldPlan;
 const p=structuredClone(S);company(id,p).plants[0].paused=true;worldClearHouseholdMarkets(p,[]);
 const paused=!(p.worldExpansion.householdSales??[]).some(r=>r.sellerId===id);
 const old=S.monthCommitted;render=()=>{};await runMonth();
 const firm=company(id,S),receipt=S.worldExpansion.householdSales?.find(r=>r.sellerId===id),delivery=S.worldExpansion.physicalDeliveries.find(r=>r.buyerId===id);
 return {enabled,paused,manualTrade,close:S.monthCommitted===old+1&&!LAST_MONTH_DIAGNOSTIC,
  sold:receipt?.quantity===4&&receipt.bookCost===8&&firm.stock['PRD-C02']?.q===2&&!firm._produced,
  linked:delivery?.quantity===6&&firm.stock['PRD-C02']?.domesticCostLayers?.[delivery.id]===2,
  restored:!check(parsePayload(savePayload(S))).length};
}""",merchant_id)
        assert all(resale.values()),resale
        print("PASS wholesale to household resale by a controlled merchant:",len(resale),flush=True)
        independent_resale=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Independent merchant retail'}),id='PRD-C02';
 const f=initFirm(s,{name:'Independent retailer',country:'JP',industry:'trade',seedBase:600000}),p=f.plants[0];
 p.siteId='JP-TOK';f.auto=true;f.staff.sales=10;f.marketPresence=['JP'];
 post(f,{materials:6},{cash:6},'検証用消費財仕入','operating',s);f.stock[id]={q:6,v:6};
 syncPlant(f);syncWorldIdentities(s);
 const opening=acc(f,'cash'),stock=acc(f,'materials'),qty=f.stock[id].q;
 const manual=structuredClone(s);company(f.id,manual).auto=false;worldClearHouseholdMarkets(manual,[]);
 const stopped=structuredClone(s);company(f.id,stopped).plants[0].householdOutlet={productId:id,quantity:0};worldClearHouseholdMarkets(stopped,[]);
 const held=structuredClone(s);
 held.worldExpansion.internationalOrders.push({id:'IO-'+held.seq++,sellerId:f.id,buyerId:s.playerId,productId:id,quantity:qty,status:'OPEN'});
 worldClearHouseholdMarkets(held,[]);
 const absent=z=>!(z.worldExpansion.householdSales??[]).some(r=>r.sellerId===f.id)&&company(f.id,z).stock[id].q===qty;
 const twin=structuredClone(s);worldClearHouseholdMarkets(s,[]);worldClearHouseholdMarkets(twin,[]);
 const row=(s.worldExpansion.householdSales??[]).find(r=>r.sellerId===f.id);
 const saved=parsePayload(savePayload(s)),restored=company(f.id,saved);
 const same=JSON.stringify(s)===JSON.stringify(twin);
 return {manual:absent(manual),explicitStop:absent(stopped),reserved:absent(held),deterministic:same,
  actual:!!row&&row.quantity>0&&row.quantity<=qty&&f.stock[id].q===qty-row.quantity&&acc(f,'cash')-opening===row.quantity*row.unitPrice&&stock-acc(f,'materials')===row.bookCost,
  noPersistentPlan:!p.householdOutlet&&!restored.plants[0].householdOutlet,
  restore:!check(saved).length&&JSON.stringify(saved.worldExpansion.householdSales)===JSON.stringify(s.worldExpansion.householdSales)};
}""")
        assert all(independent_resale.values()),independent_resale
        print("PASS independent merchant stock resale and manual/contract protections:",len(independent_resale),flush=True)
        auto_wholesale=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Independent wholesale and retail'}),id='PRD-C02';
 // Isolate the two firms for exact bilateral cash and quantity assertions.
 // The seeded world also contains independent competing merchants.
 for(const f of s.firms)f.auto=false;
 const buyer=initFirm(s,{name:'Wholesale buyer',country:'JP',industry:'trade',seedBase:600000});
 const seller=initFirm(s,{name:'Wholesale supplier',country:'JP',industry:'manufacturing',seedBase:600000});
 const bp=buyer.plants[0],sp=seller.plants[0];
 for(const f of [buyer,seller]){f.plants[0].siteId='JP-TOK';f.auto=true;f.staff.sales=10;f.marketPresence=['JP'];}
 bp.householdOutlet={productId:id,quantity:4};
 const stock=6;post(seller,{materials:stock},{cash:stock},'検証用卸売在庫','operating',s);seller.stock[id]={q:stock,v:stock};
 syncPlant(buyer);syncPlant(seller);syncWorldIdentities(s);
 const cash=acc(buyer,'cash'),sellerCash=acc(seller,'cash'),opening=seller.stock[id].q;
 const clone=()=>structuredClone(s),blocked=z=>worldPlanSameSitePurchases(z).every(r=>r.buyerId!==buyer.id)&&!company(buyer.id,z).stock[id]?.q;
 const manual=clone();company(buyer.id,manual).auto=false;
 const stop=clone();company(buyer.id,stop).plants[0].householdOutlet.quantity=0;
 const reserve=clone();reserve.worldExpansion.internationalOrders.push({id:'IO-'+reserve.seq++,sellerId:seller.id,buyerId:s.playerId,productId:id,quantity:stock,status:'OPEN'});
 const expensive=clone(),es=company(seller.id,expensive),market=WORLD_MARKET_BY_ID.get('MKT-14');
 const quote=worldPhase3ConsumerQuoteForEngine(s,market,id,'JP').cities.find(c=>c.cityId===WORLD_SITE_CITIES['JP-TOK']);
 const value=stock*(quote.referencePrice+1);post(es,{materials:value-stock},{cash:value-stock},'検証用原価増加','operating',expensive);es.stock[id].v=value;
 const protection=blocked(manual)&&blocked(stop)&&blocked(reserve)&&blocked(expensive);
 const automatic=clone();delete company(buyer.id,automatic).plants[0].householdOutlet;
 const autonomous=worldPlanSameSitePurchases(automatic).some(r=>r.buyerId===buyer.id&&r.productId===id&&r.quantity>0);
 // Reserved consumer stock cannot be sold; another viable product must remain procurable.
 const heldLine=clone(),hb=company(buyer.id,heldLine),hs=company(seller.id,heldLine),otherId='PRD-C01';
 delete hb.plants[0].householdOutlet;
 post(hb,{materials:4},{cash:4},'検証用予約在庫','operating',heldLine);hb.stock[otherId]={q:4,v:4};
 heldLine.worldExpansion.internationalOrders.push({id:'IO-'+heldLine.seq++,sellerId:hb.id,buyerId:heldLine.playerId,productId:otherId,quantity:4,status:'OPEN'});
 const heldCash=acc(hb,'cash'),heldReceipts=worldPlanSameSitePurchases(heldLine).filter(r=>r.buyerId===hb.id);
 const reservedLine=heldReceipts.length===1&&heldReceipts[0].productId===id&&hb.stock[otherId].q===4
  &&heldCash-acc(hb,'cash')===heldReceipts[0].amount&&hs.stock[id].q===stock-heldReceipts[0].quantity;
 const freeLine=clone(),fb=company(buyer.id,freeLine);
 delete fb.plants[0].householdOutlet;
 post(fb,{materials:4},{cash:4},'検証用販売在庫','operating',freeLine);fb.stock[otherId]={q:4,v:4};
 const freeFirst=worldPlanSameSitePurchases(freeLine).every(r=>r.buyerId!==fb.id);
 // Reserved stock of the very same consumer line is not free retail stock.
 const sameLine=clone(),sb=company(buyer.id,sameLine),sseller=company(seller.id,sameLine);
 delete sb.plants[0].householdOutlet;sb.plants[0].capacity=4;sb.plants[0].condition=100;
 post(sb,{materials:4},{cash:4},'検証用同一品目予約在庫','operating',sameLine);sb.stock[id]={q:4,v:4};
 sameLine.worldExpansion.internationalOrders.push({id:'IO-'+sameLine.seq++,sellerId:sb.id,buyerId:sameLine.playerId,productId:id,quantity:4,status:'OPEN'});
 const sbcash=acc(sb,'cash'),sbc=acc(sseller,'cash'),sr=worldPlanSameSitePurchases(sameLine).filter(r=>r.buyerId===sb.id);
 const reservedSame=sr.length===1&&sr[0].quantity===4&&sb.stock[id].q===8&&sseller.stock[id].q===2&&sbcash-acc(sb,'cash')===sr[0].amount&&acc(sseller,'cash')-sbc===sr[0].amount;
 worldClearHouseholdMarkets(sameLine,[]);
 const sameSale=(sameLine.worldExpansion.householdSales??[]).find(r=>r.sellerId===sb.id&&r.productId===id);
 const sameResale=reservedSame&&sameSale?.quantity===4&&sb.stock[id].q===4;
 // A real retail receipt closes the month for both configured and autonomous merchants.
 const closed=clone(),clb=company(buyer.id,closed),retailer=initFirm(closed,{name:'Already cleared retailer',country:'JP',industry:'trade',seedBase:600000});
 delete clb.plants[0].householdOutlet;
 retailer.plants[0].siteId='JP-TOK';retailer.auto=true;retailer.staff.sales=10;retailer.marketPresence=['JP'];
 post(retailer,{materials:4},{cash:4},'検証用小売在庫','operating',closed);retailer.stock[otherId]={q:4,v:4};
 syncPlant(retailer);syncWorldIdentities(closed);worldClearHouseholdMarkets(closed,[]);
 const closedSnapshot=JSON.stringify(closed),afterClose=(closed.worldExpansion.householdSales??[]).some(r=>r.sellerId===retailer.id)&&worldPlanSameSitePurchases(closed).every(r=>r.buyerId!==clb.id)&&JSON.stringify(closed)===closedSnapshot;
 // A separate competing-buyer case must reconcile the full set of real receipts,
 // rather than attribute every supplier movement to the focal merchant.
 const competing=clone(),other=initFirm(competing,{name:'Second wholesale buyer',country:'JP',industry:'trade',seedBase:600000});
 other.plants[0].siteId='JP-TOK';other.auto=true;other.staff.sales=10;other.marketPresence=['JP'];
 other.plants[0].householdOutlet={productId:id,quantity:4};syncPlant(other);syncWorldIdentities(competing);
 const cs=company(seller.id,competing),cb=company(buyer.id,competing);
 const priorCash=new Map([cb,other].map(f=>[f.id,acc(f,'cash')])),beforeSupplier=acc(cs,'cash');
 const capped=structuredClone(competing),originalPop=capped.world.JP.pop;
 capped.world.JP.pop=originalPop*.0025;
 const limit=worldPhase3ConsumerQuoteForEngine(capped,market,id,'JP').cities.find(c=>c.cityId===WORLD_SITE_CITIES['JP-TOK']).quantity;
 const capReceipts=worldPlanSameSitePurchases(capped).filter(x=>x.sellerId===seller.id&&x.productId===id);
 const third=initFirm(capped,{name:'Third wholesale buyer',country:'JP',industry:'trade',seedBase:600000});
 third.plants[0].siteId='JP-TOK';third.auto=true;third.staff.sales=10;third.marketPresence=['JP'];third.plants[0].householdOutlet={productId:id,quantity:4};syncPlant(third);syncWorldIdentities(capped);
 const repeat=worldPlanSameSitePurchases(capped).filter(x=>x.sellerId===seller.id&&x.productId===id);
 const cityCap=limit>4&&limit<stock&&capReceipts.length===2&&capReceipts.reduce((n,x)=>n+x.quantity,0)===limit
  &&repeat.length===0&&company(seller.id,capped).stock[id].q===stock-limit;
 capped.world.JP.pop=originalPop;
 const capRestore=!check(parsePayload(savePayload(capped))).length;
 const multi=worldPlanSameSitePurchases(competing).filter(x=>x.sellerId===seller.id&&x.productId===id);
 const totalQty=multi.reduce((n,x)=>n+x.quantity,0),totalAmount=multi.reduce((n,x)=>n+x.amount,0);
 const competition=multi.length===2&&new Set(multi.map(x=>x.buyerId)).size===2&&totalQty===stock&&cs.stock[id].q===stock-totalQty&&acc(cs,'cash')-beforeSupplier===totalAmount
  &&multi.every(x=>x.quantity>0&&x.quantity<=4&&company(x.buyerId,competing).stock[id].q===x.quantity&&priorCash.get(x.buyerId)-acc(company(x.buyerId,competing),'cash')===x.amount)
  &&!check(parsePayload(savePayload(competing))).length;
 const receipts=worldPlanSameSitePurchases(s),r=receipts.find(x=>x.buyerId===buyer.id);
 const bought=!!r&&r.quantity===4&&r.sellerId===seller.id&&buyer.stock[id].q===4&&seller.stock[id].q===opening-4&&cash-acc(buyer,'cash')===r.amount&&acc(seller,'cash')-sellerCash===r.amount;
 const snapshot=JSON.stringify(s),once=worldPlanSameSitePurchases(s).every(x=>x.buyerId!==buyer.id)&&JSON.stringify(s)===snapshot;
 worldClearHouseholdMarkets(s,[]);
 const sold=(s.worldExpansion.householdSales??[]).find(x=>x.sellerId===buyer.id&&x.productId===id);
 const resale=!!sold&&sold.quantity===4&&sold.bookCost===r.amount&&acc(buyer,'cash')-cash===sold.quantity*sold.unitPrice-r.amount;
 const restore=!check(parsePayload(savePayload(s))).length;
 return {protection,autonomous,bought,once,resale,restore,competition,cityCap,capRestore,reservedLine,freeFirst,reservedSame,sameResale,afterClose};
}""")
        assert all(auto_wholesale.values()),auto_wholesale
        print("PASS independent merchant funded same-site wholesale and retail, protection and save:",len(auto_wholesale),flush=True)
        configured_wholesale=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Multi-product wholesale'});
 for(const f of s.firms)f.auto=false;
 const b=initFirm(s,{name:'Retail outlets',country:'JP',industry:'trade',seedBase:600000});
 const a=initFirm(s,{name:'First supplier',country:'JP',industry:'manufacturing',seedBase:600000});
 const c=initFirm(s,{name:'Second supplier',country:'JP',industry:'manufacturing',seedBase:600000});
 const d=initFirm(s,{name:'Other city supplier',country:'JP',industry:'manufacturing',seedBase:600000});
 const ids=['PRD-C02','PRD-C01'];
 for(const f of [b,a,c,d]){f.auto=true;f.staff.sales=10;f.marketPresence=['JP'];f.plants[0].siteId=f===d?'JP-NGO':'JP-TOK';}
 const p=b.plants[0];p.householdOutlet={productId:ids[0],quantity:4};
 b.plants.push({...structuredClone(p),id:'P-MERCHANT-OTHER-PRODUCT',householdOutlet:{productId:ids[1],quantity:3}});
 b.plants.push({...structuredClone(p),id:'P-MERCHANT-OTHER-CITY',siteId:'JP-NGO',householdOutlet:{productId:ids[0],quantity:3}});
 const put=(f,id,q)=>{post(f,{materials:q},{cash:q},'検証用卸売在庫','operating',s);f.stock[id]={q,v:q};};
 put(a,ids[0],2);put(c,ids[0],2);put(a,ids[1],3);put(d,ids[0],3);
 for(const f of [b,a,c,d])syncPlant(f);syncWorldIdentities(s);
 // An earlier receipt must not suppress other configured products or destinations.
 const resumed=structuredClone(s),rb=company(b.id,resumed),ra=company(a.id,resumed);
 const rcash=acc(rb,'cash'),acash=acc(ra,'cash');
 const priorReceipt=worldLocalPhysicalDelivery(resumed,ra.id,ra.plants[0].id,rb.id,rb.plants[0].id,ids[0],2,2);
 const continuation=worldPlanSameSitePurchases(resumed).filter(r=>r.buyerId===rb.id);
 const resumedQuantities=rb.stock[ids[0]]?.q===7&&rb.stock[ids[1]]?.q===3
  &&continuation.filter(r=>r.productId===ids[0]&&r.siteId==='JP-TOK').reduce((n,r)=>n+r.quantity,0)===2
  &&continuation.filter(r=>r.productId===ids[0]&&r.siteId==='JP-NGO').reduce((n,r)=>n+r.quantity,0)===3
  &&continuation.filter(r=>r.productId===ids[1]).reduce((n,r)=>n+r.quantity,0)===3;
 const resumedCash=rcash-acc(rb,'cash')===priorReceipt.amount+continuation.reduce((n,r)=>n+r.amount,0)
  &&acc(ra,'cash')-acash===priorReceipt.amount+continuation.filter(r=>r.sellerId===ra.id).reduce((n,r)=>n+r.amount,0);
 const resumedSnapshot=JSON.stringify(resumed),resumedOnce=worldPlanSameSitePurchases(resumed).every(r=>r.buyerId!==rb.id)&&JSON.stringify(resumed)===resumedSnapshot;
 const resumedRestore=!check(parsePayload(savePayload(resumed))).length;
 worldClearHouseholdMarkets(resumed,[]);
 const resumedRetail=(resumed.worldExpansion.householdSales??[]).filter(r=>r.sellerId===rb.id).reduce((n,r)=>n+r.quantity,0)===10
  &&worldPlanSameSitePurchases(resumed).every(r=>r.buyerId!==rb.id)&&!check(parsePayload(savePayload(resumed))).length;
 const before=acc(b,'cash'),rs=worldPlanSameSitePurchases(s).filter(r=>r.buyerId===b.id);
 const counts=(id,site)=>rs.filter(r=>r.productId===id&&r.siteId===site).reduce((n,r)=>n+r.quantity,0);
 const byProduct=counts(ids[0],'JP-TOK')===4&&counts(ids[1],'JP-TOK')===3;
 const byCity=counts(ids[0],'JP-NGO')===3;
 const split=rs.filter(r=>r.productId===ids[0]&&r.siteId==='JP-TOK').length===2;
 const cost=rs.reduce((n,r)=>n+r.amount,0),funded=before-acc(b,'cash')===cost&&b.stock[ids[0]].q===7&&b.stock[ids[1]].q===3;
 const once=worldPlanSameSitePurchases(s).every(r=>r.buyerId!==b.id);
 const restore=!check(parsePayload(savePayload(s))).length;
 worldClearHouseholdMarkets(s,[]);
 const sold=(s.worldExpansion.householdSales??[]).filter(r=>r.sellerId===b.id);
 const retail=sold.reduce((n,r)=>n+r.quantity,0)===10&&sold.reduce((n,r)=>n+r.bookCost,0)===cost;
 const afterClose=worldPlanSameSitePurchases(s).every(r=>r.buyerId!==b.id);
 const clean=!check(s).length&&!consolidate(s).errors.length&&!check(parsePayload(savePayload(s))).length;
 return {byProduct,byCity,split,funded,once,restore,retail,afterClose,clean,resumedQuantities,resumedCash,resumedOnce,resumedRestore,resumedRetail};
}""")
        assert len(configured_wholesale)==14 and all(configured_wholesale.values()),configured_wholesale
        print("PASS multi-product, multi-site configured wholesale and continuation: 14/14",flush=True)
        legacy_clearing=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Legacy shared goods demand',era:2020});
 const a=initFirm(s,{name:'Trade A',country:'JP',industry:'trade',seedBase:2000000}),b=initFirm(s,{name:'Trade B',country:'JP',industry:'trade',seedBase:2000000});
 for(const f of s.firms){f.marketThisMonth={};if(f!==a&&f!==b)f.marketPresence=f.marketPresence.filter(x=>x!=='JP');}
 for(const f of [a,b]){f.marketPresence=['JP'];f._salesNow=0;f._unitsNow=0;syncPlant(f);}
 syncWorldIdentities(s);s.world.JP.demand=40;
 const opening=new Map([a,b].map(f=>[f.id,{q:f.goods.TRADE.q,v:f.goods.TRADE.v,cash:acc(f,'cash'),ar:acc(f,'ar'),sales:acc(f,'sales'),cogs:acc(f,'cogs')}]));
 const rows=worldClearLegacyGoodsMarket(s,'JP',[]),goods=rows.filter(r=>r.productId==='TRADE');
 const conservation=goods.length===2&&goods.reduce((n,r)=>n+r.quantity,0)===10;
 const actual=goods.every(r=>{const f=company(r.sellerId,s),o=opening.get(f.id),cost=o.v-f.goods.TRADE.v;
  return o.q-f.goods.TRADE.q===r.quantity&&acc(f,'cogs')-o.cogs===cost
   &&acc(f,'cash')-o.cash+acc(f,'ar')-o.ar===o.sales-acc(f,'sales')
   &&f.marketThisMonth.JP.models.TRADE.units===r.quantity;});
 const before=JSON.stringify(s),once=worldClearLegacyGoodsMarket(s,'JP',[]).length===0&&JSON.stringify(s)===before;
 const clean=!check(s).length;
 return {conservation,actual,once,clean};
}""")
        assert all(legacy_clearing.values()),legacy_clearing
        print("PASS legacy competing merchants share national demand, actual journals and repeat protection:",len(legacy_clearing),flush=True)
        raw_reservations=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Raw reservation market protection',era:2020});
 const seller=initFirm(s,{name:'Reserved raw supplier',country:'JP',industry:'resource',seedBase:2000000});
 const buyer=company(s.playerId,s),other=initFirm(s,{name:'Second raw buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 for(const f of s.firms){f.marketThisMonth={};if(f!==seller)f.marketPresence=f.marketPresence.filter(c=>c!=='JP');}
 seller.marketPresence=['JP'];seller._salesNow=0;seller._unitsNow=0;
 ensureRawV032(seller);syncPlant(seller);syncWorldIdentities(s);
 const type='steel',key=rawKeyV032(type),id='CORP:'+seller.id+':'+type,bin=seller.goods[key];
 const qty=10,value=10000;
 post(seller,{goods:value},{cash:value},'Test funded raw inventory','operating',s);bin.q+=qty;bin.v+=value;
 ensureSupplyNetwork(s);
 const initial=bin.q,month=ym(s.year,s.month),shipments=[];
 // Distinct legal buyer records with the production supplier ID format.
 for(const [f,q] of [[buyer,3],[other,4]]){
  ensureNetwork(f,s);
  const shipment={id:'SHIP'+s.seq++,type,origin:'JP',supplierId:id,qty:q,totalBase:q*1000,due:month+1,npcReserved:false};
  f.supply.inbound.push(shipment);shipments.push([f,shipment.id]);
 }
 const holds=worldLegacyRawCommitments(s);
 const aggregate=holds.get(rawCommitmentKeyV032(id,type))===7&&rawCommittedV032(s,id,type)===7
  &&!holds.has(rawCommitmentKeyV032(id,'rubber'));
 s.world.JP.demand=40;
 const rows=worldClearLegacyGoodsMarket(s,'JP',[],holds).filter(r=>r.productId===key);
 const protectedStock=rows.length===1&&rows[0].quantity===initial-7&&bin.q===7;
 const before=JSON.stringify(s),repeat=worldClearLegacyGoodsMarket(s,'JP',[],holds).length===0&&JSON.stringify(s)===before;
 // Remove only the two fixture commitments to simulate their cancellation.
 for(const [f,shipId] of shipments)f.supply.inbound=f.supply.inbound.filter(t=>t.id!==shipId);
 const released=worldClearLegacyGoodsMarket(s,'JP',[]).filter(r=>r.productId===key);
 return {aggregate,protectedStock,repeat,released:released.length===1&&released[0].quantity===7&&bin.q===0&&bin.v===0,
  accounted:seller.marketThisMonth.JP.models[key].units===initial&&!check(s).length};
}""")
        assert all(raw_reservations.values()),raw_reservations
        print("PASS shared raw commitment index, reserved inventory, cancellation and actual sale:",len(raw_reservations),flush=True)
        legacy_index=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Shared market membership',era:2020}),foreign=Object.keys(s.world).find(c=>c!=='JP');
 const a=initFirm(s,{name:'Multi-market merchant',country:'JP',industry:'trade',seedBase:2000000});
 for(const f of s.firms){f.marketThisMonth={};if(f!==a)f.marketPresence=f.marketPresence.filter(c=>c!=='JP'&&c!==foreign);}
 a.marketPresence=['JP',foreign];a._salesNow=0;a._unitsNow=0;syncPlant(a);syncWorldIdentities(s);
 s.world.JP.demand=40;s.world[foreign].demand=400;
 const baseline=structuredClone(s),index=worldLegacyGoodsMarketIndex(s),holds=worldLegacyRawCommitments(s),opening=a.goods.TRADE.q;
 const membership=index.get('JP').firms.length===1&&index.get(foreign).firms[0]===a;
 const first=worldClearLegacyGoodsMarket(s,'JP',[],holds,index);
 const snapshot=JSON.stringify(s),repeat=worldClearLegacyGoodsMarket(s,'JP',[],holds,index).length===0&&snapshot===JSON.stringify(s);
 const second=worldClearLegacyGoodsMarket(s,foreign,[],holds,index);
 worldClearLegacyGoodsMarket(baseline,'JP',[]);worldClearLegacyGoodsMarket(baseline,foreign,[]);
 return {membership,repeat,equivalence:JSON.stringify(s)===JSON.stringify(baseline),
  physical:first.reduce((n,r)=>n+r.quantity,0)===10&&second.reduce((n,r)=>n+r.quantity,0)===opening-10&&a.goods.TRADE.q===0,
  accounting:!check(s).length};
}""")
        assert all(legacy_index.values()),legacy_index
        print("PASS indexed multi-country legacy clearing, live stock and exact direct equivalence:",len(legacy_index),flush=True)
        legacy_quarter=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Legacy quarterly share audit',era:2020});
 const firms=s.firms.filter(f=>f.models?.length>=1).slice(0,2),[a,b]=firms;
 if(!a||!b)throw Error('missing vehicle firms');
 const start=ym(s.year,1);
 s.month=4;s.monthCommitted=start+2;
 for(const f of [a,b]){f.marketHistory=[];f.marketThisMonth={};}
 // Use the production sale recorder, with explicit closed-month snapshots.
 registerMarketSale(a,'JP',a.models[0].id,2,200,s);
 registerMarketSale(b,'JP',b.models[0].id,6,600,s);
 registerMarketSale(a,'JP','AGENCY',20,100,s);
 registerMarketSale(a,'JP','RAW:iron',3,30,s);
 for(const f of [a,b]){f.marketHistory.push({month:start,markets:structuredClone(f.marketThisMonth)});f.marketThisMonth={};}
 registerMarketSale(a,'JP',a.models[0].id,99,9900,s);
 a.marketHistory.push({month:start+3,markets:structuredClone(a.marketThisMonth)});
 const before=JSON.stringify(s),rows=worldPhase3LegacyQuarterShares(s,'JP'),v=rows.find(r=>r.productId==='LEGACY-VEHICLE');
 const actual=v?.totalQuantity===8&&v.sellers.find(x=>x.sellerId===a.id)?.shareBps===2500&&v.sellers.find(x=>x.sellerId===b.id)?.shareBps===7500;
 const separate=rows.find(r=>r.productId==='LEGACY-RAW:iron')?.totalQuantity===3&&!rows.some(r=>r.productId.includes('AGENCY'));
 const observed=worldPhase3ObservedFirmQuarterShares(s).get(a.id)?.channels.some(x=>x.productId==='LEGACY-VEHICLE'&&x.shareBps===2500&&x.channel==='legacy');
 const clone=structuredClone(s);clone.month=3;
 const boundary=worldPhase3LegacyQuarterShares(clone,'JP').length===0;
 const readOnly=JSON.stringify(s)===before;
 const panel=worldMarketPanel(s).includes('data-legacy-quarter');
 return {actual,separate,observed,boundary,readOnly,panel};
}""")
        assert all(legacy_quarter.values()),legacy_quarter
        print("PASS completed legacy vehicle and merchandise shares, observed acquisition input and UI:",len(legacy_quarter),flush=True)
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
