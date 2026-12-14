"""SPEC-149 cargo eligibility, volumetric load, split allocation and receipts."""
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"],
        )
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        result = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Freight matrix'});
 const factors={road:3,rail:3,'road+rail-shuttle':3,sea:2,'rail+sea':2,air:6};
 const incompatible=['PRD-R05','PRD-R06','PRD-R07','PRD-R30','PRD-M25','PRD-M43'];
 let cases=0,allowed=0;
 const international=Object.keys(WORLD_INTERNATIONAL_ROUTE_EVIDENCE),domestic=Object.keys(WORLD_DOMESTIC_CORRIDORS);
 for(const id of [...international,...domestic]){
  const local=domestic.includes(id),p=local?WORLD_DOMESTIC_CORRIDORS[id]:worldInternationalProfile(id,s);
  const h=local?WORLD_DOMESTIC_WAREHOUSE_PROFILES[p.warehouse]:WORLD_INTERNATIONAL_ROUTE_EVIDENCE[id];
  let accepted=0;
  for(const [key,item] of WORLD_PRODUCT_BY_ID){
   const dry=['resource','material'].includes(item.category)&&worldProductUnit(key)==='kg'&&!incompatible.includes(key);
   const expected=dry&&(!h.products||h.products.includes(key));
   const ok=local?worldDomesticDryCargo(key,h):worldInternationalCargoAllowed(key,id);
   if(ok!==expected)throw Error(id+' '+key+' eligibility mismatch');
   cases++;
   if(!ok)continue;
   const factor=factors[p.mode],load=local?worldDomesticLoad:worldInternationalLoad;
   const weight=load(p,2,1),boundary=load(p,2,2*factor),volume=load(p,2,2*factor+1);
   if(weight.loadKg!==2||boundary.loadKg!==2||volume.loadKg!==3||volume.cargoLitres!==2*factor+1||
    load(p,2,4*factor+1,4).loadKg!==3||!(worldFreightCharge(p,3,'JP',s)>worldFreightCharge(p,2,'JP',s)))
     throw Error(id+' '+key+' chargeable mass');
   accepted++;allowed++;
  }
  if(!accepted)throw Error('No admissible freight: '+id);
 }
 return {international:international.length,domestic:domestic.length,cases,allowed};
}""")
        assert result["international"] == 53 and result["domestic"] == 19, result
        assert result["cases"] == 150 * (result["international"] + result["domestic"]), result
        assert 0 < result["allowed"] < result["cases"], result
        print("PASS modal cargo eligibility and chargeable mass", result, flush=True)
        flows = page.evaluate("""()=>{
 const flows=[];
 for(const id of ['JP-SHIMBASHI-YOKOHAMA','JP-TOMEI-TOKYO-KOMAKI']){
  const s=newWorldGame({country:'JP',name:'Domestic volume'}),w=s.worldExpansion,p=WORLD_DOMESTIC_CORRIDORS[id];
  const b=company(s.playerId,s),f=initFirm(s,{country:'JP',name:'Carrier',seedBase:5000000});
  const date=m=>{s.year=1970;s.month=m;s.monthCommitted=ym(s.year,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
  b.plants[0].siteId=p.to;f.plants[0].siteId=p.from;
  for(const firm of [b,f]){
   firm.auto=false;
   if(!firm.research.tree.done.includes('production-1'))firm.research.tree.done.push('production-1');
  }
  date(1);
  const put=(firm,key,q,v)=>{post(firm,{materials:v},{cash:v},'検証用資材','operating',s);firm.stock[key]={q,v}};
  for(const key of p.equipment)put(f,key,1,500);
  put(b,'PRD-E20',1,400);put(f,p.fuel,60,600);put(f,'PRD-R22',20,200);
  const h=worldInstallDomesticWarehouse(s,b.id,b.plants[0].id,p.warehouse);
  s.playerId=f.id;
  const r=worldRegisterDomesticRoute(s,f.id,p.from,p.to,p.km,'VERIFIED',id);s.playerId=b.id;
  const room=Math.min(p.capacity,WORLD_DOMESTIC_WAREHOUSE_PROFILES[p.warehouse].capacity);
  const filled=room/2,requested=filled+1;
  const preview=q=>worldFreightAlternatives(s,b,false,r.id,h.id,'PRD-R22',q,100,1000000,0,6*q);
  const cost=worldFreightCharge(p,room,'JP',s);
  if(preview(requested).length||preview(filled)[0]?.freight!==cost)throw Error('preview mismatch '+id);
  const order=vol=>worldPlaceDomesticOrder(s,b.id,{routeId:r.id,warehouseId:h.id,productId:'PRD-R22',
    quantity:requested,cargoLitres:vol,unitPrice:100,maxFreight:1000000,orderDay:1,paymentDays:0});
  for(const invalid of [-1,0.5,10000001]){
   let rejected=false;try{order(invalid)}catch{rejected=true}
   if(!rejected)throw Error('invalid volume accepted');
  }
  const o=order(requested*6),holds=worldProcurementDomesticPathHolds(s);
  if(holds.route.get(r.id)!==requested*2||holds.warehouse.get(h.id)!==requested*2||
    worldProcurementOrderFuel(s,o).quantity!==Math.ceil(p.km*requested*2/p.fuelScale))throw Error('reservation');
  s.playerId=f.id;worldActOnDomesticOrder(s,f.id,o.id,'approve');s.playerId=b.id;
  worldResolvePhysicalOrders(s);
  const t=w.domesticShipments[0];
  if(o.status!=='PARTIAL'||t.quantity!==filled||t.loadKg!==room||t.cargoLitres!==filled*6||
    t.freightCost!==cost||t.fuelQuantity!==Math.ceil(p.km*room/p.fuelScale)||
    f.stock['PRD-R22'].q!==20-filled||f.stock[p.fuel].q!==60-t.fuelQuantity||
    worldRouteCapacityForMonth(r,[t],t.dispatchedAt,false).used!==room||
    worldDomesticWarehouseReservations(w,h.id)!==room||!worldDomesticCorridorIndex(w,t.dispatchedAt).used.size)
   throw Error('domestic load '+JSON.stringify([o,t]));
  const reload=x=>parsePayload(savePayload(x));
  for(const edit of [x=>x.domesticOrders[0].cargoLitres++,x=>x.domesticShipments[0].loadKg--,x=>delete x.domesticShipments[0].cargoLitres]){
   const bad=structuredClone(s);edit(bad.worldExpansion);
   let rejected=false;try{reload(bad)}catch{rejected=true}
   if(!rejected)throw Error('forged manifest accepted');
  }
  date(2);worldAcceptDomesticShipment(s,b.id,t.id,1);
  const restored=reload(s);
  if(worldDomesticWarehouseReservations(restored.worldExpansion,h.id)!==room-2)throw Error('partial storage');
  worldReceiveDomesticShipments(restored);
  const final=reload(restored),buyer=company(b.id,final);
  if(worldDomesticWarehouseReservations(final.worldExpansion,h.id)!==0||buyer.stock['PRD-R22'].q!==filled||
    buyer.stock['PRD-R22'].v!==filled*100+cost||check(final).length||consolidate(final).errors.length)
   throw Error('receipt or reconciliation '+id);
  flows.push(p.mode);
 }
 return flows;
}""")
        assert flows == ["rail", "road"], flows
        assert not errors, errors
        browser.close()
        print("PASS volumetric dispatch, fuel, FIFO, partial acceptance, save, tamper, consolidation", flows)


if __name__ == "__main__":
    main()
