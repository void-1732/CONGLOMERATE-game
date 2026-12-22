"""Domestic and international counteroffers, rolling deliveries and quality stops."""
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
        for international in [False, True]:
            result = page.evaluate("""intl=>{
 const code=intl?'UK':'JP',country=intl?'FR':'JP',key=intl?'PRD-R19':'PRD-R22';
 S=newWorldGame({country:code,name:'Buyer'});VIEW_FIRM=S.playerId;
 const buyer=company(S.playerId),bp=buyer.plants[0],capital=300000,parentJournal=S.seq;
 post(buyer,{investment:capital},{cash:capital},'検証用法人設立','investing',S);
 const seller=initFirm(S,{name:'Supplier',country,seedBase:intl?570000:300000,publicOwnership:false});
 seller.owners=[{id:buyer.id,econ:1,vote:1}];
 registerEquityLink(S,{parentId:buyer.id,childId:seller.id,ratio:1,kind:'foundation',considerationLocal:capital,
  buyerJournal:parentJournal,childJournal:seller.journals.find(j=>j.text==='創業資本').id,
  bookEquityBase:baseFromLocal(capital,code),cashAcquiredBase:baseFromLocal(acc(seller,'cash'),country)});
 bp.siteId=intl?'UK-LON':'JP-YOK';seller.plants[0].siteId=intl?'FR-PAR':'JP-TOK';
 for(const f of [buyer,seller]){
  f.auto=false;f.delegate.mode='manual';syncPlant(f);
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  post(f,{cash:100000000},{capital:100000000},'検証用資本','financing',S);
 }
 const put=(f,id,q)=>{post(f,{materials:10*q},{cash:10*q},'検証用現物取得','operating',S);f.stock[id]={q,v:10*q}};
 if(intl){put(seller,'PRD-E15',1);put(seller,'PRD-M16',100)}
 else {put(seller,'PRD-E16',1);put(seller,'PRD-E17',1);put(seller,'PRD-R04',100)}
 put(seller,key,20);put(buyer,'PRD-E20',1);
 const date=m=>{S.year=2000;S.month=m;S.monthCommitted=ym(S.year,m)-1;applyWorldHistory(S);syncWorldIdentities(S)};
 date(1);
 const channel='FR-UK-CHANNEL-1994';
 const route=intl?worldInternationalRegisterRoute(S,seller.id,channel):
  worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=intl?worldInternationalInstallWarehouse(S,buyer.id,bp.id,channel):
  worldInstallDomesticWarehouse(S,buyer.id,bp.id,'JP-YOKOHAMA-SHINKO');
 const fields={routeId:route.id,warehouseId:warehouse.id,productId:key,quantity:3,cargoLitres:12,
  paymentDays:30,orderDay:31,agreement:{months:2,quality:80}};
 const order=intl?worldInternationalPlaceOrder(S,buyer.id,{...fields,unitPriceSeller:100,maxPaymentBuyer:100000000}):
  worldPlaceDomesticOrder(S,buyer.id,{...fields,unitPrice:100,maxFreight:100000});
 const prefix=intl?'international':'domestic',orders=s=>s.worldExpansion[prefix+'Orders'],ships=s=>s.worldExpansion[prefix+'Shipments'];
 const form=f=>{
  const div=document.createElement('div');div.innerHTML=worldFreightNegotiationForms(f,orders(S),intl);
  return new FormData(div.querySelector('form'));
 };
 const proposal=form(seller);
 for(const [k,v] of Object.entries({quantity:2,price:120,days:0,months:4,quality:95,maxTransit:2}))proposal.set(k,v);
 const reject=fn=>{try{fn();return false}catch{return true}};
 let ai=true;
 if(!intl){
  const original=S;
  S=structuredClone(original);
  worldActOnDomesticOrder(S,buyer.id,order.id,'cancel');
  const other=initFirm(S,{name:'Independent shipper',country,industry:'service',seedBase:1000000});
  other.auto=true;other.plants[0].siteId='JP-TOK';syncPlant(other);syncWorldIdentities(S);ensureMAState(S);
  if(!other.research.tree.done.includes('production-1'))other.research.tree.done.push('production-1');
  put(other,'PRD-E16',1);put(other,'PRD-E17',1);put(other,'PRD-R04',100);put(other,key,4);
  const alt=worldRegisterDomesticRoute(S,other.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
  const ask=worldPlaceDomesticOrder(S,buyer.id,{...fields,routeId:alt.id,unitPrice:1,maxFreight:100000});
  const before=S.seq;
  worldRequestFreightOffer(S,buyer.id,orders(S),ask.id);
  const offered=ask.counter.ai&&ask.counter.price===11&&ask.counter.months===1&&ask.counter.maxTransit===1&&S.seq===before;
  worldNegotiateFreight(S,buyer.id,orders(S),new Map([['order',ask.id]]),true);
  S=parsePayload(savePayload(S));worldResolvePhysicalOrders(S);
  const accepted=orders(S).find(o=>o.id===ask.id);
  ai=offered&&accepted.sellerDecision==='AI'&&accepted.acceptedQty===3&&!check(parsePayload(savePayload(S))).length;
  S=original;
 }
 const badBuyer=reject(()=>worldNegotiateFreight(S,buyer.id,orders(S),proposal,false));
 worldNegotiateFreight(S,seller.id,orders(S),proposal,false);
 const pending=parsePayload(savePayload(S));
 worldResolvePhysicalOrders(pending);
 const consent=orders(pending)[0].result==='NO_CONSENT'&&!(ships(pending)?.length);
 worldNegotiateFreight(S,buyer.id,orders(S),form(buyer),true);
 const cash=acc(buyer,'cash');worldResolvePhysicalOrders(S);
 const one=order.status==='FILLED'&&order.acceptedQty===2&&order.original.days===30&&order.paymentTerms.paymentDays===0&&acc(buyer,'cash')<cash;
 S=parsePayload(savePayload(S));
 const corrupt=fn=>{const x=structuredClone(S);fn(x);return reject(()=>parsePayload(savePayload(x)))};
 const tampering=corrupt(x=>orders(x)[0].agreement.maxTransit++)&&corrupt(x=>orders(x)[0].counter.price++)&&corrupt(x=>ships(x)[0].freightReceipt+='x');
 const enough=structuredClone(S);
 let full=true;
 if(!intl){
  date(2);worldResolvePhysicalOrders(S);date(3);worldResolvePhysicalOrders(S);
  full=orders(S)[2]?.status==='REJECTED'&&orders(S)[2].result==='NO_ALLOCATION'&&ships(S).length===2;
  S=structuredClone(enough);
 }
 for(const m of [2,3,4,5]){
  date(m);worldReceiveDomesticShipments(S);worldInternationalReceiveShipments(S);
  worldResolvePhysicalOrders(S);worldResolvePhysicalOrders(S);
  S=parsePayload(savePayload(S));
 }
 const series=orders(S).map(o=>[o.status,o.paymentTerms.orderDay,o.agreement.months]);
 const link=corrupt(x=>orders(x)[1].agreement.previous='invalid');
 const audit=!check(S).length&&!consolidate(S).errors.length;
 S=enough;date(2);S.worldExpansion[prefix+'Warehouses'][warehouse.id].condition=90;
 const before=acc(company(buyer.id),'cash');worldResolvePhysicalOrders(S);
 date(3);worldResolvePhysicalOrders(S);
 const stop=orders(S).length===2&&orders(S)[1].inspected===90&&orders(S)[1].status==='REJECTED'&&
  acc(company(buyer.id),'cash')===before&&company(seller.id).stock[key].q===18;
 const shortfall=orders(S).reduce((n,o)=>n+worldFreightShortfall(S,o),0)===6&&worldFreightSummary(orders(S)[1]).includes('未履行 6 kg');
 return {ai,shortfall,deadline:orders(S).every(o=>o.agreement.maxTransit===2),badBuyer,consent,one,tampering,series,link,audit,stop,full};
}""", international)
            assert result["series"] == [
                ["FILLED", 31, 4], ["FILLED", 29, 3], ["FILLED", 31, 2], ["FILLED", 30, 1]
            ], result
            assert all(result.values()), result
            print("PASS", "international" if international else "domestic", result)
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
