"""Offline rail-to-steamship acceptance at Yokohama's Shinko cargo pier."""

import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]


def main(observe_receipts=None):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"],
        )
        page = browser.new_context(offline=True).new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        if observe_receipts is not None:
            observe_receipts(page)
        result = page.evaluate("""() => {
          const rejects=action=>{try{action();return false;}catch{return true;}};
          const profile='JP-US-YOKOHAMA-TRANSFER';
          const advance=month=>{S.month=month;applyWorldHistory(S);syncWorldIdentities(S);};
          const routeDetail=()=>worldMapRouteDetail(S,worldMapNetwork(S).routes.find(r=>r.id===profile));
          const mapPosition=(cargo,position,site=null)=>{
            const snapshot=JSON.stringify(S);
            PAGE='worldMap';render();
            if(WORLD_MAP_SELECTED_ROUTE_ID!==profile){
              document.querySelector('[data-world-map-select-route="'+profile+'"]').click();
            }
            const rows=document.querySelector('[data-world-map-shipment="'+cargo.id+'"]');
            const markers=[...document.querySelectorAll('[data-world-map-freight-site]')];
            return rows?.cells[4].textContent===position
              &&markers.length===(site?1:0)
              &&(!site||markers[0].dataset.worldMapFreightSite===site)
              &&JSON.stringify(S)===snapshot;
          };
          S=newWorldGame({country:'JP',name:'Shimbashi paper merchant'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
          const closedEarly=!worldInternationalRouteAvailable(S,profile);
          S.year=1920;S.month=1;S.monthCommitted=ym(1920,1)-1;
          applyWorldHistory(S);syncWorldIdentities(S);
          PAGE='corporateSubsidiaries';render();
          document.querySelector('#subName').value='Seattle paper importer';
          document.querySelector('#subCountry').value='US';
          document.querySelector('#subIndustry').value='manufacturing';
          document.querySelector('#subCapital').value='650000';
          createSub();
          const seller=company(S.playerId),buyer=S.firms.find(f=>f.name==='Seattle paper importer');
          const origin=seller.plants[0],destination=buyer.plants[0];
          destination.siteId='US-SEA';
          const terminal={id:'P'+S.seq++,name:'横浜新港',siteId:'JP-YOK',siteCountry:'JP',capacity:15,
            kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
          const assetCost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP');
          post(seller,{ppe:assetCost},{cash:assetCost},'検証用の有償荷役拠点','investing',S);
          seller.plants.push(terminal);
          syncPlant(seller);
          syncWorldIdentities(S);
          for(const firm of [buyer,seller]){
            firm.auto=false;firm.research.tree.done=[...new Set([...firm.research.tree.done,'production-1'])];
          }
          for(const [firm,id,q,value] of [[seller,'PRD-E16',1,4200],[seller,'PRD-E17',1,1200],
             [seller,'PRD-E18',1,3600],[seller,'PRD-E20',1,900],[seller,'PRD-M14',10,1000],
             [seller,'PRD-R04',15,1800],[buyer,'PRD-E20',1,700],[buyer,'PRD-E21',1,900]]){
            post(firm,{materials:value},{cash:value},'検証用の有償現物調達','operating',S);
            firm.stock[id]={q,v:value};
          }
          const blocked=rejects(()=>worldInternationalRegisterRoute(S,seller.id,profile));
          const depot=worldInstallDomesticWarehouse(S,seller.id,terminal.id,'JP-YOKOHAMA-SHINKO');
          const route=worldInternationalRegisterRoute(S,seller.id,profile);
          const inactive=structuredClone(S),closedBuyer=company(buyer.id,inactive);
          closedBuyer.reorgStatus='integrated';
          const beforeDenied=JSON.stringify(inactive);
          const inactiveRejected=rejects(()=>worldInternationalInstallWarehouse(
            inactive,buyer.id,destination.id,profile))&&JSON.stringify(inactive)===beforeDenied;
          const warehouse=worldInternationalInstallWarehouse(S,buyer.id,destination.id,profile);
          const openBuyerHub=worldMapWarehouseLedger(S).find(h=>h.id===warehouse.id);
          const dateYear=S.year,dateMonth=S.month;
          S.year=1900;S.month=1;
          const closedBuyerHub=worldMapWarehouseLedger(S).find(h=>h.id===warehouse.id);
          S.year=dateYear;S.month=dateMonth;
          const routeGatedCapacity=openBuyerHub?.status==='稼働設備'&&openBuyerHub?.available>0
            &&closedBuyerHub?.status==='航路条件待ち'&&closedBuyerHub?.available===0;
          const registered=route.plantId===origin.id&&route.transferWarehouseId===depot.id
            &&route.assetValue===9000&&route.capacityKg===10;
          const options={routeId:route.id,warehouseId:warehouse.id,productId:'PRD-M14',
            quantity:9,cargoLitres:36,unitPriceSeller:1200,maxPaymentBuyer:100000,paymentDays:60};
          // Shared seller inventory: domestic and foreign orders must consume
          // the same stock in global receipt order, regardless of channel.
          const fifo=[];
          for(const firstKind of ['international','domestic'])for(const explicit of [false,true]){
            const trial=structuredClone(S),producer=company(seller.id,trial);
            const capital=localFromBase(5000000,'JP',trial);
            post(producer,{cash:capital},{capital:capital},'検証用払込資本','financing',trial);
            const payer=trial.seq;
            post(producer,{investment:capital},{cash:capital},'検証用の国内法人設立','investing',trial);
            const {seedBase}=worldFoundationCapital(trial,producer,'JP',capital);
            const local=initFirm(trial,{name:'FIFO domestic importer',country:'JP',industry:'manufacturing',seedBase,size:.7,publicOwnership:false});
            local.owners=[{id:producer.id,econ:1,vote:1}];
            registerEquityLink(trial,{parentId:producer.id,childId:local.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:payer,
              childJournal:local.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,'JP',trial),
              cashAcquiredBase:baseFromLocal(acc(local,'cash'),'JP',trial)});
            // Two distinct sellers compete for the same depot. Reverse the
            // approval order so that only the original order IDs can set FIFO.
            if(!explicit){
              const g=structuredClone(trial),w=g.worldExpansion,source=company(local.id,g);
              source.plants[0].siteId='JP-TOK';source.auto=false;
              source.research.tree.done=[...new Set([...source.research.tree.done,'production-1'])];
              syncPlant(source);syncWorldIdentities(g);
              for(const [id,q,v] of [['PRD-E16',1,4200],['PRD-E17',1,1200],['PRD-M14',10,1000],['PRD-R04',15,1800]]){
                post(source,{materials:v},{cash:v},'検証用国内物流設備・現物','operating',g);
                source.stock[id]={q,v};
              }
              const rail=worldRegisterDomesticRoute(g,source.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
              const send=()=>worldPlaceDomesticOrder(g,producer.id,{routeId:rail.id,warehouseId:depot.id,productId:'PRD-M14',
                quantity:6,unitPrice:1200,maxFreight:100000});
              const ship=()=>worldInternationalPlaceOrder(g,buyer.id,{...options,quantity:3,cargoLitres:12,paymentDays:0});
              const foreignFirst=firstKind==='international';
              const a=foreignFirst?ship():send(),b=foreignFirst?send():ship();
              for(const o of [b,a]){
                if(o.id.startsWith('DO-'))worldActOnDomesticOrder(g,source.id,o.id,'approve');
                else worldInternationalActOrder(g,producer.id,o.id,'approve');
              }
              const date=m=>{g.month=m;g.monthCommitted=ym(1920,m)-1;applyWorldHistory(g);syncWorldIdentities(g);};
              date(2);worldResolvePhysicalOrders(g);
              const d=w.domesticShipments[0],i=w.internationalShipments[0];
              if(a.status!=='FILLED'||b.status!=='PARTIAL'||worldDomesticWarehouseReservations(w,depot.id)!==8
                ||i.loadKg!==(foreignFirst?6:2)||d.quantity!==(foreignFirst?2:6)||check(parsePayload(savePayload(g))).length)
                throw Error('Domestic receipt and export competing for one Yokohama depot: '+firstKind);
              for(let m=3;m<=8;m++){
                date(m);worldReceiveDomesticShipments(g);worldInternationalReceiveShipments(g);
                if(worldDomesticWarehouseReservations(w,depot.id)!==(m===3?i.loadKg:0))throw Error('Depot release month');
              }
              if(d.status!=='DELIVERED'||i.status!=='DELIVERED'||check(g).length||consolidate(g).errors.length)
                throw Error('Shared depot settlement');
            }
            local.plants[0].siteId='JP-YOK';local.auto=false;
            local.research.tree.done=[...new Set([...local.research.tree.done,'production-1'])];
            syncPlant(local);syncWorldIdentities(trial);
            for(const [firm,id,q,value] of [[producer,'PRD-E16',1,4200],[producer,'PRD-E17',1,1200],[local,'PRD-E20',1,700]]){
              post(firm,{materials:value},{cash:value},'検証用国内物流設備','operating',trial);
              firm.stock[id]={q,v:value};
            }
            if(phase7AvailableCash(trial,local)<100000)throw Error('FIFO buyer lacks genuine settlement capital');
            const dr=worldRegisterDomesticRoute(trial,producer.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
            const dw=worldInstallDomesticWarehouse(trial,local.id,local.plants[0].id,'JP-YOKOHAMA-SHINKO');
            const intl=()=>worldInternationalPlaceOrder(trial,buyer.id,{...options,quantity:7,cargoLitres:14,paymentDays:60,...(explicit?{orderDay:31}:{})});
            const domestic=()=>worldPlaceDomesticOrder(trial,local.id,{routeId:dr.id,warehouseId:dw.id,productId:'PRD-M14',
              quantity:7,unitPrice:1200,maxFreight:100000,...(explicit?{orderDay:31,paymentDays:60}:{})});
            // Ten units of stock fit the nominal rail capacity, but the
            // four-unit export's 16 litres take eight slots on the same train.
            if(!explicit){
              const run=legacy=>{
                const game=structuredClone(trial),w=game.worldExpansion;
                if(legacy)delete w.sharedIntermodalFromSeq;
                const ship=()=>worldInternationalPlaceOrder(game,buyer.id,{...options,quantity:4,cargoLitres:16,paymentDays:0});
                const send=()=>worldPlaceDomesticOrder(game,local.id,{routeId:dr.id,warehouseId:dw.id,productId:'PRD-M14',
                  quantity:6,unitPrice:1200,maxFreight:100000});
                const foreignFirst=firstKind==='international';
                const a=foreignFirst?ship():send(),b=foreignFirst?send():ship();
                for(const o of [b,a]){
                  if(o.id.startsWith('DO-'))worldActOnDomesticOrder(game,producer.id,o.id,'approve');
                  else worldInternationalActOrder(game,producer.id,o.id,'approve');
                }
                const date=m=>{game.month=m;game.monthCommitted=ym(1920,m)-1;applyWorldHistory(game);syncWorldIdentities(game);};
                date(2);worldResolvePhysicalOrders(game);
                const d=w.domesticShipments[0],i=w.internationalShipments[0],month=ym(1920,2);
                const [early,late]=foreignFirst?[i,d]:[d,i];
                const delay=legacy?0:1,railDate=month+1+(foreignFirst?0:delay);
                if(!(a.status==='FILLED'&&b.status==='FILLED'&&early.corridorQueue.slot===month
                  &&late.corridorQueue.slot===month+delay&&late.corridorQueue.delay===delay
                  &&i.loadKg===8&&d.quantity===6&&i.transfer.railDueAt===railDate
                  &&i.dueAt===railDate+4&&d.dueAt===month+1+(foreignFirst?delay:0)
                  &&!acc(company(producer.id,game),'sales')))
                  throw Error('Cross-channel shared rail booking '+JSON.stringify({firstKind,legacy,d,i}));
                const saved=parsePayload(savePayload(game));
                if(check(saved).length||legacy&&saved.worldExpansion.sharedIntermodalFromSeq!==game.seq)
                  throw Error('Rail booking save migration');
                if(legacy)return;
                const changed=structuredClone(game),cw=changed.worldExpansion;
                const forged=foreignFirst?cw.domesticShipments[0]:cw.internationalShipments[0];
                forged.corridorQueue.slot--;forged.corridorQueue.delay--;forged.dueAt--;
                if(forged.transfer)forged.transfer.railDueAt--;
                if(!rejects(()=>parsePayload(savePayload(changed))))throw Error('Forged cross-channel date accepted');
                date(3);worldReceiveDomesticShipments(game);worldInternationalReceiveShipments(game);
                if((d.status==='DELIVERED')===foreignFirst||(i.transfer.arrivedAt===month+1)!==foreignFirst)
                  throw Error('Shared railway early delivery');
                for(let m=4;m<=8;m++){
                  date(m);worldReceiveDomesticShipments(game);worldInternationalReceiveShipments(game);
                }
                if(!(d.status==='DELIVERED'&&i.status==='DELIVERED'&&i.receivedAt===railDate+4
                  &&company(local.id,game).stock['PRD-M14'].q===6&&company(buyer.id,game).stock['PRD-M14'].q===4
                  &&!acc(company(producer.id,game),'worldShipmentStock')&&!check(parsePayload(savePayload(game))).length
                  &&!consolidate(game).errors.length))throw Error('Shared rail settlement');
              };
              run(false);run(true);
            }
            const first=firstKind==='international'?intl():domestic(),second=firstKind==='international'?domestic():intl();
            const approve=o=>o.id.startsWith('DO-')?worldActOnDomesticOrder(trial,producer.id,o.id,'approve'):worldInternationalActOrder(trial,producer.id,o.id,'approve');
            approve(second);approve(first);
            if(!explicit){trial.month=2;trial.monthCommitted=ym(1920,2)-1;}
            worldResolvePhysicalOrders(trial);
            const dt=trial.worldExpansion.domesticShipments[0],it=trial.worldExpansion.internationalShipments[0];
            const exact=first.acceptedQty===7&&second.acceptedQty===3&&first.closedSequence<second.closedSequence
              &&producer.stock['PRD-M14'].q===0&&dt.quantity+it.quantity===10
              &&acc(producer,'worldShipmentStock')===1000&&acc(producer,'sales')===0;
            const terms=!explicit||it.credit.dueDate==='1920-03-31'&&dt.credit.dueDate==='1920-03-31'
              &&it.dispatchedAt===ym(1920,1)&&dt.dispatchedAt===ym(1920,1);
            const clean=!check(parsePayload(savePayload(trial))).length&&!consolidate(trial).errors.length;
            const before=JSON.stringify(trial);worldResolvePhysicalOrders(trial);
            const replay=before===JSON.stringify(trial);
            const tamper=!explicit||rejects(()=>{const copy=structuredClone(trial);copy.worldExpansion.internationalOrders[0].paymentTerms.dueDate='1920-04-01';parsePayload(savePayload(copy));});
            fifo.push({firstKind,explicit,exact,terms,clean,replay,tamper,diagnostic:{
              firstQty:first.acceptedQty,secondQty:second.acceptedQty,firstStatus:first.status,secondStatus:second.status,
              firstSequence:first.closedSequence,secondSequence:second.closedSequence,stock:producer.stock['PRD-M14'],
              shipmentStock:acc(producer,'worldShipmentStock'),sales:acc(producer,'sales'),
              domesticCash:acc(local,'cash'),domesticQuantity:dt?.quantity,foreignQuantity:it?.quantity}});
          }
          if(!fifo.every(x=>x.exact&&x.terms&&x.clean&&x.replay&&x.tamper))throw Error('Cross-channel FIFO '+JSON.stringify(fifo));
          // A 28 kg direct consignment competes with an 8 kg-equivalent
          // handoff for the same 32 kg Yokohama-Seattle sailing.
          for(const transferFirst of [true,false]){
            const g=structuredClone(S),w=g.worldExpansion,producer=company(seller.id,g);
            const importer=initFirm(g,{country:'US',name:'Seattle direct buyer',seedBase:1900000});
            importer.plants[0].siteId='US-SEA';importer.auto=false;
            importer.research.tree.done=[...new Set([...importer.research.tree.done,'production-1'])];
            syncWorldIdentities(g);
            for(const [f,id,q,v] of [[producer,'PRD-E18',1,3600],[producer,'PRD-R19',28,2800],
              [importer,'PRD-E20',1,700],[importer,'PRD-E21',1,900]]){
              post(f,{materials:v},{cash:v},'検証用現物調達','operating',g);f.stock[id]={q,v};
            }
            post(producer,{materials:1200},{cash:1200},"検証用石炭調達","operating",g);
            producer.stock["PRD-R04"].q+=10;producer.stock["PRD-R04"].v+=1200;
            const sea='JP-US-SEATTLE-STEAM',r=worldInternationalRegisterRoute(g,producer.id,sea);
            g.playerId=importer.id;
            const h=worldInternationalInstallWarehouse(g,importer.id,importer.plants[0].id,sea);
            g.playerId=producer.id;
            // With four slots left, a two-slot lot must not jump a six-slot
            // lot in the same depot. Both keep title and reserve the depot.
            if(!transferFirst){
              const game=structuredClone(g),world=game.worldExpansion;
              const moveTo=m=>{game.month=m;game.monthCommitted=ym(1920,m)-1;applyWorldHistory(game);syncWorldIdentities(game);};
              for(const quantity of [3,1]){
                const x=worldInternationalPlaceOrder(game,buyer.id,{...options,quantity,cargoLitres:quantity*4,paymentDays:0});
                worldInternationalActOrder(game,producer.id,x.id,'approve');
              }
              moveTo(2);worldResolvePhysicalOrders(game);
              moveTo(3);worldInternationalReceiveShipments(game);
              game.playerId=importer.id;
              const order=worldInternationalPlaceOrder(game,importer.id,{routeId:r.id,warehouseId:h.id,productId:'PRD-R19',
                quantity:28,unitPriceSeller:1200,maxPaymentBuyer:100000});
              game.playerId=producer.id;worldInternationalActOrder(game,producer.id,order.id,'approve');
              moveTo(4);worldResolvePhysicalOrders(game);
              const [first,last,priority]=world.internationalShipments,april=ym(1920,4),before=JSON.stringify(game);
              const plan=worldSharedSailingPlan(game,Infinity);
              const closes=structuredClone(game);
              closes.year=1922;closes.month=11;
              if(worldInternationalPlannedMonths(closes,route,{loadKg:2})!==null
                ||worldInternationalPlannedMonths(game,route,{loadKg:2})!==5)throw Error('Transfer must board before route closes');
              if(priority.loadKg!==28||first.loadKg!==6||last.loadKg!==2
                ||plan.get(first.id)!==april+1||plan.get(last.id)!==april+1||before!==JSON.stringify(game))
                throw Error('Sailing projection bypasses the front of the queue or mutates state');
              worldInternationalReceiveShipments(game);
              if(first.transfer.boardedAt!==null||last.transfer.boardedAt!==null
                ||worldDomesticWarehouseReservations(world,depot.id)!==8||acc(company(producer.id,game),'sales'))
                throw Error('Smaller lot skipped first transfer or premature revenue');
              const restored=parsePayload(savePayload(game));
              restored.month=5;restored.monthCommitted=april;applyWorldHistory(restored);syncWorldIdentities(restored);
              worldInternationalReceiveShipments(restored);
              const [a,b]=restored.worldExpansion.internationalShipments;
              if(a.transfer.boardedAt!==april+1||b.transfer.boardedAt!==april+1||!(a.transfer.seaSequence<b.transfer.seaSequence)
                ||worldDomesticWarehouseReservations(restored.worldExpansion,depot.id)!==0)
                throw Error('FIFO departure after save and load');
              const pressure=month=>worldInfrastructureRoutePressure(restored,'IR',month)
                .some(x=>x.buyerId===producer.id&&x.profileId===route.profileId);
              if(pressure(april+2))throw Error('Unpaid transfer counted as realized income');
              for(let m=6;m<=8;m++){
                restored.month=m;restored.monthCommitted=ym(1920,m)-1;applyWorldHistory(restored);syncWorldIdentities(restored);
                worldInternationalReceiveShipments(restored);
              }
              if(a.receivedAt!==april+4||b.receivedAt!==april+4||company(buyer.id,restored).stock['PRD-M14'].q!==4
                ||acc(company(producer.id,restored),'worldShipmentStock')||check(parsePayload(savePayload(restored))).length
                ||consolidate(restored).errors.length)throw Error('Shared depot FIFO settlement');
              if(!pressure(april+5)||pressure(april+13))throw Error('Paid sea-leg congestion window');
            }
            const order=worldInternationalPlaceOrder(g,buyer.id,{...options,paymentDays:0});
            worldInternationalActOrder(g,producer.id,order.id,'approve');
            const move=m=>{g.month=m;g.monthCommitted=ym(1920,m)-1;applyWorldHistory(g);syncWorldIdentities(g);};
            move(2);worldInternationalResolveOrders(g);
            move(3);worldInternationalReceiveShipments(g);
            g.playerId=importer.id;
            const direct=worldInternationalPlaceOrder(g,importer.id,{routeId:r.id,warehouseId:h.id,productId:'PRD-R19',
              quantity:28,unitPriceSeller:1200,maxPaymentBuyer:100000});
            g.playerId=producer.id;worldInternationalActOrder(g,producer.id,direct.id,'approve');
            move(4);
            if(transferFirst)worldInternationalReceiveShipments(g);
            worldInternationalResolveOrders(g);worldInternationalReceiveShipments(g);
            const [x,y]=w.internationalShipments,april=ym(1920,4);
            if(!(x.loadKg===8&&y?.loadKg===28&&x.transfer.boardedAt===(transferFirst?april:null)
              &&y.corridorQueue.slot===april+(transferFirst?1:0)
              &&worldDomesticWarehouseReservations(w,depot.id)===(transferFirst?0:8)
              &&!check(parsePayload(savePayload(g))).length))throw Error('Shared sailing '+JSON.stringify({x,y,direct}));
            move(5);worldInternationalReceiveShipments(g);
            if(x.transfer.boardedAt!==april+(transferFirst?0:1))throw Error('Missed next sailing');
            const forged=structuredClone(g),fx=forged.worldExpansion.internationalShipments[0];
            delete fx.transfer.seaSequence;
            if(!rejects(()=>parsePayload(savePayload(forged))))throw Error('Missing sea booking');
            move(7);worldInternationalReceiveShipments(g);
            if((x.status==='DELIVERED')!==transferFirst||(y.status==='DELIVERED')===transferFirst)throw Error('Sea early delivery');
            move(8);worldInternationalReceiveShipments(g);
            if(!(x.status==='DELIVERED'&&y.status==='DELIVERED'&&importer.stock['PRD-R19'].q===28
              &&!acc(producer,'worldShipmentStock')&&!check(parsePayload(savePayload(g))).length&&!consolidate(g).errors.length))
              throw Error('Sea final receipt');
          }
          // Phase 4 regression: a damaged transfer depot must cap new
          // international allocation, not merely the unchanged route capacity.
          const damaged=structuredClone(S),d=damaged.worldExpansion.domesticWarehouses[depot.id];
          d.condition=50;
          const damagedOrder=worldInternationalPlaceOrder(damaged,buyer.id,options);
          worldInternationalActOrder(damaged,seller.id,damagedOrder.id,'approve');
          damaged.month=2;worldInternationalResolveOrders(damaged);
          const damagedCargo=damaged.worldExpansion.internationalShipments[0];
          const damagedHub=worldMapWarehouseLedger(damaged).find(h=>h.id===depot.id);
          const damagedCapacity=damagedOrder.acceptedQty===2&&damagedCargo?.loadKg===4
            &&damagedHub?.effectiveCapacity===4&&damagedHub?.reserved===4
            &&damagedHub?.available===0&&damagedHub?.status==='稼働設備'
            &&!check(damaged).length;
          const first=worldInternationalPlaceOrder(S,buyer.id,options);
          const second=worldInternationalPlaceOrder(S,buyer.id,{...options,quantity:1,cargoLitres:2});
          for(const o of [first,second])worldInternationalActOrder(S,seller.id,o.id,'approve');
          route.condition=90;
          advance(2);worldInternationalResolveOrders(S);worldInternationalSettleCredit(S);
          const [cargo]=S.worldExpansion.internationalShipments;
          const loaded=first.acceptedQty===4&&second.result==='NO_ALLOCATION'&&cargo?.loadKg===8
            &&cargo.transfer.fuelRail===1&&cargo.transfer.fuelSea===4&&seller.stock['PRD-R04'].q===10
            &&worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===8
            &&rejects(()=>worldRetireDomesticAsset(S,seller.id,'warehouse',depot.id))
            &&!buyer.stock['PRD-M14']?.q&&acc(seller,'worldShipmentStock')===cargo.bookCost;
          const showingRail=mapPosition(cargo,'東京・京浜 [JP-TOK] → 横浜・桜木町／新港 [JP-YOK]');
          const equipment=document.querySelector('[data-world-map-equipment="'+route.id+'"]');
          const routeCapacity=showingRail&&equipment?.cells[3].textContent==='9 kg'
            &&equipment?.cells[4].textContent==='8 kg'&&equipment?.cells[5].textContent==='1 kg';
          terminal.paused=true;syncPlant(seller);
          advance(3);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);
          const pausedHub=worldMapWarehouseLedger(S).find(h=>h.id===depot.id);
          const pausedCapacity=pausedHub?.status==='拠点休止中'&&pausedHub?.available===0
            &&pausedHub?.reserved===8;
          const waits=cargo.transfer.arrivedAt===null&&cargo.transfer.boardedAt===null
            &&cargo.credit.dueDate==='1920-04-01'&&cargo.credit.paidAt===null;
          const railPosition=mapPosition(cargo,'東京・京浜 [JP-TOK] → 横浜・桜木町／新港 [JP-YOK]');
          terminal.paused=false;syncPlant(seller);
          advance(4);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);
          const savedInPort=parsePayload(savePayload(S));
          const held=cargo.transfer.arrivedAt===ym(1920,4)&&cargo.transfer.boardedAt===null
            &&cargo.credit.paidAt===ym(1920,4)&&!acc(seller,'sales')
            &&savedInPort.worldExpansion.internationalShipments[0].transfer.arrivedAt===ym(1920,4)
            &&worldInternationalTradePanel(seller,true).includes('横浜新港で積替え待ち')
            &&routeDetail().includes('横浜新港で積替え待ち');
          const portPosition=mapPosition(cargo,'横浜・桜木町／新港 [JP-YOK]','JP-YOK');
          const forged=structuredClone(S);forged.worldExpansion.internationalShipments[0].transfer.railDueAt--;
          const audit=rejects(()=>parsePayload(savePayload(forged)));
          advance(5);worldInternationalReceiveShipments(S);
          const boarded=cargo.transfer.boardedAt===ym(1920,5)&&cargo.dueAt===ym(1920,8)
            &&worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===0&&!buyer.stock['PRD-M14']?.q
            &&routeDetail().includes('船積み済み')&&routeDetail().includes('1920年8月');
          const seaPosition=mapPosition(cargo,'横浜・桜木町／新港 [JP-YOK] → シアトル港 [US-SEA]');
          advance(7);worldInternationalReceiveShipments(S);
          const stillOwned=cargo.status==='IN_TRANSIT'&&acc(seller,'worldShipmentStock')===cargo.bookCost;
          advance(8);worldInternationalReceiveShipments(S);
          const reopened=parsePayload(savePayload(S));
          const settled=cargo.status==='DELIVERED'&&buyer.stock['PRD-M14'].q===4
            &&buyer.stock['PRD-M14'].v===cargo.totalBuyer&&!acc(seller,'worldShipmentStock')
            &&-acc(seller,'sales')===worldInternationalSale(cargo)&&!check(reopened).length&&!consolidate(reopened).errors.length;
          return {closedEarly,blocked,inactiveRejected,registered,routeGatedCapacity,damagedCapacity,loaded,pausedCapacity,waits,
            routeCapacity,railPosition,held,portPosition,audit,boarded,seaPosition,stillOwned,settled};
        }""")
        assert all(result.values()), result
        assert not errors, errors
        browser.close()
    print("PASS shared sailing queue: smaller lot waits behind blocked cargo, save, departure and revenue")
    print("PASS direct and transferred sea freight in both booking orders, depot retention, receipts and save")
    print("PASS domestic receipt and international transshipment competing for one depot, both priorities and release")
    print("PASS shared rail FIFO in both order directions, volume, delayed receipts, migration and tamper rejection")
    print("PASS cross-channel domestic/international FIFO: four real shared-stock and order-date cases, original terms, no replay, save and tamper rejection")
    print("PASS Phase 4 Tokyo–Yokohama–Seattle: rail, finite transfer warehouse, steamship, title, journals and save")


if __name__ == "__main__":
    main()
