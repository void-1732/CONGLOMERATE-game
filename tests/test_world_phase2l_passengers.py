"""Dated rail trips settle real business travel costs without generic service sales."""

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
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        carrier_cases=page.evaluate("""()=>{
 const results=[];
 for(const [country,routeId] of [['JP','RAIL-JP-TOK-NGO'],['UK','RAIL-UK-LON-FR-PAR']]){
  const s=newWorldGame({country,era:2020,name:'Corporate passenger carrier'}),client=company(s.playerId,s),route=WORLD_PASSENGER_ROUTES[routeId],origin=client.plants[0];
  origin.siteId=route.from;const dest={...structuredClone(origin),id:'P-CORP-TRIP-'+country,siteId:route.to,name:'Destination'};client.plants.push(dest);syncPlant(client);
  const capital=localFromBase(600000,country,s),journal=s.seq;
  post(client,{investment:capital},{cash:capital},'検証用設立','investing',s);
  const p=initFirm(s,{name:'Carrier',country,industry:'service',seedBase:600000,publicOwnership:false});
  p.owners=[{id:client.id,econ:1,vote:1}];
  registerEquityLink(s,{parentId:client.id,childId:p.id,ratio:1,kind:'foundation',considerationLocal:capital,buyerJournal:journal,childJournal:p.journals.find(j=>j.text==='創業資本').id,bookEquityBase:baseFromLocal(capital,country,s),cashAcquiredBase:baseFromLocal(acc(p,'cash'),country,s)});
  p.plants[0].siteId=route.from;syncPlant(p);client.staff.sales=8;p.staff.sales=3;syncWorldIdentities(s);
  const book=n=>worldBookPassengerTrip(s,client.id,routeId,origin.id,dest.id,n,p.id,p.plants[0].id);
  const reject=fn=>{try{fn();return false}catch{return true}};
  const noVehicle=reject(()=>book(1));
  const put=(id,q,v)=>{post(p,{materials:v},{cash:v},'検証用旅客現物','operating',s);p.stock[id]={q,v};};
  put('PRD-E16',1,1200);const noInfrastructure=reject(()=>book(1));
  put('PRD-E04',1,600);put('PRD-R04',2,180);p.research.tree.done=[...new Set([...p.research.tree.done,'energy-1'])];
  worldInstallGenerator(s,p.id,p.plants[0].id);const power=worldGeneratePower(s,p.id,p.plants[0].id,2),budget=s.worldExpansion.powerAllocations[p.plants[0].id];
  const noFleet=reject(()=>book(1)),ppe=acc(p,'ppe'),material=acc(p,'materials');
  const fleet=worldInstallPassengerFleet(s,p.id,p.plants[0].id),capitalized=acc(p,'ppe')===ppe+1200&&acc(p,'materials')===material-1200&&!p.stock['PRD-E16'].q;
  const operatingFuel=acc(p,'otherExpense');
  const start=acc(client,'cash'),pc=acc(p,'cash'),before=consolidate(s).pl.intercompanySales;
  const trip=book(2),advance=trip.status==='BOOKED'&&acc(p,'cash')===pc&&acc(client,'worldTravelAdvance')===trip.fare&&!worldServiceActivity(s,route.productId).length;
  const snap=JSON.stringify(s),capacity=reject(()=>book(2))&&snap===JSON.stringify(s);
  const blocked=worldDomesticBlocksReorganization(s,p.id,p.plants[0]);
  const fleetBlocked=trip.fleetId===fleet.id&&reject(()=>worldRetireDomesticAsset(s,p.id,'passenger-fleet',fleet.id));
  const savedPending=parsePayload(savePayload(s)),pending=!check(savedPending).length&&savedPending.worldExpansion.passengerTrips[0].providerId===p.id;
  const old=structuredClone(s);delete old.worldExpansion.passengerPowerFromSeq;delete old.worldExpansion.passengerFleetFromSeq;const migrated=parsePayload(savePayload(old)),legacy=migrated.worldExpansion.passengerPowerFromSeq===old.seq&&!check(migrated).length;
  const cancel=book(1);worldCancelPassengerTrip(s,client.id,cancel.id);
  const refunded=cancel.status==='REFUNDED'&&cancel.providerJournal===null&&acc(p,'cash')===pc&&acc(client,'cash')===start-trip.fare;
  worldFinishPassengerTrips(s);const activity=worldServiceActivity(s,route.productId)[0];
  const revenue=trip.status==='ARRIVED'&&activity.providerId===p.id&&activity.quantity===2&&acc(p,'cash')===pc+trip.fare&&-acc(p,'serviceRevenue')===trip.fare&&acc(client,'worldTravelAdvance')===0;
  const eliminated=consolidate(s).pl.intercompanySales-before===baseFromLocal(trip.fare,country,s);
  const metered=trip.powerReceiptId===power.id&&trip.powerUseAt===0&&trip.powerKwh===2&&trip.powerCost===Math.floor(2*power.fuelBookCost/power.deliveredKwh)&&budget.usedKwh===2&&budget.expensedFuelCost===trip.powerCost&&p.stock['PRD-E16'].q===0&&acc(p,'otherExpense')===operatingFuel;
  const once=JSON.stringify(s);worldFinishPassengerTrips(s);const replay=once===JSON.stringify(s);
  const clean=()=>!check(parsePayload(savePayload(s))).length&&!consolidate(s).errors.length;
  const restored=clean();
  const bad=structuredClone(s);bad.worldExpansion.passengerTrips[0].providerJournal++;
  const tamper=reject(()=>parsePayload(savePayload(bad)));
  const fleetTamper=['fleetId'].every(k=>{const x=structuredClone(s);delete x.worldExpansion.passengerTrips[0][k];return reject(()=>parsePayload(savePayload(x)));})&&(()=>{const x=structuredClone(s);delete x.worldExpansion.passengerFleets[fleet.id];return reject(()=>parsePayload(savePayload(x)));})();
  const tamperPower=['powerReceiptId','powerUseAt','powerKwh','powerCost'].every(k=>{const x=structuredClone(s);delete x.worldExpansion.passengerTrips[0][k];return reject(()=>parsePayload(savePayload(x)));});
  post(p,{labor:100},{cash:100},'検証用旅客労務','operating',s);
  s.month=4;s.monthCommitted=ym(2020,4)-1;applyWorldHistory(s);syncWorldIdentities(s);worldRefreshCatalogDesiredPrices(s);
  const op=worldCurrentQuarterCatalogOperatingPrice(s,p,route.productId),idx=worldPhase3ServiceMarketIndex(s,ym(2020,3),ym(2020,1)),fee=idx.fees.get(idx.key(country,route.productId));
  const cost=100+operatingFuel;
  const pricing=op?.cost===cost&&op.quantity===2&&op.price===worldCatalogDesiredPrice(cost,2,worldCatalogMarkupAt(p,ym(2020,4)))&&fee?.amount===trip.fare;
  const stopped=book(1);worldFinishPassengerTrips(s);const failure=stopped.status==='REFUNDED'&&stopped.providerJournal===null&&stopped.powerReceiptId===undefined&&clean();
  const staffStopped=book(1);p.staff.sales=0;worldFinishPassengerTrips(s);const staffFailure=staffStopped.status==='REFUNDED'&&clean();
  const depBefore=acc(p,'accdep');worldDepreciateInfrastructure(s);const depreciation=fleet.accumulatedDepreciation===10&&acc(p,'accdep')<depBefore&&p.journals.some(j=>j.text==='旅客車両の固定維持費 '+fleet.id);
  const beforeRetire=acc(p,'ppe');worldRetireDomesticAsset(s,p.id,'passenger-fleet',fleet.id);const retirement=fleet.retiredAt===ym(s.year,s.month)&&acc(p,'ppe')===beforeRetire-1200&&clean();
  results.push({country,checks:{advance,capacity,blocked,pending,refunded,revenue,eliminated,replay,restored,tamper,pricing,failure,noVehicle,noInfrastructure,legacy,metered,tamperPower,staffFailure,noFleet,capitalized,fleetBlocked,fleetTamper,depreciation,retirement}});
 }
 return results;
}""")
        assert len(carrier_cases)==2 and all(len(c["checks"])==24 and all(c["checks"].values()) for c in carrier_cases),carrier_cases
        print("PASS corporate domestic and international passenger carrier, fixed vehicle assets and real power: 48/48",flush=True)
        page.evaluate("""() => {
          S=newWorldGame({country:'JP',name:'Rail trips'});
          VIEW_FIRM=S.playerId;PAGE='facilityProduction';
          requestOperationSaveV037=()=>true;
          saveAuto=async()=>true;
          const parent=company(S.playerId),origin=parent.plants[0];
          for(const [siteId,name] of [['JP-NGO','名古屋'],['UK-LON','ロンドン'],['FR-PAR','パリ']]){
            parent.plants.push({...structuredClone(origin),siteId,name,id:'P-TRIP-'+siteId});
          }
          syncPlant(parent);syncWorldIdentities(S);
          function date(year,month){
            S.year=year;S.month=month;S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);syncWorldIdentities(S);
          }
          date(1964,9);
          function rejects(action,fragment){try{action();return false;}catch(e){return e.message.includes(fragment);}}
          const bookDomestic=n=>worldBookPassengerTrip(S,parent.id,'RAIL-JP-TOK-NGO',origin.id,'P-TRIP-JP-NGO',n);
          const domesticEra=rejects(()=>bookDomestic(1),'運行年代');
          date(1994,11);
          const bookInternational=n=>worldBookPassengerTrip(S,parent.id,'RAIL-UK-LON-FR-PAR',
            'P-TRIP-UK-LON','P-TRIP-FR-PAR',n);
          const internationalEra=rejects(()=>bookInternational(1),'運行年代');
          date(1994,12);parent.staff.sales=6;
          const expense=acc(parent,'otherExpense'),priorCash=acc(parent,'cash');
          window.tripFixtures={domesticEra,internationalEra,expense,priorCash};
          render();
        }""")
        page.locator("#world-domestic > summary").click()
        domestic = page.locator('form[data-world-domestic="trip-book"]:has(option[value^="RAIL-JP-TOK-NGO|"])')
        domestic.locator('input[name="people"]').fill("4")
        domestic.get_by_role("button", name="鉄道出張を予約").click()
        result = page.evaluate("""async () => {
          const parent=company(S.playerId),origin=parent.plants[0],w=S.worldExpansion;
          const {domesticEra,internationalEra,expense,priorCash}=window.tripFixtures;
          const domestic=w.passengerTrips[0];
          const uiBooked=domestic.passengers===4&&domestic.status==='BOOKED'&&domestic.routeId==='RAIL-JP-TOK-NGO'
            &&acc(parent,'cash')===priorCash-domestic.fare&&acc(parent,'otherExpense')===expense
            &&acc(parent,'worldTravelAdvance')===domestic.fare&&worldServiceActivity(S,'PRD-S01').length===0;
          const bookInternational=n=>worldBookPassengerTrip(S,parent.id,'RAIL-UK-LON-FR-PAR',
            'P-TRIP-UK-LON','P-TRIP-FR-PAR',n);
          const rejects=(action,fragment)=>{try{action();return false;}catch(e){return e.message.includes(fragment);}};
          const rejectsStaff=rejects(()=>bookInternational(3),'人数');
          parent.staff.sales=20;
          const rejectsCapacity=rejects(()=>worldBookPassengerTrip(S,parent.id,'RAIL-JP-TOK-NGO',
            origin.id,'P-TRIP-JP-NGO',3),'予約枠');
          parent.staff.sales=6;
          const rejectsSite=rejects(()=>worldBookPassengerTrip(S,parent.id,'RAIL-JP-TOK-NGO',
            origin.id,'P-TRIP-FR-PAR',1),'拠点');
          const canceled=bookInternational(2);
          const blocksClosure=worldDomesticBlocksReorganization(S,parent.id,parent.plants.find(p=>p.id==='P-TRIP-FR-PAR'));
          worldCancelPassengerTrip(S,parent.id,canceled.id);
          const refund=canceled.status==='REFUNDED'&&acc(parent,'cash')===priorCash-domestic.fare
            &&rejects(()=>worldCancelPassengerTrip(S,parent.id,canceled.id),'未利用');
          const international=bookInternational(2);
          const saved=parsePayload(savePayload(S)),pendingRestored=!check(saved).length
            &&saved.worldExpansion.passengerTrips.find(x=>x.id===international.id).status==='BOOKED';
          const bad=structuredClone(saved);bad.worldExpansion.passengerTrips[0].fare++;
          const rejectsAltered=rejects(()=>worldValidatePassengerTrips(bad),'運賃');
          const scope=cloned=>{
            const provider=initFirm(cloned,{name:'No earned service',country:'JP',industry:'service'});
            provider._salesNow=0;provider._unitsNow=0;
            sellMonthly(cloned,[]);
            return -acc(provider,'serviceRevenue');
          };
          const worldIncome=scope(structuredClone(S)),legacy=structuredClone(S);
          delete legacy.worldExpansion;
          const refusesGenericService=!worldIncome&&scope(legacy)>0;
          await runMonth();
          const arrivals=S.worldExpansion.passengerTrips.filter(t=>t.status==='ARRIVED');
          const delivered=arrivals.length===2&&worldServiceActivity(S,'PRD-S01')[0]?.amount===domestic.fare
            &&worldServiceActivity(S,'PRD-S02')[0]?.amount===international.fare
            &&worldServiceActivity(S,'PRD-S02')[0]?.providerId===null;
          const closed=parsePayload(savePayload(S)),firm=company(S.playerId,closed);
          const settled=acc(firm,'worldTravelAdvance')===0&&!check(closed).length&&!consolidate(closed).errors.length
            &&arrivals.every(t=>firm.journals.find(j=>j.id===t.finishJournal)?.dr[0][0]==='otherExpense')
            &&acc(firm,'serviceRevenue')===0;
          return {domesticEra,internationalEra,uiBooked,rejectsStaff,rejectsCapacity,rejectsSite,blocksClosure,refund,
            pendingRestored,rejectsAltered,refusesGenericService,delivered,settled};
        }""")
        assert all(result.values()), result
        assert not errors, errors
        browser.close()
    print("PASS Phase 2-L dated domestic/international passenger travel, prepaid/expense/refund, save")


if __name__ == "__main__":
    main()
