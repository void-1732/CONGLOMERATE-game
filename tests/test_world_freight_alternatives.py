"""SPEC-033/048/098 compare actual domestic and international freight against dispatch."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"])
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        for kind in ("domestic", "international"):
            choice = page.evaluate("""kind=>{
              const overseas=kind==='international',country=overseas?'UK':'JP';
              S=newWorldGame({country,name:'Route comparison'});
              const b=company(S.playerId),w=S.worldExpansion,id='PRD-R19';
              b.plants[0].siteId=overseas?'UK-LON':'JP-YOK';
              b.plants.push({...structuredClone(b.plants[0]),id:'P'+S.seq++,name:'Second depot'});
              syncPlant(b);
              const sellers=[1,2].map(i=>initFirm(S,{name:'Carrier '+i,country:overseas?'FR':'JP',seedBase:5000000}));
              for(const f of [b,...sellers]){
                f.auto=false;
                if(f!==b)f.plants[0].siteId=overseas?'FR-PAR':'JP-TOK';
                if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
              }
              S.year=2000;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;
              applyWorldHistory(S);syncWorldIdentities(S);
              const put=(f,item,q,v)=>{
                post(f,{materials:v},{cash:v},'現物取得','operating',S);
                f.stock[item]={q,v};
              };
              put(b,'PRD-E20',2,400);
              const profile='FR-UK-CHANNEL-1994';
              const hubs=b.plants.map(p=>overseas?worldInternationalInstallWarehouse(S,b.id,p.id,profile)
                :worldInstallDomesticWarehouse(S,b.id,p.id,'JP-YOKOHAMA-SHINKO'));
              const routes=sellers.map(f=>{
                S.playerId=f.id;
                put(f,id,20,1000);
                if(overseas){
                  put(f,'PRD-E15',1,2500);put(f,'PRD-M16',100,1000);
                  return worldInternationalRegisterRoute(S,f.id,profile);
                }
                put(f,'PRD-E16',1,1200);put(f,'PRD-E17',1,300);put(f,'PRD-R04',10,50);
                return worldRegisterDomesticRoute(S,f.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
              });
              S.playerId=b.id;
              const quote=(qty,cap=1000000,vol=5)=>worldFreightAlternatives(S,b,overseas,
                routes[1].id,hubs[0].id,id,qty,100,cap,0,vol);
              const order=(i,quantity)=>{
                const o={routeId:routes[i].id,warehouseId:hubs[i].id,productId:id,quantity,orderDay:1,paymentDays:0};
                const order=overseas?worldInternationalPlaceOrder(S,b.id,{...o,cargoLitres:quantity,
                  unitPriceSeller:100,maxPaymentBuyer:1000000})
                  :worldPlaceDomesticOrder(S,b.id,{...o,unitPrice:100,maxFreight:1000000});
                S.playerId=sellers[i].id;
                (overseas?worldInternationalActOrder:worldActOnDomesticOrder)(S,S.playerId,order.id,'approve');
                S.playerId=b.id;
                worldResolvePhysicalOrders(S);
                if(order.status!=='FILLED')throw Error(JSON.stringify(order));
                return w[kind+'Shipments'].find(t=>t.orderId===order.id);
              };
              const start=quote(5);
              if(start.length!==2||start.filter(x=>x.selected).length!==1)throw Error(JSON.stringify(start));
              const first=order(0,6);
              const rows=quote(5),r=rows[0];
              if(rows.length!==1||r.warehouseId!==hubs[1].id||r.selected||r.routeId!==routes[1].id
                ||r.months!==start[0].months+1||first.corridorQueue.delay!==0
                ||quote(5,(overseas?r.total:r.freight)-1).length||quote(9).length
                ||(overseas&&quote(5,1000000,30).length))throw Error(JSON.stringify({rows,start}));
              VIEW_FIRM=b.id;PAGE='logisticsHubs';render();
              window.compareFixture={order,b,r,overseas,quote,before:JSON.stringify(S)};
              return [routes[1].id,hubs[0].id,id].join('|');
            }""", kind)
            page.locator(f"#world-{kind} > summary").click()
            form = page.locator(f'form[data-world-{kind}="order"]')
            field = "choice" if kind == "international" else "request"
            form.locator(f'select[name="{field}"]').select_option(choice)
            values = {"quantity": 5, "price": 100}
            values.update({"limit": 1000000, "cargoLitres": 5} if kind == "international"
                          else {"freight": 1000000})
            for key, value in values.items():
                form.locator(f'input[name="{key}"]').fill(str(value))
            page.evaluate("()=>{compareFixture.base=structuredClone(S)}")
            form.locator("[data-freight-preview]").click()
            result = page.evaluate("""kind=>{
              const {order,b,r,overseas,quote,before}=compareFixture;
              const rows=document.querySelectorAll('form[data-world-'+kind+'="order"] [data-world-freight-preview] tbody tr');
              const display=rows.length===1&&rows[0].cells[0].textContent===r.routeId+' / '+r.warehouseId+'（最安）'
                &&rows[0].cells[3].textContent===nfmt(r.total)&&rows[0].cells[4].textContent===nfmt(r.months);
              const immutable=before===JSON.stringify(S),cash=acc(b,'cash');
              const t=order(1,5);
              const timing=t.corridorQueue.delay===1&&t.dueAt-t.dispatchedAt===r.months;
              const price=(overseas?t.totalBuyer:t.prepaid)===r.total
                &&(overseas?t.freightSeller:t.freightCost)===r.freight&&cash-acc(b,'cash')===r.total;
              const full=!quote(5).length;
              for(let m=2;m<=1+r.months;m++){
                S.month=m;S.monthCommitted=ym(S.year,m)-1;applyWorldHistory(S);syncWorldIdentities(S);
                (overseas?worldInternationalReceiveShipments:worldReceiveDomesticShipments)(S);
              }
              const restored=parsePayload(savePayload(S));
              return {display,immutable,timing,price,full,received:t.status==='DELIVERED'&&b.stock['PRD-R19'].q===11,
                accounting:!check(restored).length&&!consolidate(restored).errors.length};
            }""", kind)
            assert all(result.values()) and not errors, (kind, result, errors)
            print("PASS", kind, result, flush=True)
            # Run the real form against its own branch of the same supply
            # scenario, after testing manual selection and preview immutability.
            page.evaluate("()=>{S=compareFixture.base;render()}")
            if not form.is_visible():
                page.locator(f"#world-{kind} > summary").click()
            form.locator(f'select[name="{field}"]').select_option(choice)
            for key, value in values.items():
                form.locator(f'input[name="{key}"]').fill(str(value))
            form.locator('select[name="paymentDays"]').select_option("0")
            form.locator('select[name="routing"]').select_option("time")
            form.locator("[data-freight-preview]").click()
            assert "最速" in form.locator("[data-world-freight-preview]").inner_text()
            form.locator('button[type="submit"]:not([data-freight-preview])').click()
            policy = page.evaluate("""kind=>{
              const {base,r,overseas}=compareFixture,w=S.worldExpansion,orders=w[kind+'Orders'];
              const o=orders.at(-1);
              if(o.status!=='OPEN'||o.routeId!==r.routeId||o.warehouseId!==r.warehouseId)throw Error('Policy order');
              S.playerId=o.sellerId;
              (overseas?worldInternationalActOrder:worldActOnDomesticOrder)(S,o.sellerId,o.id,'approve');
              S.playerId=o.buyerId;worldResolvePhysicalOrders(S);
              const verified=parsePayload(savePayload(S)),t=w[kind+'Shipments'].find(t=>t.orderId===o.id);
              const a={total:10,quantity:2,months:1,shortBps:0,credit:0,handling:98,brand:10010,key:'B'};
              const tie=['shortBps','credit','handling','brand'].every(k=>{
                const b={...a,key:'A',[k]:a[k]+(['brand','handling'].includes(k)?-1:1)};
                return worldFreightChoiceCompare(a,b)<0&&worldFreightChoiceCompare(b,a)>0;
              });
              const sent=o.status==='FILLED'&&t.warehouseId===r.warehouseId&&t.dueAt-t.dispatchedAt===r.months;
              const history=structuredClone(S),ledger=history.worldExpansion;
              history.month=2;
              ledger[kind+'Shipments']=[{routeId:r.routeId,quantity:5,status:'REFUNDED',refundedAt:ym(2000,1),acceptances:[{quantity:3}]},
                {routeId:r.routeId,quantity:5,status:'IN_TRANSIT'},
                {routeId:r.routeId,quantity:5,status:'REFUNDED',refundedAt:ym(1998,1)}];
              const performance=worldFreightPerformance(history,overseas)(company(o.sellerId,history),
                ledger[kind+'Routes'][r.routeId],ledger[kind+'Warehouses'][r.warehouseId]);

              return {tie,sent,history:performance.observed&&performance.shortBps===4000,balanced:!check(verified).length};
            }""", kind)
            assert all(policy.values()), policy
            print("PASS", kind, "route policy", policy)
        browser.close()


if __name__ == "__main__":
    main()
