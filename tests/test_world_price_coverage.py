"""SPEC-010/052/089: one opening quarter, independent offers and local retail feedback."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
            args=["--no-sandbox"],
        )
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        result = page.evaluate("""()=>{
 const checkTrue=(v,k)=>{if(!v)throw Error(k)};
 const ignored=fn=>{try{fn()}catch{return true}return false};
 const run=country=>{
  const s=newWorldGame({country,era:2020,name:'Corporate pricing'}),buyer=company(s.playerId,s),
   routeId=country==='JP'?'RAIL-JP-TOK-NGO':'RAIL-UK-LON-FR-PAR',route=WORLD_PASSENGER_ROUTES[routeId];
  const p=initFirm(s,{name:'Service',country,industry:'service',seedBase:1000000});
  const origin=buyer.plants[0],source=p.plants[0],root=buyer.id;
  const add=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証現物','operating',s);f.stock[id]={q,v}};
  const move=m=>{s.month=m;s.monthCommitted=ym(s.year,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
  source.siteId=origin.siteId=route.from;
  const dest={...structuredClone(origin),id:'P-PQ-D',siteId:route.to};buyer.plants.push(dest);
  p.staff.sales=buyer.staff.sales=6;p.staff.research=6;buyer.staff.designEngineers=1;
  p.auto=true;syncPlant(p);syncPlant(buyer);syncWorldIdentities(s);
  const schedule=(f,id)=>worldCapacityPriceReference(s,f,id);
  const id=route.productId;
  checkTrue(!schedule(p,id),'no offer without fleet');
  s.playerId=p.id;
  p.research.tree.done=[...new Set([...p.research.tree.done,'energy-1'])];
  add(p,'PRD-E04',1,200);add(p,'PRD-R04',2,40);add(p,'PRD-E16',1,100);
  worldInstallGenerator(s,p.id,source.id);worldGeneratePower(s,p.id,source.id,2);
  worldInstallPassengerFleet(s,p.id,source.id);
  worldSetCatalogMarkup(s,p,2300);
  s.playerId=root;
  const before=JSON.stringify(s),fare=schedule(p,id),train=schedule(p,'PRD-S09');
  checkTrue([fare,train].every(x=>x.basis==='LAUNCH_FORECAST'&&x.price===worldCatalogDesiredPrice(x.costValue,x.costQuantity,500))
    &&JSON.stringify(s)===before,'preview writes state');
  checkTrue(!worldTrainingQuote(s,buyer,p,1,train.price-1),'budget not enforced');
  const policy=buyer.partOperations.engineering.policy;
  policy.trainingProviderId=p.id;policy.trainingBase=200000;
  const cash=acc(p,'cash');
  processEngineering(s,buyer);
  checkTrue(acc(p,'cash')===cash+train.price&&p.capacityLaunchPrices['PRD-S09'].price===train.price,'training receipt '+train.price);
  const book=()=>worldBookPassengerTrip(s,root,routeId,origin.id,dest.id,1,p.id,source.id);
  const trip=book();worldFinishPassengerTrips(s);
  checkTrue(trip.status==='ARRIVED'&&trip.fare===fare.price&&acc(p,'cash')===cash+train.price+trip.fare,'fare');
  p.staff.sales++;p.staff.research++;
  const copy=parsePayload(savePayload(s)),other=company(p.id,copy);
  checkTrue(worldCapacityOffer(copy,other,id)===fare.price&&worldCapacityOffer(copy,other,'PRD-S09')===train.price,'changed during quarter');
  other.capacityLaunchPrices[id].maintenance++;
  checkTrue(ignored(()=>parsePayload(savePayload(copy))),'tamper');
  post(p,{labor:10000},{cash:10000},'実績労務','operating',s);
  move(4);worldRefreshCatalogDesiredPrices(s);
  for(const ref of [id,'PRD-S09']){
   const op=worldCurrentQuarterCatalogOperatingPrice(s,p,ref);
   checkTrue(op&&op.price===worldCatalogDesiredPrice(op.cost,op.quantity,2300)&&schedule(p,ref).price===op.price,'observed '+ref);
  }
  p.auto=false;
  checkTrue(worldCapacityOffer(s,p,id)===null&&trip.fare===fare.price,'contract changed');
  return check(parsePayload(savePayload(s)));
 };
 const s=newWorldGame({country:'JP',era:2020,name:'City supply'}),buyer=company(s.playerId,s);
 const p=initFirm(s,{country:'JP',name:'Storage',industry:'trade',seedBase:2000000});
 p.auto=true;p.plants[0].siteId=buyer.plants[0].siteId='JP-YOK';
 p.research.tree.done=[...new Set([...p.research.tree.done,'production-1'])];
 s.playerId=p.id;
 post(p,{materials:1200},{cash:1200},'保管設備','operating',s);p.stock['PRD-E20']={q:1,v:1200};
 const depot=worldInstallDomesticWarehouse(s,p.id,p.plants[0].id,'JP-YOKOHAMA-SHINKO');
 s.playerId=buyer.id;
 post(buyer,{materials:300},{cash:300},'寄託品','operating',s);buyer.stock['PRD-R19']={q:3,v:300};
 syncPlant(buyer);syncPlant(p);syncWorldIdentities(s);
 const quote=worldCapacityOffer(s,p,'PRD-S04');
 const store=fee=>worldStartStorageService(s,buyer.id,buyer.plants[0].id,depot.id,'PRD-R19',3,1,fee);
 checkTrue(ignored(()=>store(quote-1))&&!p.capacityLaunchPrices,'storage rejection');
 const t=store(Math.max(quote,10000));checkTrue(p.capacityLaunchPrices['PRD-S04'].price===quote,'storage acceptance');
 const shop=initFirm(s,{country:'JP',name:'Retail',industry:'trade',seedBase:1800000});
 shop.auto=true;shop.plants[0].siteId='JP-TOK';syncPlant(shop);syncWorldIdentities(s);
 const key='PRD-C02',city=WORLD_SITE_CITIES['JP-TOK'];
 const retail=()=>worldPhase3ConsumerQuote(s,'MKT-14',key).cities.find(c=>c.cityId===city);
 const start=retail();
 post(shop,{materials:3},{cash:3},'小売購入','operating',s);
 shop.stock[key]={q:3,v:3};
 shop.plants[0].householdOutlet={productId:key,quantity:1};shop.staff.sales=3;
 worldClearHouseholdMarkets(s);
 checkTrue(start.quantity>3&&s.worldExpansion.householdSales.some(x=>x.sellerId===shop.id&&x.unitPrice===start.referencePrice),'opening city sale');
 s.month=2;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 worldFinishStorageServices(s);
 const next=retail();
 checkTrue(t.closedAt===s.monthCommitted+1&&t.unitFee===Math.max(quote,10000),'custody terms');
 const base=structuredClone(s);delete base.worldExpansion.householdSales;
 const baseline=worldPhase3ConsumerQuote(base,'MKT-14',key).cities;
 checkTrue(next.referencePrice>baseline.find(c=>c.cityId===city).referencePrice&&
   worldPhase3ConsumerQuote(s,'MKT-14',key).cities.every(c=>c.cityId===city||c.referencePrice===baseline.find(x=>x.cityId===c.cityId).referencePrice),'pressure leaked');
 worldClearHouseholdMarkets(s);
 checkTrue(s.worldExpansion.householdSales.some(x=>x.month===ym(s.year,s.month)&&x.sellerId===shop.id&&x.unitPrice===next.referencePrice),'regional price not posted');
 return [run('JP'),run('UK'),check(parsePayload(savePayload(s)))];
}""")
        assert result == [[], [], []], result
        brand = page.evaluate("""()=>{
 const state=year=>newWorldGame({country:'US',name:'Brand',era:year});
 const s=state(1900),us=company(s.playerId,s),later=state(2020),other=company(later.playerId,later);
 const basis=us.brandOrigin,model=us.models[0],score=()=>segmentCompatibility(us,model,'mass',s,'US');
 const reference=score();
 us.brand.US+=10;
 const raised=score();
 const advertised=basis.bps===worldBrandWeight(us)&&raised>reference;
 model.mergerBrandOrigin=other.brandOrigin;
 const retained=Math.abs(score()/raised-other.brandOrigin.bps/basis.bps)<1e-9;
 delete model.mergerBrandOrigin;
 const year=worldBrandOrigin('US',2050);
 const legacy=structuredClone(s);delete legacy.worldExpansion.brandOriginVersion;
 for(const f of legacy.firms)delete f.brandOrigin;
 const old=parsePayload(savePayload(legacy));
 const offers=[{id:'a',f:us,target:10000},{id:'b',f:other,target:10000}];
 const demand=worldAllocateBrandedOffers(offers,10000);
 offers[0].target=1;
 const limited=worldAllocateBrandedOffers(offers,10001);
 const bad=structuredClone(s);company(us.id,bad).brandOrigin.bps++;
 let rejected=false;try{parsePayload(savePayload(bad))}catch(e){rejected=e.message.includes('ブランド')}
 const restored=parsePayload(savePayload(s)),f=company(us.id,restored);
 return {advertised,retained,rejected,legacy:worldBrandWeight(company(us.id,old))===10000,
  dated:basis.bps!==other.brandOrigin.bps&&basis.referenceYear===1900&&year.referenceYear<=2022,
  demand:demand.get('a')+demand.get('b')===10000&&demand.get('a')!==demand.get('b')&&limited.get('a')===1,
  history:worldBrandPanel(f).includes('1900')&&worldBrandWeight(f)===basis.bps&&!check(restored).length};
}""")
        assert all(brand.values()), brand
        print("PASS fixed founding-market brand weight, recognition, sales and legacy saves", brand)
        assert not errors, errors
        browser.close()
        print("PASS quarterly training, passenger and storage offers, trade terms and city retail settlement")


if __name__ == "__main__":
    main()
