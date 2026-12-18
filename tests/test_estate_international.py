"""Paired international estate sales, cargo custody, accounting and historical dispatch."""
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
        result = page.evaluate("""()=>{
 const s=newWorldGame({country:'UK',name:'International logistics liquidation'}),root=s.playerId,
  w=s.worldExpansion,profileId='FR-UK-CHANNEL-1994';
 const date=m=>{s.year=2000;s.month=m;s.monthCommitted=ym(2000,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物取得','operating',s);f.stock[id]={q,v};};
 const setup=(name,country,site)=>{
  const f=initFirm(s,{name,country,seedBase:1900000,industry:'service'});
  ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);f.plants[0].siteId=site;
  f.research.tree.done=[...new Set([...f.research.tree.done,'production-1'])];
  syncPlant(f);return f;
 };
 const sender=setup('Old sender','FR','FR-PAR'),receiver=setup('Old receiver','UK','UK-LON'),
  carrier=setup('New carrier','FR','FR-PAR'),terminal=setup('New terminal','UK','UK-LON');
 for(const f of s.firms)f.auto=[carrier,terminal].includes(f);
 for(const f of [carrier,terminal]){
  f.competitive.year=2000;f.competitive.annualCapexBudgetBase=10000000;f.competitive.reserveBase=0;f.monthly.profit=20000;
 }
 date(1);
 put(sender,'PRD-E15',1,2500);put(receiver,'PRD-E20',1,1250);
 s.playerId=sender.id;const route=worldInternationalRegisterRoute(s,sender.id,profileId);
 s.playerId=receiver.id;const depot=worldInternationalInstallWarehouse(s,receiver.id,receiver.plants[0].id,profileId);
 s.playerId=root;
 function send(f,b,r,h,m){
  put(f,'PRD-M16',worldInternationalFuelRequired(WORLD_INTERNATIONAL_CORRIDORS[profileId],3),1000);put(f,'PRD-R19',3,80);
  s.playerId=b.id;
  const o=worldInternationalPlaceOrder(s,b.id,{routeId:r.id,warehouseId:h.id,productId:'PRD-R19',quantity:3,
   unitPriceSeller:100,maxPaymentBuyer:1000000});
  s.playerId=f.id;worldInternationalActOrder(s,f.id,o.id,'approve');s.playerId=root;
  date(m);worldInternationalResolveOrders(s);
  if(o.status!=='FILLED')throw Error('Order rejected '+JSON.stringify(o));
  return w.internationalShipments.find(t=>t.orderId===o.id);
 }
 const first=send(sender,receiver,route,depot,2);
 const exit=(state,x)=>{
  const f=company(x.id,state);f.lifecycle.phase='withdrawn';f.lifecycle.exited=ym(state.year,state.month);f.auto=false;
 };
 const pending=structuredClone(s);
 for(const f of [sender,receiver])exit(pending,f);
 processBankruptcyLiquidations(pending,[]);
 const held=!pending.bankruptcyLiquidations.some(e=>e.internationalSales)&&
  worldInternationalAssetBusy(pending.worldExpansion,route.id)&&worldInternationalAssetBusy(pending.worldExpansion,depot.id);
 date(3);worldInternationalReceiveShipments(s);
 if(first.status!=='DELIVERED')throw Error('No original receipt');
 for(const [f,a] of [[sender,route],[receiver,depot]]){
  worldDepreciateAsset(s,a,f,ym(2000,3),'検証償却');exit(s,f);
 }
 const before=[sender,receiver,carrier,terminal].map(f=>[acc(f,'cash'),acc(f,'ppe'),acc(f,'accdep')]);
 const blocked=structuredClone(s);
 for(const f of [carrier,terminal])company(f.id,blocked).competitive.annualCapexBudgetBase=0;
 processBankruptcyLiquidations(blocked,[]);
 const budget=!blocked.bankruptcyLiquidations.some(e=>e.internationalSales);
 processBankruptcyLiquidations(s,[]);
 const paid=(f,b,a,assets,i)=>{
  const entry=s.bankruptcyLiquidations.find(e=>e.firmId===f.id);
  const r=entry.internationalSales?.[0],next=assets[a.nextTitle];
  if(!r||!next)throw Error('No title '+JSON.stringify(entry));
  if(r.previous!==a.id||r.id!==next.id||next.ownerCompanyId!==b.id||next.plantId!==b.plants[0].id||
   r.price!==a.assetValue-a.accumulatedDepreciation||r.price!==next.assetValue||entry.remainingInfrastructure!==0||
   acc(f,'cash')!==before[i][0]+r.price||acc(f,'ppe')!==before[i][1]-a.assetValue||
   acc(f,'accdep')!==before[i][2]+a.accumulatedDepreciation||acc(b,'cash')!==before[i+2][0]-r.price||
   acc(b,'ppe')!==before[i+2][1]+r.price||worldDepreciateAsset(s,next,b,r.month,'重複')!==0)
   throw Error('Bad asset or payment '+JSON.stringify(entry));
  return next;
 };
 const acquired=paid(sender,carrier,route,w.internationalRoutes,0),installed=paid(receiver,terminal,depot,w.internationalWarehouses,1);
 const second=send(carrier,terminal,acquired,installed,4);
 date(5);worldInternationalReceiveShipments(s);
 const delivery=second.status==='DELIVERED'&&second.routeId===acquired.id&&second.warehouseId===installed.id&&
  first.routeId===route.id&&first.warehouseId===depot.id&&terminal.stock['PRD-R19'].q===3;
 const fresh=parsePayload(savePayload(s));
 const reject=change=>{
  const bad=structuredClone(s);
  change(bad,bad.bankruptcyLiquidations.find(e=>e.firmId===sender.id).internationalSales[0]);
  try{parsePayload(savePayload(bad));return false}catch{return true}
 };
 const tamper=reject((s,t)=>t.price++)&&reject((s,t)=>t.buyerJournal++)&&
  reject((s,t)=>delete s.worldExpansion.internationalRoutes[t.id].previousTitle)&&
  reject((s,t)=>s.bankruptcyLiquidations.find(e=>e.firmId===sender.id).internationalSales=[]);
 return {held,budget,delivery,tamper,restored:!check(fresh).length&&!consolidate(fresh).errors.length};
}""")
        assert all(result.values()), result
        assert not errors, errors
        browser.close()
        print("PASS international route and depot sale, custody, payment, reuse, save", result)


if __name__ == "__main__":
    main()
