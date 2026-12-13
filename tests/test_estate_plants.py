"""SPEC-026/060: real specialist and service purchases, audit and month close."""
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
        result = page.evaluate("""async()=>{
 const outcomes=[];
 for(const kind of ['engine','body','components','service']){
  const s=newWorldGame({country:'JP',name:'Estate '+kind});
  const specialist=kind!=='service',industry=specialist?'manufacturing':'service';
  const setup=name=>{
   const f=initFirm(s,{name,country:'JP',industry,seedBase:2000000});
   ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);return f;
  };
  const seller=setup('Withdrawn'),buyer=setup('Acquirer'),p=seller.plants[0];
  for(const f of s.firms)f.auto=f===buyer;
  if(specialist){
   const used=["steel","rubber"].reduce((n,key)=>n+consume(seller,key,seller.stock[key].q),0);
   post(seller,{cogs:used},{materials:used},"材料使用","operating",s);
   p.kind=kind;ensureFactoryV21(seller);seller.factoryOps.plans[p.id]=3;
   buyer.factoryOps.mode='detailed';
  }
  seller.lifecycle.phase='withdrawn';seller.lifecycle.exited=ym(s.year,s.month);
  buyer.monthly.profit=10000;buyer.staff.production=200;
  buyer.competitive.annualCapexBudgetBase=100000000;buyer.competitive.reserveBase=0;
  post(buyer,{cash:1000000000},{capital:1000000000},'検証資金','financing',s);
  post(seller,{depreciation:1234},{accdep:1234},'償却','operating',s);
  syncPlant(seller);syncWorldIdentities(s);
  const cash=acc(seller,'cash'),funds=acc(buyer,'cash'),book=acc(seller,'ppe'),ppe=acc(buyer,'ppe');
  const expected=Math.round((book-1234)*.8*p.condition/100);
  const blocked=structuredClone(s);
  company(buyer.id,blocked).competitive.annualCapexBudgetBase=0;
  processBankruptcyLiquidations(blocked,[]);
  if(company(seller.id,blocked).plants.length!==1||acc(company(buyer.id,blocked),'cash')!==funds)
   throw Error('budget bypass: '+kind);
  processBankruptcyLiquidations(s,[]);
  const e=s.bankruptcyLiquidations.find(x=>x.firmId===seller.id),r=e?.plantSales?.[0];
  if(!r||r.price!==expected||r.buyerId!==buyer.id||e.remainingPlants||e.proceedsLocal!==expected)
   throw Error('sale: '+kind+' '+JSON.stringify(e));
  if(acc(seller,'cash')!==cash+expected||acc(buyer,'cash')!==funds-expected||
     acc(seller,'ppe')||acc(seller,'accdep')||acc(buyer,'ppe')!==ppe+expected||
     acc(seller,'otherExpense')!==book-1234-expected)throw Error('posting: '+kind);
  if(specialist&&(seller.factoryOps.plans[p.id]!==undefined||
     buyer.factoryOps.plans[p.id]!==defaultSpecialistPlanV036(p)||
     buyer.factoryOps.routes[p.id]?.to!==buyer.plants[0].id))throw Error('routing: '+kind);
  const invalid=structuredClone(s);
  invalid.bankruptcyLiquidations.find(x=>x.firmId===seller.id).plantSales[0].buyerJournal++;
  let rejected=false;
  try{parsePayload(savePayload(invalid))}catch{rejected=true}
  if(!rejected)throw Error('forged purchase accepted: '+kind);
  S=parsePayload(savePayload(s));VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
  const m=S.monthCommitted;await runMonth();
  if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
  const acquired=company(buyer.id,S).plants.find(q=>q.id===p.id);
  if(!acquired||acquired.paused||company(seller.id,S).plants.length||
    S.worldExpansion.facilities['FAC-'+p.id]?.ownerCompanyId!==buyer.id||
    S.bankruptcyLiquidations.find(x=>x.firmId===seller.id).plantSales.length!==1||
    check(S).length)throw Error('following month: '+kind+' '+JSON.stringify(check(S)));
  outcomes.push(kind);
 }
 return outcomes;
}""")
        assert result == ["engine", "body", "components", "service"], result
        logistics = page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Logistics auction'});VIEW_FIRM=S.playerId;
 const s=S,add=name=>initFirm(s,{name,country:'JP',industry:'service',seedBase:2000000});
 const seller=add('Carrier'),buyer=add('Successor');
 s.year=2001;s.month=1;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);
 for(const f of s.firms)f.auto=f===buyer;
 for(const f of [seller,buyer]){
  ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);
  f.competitive.annualCapexBudgetBase=100000000;f.competitive.reserveBase=0;
  f.plants[0].siteId='JP-TOK';
  f.plants.push({...f.plants[0],id:'P'+s.seq++,name:'横浜',siteId:'JP-YOK'});
  post(f,{ppe:100000},{cash:100000},'支店設備','investing',s);
  syncPlant(f);
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 }
 syncWorldIdentities(s);
 for(const [key,v] of [['PRD-E16',12000],['PRD-E17',1200],['PRD-E20',12000]]){
  post(seller,{materials:v},{cash:v},'材料仕入','operating',s);seller.stock[key]={q:1,v};
 }
 const profile='JP-SHIMBASHI-YOKOHAMA',terms=WORLD_DOMESTIC_CORRIDORS[profile];
 const route=worldRegisterDomesticRoute(s,seller.id,terms.from,terms.to,terms.km,'VERIFIED',profile);
 const depot=worldInstallDomesticWarehouse(s,seller.id,seller.plants[1].id,'JP-YOKOHAMA-SHINKO');
 const price=route.assetValue+depot.assetValue,cash=acc(seller,'cash'),funds=acc(buyer,'cash');
 seller.lifecycle.phase='withdrawn';seller.lifecycle.exited=ym(s.year,s.month);
 processBankruptcyLiquidations(s,[]);
 const e=s.bankruptcyLiquidations.find(x=>x.firmId===seller.id);
 if(e.logisticsSales?.length!==2||e.proceedsLocal!==price||acc(seller,'cash')!==cash+price||
   acc(buyer,'cash')!==funds-price||route.ownerCompanyId!==buyer.id||depot.ownerCompanyId!==buyer.id||
   depot.plantId!==buyer.plants[1].id||phase7EstateInfrastructure(s,seller)!==0)
   throw Error('freight auction '+JSON.stringify(e));
 const invalid=structuredClone(s);
 invalid.bankruptcyLiquidations.find(x=>x.firmId===seller.id).logisticsSales.pop();
 let rejected=false;try{parsePayload(savePayload(invalid))}catch{rejected=true}
 if(!rejected)throw Error('missing freight receipt');
 S=parsePayload(savePayload(s));
 const m=S.monthCommitted;await runMonth();
 if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 return S.worldExpansion.domesticRoutes[route.id].ownerCompanyId===buyer.id&&
  S.worldExpansion.domesticWarehouses[depot.id].ownerCompanyId===buyer.id&&!check(S).length;
}""")
        assert logistics, "route and depot roundtrip"
        assert not errors, errors
        browser.close()
        print("PASS estate purchases, budget, PPE, ownership, plans, journals, save and next close", result, "route + depot")


if __name__ == "__main__":
    main()
