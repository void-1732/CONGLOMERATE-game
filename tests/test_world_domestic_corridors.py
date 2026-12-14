"""Exercise the full domestic freight catalog in a single ledger."""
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
 S=newWorldGame({country:'JP',name:'Domestic freight'});
 const month=ym(2013,1);
 function date(n){S.year=Math.floor(n/12);S.month=n%12+1;S.monthCommitted=n-1;applyWorldHistory(S);syncWorldIdentities(S)}
 date(month);
 const pairs=new Set(),expected=[];
 const pickup=(site,name)=>{
  const country=findSite(site).country;
  const f=initFirm(S,{name,country,industry:'manufacturing',seedBase:20000000});
  f.plants[0].siteId=site;
  f.auto=false;
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  syncPlant(f);
  return f;
 };
 function buy(f,key,q){
  post(f,{materials:10*q},{cash:10*q},'試験在庫購入','operating',S);
  const stock=f.stock[key]??={q:0,v:0};
  stock.q+=q;stock.v+=10*q;
 }
 for(const [id,p] of Object.entries(WORLD_DOMESTIC_CORRIDORS)){
  const pair=p.from+'>'+p.to;
  const dep=WORLD_DOMESTIC_WAREHOUSE_PROFILES[p.warehouse];
  if(pairs.has(pair)||dep.site!==p.to||!worldRouteDistanceReference(id,S).matched||
     worldConstructionTerms(S,'DR',id).site!==p.from||worldConstructionTerms(S,'DW',p.warehouse).site!==p.to)
    throw Error('Bad endpoint, distance or equipment: '+id);
  pairs.add(pair);
  for(const offset of [-1,0]){
   const m=p.opensAt+offset;
   const row=worldMapNetwork({...S,year:Math.floor(m/12),month:m%12+1}).routes.find(r=>r.id===id);
   if(row.available!==(offset===0)||row.distanceKm!==p.km)throw Error('Map gate: '+id);
  }
  const seller=pickup(p.from,'Sender '+id),buyer=pickup(p.to,'Receiver '+id);
  const key='PRD-R22',qty=3,fuel=Math.ceil(p.km*qty/p.fuelScale);
  for(const product of p.equipment)buy(seller,product,1);
  buy(buyer,'PRD-E20',1);buy(seller,p.fuel,fuel);buy(seller,key,qty);
  syncWorldIdentities(S);
  const route=worldRegisterDomesticRoute(S,seller.id,p.from,p.to,p.km,'VERIFIED',id);
  const depot=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,p.warehouse);
  const cash=acc(buyer,'cash');
  const t=worldDispatchDomesticShipment(S,route.id,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,key,qty,100);
  if(t.fuelQuantity!==fuel||seller.stock[p.fuel].q||seller.stock[key].q||
     acc(buyer,'cash')!==cash-t.prepaid||t.dueAt!==month+Math.ceil(p.km/400)||
     worldDomesticWarehouseReservations(S.worldExpansion,depot.id)!==qty)throw Error('Dispatch: '+id);
  expected.push({id:t.id,seller:seller.id,buyer:buyer.id,depot:depot.id,qty,key,due:t.dueAt,paid:t.prepaid});
 }
 S=parsePayload(savePayload(S));
 for(let m=month+1;m<=Math.max(...expected.map(e=>e.due));m++){
  date(m);
  worldReceiveDomesticShipments(S);
  for(const e of expected){
   const w=S.worldExpansion,t=w.domesticShipments.find(t=>t.id===e.id);
   if(m<e.due){if(t.status!=='IN_TRANSIT')throw Error('Premature receipt: '+e.id);continue}
   const lot=company(e.buyer).stock[e.key];
   if(t.status!=='DELIVERED'||lot?.q!==e.qty||lot.v!==e.paid||-acc(company(e.seller),'sales')!==e.paid||
     worldDomesticWarehouseReservations(w,e.depot)!==0)throw Error('Receipt: '+e.id);
  }
 }
 S=parsePayload(savePayload(S));
 return [pairs.size,check(S),consolidate(S).errors];
}""")
        assert result == [19, [], []], result
        assert not errors, errors
        browser.close()
        print("PASS 19 directed domestic corridors, map gates, equipment, deliveries, save and accounting")


if __name__ == "__main__":
    main()
