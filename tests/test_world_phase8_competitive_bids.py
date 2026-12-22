"""Phase 8 SPEC-122 competitive quote selection (actual browser game function)."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads("[[[{\"buyerId\":\"A\",\"targetId\":\"T\",\"total\":100,\"score\":90,\"accepted\":true,\"available\":1000},{\"buyerId\":\"B\",\"targetId\":\"T\",\"total\":120,\"score\":20,\"accepted\":true,\"available\":1000}],\"B\"],[[{\"buyerId\":\"A\",\"targetId\":\"T\",\"total\":100,\"score\":90,\"accepted\":true,\"available\":1000},{\"buyerId\":\"B\",\"targetId\":\"T\",\"total\":120,\"score\":20,\"accepted\":false,\"available\":1000}],\"A\"],[[{\"buyerId\":\"A\",\"targetId\":\"T\",\"total\":100,\"score\":90,\"accepted\":true,\"available\":1000},{\"buyerId\":\"B\",\"targetId\":\"T\",\"total\":120,\"score\":20,\"accepted\":true,\"available\":200}],\"A\"],[[{\"buyerId\":\"B\",\"targetId\":\"T\",\"total\":100,\"score\":90,\"accepted\":true,\"available\":1000},{\"buyerId\":\"A\",\"targetId\":\"T\",\"total\":100,\"score\":20,\"accepted\":true,\"available\":1000}],\"A\"],[[{\"buyerId\":\"A\",\"targetId\":\"T\",\"total\":100,\"score\":90,\"accepted\":false,\"available\":1000}],null],[[{\"buyerId\":\"A\",\"targetId\":\"T\",\"total\":100,\"score\":90,\"accepted\":true,\"available\":1000},{\"buyerId\":\"B\",\"targetId\":\"U\",\"total\":120,\"score\":20,\"accepted\":true,\"available\":1000}],\"A\"]]")

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"))
        page = browser.new_page()
        page.goto(os.getenv("CONGLOMERATE_TEST_URL", (ROOT / "index.html").as_uri()), wait_until="load")
        page.wait_for_function("STORAGE_READY")
        page.evaluate("()=>{window.renderMergerArchive=render}")
        for proposals, expected in CASES:
            actual = page.evaluate("(rows) => phase8SelectCompetitiveBid(rows)?.buyerId ?? null", proposals)
            assert actual == expected, (proposals, actual, expected)
        unequal_stakes = [
            {"buyerId":"A","targetId":"T","total":500,"shareQuantity":50,"score":90,"accepted":True,"available":5000},
            {"buyerId":"B","targetId":"T","total":240,"shareQuantity":20,"score":20,"accepted":True,"available":5000},
        ]
        for rows in (unequal_stakes, list(reversed(unequal_stakes))):
            assert page.evaluate("(rows) => phase8SelectCompetitiveBid(rows)?.buyerId",rows)=="B"
        print("Phase 8 SPEC-122: higher price per share wins even with a smaller additional stake")
        base = json.loads("{\"sameCountry\":true,\"sameIndustry\":true,\"buyerValue\":1000,\"targetValue\":300,\"profit\":30,\"sales\":400,\"novelTech\":0,\"marketShare\":0,\"verticalMatches\":0}")
        baseline = page.evaluate("(x) => phase8StrategicScore(x)", base)
        for name, patch, sign in json.loads("[[\"technology\",{\"novelTech\":5},1],[\"share\",{\"marketShare\":0.4},1],[\"vertical\",{\"verticalMatches\":2},1],[\"profit\",{\"profit\":-30},-1],[\"oversize\",{\"targetValue\":3000},-1],[\"no sales\",{\"sales\":0},-1]]"):
            actual = page.evaluate("(x) => phase8StrategicScore(x)", {**base, **patch})
            assert (actual > baseline) - (actual < baseline) == sign, (name, actual, baseline)
        print("Phase 8 strategic scoring: 6/6 passed")
        profile_audit=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Strategic profile audit'}),a=company(s.playerId,s);
 const b=initFirm(s,{name:'Supply chain target',country:'JP',industry:'manufacturing',seedBase:2000000});
 const p=a.plants[0],q=b.plants[0];
 for(const f of [a,b])for(const id of ['production-1','materials-1'])if(!f.research.tree.done.includes(id))f.research.tree.done.push(id);
 p.worldPlan={productId:'PRD-C02',quantity:4};q.worldPlan={productId:'PRD-M12',quantity:2};
 const before=JSON.stringify(s),profiles=new Map(),peers=new Map();
 for(const f of s.firms)if(isActiveCorporateFirm(f)){
  profiles.set(f.id,phase8StrategicProfile(s,f));
  const key=f.country+'|'+f.industry;peers.set(key,(peers.get(key)??0)+Math.max(0,f.monthly?.sales??0));
 }
 const firms=[...profiles.keys()].map(id=>company(id,s));
 let pairs=0,exact=true;
 for(const x of firms.slice(0,7))for(const y of firms){if(x===y)continue;
  const v=maValuation(s,x),plain=phase8StrategicInputs(s,x,y,v,peers),cached=phase8StrategicInputs(s,x,y,v,peers,profiles);
  exact&&=JSON.stringify(plain)===JSON.stringify(cached);pairs++;
 }
 const recipe=WORLD_SUPPLEMENTAL_BY_ID.get(p.worldPlan.productId);
 const inputs=recipe.inputs.every(([id])=>profiles.get(a.id).inputs.get(id)===worldDomesticPlannedInput(s,a,id));
 return {exact,pairs:pairs>100,inputs,readOnly:JSON.stringify(s)===before};
}""")
        assert all(profile_audit.values()),profile_audit
        print("PASS strategic acquisition profile equivalence:",len(profile_audit),flush=True)
        quoted_ranking=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Actual consideration and operating size'});
 const f=initFirm(s,{name:'Strategic acquirer',country:'JP',industry:'manufacturing',seedBase:5000000});
 const t=initFirm(s,{name:'Strategic target',country:'JP',industry:'manufacturing',seedBase:2000000});
 const u=initFirm(s,{name:'Alternative target',country:'JP',industry:'manufacturing',seedBase:2000000});
 post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 syncWorldIdentities(s);ensureMAState(s);
 const v=maValuation(s,f),profiles=new Map([[f.id,phase8StrategicProfile(s,f)],[t.id,phase8StrategicProfile(s,t)]]);
 const input=phase8StrategicInputs(s,f,t,v,new Map(),profiles);
 const operatingSize=phase8StrategicScore({...input,buyerWorkers:100,targetWorkers:20})
  >phase8StrategicScore({...input,buyerWorkers:100,targetWorkers:180});
 const before=JSON.stringify(s),cheap=maQuote(s,f,t,70,1.6),dear=maQuote(s,f,u,70,2.4),score=phase8StrategicScore(input);
 const proposal=(target,q)=>({buyerId:f.id,targetId:target.id,total:q.total,available:q.available,accepted:q.accepted,
  shareQuantity:q.shareQuantity,score:phase8PriceAdjustedBidScore(score,q)});
 const p=proposal(t,cheap),q=proposal(u,dear);
 return {realQuotes:cheap.accepted&&dear.accepted&&cheap.total<dear.total,operatingSize,
  priceRank:p.score>q.score&&phase8SelectCompetitiveBid([q,p])===p,
  ledgerSafe:before===JSON.stringify(s),cache:input.buyerWorkers===worldLaborHeadcount(f)&&input.targetWorkers===worldLaborHeadcount(t)};
}""")
        assert all(quoted_ranking.values()),quoted_ranking
        print("PASS strategic ranking uses operating size and actual accepted consideration:",len(quoted_ranking),flush=True)
        valuation=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Observed acquisition price',era:2020}),buyer=company(s.playerId,s);
 const t=initFirm(s,{name:'Market observation target',country:'JP',industry:'manufacturing',seedBase:2000000,publicOwnership:true});
 post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);syncWorldIdentities(s);ensureMAState(s);
 const fundamental=maValuation(s,t).reference,prior=maQuote(s,buyer,t,10,2.5);
 const deal=executeMADeal(s,buyer.id,t.id,10,2.5),same=maQuote(s,buyer,t,10,2.5);
 s.month=2;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const before=JSON.stringify(s),next=maQuote(s,buyer,t,10,2.5),basis=maValuation(s,t).reference;
 const expected=Math.round(basis*.8+clamp(deal.priceBase*10,basis*.5,basis*1.5)*.2);
 const readonly=before===JSON.stringify(s),related=phase8AcquisitionPriceReference(s,buyer,t,.7,maValuation(s,t),false);
 return {first:prior.reference===fundamental&&prior.marketReference===null,
  sameMonth:same.marketReference===null,observed:next.marketReference===deal.priceBase*10,
  paidQuote:next.reference===expected&&next.total===Math.round(expected*.1*2.5),
  noSynergy:next.synergyBase===0,related:related.reference===basis&&related.marketReference===null,readonly};
}""")
        assert all(valuation.values()),valuation
        print("PASS actual prior market consideration in acquisition pricing and related-party isolation:",len(valuation),flush=True)
        synergy=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Staged control synergy',era:2020});
 const b=initFirm(s,{name:'Synergy buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 const t=initFirm(s,{name:'Synergy target',country:'JP',industry:'manufacturing',seedBase:2000000});
 post(b,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 for(const f of [b,t]){
  f.plans=Object.fromEntries(Object.keys(f.plans).map(id=>[id,0]));
  for(const p of f.plants){p.kind='integrated';p.focus='all';p.lastProduced=0;p.lastUtilization=0;p.paused=false;p.worldPlan=null;p.wirePlan=0;p.componentLines=[];}
  syncPlant(f);
 }
 b.monthly.profit=20000;syncWorldIdentities(s);ensureMAState(s);
 const trial=structuredClone(s),bidder=company(b.id,trial),issuer=company(t.id,trial);
 const ally=initFirm(trial,{name:'Domestic ally',country:'JP',industry:'manufacturing',seedBase:200000000});
 syncWorldIdentities(trial);ensureMAState(trial);
 post(bidder,{cash:10000000000},{capital:10000000000},'防衛試験資本','financing',trial);
 const q=maQuote(trial,bidder,issuer,70,1.8),lead={...q,score:1,buyerId:b.id,targetId:t.id};
 const snap=JSON.stringify(trial),defend=(pool,m)=>phase8DefendIndependentBid(trial,lead,pool,m,new Set());
 const counter=defend([],ym(2020,1)),white=defend([ally],ym(2020,1));
 const tender=structuredClone(trial),player=company(tender.playerId,tender),issuer2=company(t.id,tender);
 post(player,{cash:10000000000},{capital:10000000000},'対抗買付用資本','financing',tender);
 executeMADeal(tender,player.id,t.id,10,2.5);
 const tenderCash=acc(player,'cash'),min=phase7TenderBounds(tender,player,issuer2).minimum;
 const reservation=phase7ProposeTender(tender,player.id,t.id,min,1.8);
 const won=phase7SettleMA(tender,player.id,reservation.id);
 const defense=won.counterBuyer===ally.id&&acc(player,'cash')===tenderCash&&!phase7ReservedCash(tender,player.id)&&
  controller(parsePayload(savePayload(tender)),t.id,ally.id)&&lead.accepted&&counter.total>lead.total&&white.buyerId===ally.id&&white.total>counter.total&&
  defend([ally],ym(1900,1))===lead&&JSON.stringify(trial)===snap;
 // Apply a genuine reservation in the UK on both sides of the dated
 // capital action gate, then verify release restores ordinary quoting.
 const uk=newWorldGame({country:'UK',name:'UK capital defense',era:2020}),ukBuyer=company(uk.playerId,uk);
 const ukIssuer=uk.firms.find(f=>!f.player&&f.country==='UK'&&f.industry==='auto');
 post(ukBuyer,{cash:10000000000},{capital:10000000000},'検証用資本','financing',uk);
 uk.year=2024;uk.month=1;uk.monthCommitted=ym(2024,1)-1;applyWorldHistory(uk);syncWorldIdentities(uk);
 executeMADeal(uk,ukBuyer.id,ukIssuer.id,10,2.5);
 const ukMin=phase7TenderBounds(uk,ukBuyer,ukIssuer).minimum,ukReservation=phase7ProposeTender(uk,ukBuyer.id,ukIssuer.id,ukMin,2);
 const ukSnapshot=JSON.stringify(uk),held=fn=>{try{fn();return false}catch(e){return e.message.includes('英国公開買付中')}};
 const ukHeld=phase8CapitalDefenseHold(uk,ukIssuer)&&held(()=>capitalQuote(uk,ukIssuer,5,1))&&held(()=>shareBuybackQuoteV0271(uk,ukIssuer,1,1.5))&&JSON.stringify(uk)===ukSnapshot;
 const beforeRule={...uk,year:2023,month:12,worldExpansion:{...uk.worldExpansion,maReservations:[{...ukReservation,month:ym(2023,12)}]}};
 const ukBoundary=!phase8CapitalDefenseHold(beforeRule,ukIssuer);
 const ukRestored=parsePayload(savePayload(uk)),restoredHold=phase8CapitalDefenseHold(ukRestored,company(ukIssuer.id,ukRestored));
 phase7CancelMA(uk,ukBuyer.id,ukReservation.id);
 const ukReleased=!phase8CapitalDefenseHold(uk,ukIssuer)&&capitalQuote(uk,ukIssuer,5,1).newShares>0&&shareBuybackQuoteV0271(uk,ukIssuer,1,1.5).qty>0;
 // Germany's dated WpÜG restriction: genuine public reservation, no
 // invented approvals, and no restriction once the reservation is cancelled.
 const de=newWorldGame({country:'DE',name:'DE capital defense',era:1900}),deBuyer=company(de.playerId,de);
 const deIssuer=de.firms.find(f=>!f.player&&f.country==='DE'&&f.industry==='auto');
 post(deBuyer,{cash:10000000000},{capital:10000000000},'検証用資本','financing',de);
 de.year=2002;de.month=1;de.monthCommitted=ym(2002,1)-1;applyWorldHistory(de);syncWorldIdentities(de);
 executeMADeal(de,deBuyer.id,deIssuer.id,10,2.5);
 const deReservation=phase7ProposeTender(de,deBuyer.id,deIssuer.id,phase7TenderBounds(de,deBuyer,deIssuer).minimum,2);
 const deSnapshot=JSON.stringify(de),deHeldFn=fn=>{try{fn();return false}catch(e){return e.message.includes('ドイツ公開買付中')}};
 const deHeld=phase8CapitalDefenseHold(de,deIssuer)&&deHeldFn(()=>capitalQuote(de,deIssuer,5,1))&&deHeldFn(()=>shareBuybackQuoteV0271(de,deIssuer,1,1.5))&&JSON.stringify(de)===deSnapshot;
 const deBefore={...de,year:2001,month:12,worldExpansion:{...de.worldExpansion,maReservations:[{...deReservation,month:ym(2001,12)}]}};
 const deBoundary=!phase8CapitalDefenseHold(deBefore,deIssuer);
 const deRestored=parsePayload(savePayload(de)),dePersisted=phase8CapitalDefenseHold(deRestored,company(deIssuer.id,deRestored));
 phase7CancelMA(de,deBuyer.id,deReservation.id);
 const deReleased=!phase8CapitalDefenseHold(de,deIssuer)&&capitalQuote(de,deIssuer,5,1).newShares>0&&shareBuybackQuoteV0271(de,deIssuer,1,1.5).qty>0;
 const tenderHold=(country,label,year,month)=>{
  const game=newWorldGame({country,name:country+' capital defense',era:2020}),buyer=company(game.playerId,game);
  const issuer=initFirm(game,{name:country+' issuer',country,industry:'service',seedBase:650000,publicOwnership:true});
  syncWorldIdentities(game);ensureMAState(game);
  post(buyer,{cash:10000000000},{capital:10000000000},'検証用資本','financing',game);
  if(country==='IN'){
   post(issuer,{cash:100000000},{capital:100000000},'取得用資本','financing',game);
   executeShareBuybackV0271(game,issuer.id,1,1.5);
  }
  executeMADeal(game,buyer.id,issuer.id,10,2.5);
  const offer=phase7ProposeTender(game,buyer.id,issuer.id,phase7TenderBounds(game,buyer,issuer).minimum,2);
  const blocked=fn=>{try{fn();return false}catch(e){return e.message.includes(label+'公開買付中')}};
  const held=!!phase8DefenseTerms(country,ym(game.year,game.month))&&blocked(()=>capitalQuote(game,issuer,5,1))&&blocked(()=>shareBuybackQuoteV0271(game,issuer,1,1.5))&&
   (country!=='IN'||blocked(()=>cancelTreasurySharesV0271(game,issuer.id)));
  const at=m=>phase8CapitalDefenseHold({...game,year,month:m,worldExpansion:{...game.worldExpansion,maReservations:[{...offer,month:ym(year,m)}]}},issuer);
  const boundary=!at(month-1)&&at(month)&&phase8CapitalDefenseHold(parsePayload(savePayload(game)),issuer);
  const original=S,view=VIEW_FIRM;
  let panel;
  try{S=game;VIEW_FIRM=issuer.id;panel=capitalPage()}finally{S=original;VIEW_FIRM=view}
  const visible=panel.includes(label+'公開買付中')&&panel.includes('data-action="issueShares" disabled')&&panel.includes('data-action="buyBackSharesV0271" disabled');
  phase7CancelMA(game,buyer.id,offer.id);
  const released=!phase8CapitalDefenseHold(game,issuer)&&capitalQuote(game,issuer,5,1).newShares>0&&
   (country!=='IN'||cancelTreasurySharesV0271(game,issuer.id).qty>0);
  return [held,boundary,released,visible];
 };
 const [esHeld,esBoundary,esReleased,esVisible]=tenderHold('ES','スペイン',2007,9);
 const [itHeld,itBoundary,itReleased,itVisible]=tenderHold('IT','イタリア',2010,7);
 const [inHeld,inBoundary,inReleased,inVisible]=tenderHold('IN','インド',2011,11);
 const knight=executeMADeal(trial,white.buyerId,t.id,white.percent,white.multiplier,'ai');
 const defended=knight.priceBase===white.total&&controller(parsePayload(savePayload(trial)),t.id,ally.id);
 const v=maValuation(s,t),before=JSON.stringify(s),first=maQuote(s,b,t,70,2.5);
 const expected=Math.min(Math.round(v.reference*.1),12*phase8PostMergerAvoidableCost(s,t,t.plants[0],false));
 const positive=expected>0&&first.synergyBase===expected&&first.reference===v.reference+expected;
 const readonly=JSON.stringify(s)===before;
 const separate=structuredClone(s),sb=company(b.id,separate),st=company(t.id,separate);
 st.plants[0].siteId='JP-NGO';
 const geographicallyBlocked=phase8AcquisitionPriceReference(separate,sb,st,.7,maValuation(separate,st)).synergyBase===0;
 const protectedState=structuredClone(s),pb=company(b.id,protectedState),pt=company(t.id,protectedState);
 protectedState.worldExpansion.manufacturingTools['PMI-PROTECTED']={ownerCompanyId:pt.id,plantId:pt.plants[0].id,retiredAt:null};
 const specialistProtected=phase8PostMergerProtectedPlant(protectedState,pt,pt.plants[0])&&phase8AcquisitionPriceReference(protectedState,pb,pt,.7,maValuation(protectedState,pt)).synergyBase===0;
 executeMADeal(s,b.id,t.id,30,2.5,'ai');
 const below=maQuote(s,b,t,39,2.5),control=maQuote(s,b,t,40,2.5);
 const basis=maValuation(s,t).reference,cash=acc(b,'cash'),deal=executeMADeal(s,b.id,t.id,40,2.5,'ai');
 const restored=parsePayload(savePayload(s));
 return {defense,defended,ukHeld,ukBoundary,restoredHold,ukReleased,deHeld,deBoundary,dePersisted,deReleased,esHeld,esBoundary,esReleased,esVisible,itHeld,itBoundary,itReleased,itVisible,inHeld,inBoundary,inReleased,inVisible,positive,readonly,geographicallyBlocked,specialistProtected,below:below.synergyBase===0,
  staged:control.synergyBase>0&&control.reference===basis+control.synergyBase,
  paid:deal.priceBase===control.total&&cash-acc(b,'cash')===localFromBase(control.total,b.country,s),
  control:controller(s,t.id,b.id),noRepeat:phase8AcquisitionPriceReference(s,b,t,.1,maValuation(s,t)).synergyBase===0,
  restore:controller(restored,t.id,b.id)&&!check(restored).length};
}""")
        assert all(synergy.values()),synergy
        print("PASS competitive defense, acquisition synergy, staged voting control, cash and restore:",len(synergy),flush=True)
        # Exact additional voting shares, including group ownership and treasury.
        control_cases = [[100,0,[["PUBLIC",100,100]],["A"],70],[100,0,[["A",30,30],["PUBLIC",70,70]],["A"],40],[100,0,[["A",20,20],["B",25,25],["PUBLIC",55,55]],["A","B"],25],[100,10,[["A",20,20],["PUBLIC",70,70]],["A"],43],[100,0,[["A",30,40],["PUBLIC",70,60]],["A"],35],[100,0,[["A",30,30],["B",40,40],["PUBLIC",30,30]],["A"],0],[100,0,[["A",70,70],["PUBLIC",30,30]],["A"],0],[3,0,[["A",1,1],["PUBLIC",2,2]],["A"],2]]
        for issued, treasury, owners, group, expected in control_cases:
            registry = {"issued":issued,"treasury":treasury,"owners":[{"id":i,"count":q,"votes":v} for i,q,v in owners]}
            actual = page.evaluate("([r,g]) => phase8ControlPurchaseQuantity(r,new Set(g))", [registry,group])
            assert actual == expected, (registry,group,actual,expected)
        print("Phase 8 additional whole-share control acquisition: 8/8 passed")
        staged = page.evaluate("""()=>{
          const s=newWorldGame({country:'JP',name:'Phase8 staged acquisition'}),root=company(s.playerId,s);
          const [buyer,target]=s.firms.filter(f=>f.id!==root.id&&f.country==='JP'&&f.owners.every(o=>o.id==='PUBLIC'));
          if(!buyer||!target)throw Error('Test fixture unavailable');
          post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
          executeMADeal(s,buyer.id,target.id,30,2.5,'ai');
          const quantity=phase8ControlPurchaseQuantity(phase7ReadShareRegistry(target),controlSet(s,buyer.id));
          const percent=phase7SharePercent(target,quantity),quote=maQuote(s,buyer,target,percent,2.5),cash=acc(buyer,'cash');
          const deal=executeMADeal(s,buyer.id,target.id,percent,2.5,'ai');
          const restored=parsePayload(savePayload(s));
          const group=phase8ControlledCompanies(restored);
          return {quantity:quantity===400000,control:controller(s,target.id,buyer.id),
            exact:target.shareRegistry.owners.find(o=>o.id===buyer.id).count===700000,
            payment:cash-acc(buyer,'cash')===localFromBase(quote.total,buyer.country,s),
            deal:deal.actor==='ai'&&deal.control===true,
            independence:group.has(target.id)&&!group.has(buyer.id)&&!group.has(root.id),
            restored:controller(restored,target.id,buyer.id)&&!check(restored).length,
            clean:!check(s).length};
        }""")
        assert len(staged)==8 and all(staged.values()),staged
        print("Phase 8 staged AI acquisition, independent bidder scope, settlement and save: 8/8 passed")
        for market, expected in json.loads("[[{},1],[{\"cycle\":-0.12},0.61],[{\"unemployment\":0.18},0.675],[{\"rate\":0.18},0.675],[{\"war\":true},0.5775],[{\"cycle\":-1},0.35],[{\"cycle\":0.12,\"unemployment\":0.03,\"rate\":0.04},1]]"):
            actual = page.evaluate("(w) => phase8CrisisFactor(w)", market)
            assert abs(actual - expected) < 1e-9, (market, actual, expected)
        print("Phase 8 crisis spending policy: 7/7 passed")
        trade_rows = json.loads("[{\"month\":22800,\"from\":\"US\",\"to\":\"UK\",\"goodsSeller\":101,\"sellerRate\":150000,\"status\":\"DELIVERED\",\"id\":\"a\"},{\"month\":22800,\"from\":\"US\",\"to\":\"UK\",\"goodsSeller\":50,\"sellerRate\":200000,\"status\":\"DELIVERED\",\"id\":\"b\"},{\"month\":22800,\"from\":\"UK\",\"to\":\"US\",\"goodsSeller\":40,\"sellerRate\":50000,\"status\":\"DELIVERED\",\"id\":\"c\"},{\"month\":22800,\"from\":\"US\",\"to\":\"UK\",\"goodsSeller\":101,\"sellerRate\":150000,\"status\":\"IN_TRANSIT\",\"id\":\"d\"},{\"month\":22800,\"from\":\"US\",\"to\":\"UK\",\"goodsSeller\":101,\"sellerRate\":150000,\"status\":\"REFUNDED\",\"id\":\"e\"},{\"month\":22800,\"from\":\"US\",\"to\":\"US\",\"goodsSeller\":101,\"sellerRate\":150000,\"status\":\"DELIVERED\",\"id\":\"f\"},{\"month\":22801,\"from\":\"US\",\"to\":\"UK\",\"goodsSeller\":101,\"sellerRate\":150000,\"status\":\"DELIVERED\",\"id\":\"g\"}]")
        trade_expected = json.loads("[{\"month\":22800,\"jurisdictionId\":\"UK\",\"exports\":20,\"imports\":252},{\"month\":22800,\"jurisdictionId\":\"US\",\"exports\":252,\"imports\":20},{\"month\":22801,\"jurisdictionId\":\"UK\",\"exports\":0,\"imports\":152},{\"month\":22801,\"jurisdictionId\":\"US\",\"exports\":152,\"imports\":0}]")
        assert page.evaluate("(rows) => phase8AggregateTrade(rows)", trade_rows) == trade_expected
        assert page.evaluate("(row) => {try {phase8AggregateTrade([row,row]);return false;}catch(e){return true;}}", trade_rows[0])
        actual = page.evaluate("""() => {
            const w=makeWorldExpansion();
            w.internationalRoutes.R={profileId:'US-UK-SEA-1900'};
            w.internationalShipments=[
              {id:'A',routeId:'R',status:'DELIVERED',receivedAt:ym(1900,2),goodsSeller:100,sellerRate:200000},
              {id:'B',routeId:'R',status:'IN_TRANSIT',receivedAt:null,goodsSeller:100,sellerRate:200000}];
            return phase8TradeByJurisdiction({worldExpansion:w},ym(1900,1),ym(1900,3));
        }""")
        assert actual == [{"month":22801,"jurisdictionId":"JUR-UK","exports":0,"imports":200},{"month":22801,"jurisdictionId":"JUR-US","exports":200,"imports":0}], actual
        print("Phase 8 delivered international trade aggregation: 3/3 passed")
        vehicles = page.evaluate("""async () => {
          S=newWorldGame({country:'JP',name:'Completed vehicle trade evidence'});
          VIEW_FIRM=S.playerId;render=()=>{};saveAuto=async()=>true;
          const firm=company(S.playerId),model=firm.models[0],from=S.monthCommitted+1;
          post(firm,{goods:1200},{cash:1200},'検証用輸出完成車','operating',S);
          firm.goods[model.id]={q:3,v:1200};
          exportShipment(S,firm,model.id,3,200,'UK',[]);
          const noDispatchTrade=phase8TradeByJurisdiction(S,from,from+1).length===0;
          await runMonth();
          const noEarlyReceipt=!(S.worldExpansion.vehicleExportReceipts??[]).length;
          await runMonth();
          if(S.monthCommitted!==from+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
          const restored=parsePayload(savePayload(S)),receipt=restored.worldExpansion.vehicleExportReceipts
            .find(t=>t.firmId===firm.id&&t.country==='UK');
          const trade=phase8TradeByJurisdiction(restored,from+1,from+1);
          const value=Math.round(receipt.goodsSeller*receipt.sellerRate/100000);
          const posted=receipt.quantity===3&&receipt.month===from+1
            &&company(firm.id,restored).journals.find(j=>j.id===receipt.journal).amount===receipt.goodsSeller;
          const balance=trade.find(t=>t.jurisdictionId==='JUR-JP')?.exports===value
            &&trade.find(t=>t.jurisdictionId==='JUR-UK')?.imports===value;
          const history=code=>new DOMParser().parseFromString(worldMacroHistoryPanel(restored,code),'text/html');
          const stateBefore=JSON.stringify(restored);
          const exportPage=history('JP'),importPage=history('UK');
          const values=doc=>[...doc.querySelectorAll('[data-world-macro-history] tbody tr td:last-child')].map(td=>td.textContent);
          const [exports,exportDispatch]=values(exportPage),[imports,importDispatch]=values(importPage);
          const macroBalances=exports===baseMoney(value)&&imports===baseMoney(-value);
          const macroDispatch=exportDispatch===baseMoney(0)&&importDispatch===baseMoney(0);
          const points=(doc,kind)=>[...doc.querySelectorAll('[data-macro-chart="'+kind+'"] polyline')].map(
            row=>row.getAttribute('points').split(' ').map(point=>point.split(',').map(Number)));
          const exportLine=points(exportPage,'goods-trade')[0],importLine=points(importPage,'goods-trade')[0];
          const tradeCharts=exportLine?.length===2&&importLine?.length===2
            &&exportLine[1][1]<exportLine[0][1]&&importLine[1][1]>importLine[0][1];
          const outputAndRates=points(exportPage,'output-index')[0]?.length===2
            &&points(exportPage,'rates').length===3;
          const firstSample=worldMacroSeries(restored,'JP',2).slice(0,1);
          const firstPage=new DOMParser().parseFromString(worldMacroHistoryPanel(restored,'JP',firstSample),'text/html');
          const singleMonth=firstPage.querySelectorAll('[data-macro-chart] circle').length===5;
          const noHistory=newWorldGame({country:'JP',name:'No committed macro months'});
          const empty=new DOMParser().parseFromString(worldMacroHistoryPanel(noHistory,'JP'),'text/html');
          const emptyChart=!empty.querySelector('[data-macro-chart]')&&empty.body.textContent.includes('月次確定後');
          const noMutation=JSON.stringify(restored)===stateBefore;
          window.macroPolicyTest={saved:savePayload(restored),tradeValue:value};
          receipt.sellerRate++;
          let rejects=false;try{parsePayload(savePayload(restored));}catch(e){rejects=e.message.includes('輸出検収');}
          return {noDispatchTrade,noEarlyReceipt,posted,balance,rejects,macroBalances,macroDispatch,tradeCharts,outputAndRates,singleMonth,emptyChart,noMutation};
        }""")
        assert len(vehicles) == 12 and all(vehicles.values()), vehicles
        print("Phase 8 finished vehicle trade: dispatch exclusion, real delivery, saved accounting and tamper rejection")
        print("PASS national macro trade balance and charts from actual vehicle deliveries and JSON restore")
        page.evaluate("""()=>{
          S=parsePayload(window.macroPolicyTest.saved);
          VIEW_FIRM=S.playerId;
          VIEW_COUNTRY='JP';
          PAGE='worldPolicy';
          render=window.renderMergerArchive;
          render();
        }""")
        for country, sign in (("JP", 1), ("UK", -1)):
            page.locator(f'[data-world-region="{country}"]').click()
            expected = page.evaluate("""([country,sign])=>({
              gdp:nfmt(worldReferenceGdp(country,S.year)),
              prices:nfmt(100*(S.world[country].consumerPriceIndex??1)),
              trade:baseMoney(sign*window.macroPolicyTest.tradeValue),
              unemployment:nfmt(S.world[country].unemployment*100)+'%',
              rate:nfmt(S.world[country].rate*100)+'%'
            })""", [country, sign])
            for indicator in ("gdp", "prices", "trade"):
                assert expected[indicator] in page.locator(f"[data-world-macro-{indicator}]").inner_text()
            indicators = page.locator("section.panel").filter(has=page.locator("[data-world-macro-gdp]")).inner_text()
            assert "失業率" in indicators and expected["unemployment"] in indicators and expected["rate"] in indicators
        print("PASS national macro indicators follow the real country selector after JSON restore")
        merger=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'AI merger scenario'}),root=company(s.playerId,s);
 const buyer=initFirm(s,{name:'AI service parent',country:'JP',industry:'service',seedBase:2000000});
 const target=initFirm(s,{name:'AI service target',country:'JP',industry:'service',seedBase:450000});
 syncWorldIdentities(s);ensureMAState(s);
 post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 buyer.monthly.profit=20000;target.monthly.profit=100;
 const reject=fn=>{try{fn();return false}catch{return true}};
 const business=phase8MergerBusinessCase(s,buyer,target);
 const notPlayer=reject(()=>startGroupMerger(s,buyer.id,target.id,buyer.id));
 executeMADeal(s,buyer.id,target.id,100,2.5,'ai');
 const p=s.maPlans.find(x=>x.buyer===buyer.id&&x.target===target.id);
 const early=phase8PlanWhollyOwnedMergers(s,[]).length===0;
 p.done=true;p.mode='completed';p.months=p.duration;p.progress=100;
 const saved=parsePayload(savePayload(s));const b=company(buyer.id,saved),t=company(target.id,saved);
 const count=saved.firms.filter(isActiveCorporateFirm).length,assets=acc(b,'ppe')+acc(t,'ppe'),cash=acc(b,'cash')+acc(t,'cash'),staff=b.staff.production+t.staff.production;
 b.brand.JP=30;t.brand.JP=75;b.dealers.JP=65;t.dealers.JP=20;b.integratedBrands=['Shared legacy'];t.integratedBrands=['Earlier brand','Shared legacy'];
 const ev=[];const plans=phase8PlanWhollyOwnedMergers(saved,ev);
 const planned=plans.length===1&&plans[0].actor==='ai'&&plans[0].parentId===b.id;
 if(!planned)throw Error('Merger not planned: '+JSON.stringify({safe:phase8MergerSettlementSafe(saved,b,t),active:isActiveCorporateFirm(t),business:phase8MergerBusinessCase(saved,b,t),equity:financials(t).equity,eligibility:(()=>{try{return siblingMergerEligibility(saved,b,t,b,'ai')}catch(e){return e.message}})()}));
 const once=phase8PlanWhollyOwnedMergers(saved,[]).length===0;
 const duration=plans[0].duration;
 for(let n=0;n<duration;n++){
  const month=ym(saved.year,saved.month)+1;saved.year=Math.floor(month/12);saved.month=month%12+1;
  saved.monthCommitted=month-1;applyWorldHistory(saved);processGroupMergers(saved,ev);
 }
 const b2=company(b.id,saved),t2=company(t.id,saved),plan=groupMergerPlans(saved).find(m=>m.id===plans[0].id);
 const completed=plan.status==='completed';
 if(!completed)throw Error('Merger incomplete: '+plan.issue);
 const restored=parsePayload(savePayload(saved));
 window.mergerArchiveFixture={restored,source:t2.id,successor:b2.id,month:plan.finishedMonth};
 return {business,notPlayer,early,planned,once,completed,
  activeCount:saved.firms.filter(isActiveCorporateFirm).length===count-1,
  archive:t2.reorgStatus==='integrated'&&t2.integrationInto===b2.id,
  assetSuccession:acc(b2,'ppe')===assets&&acc(b2,'cash')===cash&&b2.staff.production===staff,
  preservedOwner:t2.owners[0].id===b2.id,
  brandCarry:b2.brand.JP===75&&b2.dealers.JP===65,
  brandLabels:JSON.stringify(b2.integratedBrands)===JSON.stringify(['Shared legacy',t2.name,'Earlier brand']),
  brandSource:t2.brand.JP===75&&t2.dealers.JP===20,
  brandRestore:company(b2.id,restored).brand.JP===75&&company(b2.id,restored).dealers.JP===65&&JSON.stringify(company(b2.id,restored).integratedBrands)===JSON.stringify(b2.integratedBrands),
  saved:!check(restored).length,
  clean:!check(saved).length&&!consolidate(saved,b2.id).errors.length};
}""")
        assert len(merger)==16 and all(merger.values()),merger
        print("PASS SPEC-139 partial brand carryover: 4/4 within merger fixture")
        pmi=page.evaluate("""()=>{
 const {restored,source,successor}=window.mergerArchiveFixture;
 const s=structuredClone(restored),p=s.groupMergerPlans.find(x=>x.fromId===source&&x.toId===successor),f=company(successor,s);
 const review=p.postMerger;
 if(!review)throw Error('No PMI snapshot');
 const cash=acc(f,'cash'),ppe=acc(f,'ppe'),headcount=worldLaborHeadcount(f),events=[];
 phase8ReviewPostMerger(s,events);
 const waiting=review.lastReview===null;
 let month=p.finishedMonth+3;while(![1,4,7,10].includes(month%12+1))month++;
 s.year=Math.floor(month/12);s.month=month%12+1;
 phase8ReviewPostMerger(s,events);
 const processed=review.lastReview===month&&review.decision!=='pending',count=events.length;
 phase8ReviewPostMerger(s,events);
 return {waiting,processed,once:count===events.length,
  assets:acc(f,'ppe')===ppe,staff:worldLaborHeadcount(f)===headcount,cash:acc(f,'cash')===cash,
  retain:phase8BrandDecision(80,20000,1000,true)==='retain',
  integrate:phase8BrandDecision(50,1000,1000,true)==='integrate',
  retire:phase8BrandDecision(10,1000,1000,true)==='retire',
  reserve:phase8BrandDecision(80,20000,1000,false)==='integrate',
  snapshot:review.recognition===75&&review.plantIds.length>0,
  panel:phase8PostMergerPanel(s).includes('AI合併後再編')};
}""")
        assert all(pmi.values()),pmi
        print("PASS post-merger review:",len(pmi),flush=True)
        workforce=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'PMI workforce scenario'});
 const f=initFirm(s,{name:'AI production successor',country:'JP',industry:'manufacturing',seedBase:2000000});
 ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);syncWorldIdentities(s);
 s.month=1;f.monthly.profit=-1000;f.staff.production=100;
 f.plants[0].paused=true;syncPlant(f);
 const review={pausedPlants:[f.plants[0].id],inheritedProduction:12,releasedProduction:0,workforceCost:0};
 const cash=acc(f,'cash'),available=worldLaborAvailable(s,f.country),other=f.staff.research+f.staff.sales+engineers(f);
 const events=[];const released=worldIndependentWorkforceReview(s,f,events,review);
 const first=review.releasedProduction===released&&released===10&&f.staff.production===90;
 const payment=review.workforceCost>0&&cash-acc(f,'cash')===review.workforceCost;
 const labor=worldLaborAvailable(s,f.country)===available+released;
 const preserved=f.staff.research+f.staff.sales+engineers(f)===other;
 const once=worldIndependentWorkforceReview(s,f,events,review)===0;
 s.month=4;review.soldPlants=[{id:f.plants[0].id}];f.plants[0].paused=false;syncPlant(f);
 const second=worldIndependentWorkforceReview(s,f,events,review);
 s.month=7;const cap=worldIndependentWorkforceReview(s,f,events,review)===0;
 return {first,payment,labor,preserved,once,second:second===2,cap:cap&&review.releasedProduction===12};
}""")
        assert all(workforce.values()),workforce
        print("PASS partial SPEC-138 PMI workforce review:",len(workforce),flush=True)
        sale=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'PMI sale fixture'}),f=initFirm(s,{name:'Seller',country:'JP',industry:'manufacturing',seedBase:2000000}),b=initFirm(s,{name:'Buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 for(const q of [f,b]){ensureV09Firm(q,s);ensureCompetitionPolicy(q,s);q.factoryOps.staffAssignments={};q.step4OrgV1=undefined;}
 const p={...structuredClone(f.plants[0]),id:'P-PMI-'+s.seq++,name:'Inherited idle plant',capacity:5,paused:true,lastProduced:0,lastUtilization:0};
 f.plants.push(p);post(f,{ppe:10000},{cash:10000},'検証工場取得','investing',s);
 f.plans=Object.fromEntries(Object.keys(f.plans).map(id=>[id,0]));syncPlant(f);ensureFactoryV21(f);syncWorldIdentities(s);
 b.monthly.profit=1000;b.staff.production=200;
 b.plans=Object.fromEntries(Object.keys(b.plans).map(id=>[id,b.plant.capacity]));
 b.competitive.annualCapexBudgetBase=100000000;b.competitive.reserveBase=0;
 post(b,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);
 const rival=initFirm(s,{name:'Cash rich lower pressure buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 ensureV09Firm(rival,s);ensureCompetitionPolicy(rival,s);rival.factoryOps.staffAssignments={};rival.step4OrgV1=undefined;
 rival.monthly.profit=1000;rival.staff.production=200;rival.auto=true;
 rival.plans=Object.fromEntries(Object.keys(rival.plans).map((id,i)=>[id,i===0?Math.ceil(rival.plant.capacity*.8):0]));
 rival.competitive.annualCapexBudgetBase=100000000;rival.competitive.reserveBase=0;
 post(rival,{cash:2000000000},{capital:2000000000},'検証資本','financing',s);syncWorldIdentities(s);
 for(const q of s.firms)if(q!==f&&q!==b&&q!==rival)q.auto=false;
 const basis=phase8PostMergerSaleBasis(s,f,p),review={pausedPlants:[p.id],soldPlants:[]};
 if(!basis)throw Error('No sale basis');
 const cash=acc(f,'cash'),buyerCash=acc(b,'cash'),ppe=acc(f,'ppe'),buyerPpe=acc(b,'ppe'),macro=worldMacroInputs(s).JP.investment;
 const blocked=!phase8PostMergerSaleBuyer(s,f,b,p,buyerCash+1);
 const lower=structuredClone(b);lower.plans=Object.fromEntries(Object.keys(b.plans).map(id=>[id,0]));
 const pressure=phase8PostMergerBuyerPressure(b)>phase8PostMergerBuyerPressure(lower)
  &&phase8PostMergerBuyerPressure(b)>phase8PostMergerBuyerPressure(rival)
  &&phase8PostMergerSaleBuyer(s,f,rival,p,basis.price)&&phase7AvailableCash(s,rival)>phase7AvailableCash(s,b);
 const specialist=structuredClone(b);
 for(const plant of specialist.plants)plant.worldPlan={productId:'PRD-C02',quantity:1};
 const incompatible=!phase8PostMergerSaleBuyer(s,f,specialist,p,basis.price)&&phase8PostMergerBuyerPressure(specialist)===0;
 const used=structuredClone(b);for(const plant of used.plants)plant.lastProduced=plant.capacity;
 const observed=phase8PostMergerBuyerDemand(used).actual>0&&phase8PostMergerBuyerDemand(used).effective>0;
 const trial=structuredClone(s),tf=company(f.id,trial),tp=tf.plants.find(q=>q.id===p.id);
 const older={...structuredClone(tp),id:'P-OLDER-FIXTURE',condition:Math.max(1,tp.condition-10)};
 tf.plants.push(older);
 const ranked=phase8PostMergerIdleCandidates(trial,tf,[tp.id,older.id],true);
 const rankedIdle=ranked.length===2&&ranked[0].id===older.id;
 const activeCost=worldFactoryFixedCostBase(trial,tf,tp,false),idleCost=worldFactoryFixedCostBase(trial,tf,tp,true);
 const avoided=activeCost>idleCost&&idleCost>0&&phase8PostMergerAvoidableCost(trial,tf,tp,false)===activeCost-idleCost
  &&phase8PostMergerAvoidableCost(trial,tf,tp,true)===idleCost;
 const localActive=localFromBase(activeCost,tf.country,trial),localIdle=localFromBase(idleCost,tf.country,trial);
 const localSavings=phase8PostMergerAvoidableLocalCost(trial,tf,tp,false)===localActive-localIdle
  &&phase8PostMergerAvoidableLocalCost(trial,tf,tp,true)===localIdle;
 const reopening=phase8PostMergerReopenCandidates(trial,tf,{pausedPlants:[tp.id,older.id],soldPlants:[]});
 const rankedReopen=reopening.length===2&&reopening[0].id===tp.id
  &&phase8PostMergerReopenCandidates(trial,tf,{pausedPlants:[tp.id,older.id],soldPlants:[{id:tp.id}]}).every(q=>q.id!==tp.id);
 tf.plans['retired-fixture']=1000000;
 tf.models.push({id:'retired-fixture',status:'legacy'});
 const inactivePlanIgnored=phase8PostMergerPlantCandidate(trial,tf,tp,true);
 // Earlier PMI reviews may have reserved actual cash for a factory restart.
 const reserved=structuredClone(s),rs=company(f.id,reserved),rb=company(b.id,reserved),rr=company(rival.id,reserved),rp=rs.plants.find(x=>x.id===p.id);
 const reserve=phase7AvailableCash(reserved,rb)-basis.price+1;
 const reserveCheck=!phase8PostMergerSaleBuyer(reserved,rs,rb,rp,basis.price,reserve)
  &&phase8PostMergerSaleBuyer(reserved,rs,rb,rp,basis.price,reserve-1);
 const reserveReview={pausedPlants:[rp.id],soldPlants:[]},rbCash=acc(rb,'cash'),rrCash=acc(rr,'cash'),rsCash=acc(rs,'cash');
 const alternative=phase8SellPostMergerPlant(reserved,rs,rp,reserveReview,[],new Map([[rb.id,reserve]]));
 const reservedAlternative=alternative?.buyerId===rr.id&&acc(rb,'cash')===rbCash&&rrCash-acc(rr,'cash')===basis.price&&acc(rs,'cash')-rsCash===basis.price
  &&rr.plants.some(q=>q.id===rp.id)&&!check(reserved).length;
 const none=structuredClone(s),ns=company(f.id,none),np=ns.plants.find(x=>x.id===p.id),nr={pausedPlants:[np.id],soldPlants:[]};
 const noCash=new Map([b.id,rival.id].map(id=>[id,phase7AvailableCash(none,company(id,none))]));
 const noSnapshot=JSON.stringify(none),allReserved=phase8SellPostMergerPlant(none,ns,np,nr,[],noCash)===null&&JSON.stringify(none)===noSnapshot&&!nr.soldPlants.length;
 const receipt=phase8SellPostMergerPlant(s,f,p,review,[]);
 if(!receipt)throw Error('No paid sale');
 const plan={toId:f.id,finishedMonth:receipt.month-3},valid=phase8PostMergerSaleReceiptValid(s,plan,review,receipt);
 const corrupt={...receipt,dep:receipt.dep+1};
 const archived=structuredClone(s),sf=company(f.id,archived),bf=company(b.id,archived);
 for(const [firm,jid] of [[sf,receipt.sellerJournal],[bf,receipt.buyerJournal]]){const removed=firm.journals.splice(0,firm.journals.findIndex(j=>j.id===jid)+1);phase7ArchiveFunding(archived,firm,removed);}
 const rollover=phase8PostMergerSaleReceiptValid(archived,plan,review,receipt);
 delete sf.phase7FundingArchive.pmiJournals[receipt.sellerJournal];
 const missing=!phase8PostMergerSaleReceiptValid(archived,plan,review,receipt);
 return {blocked,pressure,incompatible,observed,rankedIdle,rankedReopen,avoided,localSavings,inactivePlanIgnored,reserveCheck,reservedAlternative,allReserved,receipt:receipt.buyerId===b.id,valid,tamper:!phase8PostMergerSaleReceiptValid(s,plan,review,corrupt),rollover,missing,once:phase8SellPostMergerPlant(s,f,p,review,[])===null,
  cash:acc(f,'cash')-cash===basis.price&&buyerCash-acc(b,'cash')===basis.price,
  ppe:ppe-acc(f,'ppe')===basis.gross&&acc(b,'ppe')-buyerPpe===basis.price,
  physical:!f.plants.some(q=>q.id===p.id)&&b.plants.some(q=>q.id===p.id&&!q.paused),
  owner:s.worldExpansion.facilities['FAC-'+p.id]?.ownerCompanyId===b.id,
  macro:worldMacroInputs(s).JP.investment===macro};
}""")
        assert all(sale.values()),sale
        print("PASS partial SPEC-123 used plant cash sale:",len(sale),flush=True)
        integrated_pmi=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'PMI integrated trial'}),b=initFirm(s,{name:'PMI parent',country:'JP',industry:'manufacturing',seedBase:2000000}),t=initFirm(s,{name:'PMI target',country:'JP',industry:'manufacturing',seedBase:2000000}),c=initFirm(s,{name:'PMI buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 syncWorldIdentities(s);ensureMAState(s);
 for(const f of [b,c]){ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);post(f,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);}
 b.monthly.profit=20000;t.monthly.profit=100;
 executeMADeal(s,b.id,t.id,100,2.5,'ai');
 const ma=s.maPlans.find(x=>x.buyer===b.id&&x.target===t.id);ma.done=true;ma.mode='completed';ma.months=ma.duration;ma.progress=100;
 const plans=phase8PlanWhollyOwnedMergers(s,[]),id=plans[0].id;
 const date=m=>{s.year=Math.floor(m/12);s.month=m%12+1;s.monthCommitted=m-1;applyWorldHistory(s);syncWorldIdentities(s);};
 for(let n=0;n<plans[0].duration;n++){
  date(ym(s.year,s.month)+1);
  if(n===plans[0].duration-1){
   const failed=structuredClone(s),expected=structuredClone(s),original=check;
   const pending=groupMergerPlans(expected).find(p=>p.id===id);
   pending.lastProcessedMonth=ym(s.year,s.month);pending.progress=Math.min(pending.duration,pending.progress+1);
   let injected=false;
   check=(state,...args)=>{
    if(state!==failed&&company(t.id,state)?.reorgStatus==='integrated'){injected=true;return ['検証用合併事後監査失敗'];}
    return original(state,...args);
   };
   try{processGroupMergers(failed,[]);}finally{check=original;}
   pending.status='blocked';pending.issue='検証用合併事後監査失敗';
   const stopped=groupMergerPlans(failed).find(p=>p.id===id);
   if(!injected||stopped.status!=='blocked'||!stopped.issue.includes(pending.issue))throw Error('late merger audit not exercised');
   pending.issue=stopped.issue;
   if(JSON.stringify(failed)!==JSON.stringify(expected)||company(t.id,failed).reorgStatus==='integrated'||check(failed).length)throw Error('late merger audit did not roll back');
  }
  processGroupMergers(s,[]);
 }
 const plan=groupMergerPlans(s).find(p=>p.id===id),f=company(b.id,s),buyer=company(c.id,s),review=plan.postMerger;
 const plant=f.plants.find(p=>review.plantIds.includes(p.id)),pid=plant.id,initialStaff=f.staff.production;
 const completed=plan.status==='completed'&&company(t.id,s).reorgStatus==='integrated'&&!check(s).length;
 f.monthly.profit=-1000;f.plans=Object.fromEntries(Object.keys(f.plans).map(id=>[id,0]));
 buyer.monthly.profit=1000;buyer.staff.production=200;buyer.plans=Object.fromEntries(Object.keys(buyer.plans).map(id=>[id,buyer.plant.capacity]));
 buyer.competitive.annualCapexBudgetBase=100000000;buyer.competitive.reserveBase=0;
 for(const q of s.firms)if(q!==f&&q!==buyer)q.auto=false;
 let m=plan.finishedMonth+3;while(![1,4,7,10].includes(m%12+1))m++;
 date(m);
 const protectedState=structuredClone(s),pf=company(f.id,protectedState),pp=pf.plants.find(q=>q.id===pid);
 for(const q of pf.plants)if(q.id!==pid)q.worldPlan={productId:'PRD-C02',quantity:1};
 const protectedReplacement=!phase8PostMergerPlantCandidate(protectedState,pf,pp);
 const alternate=pf.plants.find(q=>q.id!==pid);
 delete alternate.worldPlan;
 alternate.capacity=1;alternate.condition=100;
 pp.capacity=8;pp.condition=100;
 pf.plans=Object.fromEntries(Object.keys(pf.plans).map((id,i)=>[id,i===0?8:0]));
 pf.plants.push({...alternate,id:'PMI-REMOTE-REPLACEMENT',siteId:'JP-NGO',capacity:100});
 const protectedLocalCapacity=!phase8PostMergerPlantCandidate(protectedState,pf,pp);
 alternate.capacity=8;
 const adequateLocalCapacity=phase8PostMergerPlantCandidate(protectedState,pf,pp);
 phase8ReviewPostMerger(s,[]);
 const paused=plant.paused&&review.pausedPlants.includes(pid)&&review.soldPlants.length===0;
 const first=review.releasedProduction,firstReceipt=first>0&&review.workforceReceipts.length===1&&!check(s).length;
 const recovery=structuredClone(s),rf=company(f.id,recovery),rp=rf.plants.find(q=>q.id===pid);
 const recoveryMonth=m+3;
 recovery.year=Math.floor(recoveryMonth/12);recovery.month=recoveryMonth%12+1;recovery.monthCommitted=recoveryMonth-1;
 applyWorldHistory(recovery);syncWorldIdentities(recovery);
 const activeCapacity=rf.plant.capacity;
 rf.staff.production=Math.ceil((activeCapacity+rp.capacity)*40/54)+5;
 rf.plans[Object.keys(rf.plans)[0]]=activeCapacity+1;
 const recoveryReview=groupMergerPlans(recovery).find(x=>x.id===id).postMerger;
 const recoveryPpe=acc(rf,'ppe'),recoveryWorkers=rf.staff.production;
 const reacquiredReview=structuredClone(recoveryReview);reacquiredReview.soldPlants.push({id:pid});
 const reacquiredExcluded=!phase8ReopenPostMergerPlant(recovery,rf,reacquiredReview,[])&&rp.paused;
 const poor=structuredClone(recovery),poorFirm=company(f.id,poor),poorReview=groupMergerPlans(poor).find(x=>x.id===id).postMerger;
 const cashPoor=acc(poorFirm,'cash');if(cashPoor>0)post(poorFirm,{otherExpense:cashPoor},{cash:cashPoor},'検証用資金不足','operating',poor);
 const unfundedSnapshot=JSON.stringify(poor);
 const unfundedReopen=!phase8ReopenPostMergerPlant(poor,poorFirm,poorReview,[])&&JSON.stringify(poor)===unfundedSnapshot;
 const reservedSnapshot=JSON.stringify(recovery);
 const reservedReopen=!phase8ReopenPostMergerPlant(recovery,rf,recoveryReview,[],new Map([[rf.id,phase7AvailableCash(recovery,rf)]]))&&JSON.stringify(recovery)===reservedSnapshot;
 phase8ReviewPostMerger(recovery,[]);
 const reopened=!rp.paused&&rf.plant.capacity===activeCapacity+rp.capacity&&recoveryReview.reopenedPlants.length===1
  &&recoveryReview.reopenedPlants[0].id===pid&&!recoveryReview.soldPlants.length&&acc(rf,'ppe')===recoveryPpe
  &&rf.staff.production===recoveryWorkers&&!check(parsePayload(savePayload(recovery))).length;
 const forgedReopen=structuredClone(recovery);
 groupMergerPlans(forgedReopen).find(x=>x.id===id).postMerger.reopenedPlants[0].month++;
 let rejectReopen=false;try{parsePayload(savePayload(forgedReopen))}catch(e){rejectReopen=e.message.includes('工場再開記録')}
 const sellerCash=acc(f,'cash'),buyerCash=acc(buyer,'cash'),firstCost=review.workforceCost;
 date(m+3);phase8ReviewPostMerger(s,[]);
 const sale=review.soldPlants[0],sold=!!sale&&sale.buyerId===buyer.id&&!f.plants.some(p=>p.id===pid)&&buyer.plants.some(p=>p.id===pid);
 const workforce=review.releasedProduction>first&&review.releasedProduction<=review.inheritedProduction&&f.staff.production===initialStaff-review.releasedProduction;
 const cash=sold&&acc(f,'cash')-sellerCash===sale.price-(review.workforceCost-firstCost)&&buyerCash-acc(buyer,'cash')===sale.price;
 const ownership=s.worldExpansion.facilities['FAC-'+pid]?.ownerCompanyId===buyer.id;
 const snapshot=JSON.stringify(review);phase8ReviewPostMerger(s,[]);const once=JSON.stringify(review)===snapshot;
 const saved=parsePayload(savePayload(s)),savedPlan=groupMergerPlans(saved).find(p=>p.id===id);
 const restore=JSON.stringify(savedPlan.postMerger)===snapshot&&!check(saved).length&&!consolidate(saved).errors.length;
 const forged=structuredClone(saved);groupMergerPlans(forged).find(p=>p.id===id).postMerger.workforceReceipts[0].cost++;
 let reject=false;try{parsePayload(savePayload(forged))}catch(e){reject=e.message.includes('人員再編仕訳')}
 const forgedSale=structuredClone(saved);groupMergerPlans(forgedSale).find(p=>p.id===id).postMerger.soldPlants[0].price++;
 let rejectSale=false;try{parsePayload(savePayload(forgedSale))}catch(e){rejectSale=e.message.includes('工場売却仕訳')}
 return {reacquiredExcluded,unfundedReopen,reservedReopen,completed,protectedReplacement,protectedLocalCapacity,adequateLocalCapacity,paused,firstReceipt,reopened,rejectReopen,sold,workforce,cash,ownership,once,restore,reject,rejectSale};
}""")
        assert all(integrated_pmi.values()),integrated_pmi
        brand_receipts=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'PMI integrated trial'}),b=initFirm(s,{name:'PMI parent',country:'JP',industry:'manufacturing',seedBase:2000000}),t=initFirm(s,{name:'PMI target',country:'JP',industry:'manufacturing',seedBase:2000000}),c=initFirm(s,{name:'PMI buyer',country:'JP',industry:'manufacturing',seedBase:2000000});
 syncWorldIdentities(s);ensureMAState(s);
 for(const f of [b,c]){ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);post(f,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);}
 b.monthly.profit=20000;t.monthly.profit=100;
 executeMADeal(s,b.id,t.id,100,2.5,'ai');
 const ma=s.maPlans.find(x=>x.buyer===b.id&&x.target===t.id);ma.done=true;ma.mode='completed';ma.months=ma.duration;ma.progress=100;
 const plans=phase8PlanWhollyOwnedMergers(s,[]),id=plans[0].id;
 const date=m=>{s.year=Math.floor(m/12);s.month=m%12+1;s.monthCommitted=m-1;applyWorldHistory(s);syncWorldIdentities(s);};
 for(let n=0;n<plans[0].duration;n++){date(ym(s.year,s.month)+1);processGroupMergers(s,[]);}
 const plan=groupMergerPlans(s).find(p=>p.id===id),f=company(b.id,s),buyer=company(c.id,s),review=plan.postMerger;
 
 const m=f.models.find(q=>review.modelIds.includes(q.id));
 if(!m)throw Error('missing inherited model');
 // A real booked sale of inherited finished goods; use existing accounting and sale path.
 const qty=10,cost=10000;
 post(f,{goods:cost},{cash:cost},'検証用完成品在庫','operating',s);
 f.goods[m.id]={q:qty,v:cost};
 f._salesNow=0;f._unitsNow=0;f.marketThisMonth={};
 review.recognition=80;
 let at=plan.finishedMonth+3;while(![1,4,7,10].includes(at%12+1))at++;
 date(at);
 // Exercise real retirement before any inherited-model sales, separately from retain/integrate.
 const weak=structuredClone(s),wf=company(f.id,weak),wp=groupMergerPlans(weak).find(p=>p.id===id);
 wp.postMerger.recognition=10;wf.modelEconomics={};wf.monthly.profit=10000;
 const wc=acc(wf,'cash');phase8ReviewPostMerger(weak,[]);
 const wr=wp.postMerger.brandReviews[0],wm=wf.models.find(q=>q.id===m.id);
 const retired=wr?.decision==='retire'&&wr.journal===null&&wm.mergerBrandRecognition===null
  &&acc(wf,'cash')===wc&&!check(parsePayload(savePayload(weak))).length;
 sellGoods(s,f,m.id,qty,100000,f.country,[]);
 f.monthly.profit=10000;ensureCompetitionPolicy(f,s);f.competitive.annualCapexBudgetBase=100000000;f.competitive.reserveBase=0;
 const cash=acc(f,'cash'),spent=f.competitive.spentThisYearBase;phase8ReviewPostMerger(s,[]);
 const budgetCharged=f.competitive.spentThisYearBase-spent===Math.round(1200*eraCostFactor(s.year));
 const first=review.brandReviews[0],paid=first?.decision==='retain'&&first.sales>0&&cash-acc(f,'cash')===first.cost&&first.journal!==null&&m.mergerBrandRecognition===80;
 const snapshot=JSON.stringify(review);phase8ReviewPostMerger(s,[]);const once=JSON.stringify(review)===snapshot;
 date(at+3);f.modelEconomics={};phase8ReviewPostMerger(s,[]);
 const second=review.brandReviews[1],integrated=second?.decision==='integrate'&&second.journal===null&&m.mergerBrandRecognition===null;
 const saved=parsePayload(savePayload(s)),sp=groupMergerPlans(saved).find(p=>p.id===id);
 const restore=JSON.stringify(sp.postMerger.brandReviews)===JSON.stringify(review.brandReviews)&&!check(saved).length;
 const forged=structuredClone(saved);groupMergerPlans(forged).find(p=>p.id===id).postMerger.brandReviews[0].cost++;
 let reject=false;try{parsePayload(savePayload(forged))}catch(e){reject=e.message.includes('ブランド再編仕訳')}
 const archived=structuredClone(saved),af=company(f.id,archived),j=af.journals.find(q=>q.id===first.journal);
 phase7ArchiveFunding(archived,af,[j]);const archive=phase8PMIJournalMatches(af.phase7FundingArchive.pmiJournals[first.journal],first.month,'承継ブランド維持費：'+id,'operating',{advert:first.cost},{cash:first.cost});
 return {paid,budgetCharged,once,integrated,retired,restore,reject,archive,panel:phase8PostMergerPanel(s).includes('維持費累計')};
}""")
        assert all(brand_receipts.values()),brand_receipts
        print("PASS actual inherited brand sales, paid review, integration and receipt audit:",len(brand_receipts),flush=True)
        print("PASS integrated AI acquisition, legal merger, pause, paid plant sale and workforce receipts:",len(integrated_pmi),flush=True)
        mirror_audit=page.evaluate("""()=>{
 const {restored,source,successor}=window.mergerArchiveFixture;
 const p=restored.groupMergerPlans.find(x=>x.fromId===source&&x.toId===successor&&x.status==='completed'),a=p.succession;
 const fj=company(source,restored).journals.find(j=>j.id===a.sourceJournal),tj=company(successor,restored).journals.find(j=>j.id===a.targetJournal);
 const checkMirror=(f,t)=>phase8MergerJournalMirror(f,t);
 const mutate=fn=>{const f=structuredClone(fj),t=structuredClone(tj);fn(f,t);return !checkMirror(f,t);};
 const rename=(rows,from,to)=>{const row=rows.find(x=>x[0]===from);if(!row)throw Error('Fixture missing '+from);row[0]=to;};
 const actual=checkMirror(fj,tj),reverse=checkMirror(tj,fj);
 const fixedAsset=mutate((f,t)=>rename(t.dr,'ppe','materials'));
 const capital=mutate((f,t)=>rename(t.cr,'capital','payable'));
 const amount=mutate((f,t)=>t.amount++);
 const fractional=mutate((f,t)=>t.dr[0][1]+=.5);
 const unknown=mutate((f,t)=>t.dr[0][0]='unknownAccount');
 const unbalanced=mutate((f,t)=>t.dr[0][1]++);
 const neutral=j=>{j.dr.push(['ppe',1]);j.cr.push(['ppe',1]);j.amount++;};
 const twoSided=mutate((f,t)=>neutral(t));
 const duplicate=mutate((f,t)=>{
  const row=t.dr.find(r=>r[0]==='ppe');
  row[1]--;t.dr.push(['ppe',1]);
 });
 const forged=structuredClone(restored),plan=forged.groupMergerPlans.find(x=>x.id===p.id),targetJournal=company(successor,forged).journals.find(x=>x.id===a.targetJournal);
 rename(targetJournal.dr,'ppe','materials');
 let validator=false;try{phase8ValidateSuccession(forged,plan)}catch(e){validator=e.message.includes('全勘定対称性');}
 const clean=!check(parsePayload(savePayload(restored))).length;
 const rolled=structuredClone(restored),to=company(successor,rolled);
 for(let i=0;i<10000;i++)post(to,{cash:1},{otherRevenue:1},'試験用の仕訳繰越','operating',rolled);
 const archived=parsePayload(savePayload(rolled)),archivedTarget=company(successor,archived);
 const afterRollover=archivedTarget.journals.length===10000&&archivedTarget.journals[0].id>a.targetJournal&&!check(archived).length;
 const archiveMutate=(fn,reason='会計証憑')=>{
  const bad=structuredClone(archived),sourcePost=company(source,bad).journals.find(j=>j.id===a.sourceJournal);
  const succession=bad.groupMergerPlans.find(x=>x.id===p.id).succession;
  fn(sourcePost,succession);
  try{parsePayload(savePayload(bad));return false;}catch(e){return e.message.includes(reason);}
 };
 const archiveForgery=archiveMutate(neutral,'全勘定対称性');
 const archiveSubstitution=archiveMutate(j=>rename(j.cr,'ppe','resourceRights'));
 const missingTransfer=archiveMutate((_,s)=>delete s.accountTransfer);
 const transferForgery=archiveMutate((_,s)=>rename(s.accountTransfer.cr,'ppe','resourceRights'));
 const missingMarker=archiveMutate(j=>delete j.mergerAccountReceipt);
 const old=structuredClone(archived),oldPlan=old.groupMergerPlans.find(x=>x.id===p.id);
 delete old.worldExpansion.mergerAccountsFromSeq;
 delete old.worldExpansion.mergerAccountArchiveFromSeq;
 delete company(successor,old).phase7FundingArchive.mergerAccounts;
 delete oldPlan.succession.accountTransfer;
 delete company(source,old).journals.find(j=>j.id===a.sourceJournal).mergerAccountReceipt;
 const migrated=parsePayload(savePayload(old));
 const oldCompatible=migrated.worldExpansion.mergerAccountsFromSeq===old.seq
  &&migrated.worldExpansion.mergerAccountArchiveFromSeq===old.seq&&!check(migrated).length;
 const both=structuredClone(archived),from=company(source,both);
 for(let i=0;i<5000;i++){
  post(from,{cash:1},{otherRevenue:1},'試験用の仕訳繰越','operating',both);
  post(from,{otherRevenue:1},{cash:1},'試験用の仕訳繰越取消','operating',both);
 }
 const bothSaved=parsePayload(savePayload(both));
 const fromArchive=company(source,bothSaved).phase7FundingArchive,toArchive=company(successor,bothSaved).phase7FundingArchive;
 const bothRolled=fromArchive.through>=a.sourceJournal&&toArchive.through>=a.targetJournal
  &&phase8MergerJournalMirror(fromArchive.mergerAccounts[a.sourceJournal],toArchive.mergerAccounts[a.targetJournal])&&!check(bothSaved).length;
 const bothMutate=fn=>{
  const bad=structuredClone(bothSaved),receipts=bad.groupMergerPlans.find(x=>x.id===p.id).succession;
  const fArchive=company(source,bad).phase7FundingArchive,tArchive=company(successor,bad).phase7FundingArchive;
  fn(receipts,fArchive,tArchive);
  try{parsePayload(savePayload(bad));return false;}catch(e){return e.message.includes('繰越会計証憑');}
 };
 const jointForgery=bothMutate((s,f)=>{
  rename(s.accountTransfer.cr,'ppe','resourceRights');rename(f.mergerAccounts[a.sourceJournal].cr,'ppe','resourceRights');
 });
 const missingSide=bothMutate((_,f)=>delete f.mergerAccounts[a.sourceJournal]);
 const orphan=bothMutate((_,f,t)=>{f.mergerAccounts[a.targetJournal]=t.mergerAccounts[a.targetJournal];});
 const malformed=bothMutate((_,f)=>{f.mergerAccounts[a.sourceJournal]=null;});
 const previouslyArchived=structuredClone(bothSaved);
 delete previouslyArchived.worldExpansion.mergerAccountArchiveFromSeq;
 for(const id of [source,successor])delete company(id,previouslyArchived).phase7FundingArchive.mergerAccounts;
 const restoredPrevious=parsePayload(savePayload(previouslyArchived));
 const previousCompatible=restoredPrevious.worldExpansion.mergerAccountArchiveFromSeq===previouslyArchived.seq&&!check(restoredPrevious).length;
 return {actual,reverse,fixedAsset,capital,amount,fractional,unknown,unbalanced,twoSided,duplicate,validator,clean,afterRollover,
  archiveForgery,archiveSubstitution,missingTransfer,transferForgery,missingMarker,oldCompatible,bothRolled,jointForgery,
  missingSide,orphan,malformed,previousCompatible};
}""")
        assert len(mirror_audit)==25 and all(mirror_audit.values()),mirror_audit
        print("PASS SPEC-119/136 all-account merger journal mirror, rollover and receipts: 25/25")
        strategic_retention=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Strategic subsidiary retention'}),buyer=initFirm(s,{name:'AI parent',country:'JP',industry:'service',seedBase:2000000}),target=initFirm(s,{name:'AI target',country:'JP',industry:'service',seedBase:450000});
 syncWorldIdentities(s);ensureMAState(s);post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 buyer.monthly.profit=20000;target.monthly.profit=100;executeMADeal(s,buyer.id,target.id,100,2.5,'ai');
 const p=s.maPlans.find(x=>x.buyer===buyer.id&&x.target===target.id);p.done=true;p.mode='completed';p.months=p.duration;p.progress=100;
 const base=parsePayload(savePayload(s)),out={};
 const retain=mut=>{const x=structuredClone(base),b=company(buyer.id,x),t=company(target.id,x);mut(x,b,t);const snap=JSON.stringify(x),ev=[],result=phase8PlanWhollyOwnedMergers(x,ev);return !result.length&&!ev.length&&JSON.stringify(x)===snap&&t.reorgStatus!=='integrated';};
 out.loss=retain((x,b)=>b.monthly.profit=0);
 out.industry=retain((x,b,t)=>t.industry='manufacturing');
 out.differentSite=retain((x,b,t)=>t.plants=[]);
 out.crisis=retain(x=>x.world.JP.cycle=-1);
 out.notReviewMonth=retain(x=>x.month=2);
 out.noAuto=retain((x,b)=>b.auto=false);
 out.unreconciled=retain((x,b,t)=>post(t,{ar:100},{otherRevenue:100},'未照合売掛金','operating',x));
 out.incomplete=retain(x=>{const p=x.maPlans.find(z=>z.buyer===buyer.id);p.done=false;p.mode='active';});
 const good=structuredClone(base),events=[],plans=phase8PlanWhollyOwnedMergers(good,events);
 out.positive=plans.length===1&&plans[0].fromId===target.id&&plans[0].toId===buyer.id&&plans[0].actor==='ai'&&events.length===1;
 out.once=phase8PlanWhollyOwnedMergers(good,[]).length===0;
 out.saved=!check(parsePayload(savePayload(good))).length;
 return out;
}""")
        assert len(strategic_retention)==11 and all(strategic_retention.values()),strategic_retention
        print("PASS SPEC-114 strategic subsidiary retention and merger planning: 11/11")
        archive_fixture = page.evaluate("""()=>{
          const {restored,source,successor,month}=window.mergerArchiveFixture;
          window.beforeMergerArchive={state:S,firm:VIEW_FIRM,page:PAGE};
          S=restored;VIEW_FIRM=S.playerId;PAGE='corporateMerger';window.renderMergerArchive();
          return {source,successorName:company(successor).name,date:Math.floor(month/12)+'年'+(month%12+1)+'月'};
        }""")
        source_id = archive_fixture["source"]
        page.locator("summary").filter(has_text="非稼働法人の沿革").click()
        archive_row = page.locator(f'[data-archived-firm="{source_id}"]')
        assert archive_row.is_visible()
        cells = archive_row.get_by_role("cell").all_text_contents()
        assert "AI service target" in cells[0] and cells[3:] == ["合併完了", archive_fixture["date"], archive_fixture["successorName"]], cells
        assert page.locator(f'#companySelect option[value="{source_id}"]').count() == 0
        assert page.evaluate("id=>!maFiltered().some(f=>f.id===id)", source_id)
        page.evaluate("()=>{PAGE='worldPolicy';window.renderMergerArchive()}")
        page.locator("summary").filter(has_text="従来の世界マクロ分析を開く").click()
        heading = page.get_by_role("heading", name="競合企業・活動地域", exact=True)
        competitors = heading.locator("xpath=..").get_by_role("row")
        assert competitors.filter(has_text=archive_fixture["successorName"]).first.is_visible()
        assert competitors.filter(has_text="AI service target").count() == 0
        page.evaluate("""()=>{
          const previous=window.beforeMergerArchive;
          S=previous.state;VIEW_FIRM=previous.firm;PAGE=previous.page;window.renderMergerArchive();
        }""")
        print("PASS Phase 8 SPEC-133: restored merger archive and active-company exclusion: 5/5")
        minority = page.evaluate("""()=>{const s=newWorldGame({country:'JP',name:'Minority merger scenario'}),buyer=initFirm(s,{name:'Parent',country:'JP',industry:'service',seedBase:2000000}),target=initFirm(s,{name:'Minority',country:'JP',industry:'service',seedBase:450000});syncWorldIdentities(s);ensureMAState(s);post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);buyer.monthly.profit=20000;target.monthly.profit=100;executeMADeal(s,buyer.id,target.id,70,2.5,'ai');const pmi=s.maPlans.find(x=>x.buyer===buyer.id&&x.target===target.id);pmi.done=true;pmi.mode='completed';pmi.months=pmi.duration;pmi.progress=100;const before=JSON.stringify([buyer.owners,target.owners,buyer.ledger,target.ledger]),oldCash=acc(buyer,'cash')+acc(target,'cash'),oldAssets=acc(buyer,'ppe')+acc(target,'ppe'),q=phase8MinorityExchangeQuote(s,buyer,target),ev=[],plans=phase8PlanWhollyOwnedMergers(s,ev);if(plans.length!==1)throw Error('no plan');const plan=plans[0];const frozen=JSON.stringify([buyer.owners,target.owners,buyer.ledger,target.ledger])===before;const saved=parsePayload(savePayload(s));const altered=structuredClone(saved),tamper=altered.groupMergerPlans.find(x=>x.id===plan.id);tamper.exchange.newShares++;let bad=false;try{parsePayload(savePayload(altered))}catch(e){bad=true;}const blocked=structuredClone(saved),bt=company(target.id,blocked),bb=company(buyer.id,blocked);const changedBlock=bt.shareBlocks.find(x=>x.holding>0);changedBlock.reserve=2.6;const frozenBlocked=JSON.stringify([bb.owners,bt.owners,bb.ledger,bt.ledger]);const advance=(state)=>{for(let n=0;n<plan.duration;n++){const m=ym(state.year,state.month)+1;state.year=Math.floor(m/12);state.month=m%12+1;state.monthCommitted=m-1;applyWorldHistory(state);processGroupMergers(state,ev);}};advance(blocked);const blockedClean=blocked.groupMergerPlans.find(x=>x.id===plan.id).status==='blocked'&&JSON.stringify([company(buyer.id,blocked).owners,company(target.id,blocked).owners,company(buyer.id,blocked).ledger,company(target.id,blocked).ledger])===frozenBlocked;advance(saved);const b=company(buyer.id,saved),t=company(target.id,saved),done=saved.groupMergerPlans.find(x=>x.id===plan.id);const receiptTamper=structuredClone(saved);receiptTamper.groupMergerPlans.find(x=>x.id===plan.id).exchangeReceipt.newShares++;let receiptBad=false;try{parsePayload(savePayload(receiptTamper))}catch(e){receiptBad=true;}const reject=mutate=>{const x=structuredClone(saved),p=x.groupMergerPlans.find(z=>z.id===plan.id),b=company(buyer.id,x),j=b.journals.find(j=>j.id===p.exchangeReceipt.journal);mutate(x,p,b,j);try{parsePayload(savePayload(x));return false}catch(e){return e.message.includes('株式交換')}};
const receiptChecks={missingPlan:reject((x,p)=>{delete p.exchange;delete p.exchangeReceipt}),orphanReceipt:reject((x,p)=>{delete p.exchange}),orphanJournal:(()=>{const x=structuredClone(saved),p=x.groupMergerPlans.find(z=>z.id===plan.id),l=x.equityLinks.find(l=>l.buyerJournal===p.exchangeReceipt.journal&&l.kind==='merger-exchange');delete p.exchange;delete p.exchangeReceipt;l.kind='ordinary';return validateGroupMergerPlans(x).some(e=>e.includes('株式交換計画に対応しない仕訳'))})(),missingJournal:reject((x,p)=>p.exchangeReceipt.journal=1),wrongDebit:reject((x,p,b,j)=>j.dr[0][0]='ppe'),wrongKind:reject((x,p,b,j)=>j.kind='operating'),wrongMonth:reject((x,p,b,j)=>j.when--),wrongCredit:reject((x,p,b,j)=>j.cr[0][0]='otherRevenue'),wrongLink:reject((x,p)=>x.equityLinks.find(l=>l.buyerJournal===p.exchangeReceipt.journal).month--)};
return {...receiptChecks,quote:phase8ExchangePlanValid(q,buyer.id)&&q.minorityShares===300000&&q.newShares>0,consent:q.allocations.every(a=>BigInt(a.newShares)*BigInt(q.buyerValue)*BigInt(q.targetRegistry.issued)*10000n>=BigInt(a.oldShares)*BigInt(q.targetValue)*BigInt(q.activeShares)*BigInt(q.premiumBps)),frozen,planStored:done.exchange.newShares===q.newShares,tamper:bad,completed:done.status==='completed',issued:b.shareRegistry.issued===q.postShares,receipt:done.exchangeReceipt?.newShares===q.newShares,minorityPreserved:q.allocations.every(a=>b.shareRegistry.external.find(x=>x.id===a.id).count===(q.buyerRegistry.external.find(x=>x.id===a.id)?.count??0)+a.newShares),noCashPayment:acc(b,'cash')===oldCash,assets:acc(b,'ppe')===oldAssets,archive:t.reorgStatus==='integrated'&&t.owners[0].id===b.id,clean:!check(saved).length&&!consolidate(saved,b.id).errors.length,restored:!check(parsePayload(savePayload(saved))).length,blockedClean,receiptTamper:receiptBad};}""")
        assert len(minority)==25 and all(minority.values()),minority
        print("Phase 8 minority exchange: 25/25 passed")

        corporate_minority=page.evaluate("""()=>{
 const initial=newWorldGame({country:'JP',name:'Corporate minority exchange',era:2020});
 const b=initFirm(initial,{name:'Survivor',country:'JP',industry:'service',seedBase:2000000});
 const t=initFirm(initial,{name:'Target',country:'JP',industry:'service',seedBase:2000000});
 const h=initFirm(initial,{name:'Independent holder',country:'JP',industry:'manufacturing',seedBase:2000000});
 for(const f of [b,h])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',initial);
 syncWorldIdentities(initial);ensureMAState(initial);b.monthly.profit=20000;
 const run=allCorporate=>{
  const s=structuredClone(initial),buyer=company(b.id,s),target=company(t.id,s),holder=company(h.id,s);
  executeMADeal(s,holder.id,buyer.id,10,2.5,'ai');
  executeMADeal(s,holder.id,target.id,10,2.5,'ai');
  if(allCorporate)executeMADeal(s,holder.id,target.id,20,2.5,'ai');
  executeMADeal(s,buyer.id,target.id,70,2.5,'ai');
  const q=phase8MinorityExchangeQuote(s,buyer,target),a=q.corporateAllocations[0],basis=q.corporateBasis[0];
  const prior=phase7ReadShareRegistry(buyer).owners.find(o=>o.id===holder.id).count;
  const cash=acc(holder,'cash'),inv=acc(holder,'investment'),totalCash=acc(buyer,'cash')+acc(target,'cash'),before=JSON.stringify(s);
  const plan=startGroupMerger(s,buyer.id,target.id,buyer.id,'ai');
  const readonly=JSON.stringify(s.firms)===JSON.stringify(JSON.parse(before).firms);
  const advance=state=>{for(let n=0;n<plan.duration;n++){const m=ym(state.year,state.month)+1;state.year=Math.floor(m/12);state.month=m%12+1;state.monthCommitted=m-1;applyWorldHistory(state);processGroupMergers(state,[]);}};
  const blocked=structuredClone(s),bh=company(holder.id,blocked);bh.lifecycle??={};bh.lifecycle.phase='withdrawn';
  const snapshot=state=>JSON.stringify([buyer.id,target.id,holder.id].map(id=>{const f=company(id,state);return [f.owners,f.shareRegistry,f.ledger]}).concat([state.equityLinks]));
  const frozen=snapshot(blocked);advance(blocked);
  const refusal=blocked.groupMergerPlans.find(p=>p.id===plan.id).status==='blocked'&&snapshot(blocked)===frozen;
  const saved=parsePayload(savePayload(s));advance(saved);
  const p=saved.groupMergerPlans.find(p=>p.id===plan.id),nb=company(buyer.id,saved),nt=company(target.id,saved),nh=company(holder.id,saved);
  if(p.status!=='completed')throw Error('Corporate exchange blocked: '+p.issue);
  const rec=p.exchangeReceipt.corporateReceipts[0],replacement=saved.equityLinks.find(l=>l.id===rec.linkId);
  const reject=mutate=>{const x=structuredClone(saved),px=x.groupMergerPlans.find(p=>p.id===plan.id);mutate(x,px);try{parsePayload(savePayload(x));return false}catch(e){return true}};
  return {quote:phase8ExchangePlanValid(q,buyer.id)&&a.oldShares===(allCorporate?300000:100000)&&q.minorityShares===300000,
   allocation:a.newShares===Number((BigInt(a.oldShares)*BigInt(q.targetValue)*BigInt(q.activeShares)*BigInt(q.premiumBps)+BigInt(q.targetRegistry.issued)*BigInt(q.buyerValue)*10000n-1n)/(BigInt(q.targetRegistry.issued)*BigInt(q.buyerValue)*10000n)),
   publicCount:q.allocations.reduce((n,a)=>n+a.oldShares,0)===(allCorporate?0:200000),readonly,refusal,
   issued:nb.sharesOutstanding===q.postShares&&nb.shareRegistry.owners.find(o=>o.id===holder.id).count===prior+a.newShares,
   retired:basis.lots.every(r=>saved.equityLinks.find(l=>l.id===r.id).remainingShares===0&&saved.equityLinks.find(l=>l.id===r.id).remainingConsiderationLocal===0),
   basis:replacement.considerationLocal===basis.basis&&replacement.shareQuantity===a.newShares&&acc(nh,'investment')===inv,
   cash:acc(nh,'cash')===cash&&acc(nb,'cash')===totalCash,archive:nt.reorgStatus==='integrated'&&nt.owners[0].id===nb.id,
   audit:!check(saved).length&&!consolidate(saved,nb.id).errors.length&&!consolidate(saved,nh.id).errors.length,
   restore:!check(parsePayload(savePayload(saved))).length,
   missingPlan:reject((x,p)=>{delete p.exchange;delete p.exchangeReceipt}),
   orphanReceipt:reject((x,p)=>{delete p.exchange}),
   duplicateReplacement:(()=>{const x=structuredClone(saved),p=x.groupMergerPlans.find(z=>z.id===plan.id),l=x.equityLinks.find(l=>l.id===p.exchangeReceipt.corporateReceipts[0].linkId);x.equityLinks.push({...l,id:'EL'+x.seq++});return validateGroupMergerPlans(x).some(e=>e.includes('株式交換計画に対応しない取得原価履歴'))})(),
   tamperReceipt:reject((x,p)=>p.exchangeReceipt.corporateReceipts[0].basis++),
   tamperJournal:reject((x,p)=>company(h.id,x).journals.find(j=>j.id===p.exchangeReceipt.corporateReceipts[0].journal).cr[0][0]='capital'),
   tamperLink:reject((x,p)=>x.equityLinks.find(l=>l.id===p.exchangeReceipt.corporateReceipts[0].linkId).buyerJournal++)};
 };
 return Object.fromEntries([false,true].flatMap(all=>Object.entries(run(all)).map(([k,v])=>[(all?'corporate_':'mixed_')+k,v])));
}""")
        assert len(corporate_minority)==36 and all(corporate_minority.values()),corporate_minority
        foreign_minority=page.evaluate("""()=>{
 const initial=newWorldGame({country:'JP',name:'Corporate minority exchange',era:2020});
 const b=initFirm(initial,{name:'Survivor',country:'JP',industry:'service',seedBase:2000000});
 const t=initFirm(initial,{name:'Target',country:'JP',industry:'service',seedBase:2000000});
 const h=initFirm(initial,{name:'Independent holder',country:'US',industry:'manufacturing',seedBase:2000000});
 for(const f of [b,h])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',initial);
 syncWorldIdentities(initial);ensureMAState(initial);b.monthly.profit=20000;
 const run=(allCorporate,newHolder=false)=>{
  const s=structuredClone(initial),buyer=company(b.id,s),target=company(t.id,s),holder=company(h.id,s);
  if(!newHolder)executeMADeal(s,holder.id,buyer.id,10,2.5,'ai');
  executeMADeal(s,holder.id,target.id,10,2.5,'ai');
  if(allCorporate)executeMADeal(s,holder.id,target.id,20,2.5,'ai');
  executeMADeal(s,buyer.id,target.id,70,2.5,'ai');
  const q=phase8MinorityExchangeQuote(s,buyer,target),a=q.corporateAllocations[0],basis=q.corporateBasis[0];
  const prior=phase7ReadShareRegistry(buyer).owners.find(o=>o.id===holder.id)?.count??0;
  const cash=acc(holder,'cash'),inv=acc(holder,'investment'),totalCash=acc(buyer,'cash')+acc(target,'cash'),before=JSON.stringify(s);
  const plan=startGroupMerger(s,buyer.id,target.id,buyer.id,'ai');
  const readonly=JSON.stringify(s.firms)===JSON.stringify(JSON.parse(before).firms);
  const advance=state=>{for(let n=0;n<plan.duration;n++){const m=ym(state.year,state.month)+1;state.year=Math.floor(m/12);state.month=m%12+1;state.monthCommitted=m-1;applyWorldHistory(state);processGroupMergers(state,[]);}};
  const blocked=structuredClone(s),bh=company(holder.id,blocked);bh.lifecycle??={};bh.lifecycle.phase='withdrawn';
  const snapshot=state=>JSON.stringify([buyer.id,target.id,holder.id].map(id=>{const f=company(id,state);return [f.owners,f.shareRegistry,f.ledger]}).concat([state.equityLinks]));
  const frozen=snapshot(blocked);advance(blocked);
  const refusal=blocked.groupMergerPlans.find(p=>p.id===plan.id).status==='blocked'&&snapshot(blocked)===frozen;
  const saved=parsePayload(savePayload(s));advance(saved);
  const p=saved.groupMergerPlans.find(p=>p.id===plan.id),nb=company(buyer.id,saved),nt=company(target.id,saved),nh=company(holder.id,saved);
  if(p.status!=='completed')throw Error('Corporate exchange blocked: '+p.issue);
  const rec=p.exchangeReceipt.corporateReceipts[0],replacement=saved.equityLinks.find(l=>l.id===rec.linkId);
  const reject=mutate=>{const x=structuredClone(saved),px=x.groupMergerPlans.find(p=>p.id===plan.id);mutate(x,px);try{parsePayload(savePayload(x));return false}catch(e){return true}};
  return {quote:phase8ExchangePlanValid(q,buyer.id)&&a.oldShares===(allCorporate?300000:100000)&&q.minorityShares===300000,
   allocation:a.newShares===Number((BigInt(a.oldShares)*BigInt(q.targetValue)*BigInt(q.activeShares)*BigInt(q.premiumBps)+BigInt(q.targetRegistry.issued)*BigInt(q.buyerValue)*10000n-1n)/(BigInt(q.targetRegistry.issued)*BigInt(q.buyerValue)*10000n)),
   publicCount:q.allocations.reduce((n,a)=>n+a.oldShares,0)===(allCorporate?0:200000),readonly,refusal,
   issued:nb.sharesOutstanding===q.postShares&&nb.shareRegistry.owners.find(o=>o.id===holder.id).count===prior+a.newShares,
   retired:basis.lots.every(r=>saved.equityLinks.find(l=>l.id===r.id).remainingShares===0&&saved.equityLinks.find(l=>l.id===r.id).remainingConsiderationLocal===0),
   foreignPolicy:(newHolder?prior===0:prior>0)&&phase8ForeignMinorityAllocationValid(q,basis,a)&&!phase8ForeignMinorityAllocationValid({...q,newShares:q.activeShares},basis,{...a,newShares:q.activeShares}),
   currency:replacement.buyerCurrency===basis.foreign.currency&&replacement.targetCurrency===basis.foreign.issuerCurrency
    &&basis.foreign.country==='US'&&replacement.buyerCurrency!==replacement.targetCurrency,
   currencyTamper:reject((x,p)=>delete p.exchange.corporateBasis[0].foreign),
   basis:replacement.considerationLocal===basis.basis&&replacement.shareQuantity===a.newShares&&acc(nh,'investment')===inv,
   cash:acc(nh,'cash')===cash&&acc(nb,'cash')===totalCash,archive:nt.reorgStatus==='integrated'&&nt.owners[0].id===nb.id,
   audit:!check(saved).length&&!consolidate(saved,nb.id).errors.length&&!consolidate(saved,nh.id).errors.length,
   restore:!check(parsePayload(savePayload(saved))).length,
   missingPlan:reject((x,p)=>{delete p.exchange;delete p.exchangeReceipt}),
   orphanReceipt:reject((x,p)=>{delete p.exchange}),
   duplicateReplacement:(()=>{const x=structuredClone(saved),p=x.groupMergerPlans.find(z=>z.id===plan.id),l=x.equityLinks.find(l=>l.id===p.exchangeReceipt.corporateReceipts[0].linkId);x.equityLinks.push({...l,id:'EL'+x.seq++});return validateGroupMergerPlans(x).some(e=>e.includes('株式交換計画に対応しない取得原価履歴'))})(),
   tamperReceipt:reject((x,p)=>p.exchangeReceipt.corporateReceipts[0].basis++),
   tamperJournal:reject((x,p)=>company(h.id,x).journals.find(j=>j.id===p.exchangeReceipt.corporateReceipts[0].journal).cr[0][0]='capital'),
   tamperLink:reject((x,p)=>x.equityLinks.find(l=>l.id===p.exchangeReceipt.corporateReceipts[0].linkId).buyerJournal++)};
 };
 return Object.fromEntries([[false,false,'mixed_'],[true,false,'corporate_'],[false,true,'new_foreign_']].flatMap(([all,fresh,prefix])=>Object.entries(run(all,fresh)).map(([k,v])=>[prefix+k,v])));
}""")
        assert len(foreign_minority)==63 and all(foreign_minority.values()),foreign_minority
        print("PASS foreign corporate minority exchange, first surviving-issuer holding and original-currency basis:",len(foreign_minority),flush=True)
        print("PASS corporate and mixed minority exchange, basis succession and atomic refusal:",len(corporate_minority),flush=True)

        treasury_exchange=page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Treasury survivor',era:2020});
 const b=initFirm(s,{name:'Survivor',country:'JP',industry:'service',seedBase:2000000});
 const t=initFirm(s,{name:'Target',country:'JP',industry:'service',seedBase:2000000});
 const h=initFirm(s,{name:'Holder A',country:'JP',industry:'manufacturing',seedBase:2000000});
 const j=initFirm(s,{name:'Holder B',country:'JP',industry:'trade',seedBase:2000000});
 for(const f of [b,h,j])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 syncWorldIdentities(s);ensureMAState(s);b.monthly.profit=20000;
 executeShareBuybackV0271(s,b.id,5,1.5);
 executeMADeal(s,h.id,b.id,10,2.5,'ai');executeMADeal(s,h.id,t.id,10,2.5,'ai');
 executeMADeal(s,j.id,t.id,10,2.5,'ai');executeMADeal(s,b.id,t.id,70,2.5,'ai');
 const q=phase8MinorityExchangeQuote(s,b,t),beforeTreasury=b.treasuryShares,treasuryCost=b.treasuryCostLocal;
 const inv=acc(h,'investment'),jinv=acc(j,'investment'),cash=[b,t,h,j].map(f=>acc(f,'cash'));
 const br=phase7ReadShareRegistry(b),oldCount=id=>br.owners.find(o=>o.id===id)?.count??0;
 const plan=startGroupMerger(s,b.id,t.id,b.id,'ai');
 for(let n=0;n<plan.duration;n++){const m=ym(s.year,s.month)+1;s.year=Math.floor(m/12);s.month=m%12+1;s.monthCommitted=m-1;applyWorldHistory(s);processGroupMergers(s,[]);}
 const p=s.groupMergerPlans.find(p=>p.id===plan.id),nb=company(b.id,s),nh=company(h.id,s),nj=company(j.id,s),nt=company(t.id,s);
 const registry=phase7ReadShareRegistry(nb),active=q.postShares-beforeTreasury;
 const allocations=[...q.corporateAllocations,...q.allocations];
 const denominator=BigInt(q.targetRegistry.issued-q.targetRegistry.treasury)*BigInt(q.buyerValue)*10000n;
 const rounding=allocations.every(a=>{const numerator=BigInt(a.oldShares)*BigInt(q.targetValue)*BigInt(q.activeShares)*BigInt(q.premiumBps);return BigInt(a.newShares)*denominator>=numerator&&BigInt(a.newShares-1)*denominator<numerator});
 return {completed:p.status==='completed',twoCorporate:q.corporateAllocations.length===2,publicClasses:q.allocations.length>=2,
 treasury:beforeTreasury===50000&&nb.treasuryShares===beforeTreasury&&nb.treasuryCostLocal===treasuryCost,
 issued:registry.issued===q.postShares&&q.activeShares===br.issued-br.treasury,
 votes:registry.owners.reduce((n,o)=>n+o.votes,0)===active&&registry.owners.every(o=>o.count===o.votes),
 dilution:q.dilution===q.newShares/active,rounding,
 holders:q.corporateAllocations.every(a=>registry.owners.find(o=>o.id===a.id)?.count===oldCount(a.id)+a.newShares),
 basis:acc(nh,'investment')===inv&&acc(nj,'investment')===jinv,
 cash:acc(nb,'cash')===cash[0]+cash[1]&&acc(nh,'cash')===cash[2]&&acc(nj,'cash')===cash[3],
 archive:nt.reorgStatus==='integrated'&&p.exchangeReceipt.corporateReceipts.length===2,
 clean:!check(s).length&&!consolidate(s,b.id).errors.length&&!consolidate(s,h.id).errors.length&&!consolidate(s,j.id).errors.length,
 restored:!check(parsePayload(savePayload(s))).length};
}""")
        assert len(treasury_exchange)==14 and all(treasury_exchange.values()),treasury_exchange
        print("PASS surviving treasury shares, two corporate holders and public share classes:",len(treasury_exchange),flush=True)

        inherited_treasury=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Treasury survivor',era:2020});
 const b=initFirm(s,{name:'Survivor',country:'JP',industry:'service',seedBase:2000000});
 const t=initFirm(s,{name:'Target',country:'JP',industry:'service',seedBase:2000000});
 const h=initFirm(s,{name:'Holder A',country:'JP',industry:'manufacturing',seedBase:2000000});
 for(const f of [b,h])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 post(t,{cash:300000000},{capital:300000000},'検証用資本','financing',s);
 syncWorldIdentities(s);ensureMAState(s);b.monthly.profit=20000;
 executeShareBuybackV0271(s,b.id,5,1.5);
 executeMADeal(s,h.id,b.id,10,2.5,'ai');executeMADeal(s,h.id,t.id,10,2.5,'ai');
 executeMADeal(s,t.id,b.id,.5,2.5,'ai');executeMADeal(s,t.id,b.id,.5,2.5,'ai');executeMADeal(s,b.id,t.id,70,2.5,'ai');

 const before=b.treasuryCostLocal,cost=acc(t,'investment'),cash=acc(b,'cash')+acc(t,'cash'),inv=acc(b,'investment');
 const plan=startGroupMerger(s,b.id,t.id,b.id,'ai'),q=plan.exchange;
 const advance=x=>{for(let n=0;n<plan.duration;n++){const m=ym(x.year,x.month)+1;x.year=Math.floor(m/12);x.month=m%12+1;x.monthCommitted=m-1;applyWorldHistory(x);processGroupMergers(x,[]);}};
 const blocked=structuredClone(s),bad=blocked.equityLinks.find(l=>l.parentId===t.id&&l.childId===b.id);
 bad.remainingShares++;
 const snapshot=x=>JSON.stringify([x.equityLinks,...[b,t,h].map(f=>{const y=company(f.id,x);return [y.shareRegistry,y.ledger,y.journals]})]);
 const frozen=snapshot(blocked);advance(blocked);
 const saved=parsePayload(savePayload(s));advance(saved);
 const p=saved.groupMergerPlans.find(p=>p.id===plan.id),nb=company(b.id,saved),nt=company(t.id,saved);
 if(p.status!=='completed')throw Error('Treasury merger refused: '+p.issue);
 const r=nb.shareRegistry,move=p.succession.treasuryMove;
 const links=x=>x.equityLinks.filter(l=>l.parentId===t.id&&l.childId===b.id);
 const reject=change=>{const x=structuredClone(saved);change(x,x.groupMergerPlans.find(y=>y.id===p.id));try{parsePayload(savePayload(x));return false}catch(e){return true}};
 const restored=parsePayload(savePayload(saved)),cancel=cancelTreasurySharesV0271(restored,b.id);
 const done=snapshot(saved);advance(saved);
 return {blocked:blocked.groupMergerPlans.find(p=>p.id===plan.id).status==='blocked'&&snapshot(blocked)===frozen,
  issued:r.issued===q.postShares&&r.treasury===59500&&move.quantity===9500,
  ordinary:r.owners.every(o=>o.id!==t.id&&o.id!==b.id&&o.count===o.votes)&&r.owners.reduce((n,o)=>n+o.votes,0)===r.issued-59500,
  corporate:r.owners.find(o=>o.id===h.id).count===95000+q.corporateAllocations[0].newShares,
  basis:nb.treasuryCostLocal===before+cost&&acc(nb,'treasuryStock')===before+cost&&move.cost===cost,
  noDouble:acc(nt,'investment')===0&&acc(nb,'investment')===inv+p.exchangeReceipt.considerationLocal,
  cash:acc(nb,'cash')===cash&&acc(nt,'cash')===0,
  lots:links(saved).length===2&&links(saved).every(l=>l.remainingShares===0&&l.remainingRatio===0&&l.remainingConsiderationLocal===0&&l.mergerTreasury.quantity===4750),
  audit:!check(saved).length&&!consolidate(saved,b.id).errors.length&&!consolidate(saved,h.id).errors.length,
  once:snapshot(saved)===done,cancellation:cancel.qty===59500&&cancel.cost===before+cost&&!check(restored).length,
  forgedLot:reject(x=>links(x)[0].mergerTreasury.quantity++),
  forgedReceipt:reject((x,p)=>p.succession.treasuryMove.cost++),
  forgedJournal:reject(x=>company(b.id,x).journals.find(j=>j.id===move.journal).cr[0][0]='cash'),
  deleted:reject((x,p)=>{delete p.succession.treasuryMove;for(const l of links(x))delete l.mergerTreasury})};
}""")
        assert len(inherited_treasury)==15 and all(inherited_treasury.values()),inherited_treasury
        print("PASS minority exchange with cross-held survivor shares, two lots, treasury stock and atomic refusal: 15/15",flush=True)

        price_succession=page.evaluate("""()=>{
 const initial=newWorldGame({country:'JP',name:'Price policy succession',era:2020}),root=company(initial.playerId,initial);
 const make=name=>initFirm(initial,{name,country:'JP',industry:'manufacturing',seedBase:650000,publicOwnership:true});
 const a=make('Origin'),b=make('Successor'),d=make('Next successor'),minor=make('Minority origin');
 syncWorldIdentities(initial);ensureMAState(initial);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',initial);
 for(const f of [a,b,d,minor]){executeMADeal(initial,root.id,f.id,f===minor?70:100,2.5);post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',initial);}
 worldSetCatalogMarkup(initial,a,2300);worldSetCatalogMarkup(initial,b,1100);worldSetCatalogMarkup(initial,d,1700);worldSetCatalogMarkup(initial,minor,3200);
 initial.month=4;initial.monthCommitted=ym(initial.year,4)-1;applyWorldHistory(initial);
 const m=a.models.find(x=>x.status==='active'),mm=minor.models.find(x=>x.status==='active');
 const cost=productCostQuote(a,m.design||DESIGN_DEFAULT,initial).unitCost;worldVehicleApplyCostPlus(initial,a,m,cost);
 const mc=productCostQuote(minor,mm.design||DESIGN_DEFAULT,initial).unitCost;worldVehicleApplyCostPlus(initial,minor,mm,mc);
 const price=m.priceBase,quarter=m.worldPriceReviewQuarter;
 const get=(s,f,id)=>company(f.id,s).models.find(x=>x.id===id);
 const validate=s=>{try{worldValidateCatalogDesiredPrices(s);return true}catch(e){return false}};
 const clone=()=>structuredClone(initial),checks={};
 const tr=clone(),ta=company(a.id,tr),tb=company(b.id,tr);
 const pl=ta.plants[0];for(const plant of ta.plants)plant.focus='all';
 transferPlantBusiness(tr,ta,tb,pl.id,{modelId:m.id});
 const tm=get(tr,b,m.id);
 checks.plantTransfer=!!tm&&tm.priceBase===price&&tm.worldPriceReviewQuarter===quarter&&validate(tr);
 checks.plantRestore=!!get(parsePayload(savePayload(tr)),b,m.id);
 const it=clone(),ia=company(a.id,it),ib=company(b.id,it);
 integrateBusiness(it,ia,ib);
 checks.businessIntegration=!!get(it,b,m.id)&&get(it,b,m.id).priceBase===price&&validate(it);
 checks.businessRestore=!!get(parsePayload(savePayload(it)),b,m.id);
 const advance=(st,n)=>{for(let i=0;i<n;i++){const at=ym(st.year,st.month)+1;st.year=Math.floor(at/12);st.month=at%12+1;st.monthCommitted=at-1;applyWorldHistory(st);processGroupMergers(st,[]);}};
 const merge=(st,from,to)=>{const p=startGroupMerger(st,root.id,from.id,to.id);advance(st,p.duration);return groupMergerPlans(st).find(x=>x.id===p.id)};
 // Dispatch at the legal close, after earlier months of the merger plan.
 // Scheduled arrival must not accelerate, pay twice or change title history.
 const rolling=clone(),planFreight=startGroupMerger(rolling,root.id,a.id,b.id);
 advance(rolling,planFreight.duration-1);
 const from=company(a.id,rolling),client=company(d.id,rolling);
 ensureSupplyNetwork(rolling);ensureNetwork(from,rolling);ensureNetwork(client,rolling);ensureFactoryV21(from);
 const source={...structuredClone(from.plants[0]),id:'P'+rolling.seq++,name:'Engine line',kind:'engine',siteId:'JP-NGO'};
 from.plants.push(source);syncPlant(from);syncWorldIdentities(rolling);
 const destination=from.plants[0];destination.siteId='JP-TOK';
 post(from,{materials:2400},{cash:2400},'移送用専門部品','operating',rolling);
 from.stock.moduleEngine={q:6,v:2400};moduleAtV21(from,source.id).moduleEngine=6;
 post(from,{materials:600},{cash:600},'移送用共通部品','operating',rolling);
 from.stock.components.q+=6;from.stock.components.v+=600;
 from.interplant.siteComponents[source.id]=3;
 issueInterplantShipment(from,source.id,destination.id,2,rolling);
 issueModuleShipmentV21(from,source.id,destination.id,2,rolling);
 const dealer=rolling.firms.find(f=>f.country==='US'&&f.plants.some(p=>WORLD_SITE_CITIES[p.siteId]));
 const outlet=dealer.plants.find(p=>WORLD_SITE_CITIES[p.siteId]);
 Object.assign(from.distribution.contracts.US,{channel:'distributor',capacity:4,dealerId:dealer.id,dealerPlantId:outlet.id,dealerSiteId:outlet.siteId});
 const goods=from.goods[m.id];
 post(from,{goods:16000},{cash:16000},'輸出用製品','operating',rolling);goods.q+=8;goods.v+=16000;
 exportShipment(rolling,from,m.id,2,price,'US',[]);
 const materialCost=acc(from,'materialsTransit'),exportCost=acc(from,'goodsTransit');
 const node='CORP:'+from.id+':components',month=ym(rolling.year,rolling.month);
 client.supply.contracts.components.supplierId=node;
 rolling.supplyRisk.active[node]={delay:2,capacityFactor:1,remaining:2,start:month,type:'components',country:'JP',supplierName:from.name,reason:'輸送障害',pricePct:0};
 worldLegacyManualPurchase(rolling,client,'components',1,'primary');
 const pending=client.supply.inbound.at(-1);
 const vendor='CORP:'+client.id+':components';
 post(client,{materials:500},{cash:500},'仕入引当用部品','operating',rolling);
 client.stock.components.q+=5;client.stock.components.v+=500;
 from.supply.contracts.components.supplierId=vendor;
 rolling.supplyRisk.active[vendor]={...rolling.supplyRisk.active[node],supplierName:client.name};
 worldLegacyManualPurchase(rolling,from,'components',2,'primary');
 const inbound=from.supply.inbound.at(-1);
 const surviving=company(b.id,rolling);
 ensureNetwork(surviving,rolling);
 surviving.supply.contracts.components.supplierId=node;
 worldLegacyManualPurchase(rolling,surviving,'components',1,'primary');
 const internal=surviving.supply.inbound.at(-1);
 const combined=surviving.stock.components.q+from.stock.components.q;
 const wrong=structuredClone(rolling);company(a.id,wrong).factoryOps.shipments[0].bookCost++;
 checks.shipmentGuard=!phase8TransitSafe(wrong,company(a.id,wrong),company(b.id,wrong));
 advance(rolling,1);
 const merged=groupMergerPlans(rolling).find(x=>x.id===planFreight.id);
 if(merged.status!=='completed')throw Error(merged.issue);
 const transit=parsePayload(savePayload(rolling)),newOwner=company(b.id,transit),oldOwner=company(a.id,transit),partner=company(d.id,transit);
 checks.transitBooks=materialCost>0&&exportCost>0&&acc(newOwner,'materialsTransit')===materialCost&&acc(newOwner,'goodsTransit')===exportCost&&
  !acc(oldOwner,'materialsTransit')&&!acc(oldOwner,'goodsTransit')&&merged.succession.obligations.transit.length===6&&
  Object.values(phase8TransitQueues(oldOwner)).every(q=>!q.length);
 const inheritedModel=get(transit,b,m.id),contract=worldModelChannel(transit,newOwner,inheritedModel,'US');
 const branch=company(dealer.id,transit).plants.find(p=>p.id===outlet.id);
 const room=()=>salesRoomV031(transit,{f:newOwner,m:inheritedModel},'US',100);
 const available=room();branch.paused=true;
 checks.dealer=available>0&&available<=4&&!room()&&contract.originFirmId===a.id&&contract.dealerPlantId===outlet.id&&
  newOwner.distribution.outbound[0].dealerFirmId===dealer.id&&newOwner.distribution.contracts.US.capacity!==4;
 branch.paused=false;
 const alteredDealer=structuredClone(transit);
 get(alteredDealer,b,m.id).dealerMandates.US.capacity++;
 checks.dealerTamper=false;try{parsePayload(savePayload(alteredDealer))}catch{checks.dealerTamper=true;}
 const revised='CORP:'+b.id+':components';
 checks.supplier=partner.supply.contracts.components.supplierId===revised&&partner.supply.inbound.some(o=>o.id===pending.id&&o.supplierId===revised&&o.due===month+2);
 checks.extinguished=newOwner.stock.components.q===combined&&!newOwner.supply.inbound.some(o=>o.id===internal.id)&&
  merged.succession.obligations.transit.some(m=>m.row.id===internal.id&&m.buyerId===newOwner.id);
 checks.pendingPurchase=newOwner.supply.inbound.some(o=>o.id===inbound.id&&o.supplierId===vendor&&o.due===month+2&&o.qty===2);
 const forged=structuredClone(transit);company(b.id,forged).distribution.outbound[0].due++;
 checks.transitTamper=false;try{parsePayload(savePayload(forged))}catch{checks.transitTamper=true;}
 const settle=()=>{deliverInterplant(transit,[]);deliverModulesV21(transit,[]);deliverMaterials(transit,partner,[]);deliverMaterials(transit,newOwner,[]);deliverExports(transit,[]);};
 const beforeParts=partner.stock.components.q,priorStock=newOwner.stock.components.q;
 advance(transit,1);settle();
 const settled=transit.seq;settle();
 checks.arrived=settled===transit.seq&&!acc(newOwner,'materialsTransit')&&!acc(newOwner,'goodsTransit')&&
  newOwner.interplant.siteComponents[destination.id]===2&&moduleAtV21(newOwner,destination.id).moduleEngine===2&&
  newOwner.stock.components.q===priorStock+2+inbound.qty-pending.qty&&partner.stock.components.q===beforeParts+pending.qty-inbound.qty&&
  newOwner.supply.history.some(h=>h.firmId===partner.id&&h.qty===inbound.qty)&&partner.supply.history.some(h=>h.firmId===newOwner.id&&h.qty===pending.qty)&&
  !newOwner.supply.inbound.length&&!partner.supply.inbound.length&&!newOwner.distribution.outbound.length;
 advance(transit,1);checks.transitRestore=!check(parsePayload(savePayload(transit))).length&&!consolidate(transit).errors.length;
 const st=clone(),p1=merge(st,a,b);
 if(p1.status!=='completed')throw Error('first '+p1.issue);
 checks.firstMerger=get(st,b,m.id).priceBase===price&&validate(st)&&!check(st).length;
 const p2=merge(st,b,d);
 if(p2.status!=='completed')throw Error('second '+p2.issue);
 const inherited=get(st,d,m.id);
 checks.secondMerger=inherited.priceBase===price&&inherited.worldPriceReviewQuarter===quarter&&validate(st);
 checks.mergerRestore=!!get(parsePayload(savePayload(st)),d,m.id)&&!consolidate(st).errors.length;
 const bad=structuredClone(st),bm=get(bad,d,m.id);bm.worldPriceReviewBasis.price++;
 checks.tamperPrice=!validate(bad);
 const unknown=structuredClone(st);get(unknown,d,m.id).worldPriceReviewBasis.policyFirmId='MISSING';
 checks.tamperOrigin=!validate(unknown);
 const old=clone();delete get(old,a,m.id).worldPriceReviewBasis.policyFirmId;
 checks.legacyRead=validate(old);
 const oldA=company(a.id,old),oldB=company(b.id,old);for(const plant of oldA.plants)plant.focus='all';
 transferPlantBusiness(old,oldA,oldB,oldA.plants[0].id,{modelId:m.id});
 checks.legacyTransfer=validate(old)&&get(old,b,m.id).worldPriceReviewBasis.policyFirmId===a.id;
 const successor=company(d.id,st),newCost=productCostQuote(successor,inherited.design||DESIGN_DEFAULT,st).unitCost;
 worldVehicleApplyCostPlus(st,successor,inherited,newCost);
 checks.nextReview=inherited.worldPriceReviewBasis.policyFirmId===d.id&&inherited.priceBase===worldCatalogDesiredPrice(newCost,1,1700)&&validate(st);
 const sx=newWorldGame({country:'JP',name:'Minority priced vehicle',era:2020});
 const buyer=initFirm(sx,{name:'Surviving manufacturer',country:'JP',industry:'manufacturing',seedBase:2000000,publicOwnership:true});
 const target=initFirm(sx,{name:'Minority manufacturer',country:'JP',industry:'manufacturing',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(sx);ensureMAState(sx);post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',sx);
 executeMADeal(sx,buyer.id,target.id,70,2.5,'ai');
 // Fixture simulates policy set during a prior authorized ownership period.
 target.catalogMarkupHistory=[{fromQuarter:worldVehiclePriceReviewQuarter(sx)+3,bps:3200}];
 sx.month=4;sx.monthCommitted=ym(sx.year,4)-1;applyWorldHistory(sx);
 const model=target.models.find(x=>x.status==='active'),quoted=productCostQuote(target,model.design||DESIGN_DEFAULT,sx).unitCost;
 worldVehicleApplyCostPlus(sx,target,model,quoted);const before=model.priceBase;
 const q=phase8MinorityExchangeQuote(sx,buyer,target),plan=startGroupMerger(sx,buyer.id,target.id,buyer.id,'ai');
 advance(sx,plan.duration);const done=groupMergerPlans(sx).find(x=>x.id===plan.id),survivor=company(buyer.id,sx);
 if(done.status!=='completed')throw Error('minority '+done.issue);
 checks.minorityShares=done.exchangeReceipt.newShares===q.newShares&&survivor.shareRegistry.issued===q.postShares;
 checks.minorityVehicle=get(sx,buyer,model.id).priceBase===before&&validate(sx);
 checks.minorityRestore=!check(parsePayload(savePayload(sx))).length&&!consolidate(sx,buyer.id).errors.length;
 return checks;
}""")
        assert len(price_succession)==25 and all(price_succession.values()),price_succession
        print("PASS quarterly price policy, in-flight deliveries, supplier, dealer and minority merger succession: 25/25",flush=True)

        staff_succession=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Staff succession'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'JP',industry:'manufacturing',seedBase:650000,publicOwnership:true});
 const a=make('Origin'),b=make('First successor'),c=make('Second successor');
 syncWorldIdentities(s);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 for(const f of [a,b,c])executeMADeal(s,root.id,f.id,100,2.5);
 a.staff.designEngineers=7;b.staff.designEngineers=11;c.staff.designEngineers=13;
 const keys=['production','research','sales','designEngineers'],snapshot=f=>Object.fromEntries(keys.map(k=>[k,f.staff[k]??0]));
 const sum=(x,y)=>Object.fromEntries(keys.map(k=>[k,x[k]+y[k]]));
 const oldA=snapshot(a),oldB=snapshot(b),oldC=snapshot(c),first=sum(oldA,oldB),last=sum(first,oldC),total=worldLaborEmployed(s,'JP');
 const move=(st,from,to)=>{const p=startGroupMerger(st,root.id,from,to);for(let i=0;i<p.duration;i++){const m=ym(st.year,st.month)+1;st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);processGroupMergers(st,[]);}const done=groupMergerPlans(st).find(x=>x.id===p.id);if(done.status!=='completed')throw Error(done.issue);return done;};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),p1=move(s,a.id,b.id);
 const firstTransfer=eq(snapshot(company(b.id,s)),first)&&worldLaborHeadcount(company(a.id,s))===0&&worldLaborEmployed(s,'JP')===total;
 const firstReceipt=eq(p1.succession.staffMove,{source:oldA,target:oldB,combined:first});
 const loaded=parsePayload(savePayload(s)),p2=move(loaded,b.id,c.id);
 const secondTransfer=eq(snapshot(company(c.id,loaded)),last)&&worldLaborHeadcount(company(b.id,loaded))===0&&worldLaborEmployed(loaded,'JP')===total;
 const secondReceipt=eq(p2.succession.staffMove,{source:first,target:oldC,combined:last});
 const history=eq(groupMergerPlans(loaded).find(p=>p.id===p1.id).succession.staffMove,p1.succession.staffMove);
 const clean=!check(loaded).length&&!consolidate(loaded).errors.length;
 const restored=parsePayload(savePayload(loaded)),restore=eq(snapshot(company(c.id,restored)),last)&&!check(restored).length;
 const reject=mutate=>{const bad=structuredClone(loaded),p=groupMergerPlans(bad).find(x=>x.id===p2.id),f=company(b.id,bad),t=company(c.id,bad);mutate(bad,p,f.journals.find(j=>j.id===p.succession.sourceJournal),t.journals.find(j=>j.id===p.succession.targetJournal));try{parsePayload(savePayload(bad));return false}catch(e){return e.message.includes('人員')}};
 const wrongSum=reject((st,p,fj,tj)=>{p.succession.staffMove.combined.production++;fj.mergerStaff.combined.production++;tj.mergerStaff.combined.production++;});
 const missing=reject((st,p,fj,tj)=>{delete p.succession.staffMove;delete fj.mergerStaff;delete tj.mergerStaff;});
 const mismatch=reject((st,p,fj)=>fj.mergerStaff.source.sales++);
 const negative=reject((st,p,fj,tj)=>{for(const x of [p.succession.staffMove,fj.mergerStaff,tj.mergerStaff]){x.source.research=-1;x.combined.research=x.target.research-1;}});
 const legacy=structuredClone(loaded);delete legacy.worldExpansion.mergerStaffFromSeq;for(const p of groupMergerPlans(legacy)){if(!p.succession)continue;delete p.succession.staffMove;delete company(p.fromId,legacy).journals.find(j=>j.id===p.succession.sourceJournal).mergerStaff;delete company(p.toId,legacy).journals.find(j=>j.id===p.succession.targetJournal).mergerStaff;}
 const legacyRestored=parsePayload(savePayload(legacy)),legacyOK=legacyRestored.worldExpansion.mergerStaffFromSeq===legacy.seq&&!check(legacyRestored).length;
 return {firstTransfer,firstReceipt,secondTransfer,secondReceipt,history,clean,restore,wrongSum,missing,mismatch,negative,legacyOK};
}""")
        assert len(staff_succession)==12 and all(staff_succession.values()),staff_succession
        print("PASS Phase 8 SPEC-138 staff succession receipts: 12/12")

        held_share_succession=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Held share succession'}),root=company(s.playerId,s),make=name=>initFirm(s,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const a=make('Origin'),b=make('First'),c=make('Last'),d=make('Investment');syncWorldIdentities(s);ensureMAState(s);post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 for(const f of [a,b,c])executeMADeal(s,root.id,f.id,100,2.5);
 for(const f of [a,b,c])post(f,{cash:10000000},{otherRevenue:10000000},'検証用営業収益','operating',s);
 executeMADeal(s,a.id,d.id,20,2.5);executeMADeal(s,b.id,d.id,15,2.5);executeMADeal(s,c.id,d.id,10,2.5);
 const investment=[a,b,c].map(f=>acc(f,'investment')),initial=s.equityLinks.filter(l=>l.childId===d.id).map(l=>({id:l.id,parentId:l.parentId,buyerJournal:l.buyerJournal,considerationLocal:l.considerationLocal}));
 const merge=(st,from,to)=>{const p=startGroupMerger(st,root.id,from,to);for(let i=0;i<p.duration;i++){const m=ym(st.year,st.month)+1;st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);processGroupMergers(st,[]);}const done=groupMergerPlans(st).find(x=>x.id===p.id);if(done.status!=='completed')throw Error(done.issue);return done;};
 const count=(st,id)=>company(d.id,st).shareRegistry.owners.find(o=>o.id===id)?.count??0,eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
 const p1=merge(s,a.id,b.id),firstShares=count(s,a.id)===0&&count(s,b.id)===350000&&count(s,c.id)===100000&&count(s,'PUBLIC')===550000;
 const firstCost=acc(company(a.id,s),'investment')===0&&acc(company(b.id,s),'investment')===investment[0]+investment[1],firstReceipt=p1.succession.shareMoves.length===1&&p1.succession.shareMoves[0].id===initial[0].id;
 const st=parsePayload(savePayload(s)),p2=merge(st,b.id,c.id);
 const secondShares=count(st,a.id)===0&&count(st,b.id)===0&&count(st,c.id)===450000&&count(st,'PUBLIC')===550000;
 const secondCost=acc(company(b.id,st),'investment')===0&&acc(company(c.id,st),'investment')===investment.reduce((a,b)=>a+b,0),secondReceipt=p2.succession.shareMoves.length===2;
 const links=st.equityLinks.filter(l=>l.childId===d.id);
 const history=links.every((l,i)=>l.parentId===c.id&&l.buyerJournal===initial[i].buyerJournal&&l.considerationLocal===initial[i].considerationLocal)&&eq(links[0].mergerTransfers.map(x=>[x.fromId,x.toId,x.sourceJournal]),[[a.id,b.id,p1.succession.sourceJournal],[b.id,c.id,p2.succession.sourceJournal]])&&links[1].mergerTransfers.length===1&&!links[2].mergerTransfers;
 const clean=!check(st).length&&!consolidate(st).errors.length,restored=!check(parsePayload(savePayload(st))).length;
 const reject=mutate=>{const bad=structuredClone(st),l=bad.equityLinks.find(l=>l.id===initial[0].id),p=groupMergerPlans(bad).find(x=>x.id===p2.id),fj=company(b.id,bad).journals.find(j=>j.id===p.succession.sourceJournal),tj=company(c.id,bad).journals.find(j=>j.id===p.succession.targetJournal);mutate(l,p,fj,tj);try{parsePayload(savePayload(bad));return false}catch(e){return e.message.includes('株式承継')}};
 const badChain=reject(l=>l.mergerTransfers[1].fromId=a.id),missingHistory=reject(l=>l.mergerTransfers.pop()),badJournal=reject(l=>l.mergerTransfers[1].sourceJournal++),badReceipt=reject((l,p,fj,tj)=>{delete p.succession.shareMoves;delete fj.mergerShareMoves;delete tj.mergerShareMoves;}),badMirror=reject((l,p,fj)=>fj.mergerShareMoves[0].buyerJournal++);
 const stripAll=x=>{for(const l of x.equityLinks)for(const h of l.mergerTransfers??[])delete h.sourceJournal;for(const p of groupMergerPlans(x)){if(!p.succession)continue;delete p.succession.shareMoves;delete company(p.fromId,x).journals.find(j=>j.id===p.succession.sourceJournal).mergerShareMoves;delete company(p.toId,x).journals.find(j=>j.id===p.succession.targetJournal).mergerShareMoves;}};
 const allMissing=structuredClone(st);stripAll(allMissing);let allMissingRejected=false;try{parsePayload(savePayload(allMissing));}catch(e){allMissingRejected=e.message.includes('株式承継');}
 const emptyForgery=structuredClone(st);stripAll(emptyForgery);for(const p of groupMergerPlans(emptyForgery)){if(!p.succession)continue;p.succession.shareMoves=[];company(p.fromId,emptyForgery).journals.find(j=>j.id===p.succession.sourceJournal).mergerShareMoves=[];company(p.toId,emptyForgery).journals.find(j=>j.id===p.succession.targetJournal).mergerShareMoves=[];}let emptyForgeryRejected=false;try{parsePayload(savePayload(emptyForgery));}catch(e){emptyForgeryRejected=e.message.includes('株式承継');}
 const costForgery=reject((l,p,fj,tj)=>{p.succession.shareMoves[0].cost=0;fj.mergerShareMoves=structuredClone(p.succession.shareMoves);tj.mergerShareMoves=structuredClone(p.succession.shareMoves);});
 const legacy=structuredClone(st);delete legacy.worldExpansion.mergerSharesFromSeq;for(const l of legacy.equityLinks)for(const x of l.mergerTransfers??[])delete x.sourceJournal;for(const p of groupMergerPlans(legacy)){if(!p.succession)continue;delete p.succession.shareMoves;delete company(p.fromId,legacy).journals.find(j=>j.id===p.succession.sourceJournal).mergerShareMoves;delete company(p.toId,legacy).journals.find(j=>j.id===p.succession.targetJournal).mergerShareMoves;}
 const legacyOK=!check(parsePayload(savePayload(legacy))).length;
 return {firstShares,firstCost,firstReceipt,secondShares,secondCost,secondReceipt,history,clean,restored,badChain,missingHistory,badJournal,badReceipt,badMirror,legacyOK,allMissingRejected,emptyForgeryRejected,costForgery};
}""")
        assert len(held_share_succession)==18 and all(held_share_succession.values()),held_share_succession
        print("PASS Phase 8 SPEC-131 consecutive held-share succession and journal receipts: 18/18")



        registry_cases = page.evaluate("""()=>{
          const br={version:1,issued:100,treasury:0,owners:[{id:'PUBLIC',count:100,votes:100}],external:[{id:'x',count:100}]};
          const tr={version:1,issued:100,treasury:0,owners:[{id:'A',count:70,votes:70},{id:'PUBLIC',count:30,votes:30}],external:[{id:'x',count:30}]};
          const q=phase8ExchangeTerms(br,tr,'A',1000,500,10000);
          const cases=[
            (b,t)=>t.external=[{id:'x',count:40},{id:'y',count:-10}],
            (b,t)=>t.external=[{id:'x',count:15},{id:'x',count:15}],
            (b,t)=>t.external=[{id:'x',count:15.5},{id:'y',count:14.5}],
            (b,t)=>t.issued=101,
            (b,t)=>b.treasury=-1,
            (b,t)=>b.owners[0].votes=99,
            (b,t)=>b.owners=[{id:'PUBLIC',count:50,votes:50},{id:'PUBLIC',count:50,votes:50}],
            (b,t)=>b.external[0].count=99,
            (b,t)=>delete t.version,
            (b,t)=>t.external[0].id=''
          ];
          return [q.newShares===15&&q.minorityShares===30,
            ...cases.map(mutate=>{
              const b=structuredClone(br),t=structuredClone(tr);
              mutate(b,t);
              try{phase8ExchangeTerms(b,t,'A',1000,500,10000);return false;}
              catch(e){return e.message.includes('整数株式台帳');}
            })];
        }""")
        assert len(registry_cases)==11 and all(registry_cases),registry_cases
        print("Phase 8 frozen exchange registry integrity: 11/11 passed")
        exchange_arithmetic=page.evaluate("""()=>{
 const b={version:1,issued:101,treasury:1,owners:[{id:'PUBLIC',count:100,votes:100}],external:[{id:'x',count:100}]};
 const t={version:1,issued:100,treasury:0,owners:[{id:'A',count:70,votes:70},{id:'PUBLIC',count:30,votes:30}],external:[{id:'x',count:13},{id:'y',count:17}]};
 const q=phase8ExchangeTerms(b,t,'A',1200,503,11500),numerator=503n*100n*11500n,denominator=100n*1200n*10000n;
 return {roundUp:q.allocations.every(a=>BigInt(a.newShares)*denominator>=BigInt(a.oldShares)*numerator&&(BigInt(a.newShares)-1n)*denominator<BigInt(a.oldShares)*numerator),
  dilution:q.dilution===q.newShares/(100+q.newShares),issued:q.postShares===101+q.newShares,
  total:q.newShares===q.allocations.reduce((n,a)=>n+a.newShares,0),
  basis:q.costBase===Number((BigInt(q.newShares)*1200n+99n)/100n)};
}""")
        assert all(exchange_arithmetic.values()),exchange_arithmetic
        print("PASS exchange value ratio, exact lot rounding and dilution:",len(exchange_arithmetic),flush=True)

        macro_integrity=page.evaluate("""()=>{
 const checks={},reject=fn=>{try{fn();return false}catch(e){return true}};
 const macro=newWorldGame({country:'JP',name:'Macro history'});
 for(const [year,month] of [[1900,1],[1905,11],[1910,1],[1912,12],[1922,12],[1933,1],[2000,1]]){
  macro.year=year;macro.month=month;applyWorldHistory(macro);syncWorldIdentities(macro);
  macro.monthCommitted=ym(year,month);worldRecordMacroHistory(macro);
 }
 checks.valid=worldValidateMacroHistory(macro);
 const forged=structuredClone(macro);forged.worldExpansion.macroHistory.frames[0].rows.find(x=>x[0]==='JP')[1]='JUR-US';
 checks.jurisdiction=reject(()=>worldValidateMacroHistory(forged));
 const omitted=structuredClone(macro);omitted.worldExpansion.macroHistory.frames[0].rows.pop();
 checks.missingCountry=reject(()=>worldValidateMacroHistory(omitted));
 const future=structuredClone(macro);future.worldExpansion.macroHistory.frames[0].rows.push(structuredClone(future.worldExpansion.macroHistory.frames.at(-1).rows.find(x=>x[0]==='SA')));
 checks.futureCountry=reject(()=>worldValidateMacroHistory(future));
 const legacy=structuredClone(macro);for(const f of legacy.worldExpansion.macroHistory.frames)delete f.registryVersion;
 checks.legacy=worldValidateMacroHistory(legacy);
 legacy.worldExpansion.macroHistory.frames[0].rows.find(x=>x[0]==='JP')[1]='JUR-US';
 checks.legacyForged=reject(()=>worldValidateMacroHistory(legacy));
 return checks;
}""")
        assert len(macro_integrity)==6 and all(macro_integrity.values()),macro_integrity
        print("PASS Phase 8 historical macro jurisdiction and market opening integrity: 6 checks")

        transitions=page.evaluate("""()=>{const results={};for(const row of WORLD_POSTCOLONIAL_TRANSITIONS){
 const s=newWorldGame({country:'JP',name:'Transition '+row.code});
 const setMonth=(st,m)=>{st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);syncWorldIdentities(st);};
 setMonth(s,row.month-1);const f=initFirm(s,{name:'Local company',country:row.code,industry:'service',seedBase:650000,publicOwnership:true});syncWorldIdentities(s);
 const id=f.id,w=s.worldExpansion,before=w.companies[id].jurisdictionId,marketId=WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY[row.code]).marketId,opened=w.openMarkets[marketId];
 const snapshot=st=>{const a=company(id,st),r=st.worldExpansion.companies[id];return JSON.stringify([a.id,a.owners,a.shareRegistry,a.ledger,a.loans,a.plants,r.headquartersId,r.locationId,r.currencyId,st.world[row.code].fx,st.worldExpansion.facilities]);};
 const state=snapshot(s);
 const legacy=structuredClone(s);legacy.worldExpansion.marketRegistryVersion=22;const old=makeWorldExpansion(22);for(const event of worldHistoryThrough(row.month-1,22))recordWorldEvent(old,event);Object.assign(legacy.worldExpansion,{openMarkets:old.openMarkets,territoryJurisdictions:old.territoryJurisdictions,appliedEvents:old.appliedEvents});syncWorldIdentities(legacy);
 legacy.monthCommitted=row.month-1;worldRecordMacroHistory(legacy);setMonth(legacy,row.month);
 const restoredLegacy=parsePayload(savePayload(legacy));
 setMonth(s,row.month);applyWorldHistory(s);syncWorldIdentities(s);validateWorldExpansion(s);
 const restored=parsePayload(savePayload(s));
 results[row.code]={before:before!==row.jurisdictionId,after:w.companies[id].jurisdictionId===row.jurisdictionId,assets:snapshot(s)===state,market:w.openMarkets[marketId]===opened,once:w.appliedEvents.filter(e=>e.id==='HIST-'+row.code+'-INDEPENDENCE').length===1,save:restored.worldExpansion.companies[id].jurisdictionId===row.jurisdictionId&&!check(restored).length,migration:restoredLegacy.worldExpansion.marketRegistryVersion===23&&restoredLegacy.worldExpansion.companies[id].jurisdictionId===row.jurisdictionId&&snapshot(restoredLegacy)===state,oldMacro:restoredLegacy.worldExpansion.macroHistory.frames[0].registryVersion===22&&restoredLegacy.worldExpansion.macroHistory.frames[0].rows.find(x=>x[0]===row.code)[1]===before};
 }return results;}""")
        assert set(transitions)=={"PH","IN","ID","NG","KE"},transitions
        assert all(len(row)==8 and all(row.values()) for row in transitions.values()),transitions
        print("PASS Phase 8 sourced postcolonial jurisdiction transitions, identity preservation and v22 migration: 40/40")

        regulatory=page.evaluate("""()=>{const s=newWorldGame({country:'US',name:'Concentration review'}),buyer=company(s.playerId,s),make=(country,name)=>initFirm(s,{name,country,industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('US','Target'),peer=make('US','Peer'),foreign=make('JP','Foreign buyer');syncWorldIdentities(s);
 for(const f of s.firms)f.monthly.sales=0;
 post(buyer,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 const set=(y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 const volume=()=>{buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000};
 volume();const snap=()=>JSON.stringify(s),blocked=fn=>{try{fn();return false}catch(e){return e.message.includes('競争審査')}};
 set(1982,6);const before=maQuote(s,buyer,target,70,2.5).regulation.status==='unreviewed';
 set(1982,7);const prior=snap(),q=phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);
 const rule1982=q.status==='held'&&q.deltaHHI===150&&q.postHHI===6800&&blocked(()=>phase7ProposeMA(s,buyer.id,target.id,70,2.5))&&snap()===prior;
 const partial=maQuote(s,buyer,target,30,2.5).regulation.deltaHHI===0;
 set(2010,8);const old=blocked(()=>maQuote(s,buyer,target,70,2.5));
 set(2010,9);const mid=maQuote(s,buyer,target,70,2.5).regulation.status==='screened';
 set(2023,12);const december=maQuote(s,buyer,target,70,2.5).regulation.status==='screened';
 set(2024,1);const modern=blocked(()=>maQuote(s,buyer,target,70,2.5));
 const foreignNoOverlap=maQuote(s,foreign,target,70,2.5).regulation.status==='screened';
 buyer.monthly.sales=0;const reserve=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash'),ownership=JSON.stringify(target.owners);
 volume();const stale=blocked(()=>phase7SettleMA(s,buyer.id,reserve.id))&&!phase7ReservedCash(s,buyer.id)&&acc(buyer,'cash')===cash&&JSON.stringify(target.owners)===ownership;
 const other=make('CH','Other target');syncWorldIdentities(s);const notCovered=maQuote(s,buyer,other,70,2.5).regulation.status==='unreviewed';
 const seller=make('JP','Corporate seller');syncWorldIdentities(s);post(seller,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,seller.id,target.id,100,2.5,'ai');
 const corporate=blocked(()=>phase7ProposeCorporateMA(s,buyer.id,target.id,seller.id,70,'hostile',2.5));
 executeMADeal(s,buyer.id,seller.id,100,2.5);
 const intra=phase8MARegulatoryReview(s,buyer,target,seller.id,700000);
 const internal=intra.status==='screened'&&intra.deltaHHI===0;
 return {before,rule1982,partial,old,mid,december,modern,foreignNoOverlap,stale,notCovered,corporate,internal,clean:!check(s).length&&!check(parsePayload(savePayload(s))).length};
}""")
        assert len(regulatory)==13 and all(regulatory.values()),regulatory
        print("PASS Phase 8 US historical structural competition review: 13/13")

        jp_regulatory=page.evaluate("""()=>{const result={},rule=phase8MAConcentrationProfile('JP',ym(2007,4));
 result.date=phase8MAConcentrationProfile('JP',ym(2007,3))===null&&rule?.region==='JP';
 const held=(h,d)=>phase8ConcentrationHeld(rule,BigInt(h),BigInt(d),0n,1n);
 result.low=!held(1500,400);
 result.middle=!held(1501,250)&&held(1501,251)&&!held(2500,250)&&held(2500,251);
 result.high=!held(2501,150)&&held(2501,151);
 result.unchanged=!held(9000,0);
 result.euCountries=['DE','FR','SE','NL','IT','ES','AT','GR','BE','PT','LU','IE'].every(c=>phase8MAConcentrationProfile(c,ym(2004,3))?.region==='EU');
 result.poland=phase8MAConcentrationProfile('PL',ym(2004,4))===null&&phase8MAConcentrationProfile('PL',ym(2004,5))?.region==='EU';
 const s=newWorldGame({country:'JP',name:'Japan concentration review'}),buyer=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'JP',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peer=make('Peer');syncWorldIdentities(s);for(const f of s.firms)f.monthly.sales=0;
 post(buyer,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 s.year=2007;s.month=4;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;
 result.equal=maQuote(s,buyer,target,70,2.5).regulation.deltaHHI===150;
 target.monthly.sales=6000;peer.monthly.sales=79000;
 const q=phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000),snap=JSON.stringify(s);let denied=false;try{phase7ProposeMA(s,buyer.id,target.id,70,2.5)}catch(e){denied=e.message.includes('日本の競争審査')}
 result.blocked=q.status==='held'&&q.deltaHHI===180&&denied&&JSON.stringify(s)===snap;
 result.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 buyer.monthly.sales=0;const r=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash');buyer.monthly.sales=15000;
 let stale=false;try{phase7SettleMA(s,buyer.id,r.id)}catch(e){stale=e.message.includes('競争審査')}
 result.stale=stale&&!phase7ReservedCash(s,buyer.id)&&acc(buyer,'cash')===cash;
 result.clean=!check(parsePayload(savePayload(s))).length;
 return result;
}""")
        assert len(jp_regulatory)==12 and all(jp_regulatory.values()),jp_regulatory
        print("PASS Phase 8 JP and additional EU competition screening: 12/12")
        ca_regulatory=page.evaluate("""()=>{const rule=phase8MAConcentrationProfile('CA',ym(2024,7)),result={};
 result.date=phase8MAConcentrationProfile('CA',ym(2024,6))===null&&rule?.region==='CA';
 const held=(h,d,m)=>phase8ConcentrationHeld(rule,BigInt(h)*10000n,BigInt(d)*10000n,BigInt(m),100n);
 result.delta=!held(1900,100,40)&&held(1900,101,20);
 result.hhi=!held(1800,101,30)&&held(1801,101,30);
 result.share=!held(1700,101,30)&&held(1700,101,31);
 result.noChange=!held(9000,0,90);
 const s=newWorldGame({country:'CA',name:'Canadian merger screen'}),buyer=company(s.playerId,s),make=name=>initFirm(s,{name,country:'CA',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peer=make('Peer');syncWorldIdentities(s);for(const f of s.firms)f.monthly.sales=0;
 post(buyer,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 const set=(y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
 buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;set(2024,6);
 result.before=maQuote(s,buyer,target,70,2.5).regulation.status==='unreviewed';set(2024,7);
 const snap=JSON.stringify(s),q=phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);let denied=false;try{phase7ProposeMA(s,buyer.id,target.id,70,2.5)}catch(e){denied=e.message.includes('カナダの競争審査')}
 result.block=q.status==='held'&&q.deltaHHI===150&&denied&&JSON.stringify(s)===snap;
 result.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 buyer.monthly.sales=0;const reserve=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash');buyer.monthly.sales=15000;
 let stale=false;try{phase7SettleMA(s,buyer.id,reserve.id)}catch(e){stale=e.message.includes('カナダの競争審査')}
 result.stale=stale&&!phase7ReservedCash(s,buyer.id)&&acc(buyer,'cash')===cash;
 result.clean=!check(parsePayload(savePayload(s))).length;
 return result;
}""")
        assert len(ca_regulatory)==10 and all(ca_regulatory.values()),ca_regulatory
        print("PASS Phase 8 Canadian statutory structural presumption: 10/10")
        kr_regulatory=page.evaluate("""()=>{const rule=phase8MAConcentrationProfile('KR',ym(2016,1)),result={};
 result.date=phase8MAConcentrationProfile('KR',ym(2015,12))===null&&rule?.region==='KR';
 const held=(h,d)=>phase8ConcentrationHeld(rule,BigInt(h),BigInt(d),0n,1n);
 result.low=!held(1199,500);result.middle=!held(1200,249)&&held(1200,250)&&!held(2499,249)&&held(2499,250);
 result.high=!held(2500,149)&&held(2500,150);result.noChange=!held(9000,0);
 const s=newWorldGame({country:'KR',name:'Korean merger screen'}),buyer=company(s.playerId,s),make=name=>initFirm(s,{name,country:'KR',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peer=make('Peer');syncWorldIdentities(s);for(const f of s.firms)f.monthly.sales=0;
 post(buyer,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 const set=(y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
 buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;set(2015,12);
 result.before=maQuote(s,buyer,target,70,2.5).regulation.status==='unreviewed';set(2016,1);
 const snap=JSON.stringify(s),q=phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);let denied=false;try{phase7ProposeMA(s,buyer.id,target.id,70,2.5)}catch(e){denied=e.message.includes('韓国の競争審査')}
 result.block=q.status==='held'&&q.deltaHHI===150&&denied&&JSON.stringify(s)===snap;
 result.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 buyer.monthly.sales=0;const reserve=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash');buyer.monthly.sales=15000;
 let stale=false;try{phase7SettleMA(s,buyer.id,reserve.id)}catch(e){stale=e.message.includes('韓国の競争審査')}
 result.stale=stale&&!phase7ReservedCash(s,buyer.id)&&acc(buyer,'cash')===cash;
 result.clean=!check(parsePayload(savePayload(s))).length;
 return result;
}""")
        assert len(kr_regulatory)==10 and all(kr_regulatory.values()),kr_regulatory
        print("PASS Korea structural merger review: 10/10")
        au_regulatory=page.evaluate("""()=>{const rule=phase8MAConcentrationProfile('AU',ym(2008,12)),result={};
 result.beforeDate=phase8MAConcentrationProfile('AU',ym(2008,11))===null;
 result.region=rule?.region==='AU';
 result.lastMonth=phase8MAConcentrationProfile('AU',ym(2025,12))===rule;
 result.newRegime=phase8MAConcentrationProfile('AU',ym(2026,1))===null;
 const held=(h,d)=>phase8ConcentrationHeld(rule,BigInt(h),BigInt(d),0n,1n);
 result.low=!held(1999,500);result.belowDelta=!held(2000,99);
 result.boundary=held(2000,100);result.highBelow=!held(2001,99);result.high=held(2001,100);
 result.noChange=!held(9000,0);
 result.scaledBoundary=phase8ConcentrationHeld(rule,2000n*10000n,100n*10000n,0n,100n);
 result.scaledBelow=!phase8ConcentrationHeld(rule,2000n*10000n,99n*10000n,0n,100n);
 const s=newWorldGame({country:'AU',name:'Australian merger screen'}),buyer=company(s.playerId,s),make=name=>initFirm(s,{name,country:'AU',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peer=make('Peer');syncWorldIdentities(s);for(const f of s.firms)f.monthly.sales=0;
 post(buyer,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 const set=(y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
 buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;set(2008,11);
 result.before=maQuote(s,buyer,target,70,2.5).regulation.status==='unreviewed';set(2008,12);
 const snap=JSON.stringify(s),q=phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);let denied=false;try{phase7ProposeMA(s,buyer.id,target.id,70,2.5)}catch(e){denied=e.message.includes('豪州の競争審査')}
 result.block=q.status==='held'&&q.deltaHHI===150&&denied&&JSON.stringify(s)===snap;
 result.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 buyer.monthly.sales=0;const reserve=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash');buyer.monthly.sales=15000;
 let stale=false;try{phase7SettleMA(s,buyer.id,reserve.id)}catch(e){stale=e.message.includes('豪州の競争審査')}
 result.stale=stale&&!phase7ReservedCash(s,buyer.id)&&acc(buyer,'cash')===cash;
 result.clean=!check(parsePayload(savePayload(s))).length;
 return result;
}""")
        assert len(au_regulatory)==17 and all(au_regulatory.values()),au_regulatory
        print("PASS Australia historical structural merger review: 17/17")
        br_regulatory=page.evaluate("""()=>{const rule=phase8MAConcentrationProfile('BR',ym(2016,8)),result={};
 result.beforeDate=phase8MAConcentrationProfile('BR',ym(2016,7))===null;
 result.region=rule?.region==='BR';
 result.later=phase8MAConcentrationProfile('BR',ym(2026,11))===rule;
 const held=(h,d)=>phase8ConcentrationHeld(rule,BigInt(h),BigInt(d),0n,1n);
 result.low=!held(1499,500);result.mediumLow=!held(1500,99);result.mediumExact=!held(1500,100);result.mediumHigh=held(1500,101);
 result.mediumMax=!held(2500,100)&&held(2500,101);result.highLow=!held(2501,99);result.highExact=held(2501,100);result.highAbove=held(2501,201);
 result.noChange=!held(9000,0);
 result.scaledMedium=!phase8ConcentrationHeld(rule,2500n*10000n,100n*10000n,0n,100n);
 result.scaledHigh=phase8ConcentrationHeld(rule,2501n*10000n,100n*10000n,0n,100n);
 const s=newWorldGame({country:'BR',name:'Brazilian merger screen'}),buyer=company(s.playerId,s),make=name=>initFirm(s,{name,country:'BR',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peer=make('Peer');syncWorldIdentities(s);for(const f of s.firms)f.monthly.sales=0;
 post(buyer,{cash:5000000000},{capital:5000000000},'検証用資本','financing',s);
 const set=(y,m)=>{s.year=y;s.month=m;s.monthCommitted=ym(y,m)-1;applyWorldHistory(s);syncWorldIdentities(s)};
 buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;set(2016,7);
 result.before=maQuote(s,buyer,target,70,2.5).regulation.status==='unreviewed';set(2016,8);
 const snap=JSON.stringify(s),q=phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);let denied=false;try{phase7ProposeMA(s,buyer.id,target.id,70,2.5)}catch(e){denied=e.message.includes('ブラジルの競争審査')}
 result.block=q.status==='held'&&q.deltaHHI===150&&denied&&JSON.stringify(s)===snap;
 result.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 buyer.monthly.sales=0;const reserve=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash');buyer.monthly.sales=15000;
 let stale=false;try{phase7SettleMA(s,buyer.id,reserve.id)}catch(e){stale=e.message.includes('ブラジルの競争審査')}
 result.stale=stale&&!phase7ReservedCash(s,buyer.id)&&acc(buyer,'cash')===cash;
 result.clean=!check(parsePayload(savePayload(s))).length;
 return result;
}""")
        assert len(br_regulatory)==19 and all(br_regulatory.values()),br_regulatory
        print("PASS Brazil historical structural merger review: 19/19")
        mx_regulatory=page.evaluate("""()=>{
 const rule=phase8MAConcentrationProfile('MX',ym(2015,6)),out={};
 out.date=phase8MAConcentrationProfile('MX',ym(2015,5))===null&&rule?.region==='MX'&&rule.from===ym(2015,6);
 out.continuity=phase8MAConcentrationProfile('MX',ym(2026,11))===rule;
 const held=(post,delta,rivals)=>phase8ConcentrationHeld(rule,BigInt(post),BigInt(delta),0n,1n,0n,rivals);
 out.lowDelta=!held(10000,99,0)&&held(2501,100,0);
 out.lowHHI=!held(1999,400,0)&&held(2000,400,0);
 out.exactRank=!held(2000,100,4)&&held(2000,100,3);
 out.upperBounds=!held(2500,150,4)&&held(2501,150,4)&&held(2500,151,4);
 const s=newWorldGame({country:'MX',name:'Mexico structural competition review'}),buyer=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'MX',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peers=Array.from({length:4},(_,i)=>make('Peer '+i));
 syncWorldIdentities(s);post(buyer,{cash:5000000000},{capital:5000000000},'試験用資本','financing',s);
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 const sales=(b,t,rivals)=>{
  for(const f of s.firms)f.monthly.sales=0;
  buyer.monthly.sales=b;target.monthly.sales=t;peers.forEach((peer,i)=>peer.monthly.sales=rivals[i]??0);
 };
 const review=()=>phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);
 const fifth=[260,230,185,175],tiedFourth=[280,230,190,150];
 set(2015,5);sales(70,80,tiedFourth);
 out.before=maQuote(s,buyer,target,70,2.5).regulation.status==='unreviewed';
 set(2015,6);sales(70,80,fifth);
 const cleared=review();
 out.fifth=cleared.status==='screened'&&cleared.source===rule.source&&cleared.largerRivals===4
  &&cleared.postHHI===2078.5&&cleared.deltaHHI===112&&cleared.combinedShare===15;
 const reserve=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash');
 sales(70,80,tiedFourth);
 const blocked=review();out.tie=blocked.status==='held'&&blocked.largerRivals===3&&blocked.deltaHHI===112;
 const reject=fn=>{try{fn();return false}catch(e){return e.message.includes('メキシコの競争審査')}};
 out.stale=reject(()=>phase7SettleMA(s,buyer.id,reserve.id))&&!phase7ReservedCash(s,buyer.id)
  &&acc(buyer,'cash')===cash&&target.owners.every(owner=>owner.id==='PUBLIC');
 const snapshot=JSON.stringify(s);
 out.atomic=reject(()=>phase7ProposeMA(s,buyer.id,target.id,70,2.5))&&JSON.stringify(s)===snapshot;
 out.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 const saved=parsePayload(savePayload(s)),rb=company(buyer.id,saved),rt=company(target.id,saved);
 out.saved=!check(saved).length&&!consolidate(saved).errors.length
  &&phase8MARegulatoryReview(saved,rb,rt,'PUBLIC',700000).status==='held';
 sales(0,0,[]);out.noData=review().status==='unreviewed';
 return out;
}""")
        assert len(mx_regulatory)==14 and all(mx_regulatory.values()), mx_regulatory
        print("PASS Mexico structural merger review: 14/14")
        cl_regulatory=page.evaluate("""()=>{
 const previous=phase8MAConcentrationProfile('CL',ym(2012,11)),current=phase8MAConcentrationProfile('CL',ym(2022,6)),out={};
 out.entry=phase8MAConcentrationProfile('CL',ym(2012,10))===null&&previous?.region==='CL'&&previous.from===ym(2012,11);
 out.revision=phase8MAConcentrationProfile('CL',ym(2022,5))===previous&&current?.region==='CL'
  &&current.from===ym(2022,6)&&previous.source.includes('2012')&&current.source.includes('20220531');
 const held=(rule,post,delta)=>phase8ConcentrationHeld(rule,BigInt(post)*100n,BigInt(delta)*100n,0n,10n);
 out.low=[previous,current].every(rule=>!held(rule,1499,400));
 out.moderate=[previous,current].every(rule=>!held(rule,1501,199)&&!held(rule,2499,199)&&held(rule,1501,200));
 out.high=[previous,current].every(rule=>!held(rule,2501,99)&&held(rule,2501,100));
 out.equal=[previous,current].every(rule=>held(rule,1500,1)&&held(rule,2500,1)&&!held(rule,2500,0));
 const s=newWorldGame({country:'CL',name:'Chile structural competition review'}),buyer=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'CL',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peer=make('Peer');
 syncWorldIdentities(s);post(buyer,{cash:5000000000},{capital:5000000000},'試験用資本','financing',s);
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 for(const firm of s.firms)firm.monthly.sales=0;
 buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;
 const review=()=>phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);
 set(2012,10);out.before=maQuote(s,buyer,target,70,2.5).regulation.status==='unreviewed';
 set(2012,11);const old=review();
 out.historical=old.status==='held'&&old.source===previous.source&&old.postHHI===6800&&old.deltaHHI===150;
 set(2022,6);const result=review();out.current=result.status==='held'&&result.source===current.source&&result.deltaHHI===150;
 out.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 const reject=fn=>{try{fn();return false}catch(e){return e.message.includes('チリの競争審査')}};
 const snapshot=JSON.stringify(s);
 out.atomic=reject(()=>phase7ProposeMA(s,buyer.id,target.id,70,2.5))&&JSON.stringify(s)===snapshot;
 buyer.monthly.sales=0;
 const reserve=phase7ProposeMA(s,buyer.id,target.id,70,2.5),cash=acc(buyer,'cash');
 buyer.monthly.sales=15000;
 out.stale=reject(()=>phase7SettleMA(s,buyer.id,reserve.id))&&!phase7ReservedCash(s,buyer.id)
  &&acc(buyer,'cash')===cash&&target.owners.every(owner=>owner.id==='PUBLIC');
 const saved=parsePayload(savePayload(s));
 out.saved=!check(saved).length&&!consolidate(saved).errors.length
  &&phase8MARegulatoryReview(saved,company(buyer.id,saved),company(target.id,saved),'PUBLIC',700000).status==='held';
 buyer.monthly.sales=0;target.monthly.sales=0;peer.monthly.sales=0;out.noData=review().status==='unreviewed';
 return out;
}""")
        assert len(cl_regulatory)==14 and all(cl_regulatory.values()),cl_regulatory
        print("PASS Chile historical and revised FNE merger review: 14/14")
        transfer_era=page.evaluate("""()=>{
 const profile='JP-US-YOKOHAMA-TRANSFER',p=WORLD_INTERNATIONAL_CORRIDORS[profile],e=WORLD_INTERNATIONAL_ROUTE_EVIDENCE[profile],result={};
 const allowed=(kind,month)=>worldConstructionTransferMonthAllowed(kind,profile,month);
 result.evidence=worldInternationalOpeningMonth(p,e)===ym(1918,1)&&e.untilMonth===ym(1923,1);
 result.machine=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-E14').year===1930;
 result.noOverlap=Array.from({length:60},(_,i)=>ym(1918,1)+i).every(m=>!allowed('IR',m)&&!allowed('IW',m));
 result.before=!allowed('IR',ym(1917,12));result.last=!allowed('IR',ym(1922,12));
 result.expired=!allowed('IR',ym(1923,1));result.machineEra=!allowed('IR',ym(1930,1));
 result.invalid=!allowed('IR',NaN)&&!allowed('IR',null);
 result.nonTransfer=worldConstructionTransferMonthAllowed('IR','FR-UK-CHANNEL-1994',ym(2001,1));
 result.domestic=worldConstructionTransferMonthAllowed('DW','JP-YOKOHAMA-SHINKO',ym(2001,1));
 const fake={kind:'IR',profileId:profile,offeredAt:ym(1920,1),acceptedAt:ym(1920,1),work:[{month:ym(1920,1)},{month:ym(1920,2)}],finishedAt:ym(1920,2),status:'COMPLETE'};
 result.fakeHistory=!worldConstructionTransferHistoryAllowed(fake);
 const s=newWorldGame({country:'JP',name:'Transfer construction era'}),t=worldConstructionTerms(s,'IR',profile);
 s.year=1920;s.month=1;applyWorldHistory(s);syncWorldIdentities(s);
 result.directAvailable=worldInternationalRouteAvailable(s,profile);
 result.constructionUnavailable=!worldConstructionOpen(s,'IR',profile,t);
 s.year=1930;s.month=1;applyWorldHistory(s);syncWorldIdentities(s);
 result.lateUnavailable=!worldConstructionOpen(s,'IR',profile,worldConstructionTerms(s,'IR',profile))&&!worldInternationalRouteAvailable(s,profile);
 return result;
}""")
        assert len(transfer_era)==14 and all(transfer_era.values()),transfer_era
        print("PASS Phase 8 transfer construction historical window: 14/14")
        # All seven sourced customs corridors, all succession roles and customs stages.
        customs_profiles = [["PH-US-MANILA-SUGAR",1911,4],["TH-SG-BANGKOK-RICE",1909,3],["CO-US-CARTAGENA-COFFEE",1906,5],["MX-US-VERACRUZ-COFFEE",1906,5],["BR-US-RIO-COFFEE",1910,5],["KE-UK-MOMBASA-COFFEE",1923,4],["AU-JP-SYDNEY-WOOL",1913,5]]
        customs_cases = [
            [*profile, role, stage, False]
            for profile in customs_profiles for role in ("seller", "buyer", "both")
            for stage in ("dispatch", "bonded", "released", "claims", "refund")
        ]
        customs_cases += [[*profile, role, "bonded", True] for profile in customs_profiles
                          for role in ("seller", "buyer", "both")]
        customs_cases += [["KE-UK-MOMBASA-COFFEE", 1923, 4, role, stage, True]
                          for role in ("seller", "buyer", "both")
                          for stage in ("reassessed", "reassessed_claims", "gap", "refund")]
        multi_customs_cases = [case + [True] for case in customs_cases]
        triple_customs_cases = [case + [3] for case in customs_cases]
        quad_customs_cases = [case + [4] for case in customs_cases if case[4] == 'bonded' and not case[5]]
        for customs_case in customs_cases + multi_customs_cases + triple_customs_cases + quad_customs_cases:
            customs_succession = page.evaluate("""([profile,year,month,role,stage,legacy,multi=false])=>{
 const p=WORLD_INTERNATIONAL_CORRIDORS[profile],rule=WORLD_INTERNATIONAL_CUSTOMS[profile],product=rule.productId;
 S=newWorldGame({country:'UK',name:'Customs succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
 const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const at=m=>{S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 const advance=()=>at(ym(S.year,S.month)+1);
 at(ym(year,month));
 const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
 const seller=make('Exporter',findSite(p.from).country),buyer=make('Importer',findSite(p.to).country),sn=role!=='buyer'?make('Exporter successor',seller.country):null,bn=role!=='seller'?make('Importer successor',buyer.country):null;
 const sn2=multi&&sn?make('Second exporter successor',seller.country):null,bn2=multi&&bn?make('Second importer successor',buyer.country):null;
 const depth=multi===true?2:multi||1;
 const later=Array.from({length:Math.max(0,depth-2)},(_,i)=>({seller:sn?make('Exporter successor '+(i+3),seller.country):null,buyer:bn?make('Importer successor '+(i+3),buyer.country):null}));
 const firms=[seller,buyer,sn,bn,sn2,bn2,...later.flatMap(x=>[x.seller,x.buyer])].filter(Boolean);syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
 for(const f of [root,...firms]){const c=localFromBase(10000000,f.country,S);post(f,{cash:c},{capital:c},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
 seller.plants[0].siteId=p.from;seller.plants[0].siteCountry=seller.country;buyer.plants[0].siteId=p.to;buyer.plants[0].siteCountry=buyer.country;syncWorldIdentities(S);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用調達','operating',S);const old=f.stock[id]??{q:0,v:0};f.stock[id]={q:old.q+q,v:old.v+v};};
 for(const id of p.vehicles??[p.truck])put(seller,id,1,1000);
 for(const id of p.terminals??['PRD-E20'])put(buyer,id,1,1000);
 put(seller,p.fuel,200,1000);put(seller,product,14,14);
 const r=worldInternationalRegisterRoute(S,seller.id,profile),h=worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile);
 const credit=stage==='claims'||stage==='reassessed_claims';
 const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:r.id,warehouseId:h.id,productId:product,quantity:14,cargoLitres:30,unitPriceSeller:100,maxPaymentBuyer:1000000000,paymentDays:credit?90:0});
 worldInternationalActOrder(S,seller.id,o.id,'approve');
 if(legacy)delete S.worldExpansion.uniformDutyFromSeq;
 const cargo=()=>S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id);
 const deny=fn=>{try{fn();return false;}catch{return true}};
 advance();worldInternationalResolveOrders(S);const t=cargo();if(!t?.customs)throw Error('customs dispatch missing '+JSON.stringify(S.worldExpansion.internationalOrders));
 if(['bonded','released','claims','reassessed','reassessed_claims','gap'].includes(stage)){
  if(['reassessed','reassessed_claims','gap'].includes(stage))at(ym(1924,stage==='gap'?5:6));else at(t.dueAt);
  worldInternationalReceiveShipments(S);
  if(stage==='released'||stage==='reassessed'){
   const cap=Math.floor(buyer.plants[0].capacity*10);put(buyer,product,cap,cap);advance();worldInternationalReceiveShipments(S);
  }else if(credit){advance();worldInternationalReceiveShipments(S);}
 }
 if(stage==='refund'){at(t.dueAt+1);const c=acc(seller,'cash');post(seller,{ppe:c},{cash:c},'返金資金不足','investing',S);worldInternationalRefundShipment(S,t.id);}
 const prior=JSON.stringify(t),originalDeclaration=JSON.stringify(t.customs),participants=[...(sn?[{role:'seller',from:seller.id,to:sn.id}]:[]),...(bn?[{role:'buyer',from:buyer.id,to:bn.id}]:[])];
 const expected=participants.map(x=>phase8InternationalCargoAccountsAt(t,x.role));
 if(check(S).length||consolidate(S).errors.length)throw Error('precheck '+JSON.stringify([...check(S),...consolidate(S).errors]));
 const stageOK=credit?t.status==='DELIVERED'&&t.credit.paidAt===null:stage==='refund'?t.status==='REFUND_PENDING':stage==='dispatch'?t.customs.arrivalAt===null:stage==='released'||stage==='reassessed'?t.status==='IN_TRANSIT'&&t.customs.releasedAt!==null: t.customs.arrivalAt!==null&&t.customs.releasedAt===null;
 const mutations=[x=>{x.customs.importerId='F-invalid'},x=>{x.customs.duty++;x.dutyBuyer++},x=>{x.customs.authorityId='INVALID'},x=>{x.customs.releasedAt=x.dueAt;x.customs.arrivalAt=x.dueAt},x=>{delete x.customs}];
 const preGuard=participants.every(x=>mutations.every(m=>{const bad=structuredClone(S),tt=bad.worldExpansion.internationalShipments.find(z=>z.id===t.id);m(tt);const snap=JSON.stringify(bad);return phase8InternationalCargoMoves(bad,company(x.from,bad),company(x.to,bad))===null&&deny(()=>startGroupMerger(bad,root.id,x.from,x.to))&&JSON.stringify(bad)===snap;}));
 const plans=participants.map(x=>startGroupMerger(S,root.id,x.from,x.to));for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
 const done=plans.map(x=>groupMergerPlans(S).find(p=>p.id===x.id));if(done.some(p=>p.status!=='completed'))throw Error('merge '+JSON.stringify(done.map(p=>p.issue)));
 const preserved=JSON.stringify(cargo())===prior&&JSON.stringify(cargo().customs)===originalDeclaration;
 const parties=participants.every((x,i)=>phase8InternationalCargoPartyAt(S,cargo(),x.role)===x.to&&phase8InternationalCargoPartyAt(S,cargo(),x.role,t.journals.dispatch)===x.from);
 const accounts=participants.every((x,i)=>Object.entries(expected[i]).every(([k,v])=>!acc(company(x.from,S),k)&&acc(company(x.to,S),k)===v));
 const chain={};let last=participants,previous=done;
 if(multi){
  S=parsePayload(savePayload(S));
  const second=participants.map(x=>({role:x.role,from:x.to,to:x.role==='seller'?sn2.id:bn2.id}));
  const p2=second.map(x=>startGroupMerger(S,root.id,x.from,x.to));
  for(let i=0;i<Math.max(...p2.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
  const d2=p2.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));
  if(d2.some(p=>p.status!=='completed'))throw Error('second merge '+JSON.stringify(d2.map(p=>p.issue)));
  chain.secondCompleted=d2.every(p=>p.status==='completed');
  const history=()=>second.every((x,i)=>{
   const a=done[i].succession,b=d2[i].succession,t=cargo();
   return a.targetJournal<b.sourceJournal&&phase8InternationalCargoPartyAt(S,t,x.role,a.targetJournal)===participants[i].from&&phase8InternationalCargoPartyAt(S,t,x.role,a.targetJournal+1)===x.from&&phase8InternationalCargoPartyAt(S,t,x.role,b.sourceJournal)===x.from&&phase8InternationalCargoPartyAt(S,t,x.role,b.targetJournal+1)===x.to&&phase8InternationalCargoPartyAt(S,t,x.role)===x.to;
  });
  chain.secondHistory=history();
  chain.secondAccounts=second.every((x,i)=>Object.entries(expected[i]).every(([k,v])=>!acc(company(participants[i].from,S),k)&&!acc(company(x.from,S),k)&&acc(company(x.to,S),k)===v));
  chain.secondAssets=second.every((x,i)=>{
   const a=done[i].succession,b=d2[i].succession,t=cargo(),asset=x.role==='seller'?S.worldExpansion.internationalRoutes[t.routeId]:S.worldExpansion.internationalWarehouses[t.warehouseId];
   return asset.ownerCompanyId===x.to&&worldDomesticAssetOwnerAt(asset,[],'J-'+a.targetJournal,S)===x.from&&worldDomesticAssetOwnerAt(asset,[],'J-'+b.sourceJournal,S)===x.from&&worldDomesticAssetOwnerAt(asset,[],'J-'+b.targetJournal,S)===x.to;
  });
  chain.secondPreserved=JSON.stringify(cargo())===prior&&JSON.stringify(cargo().customs)===originalDeclaration;
  chain.secondGuard=second.every((x,i)=>{
   const bad=structuredClone(S),p=groupMergerPlans(bad).find(p=>p.id===d2[i].id);
   p.succession.sourceJournal=done[i].succession.targetJournal;
   return deny(()=>phase8InternationalCargoPartyAt(bad,bad.worldExpansion.internationalShipments.find(t=>t.id===cargo().id),x.role))&&deny(()=>parsePayload(savePayload(bad)));
  });
  S=parsePayload(savePayload(S));
  chain.secondRestore=history()&&!check(S).length&&!consolidate(S).errors.length&&JSON.stringify(cargo().customs)===originalDeclaration;
  last=second;previous=d2;
 }
 for(const [i,targets] of later.entries()){
  const prefix='hop'+(i+3),next=last.map(x=>({role:x.role,from:x.to,to:targets[x.role].id})),prev=previous;
  const plans=next.map(x=>startGroupMerger(S,root.id,x.from,x.to));
  for(let j=0;j<Math.max(...plans.map(p=>p.duration));j++){advance();processGroupMergers(S,[]);}
  const done=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));
  if(done.some(p=>p.status!=='completed'))throw Error(prefix+' '+JSON.stringify(done.map(p=>p.issue)));
  const history=()=>next.every((x,j)=>{
   const a=prev[j].succession,b=done[j].succession,t=cargo();
   const initial=participants[j],steps=groupMergerPlans(S).filter(p=>p.status==='completed'&&p.succession?.internationalCargoMoves?.some(m=>m.id===t.id&&m.role===x.role)).sort((p,q)=>p.succession.targetJournal-q.succession.targetJournal);
   return steps.length===i+3&&steps[0].fromId===initial.from&&steps.every((p,k)=>phase8InternationalCargoPartyAt(S,t,x.role,p.succession.sourceJournal)===p.fromId&&phase8InternationalCargoPartyAt(S,t,x.role,p.succession.targetJournal+1)===p.toId&&(k===0||steps[k-1].toId===p.fromId))&&a.targetJournal<b.sourceJournal&&phase8InternationalCargoPartyAt(S,t,x.role)===x.to;
  });
  chain[prefix+'Completed']=done.every(p=>p.status==='completed');
  chain[prefix+'History']=history();
  chain[prefix+'Accounts']=next.every((x,j)=>Object.entries(expected[j]).every(([k,v])=>acc(company(x.to,S),k)===v&&[participants[j].from,...groupMergerPlans(S).filter(p=>p.status==='completed'&&p.succession?.internationalCargoMoves?.some(m=>m.id===cargo().id&&m.role===x.role)).map(p=>p.fromId)].every(id=>!acc(company(id,S),k))));
  chain[prefix+'Assets']=next.every((x,j)=>{
   const b=done[j].succession,t=cargo(),asset=x.role==='seller'?S.worldExpansion.internationalRoutes[t.routeId]:S.worldExpansion.internationalWarehouses[t.warehouseId];
   return asset.ownerCompanyId===x.to&&worldDomesticAssetOwnerAt(asset,[],'J-'+b.sourceJournal,S)===x.from&&worldDomesticAssetOwnerAt(asset,[],'J-'+b.targetJournal,S)===x.to;
  });
  chain[prefix+'Preserved']=JSON.stringify(cargo())===prior&&JSON.stringify(cargo().customs)===originalDeclaration;
  chain[prefix+'Guard']=next.every((x,j)=>[
   p=>{p.succession.sourceJournal=prev[j].succession.targetJournal;},
   p=>{p.toId=participants[j].from;},
   p=>{p.succession.internationalCargoMoves.push({...p.succession.internationalCargoMoves.find(m=>m.id===cargo().id&&m.role===x.role)});}
  ].every(mutate=>{const bad=structuredClone(S),p=groupMergerPlans(bad).find(p=>p.id===done[j].id);mutate(p);return deny(()=>phase8InternationalCargoPartyAt(bad,bad.worldExpansion.internationalShipments.find(t=>t.id===cargo().id),x.role))&&deny(()=>parsePayload(savePayload(bad)));}));
  S=parsePayload(savePayload(S));
  chain[prefix+'Restore']=history()&&!check(S).length&&!consolidate(S).errors.length&&JSON.stringify(cargo().customs)===originalDeclaration;
  last=next;previous=done;
 }
 const importer=cargo().customs.importerId===buyer.id;
 const restore=parsePayload(savePayload(S));S=restore;
 const clean=!check(S).length&&!consolidate(S).errors.length;
 const tamper=mutations.every(m=>{const bad=structuredClone(S),tt=bad.worldExpansion.internationalShipments.find(z=>z.id===t.id);m(tt);return deny(()=>parsePayload(savePayload(bad)));});
 const b=company(last.find(x=>x.role==='buyer')?.to??buyer.id,S),f=company(last.find(x=>x.role==='seller')?.to??seller.id,S);
 if(stage==='released'||stage==='reassessed'){const item=b.stock[product],v=consume(b,product,item.q);post(b,{otherExpense:v},{materials:v},'試験用在庫除去','operating',S);}
 if(stage==='refund'){post(f,{cash:t.prepaidSeller},{capital:t.prepaidSeller},'返金用増資','financing',S);worldInternationalSettleCredit(S);}
 else if(stage==='gap'){worldInternationalReceiveShipments(S);worldInternationalRefundShipment(S,t.id);}
 else{for(let i=0;i<12&&worldInternationalShipmentOutstanding(cargo());i++){advance();worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);}}
 const final=cargo(),terminal=['refund','gap'].includes(stage)?final.status==='REFUNDED':final.status==='DELIVERED'&&worldInternationalAdvanceFunded(final);
 const cleared=[f,b].every(x=>PHASE8_INTL_CARGO_ACCOUNTS.every(k=>!acc(x,k)));
 const finalClean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const assessment=!['reassessed','reassessed_claims'].includes(stage)||(final.customs.assessmentId==='UK-COFFEE-DUTY-1924'&&final.customs.assessedDuty===19&&final.dutyBuyer===39);
 return {stageOK,preGuard,preserved,parties,accounts,importer,clean,tamper,terminal,cleared,finalClean,assessment,...chain};
}""", customs_case)
            expected_count = 12 + 7 * (int(customs_case[6]) - 1 if type(customs_case[6]) is int else 1) if len(customs_case) == 7 else 12
            assert len(customs_succession)==expected_count and all(customs_succession.values()), (customs_case, customs_succession)
        print(f"PASS Phase 8 all sourced customs succession: {len(customs_cases)*12}/{len(customs_cases)*12}")
        print(f"PASS Phase 8 two-hop customs succession: {len(multi_customs_cases)*19}/{len(multi_customs_cases)*19}")
        print(f"PASS Phase 8 three-hop customs succession: {len(triple_customs_cases)*26}/{len(triple_customs_cases)*26}")
        print(f"PASS Phase 8 four-hop customs succession: {len(quad_customs_cases)*33}/{len(quad_customs_cases)*33}")
        for insurance_loss in (False, True):
            insurance_succession=page.evaluate("""async(loss)=>{S=newWorldGame({country:'JP',name:'Insurance succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const seller=add('Insured carrier'),buyer=add('Cargo receiver'),source=add('Original insurer'),target=add('Successor insurer');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,buyer,source,target])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,seller,buyer,source,target]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 buyer.plants[0].siteId='JP-YOK';syncPlant(buyer);syncWorldIdentities(S);
 for(const f of [seller,buyer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(seller,'PRD-E16',1,1200);put(seller,'PRD-E17',1,300);put(seller,'PRD-R04',8,40);put(seller,'PRD-R19',10,100);
 put(buyer,'PRD-E20',1,120);
 const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const cargo=worldDispatchDomesticShipment(S,route.id,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,'PRD-R19',3,10);
 const policy=worldBuyCargoInsurance(S,seller.id,source.id,cargo.id,20,3),snapshot=JSON.stringify(policy);
 buyer.plants[0].paused=true;syncPlant(buyer);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8InsuranceMoves(S,source,target)?.some(m=>m.id===policy.id&&m.premium===3&&m.coverage===20);
 const self=phase8InsuranceMoves(S,source,seller)===null&&reject(()=>startGroupMerger(S,root.id,source.id,seller.id));
 const plan=startGroupMerger(S,root.id,source.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.cargoInsurance.find(x=>x.id===policy.id),a=company(source.id,S),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&acc(a,'worldInsuranceReserve')===0&&acc(a,'worldInsuranceUnearned')===0&&acc(b,'worldInsuranceReserve')===20&&-acc(b,'worldInsuranceUnearned')===3;
 const chain=phase8InsuranceProviderAt(S,row,row.journal)===source.id&&phase8InsuranceProviderAt(S,row)===target.id;
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.insuranceMoves[0].coverage++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(p=>p.id===plan.id).succession.insuranceMoves;
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const receiver=company(buyer.id,S);if(loss){worldRefundDomesticShipment(S,cargo.id)}else{receiver.plants[0].paused=false;syncPlant(receiver);await close();}
 const final=S.worldExpansion.cargoInsurance.find(x=>x.id===policy.id),f=company(target.id,S);
 const settled=final.closedAt!==null&&final.payout===(loss?20:0)&&f.journals.some(j=>j.id===final.closeJournal+2&&journalAccountFlow(j,'worldInsuranceReserve')===-20)&&acc(f,'worldInsuranceReserve')===0&&acc(f,'worldInsuranceUnearned')===0;
 const history=final.providerId===source.id&&phase8InsuranceProviderAt(S,final,final.closeJournal)===target.id&&worldServiceActivity(S,'PRD-S07').find(x=>x.ref===policy.id)?.providerId===target.id;
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return {candidate,self,inherited,chain,bad,rejectMissing,saved,settled,history,clean};
}""", insurance_loss)
            assert len(insurance_succession)==10 and all(insurance_succession.values()),insurance_succession
        print("PASS Phase 8 open cargo insurer succession: 20/20")
        for refund, via_order in ((False, False), (True, False), (False, True), (True, True)):
            uninsured = page.evaluate("""async([refund,viaOrder])=>{
 S=newWorldGame({country:'JP',name:'Domestic freight without cover'});saveAuto=async()=>true;
 S.year=2001;S.month=1;S.monthCommitted=ym(2001,1)-1;applyWorldHistory(S);
 const root=company(S.playerId,S);VIEW_FIRM=root.id;ensureMAState(S);
 post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',S);
 const make=name=>{
  const firm=initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
  syncWorldIdentities(S);executeMADeal(S,root.id,firm.id,100,2.5);
  firm.auto=false;firm.delegate.mode='manual';firm.rnd.budgetBase=0;
  post(firm,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
  if(!firm.research.tree.done.includes('production-1'))firm.research.tree.done.push('production-1');
  return firm;
 };
 const seller=make('Original carrier'),buyer=make('Receiver'),first=make('First successor'),second=make('Second successor');
 const put=(firm,id,q,v)=>{post(firm,{materials:v},{cash:v},'検証用仕入','operating',S);firm.stock[id]={q,v};};
 for(const [id,q,v] of [['PRD-E16',1,1200],['PRD-E17',1,300],['PRD-R04',8,40],['PRD-R19',10,100]])put(seller,id,q,v);
 buyer.plants[0].siteId='JP-YOK';put(buyer,'PRD-E20',1,120);syncPlant(buyer);syncWorldIdentities(S);
 const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const idleRoute=phase8InfrastructureMoves(S,seller).some(m=>m.id===route.id&&m.directOrderAsset===true);
 const idleWarehouse=phase8InfrastructureMoves(S,buyer).some(m=>m.id===warehouse.id&&m.directOrderAsset===true);
 const machineRecipe=WORLD_SUPPLEMENTAL_BY_ID.get('PRD-E14');
 seller.research.tree.done=[...new Set([...seller.research.tree.done,...techPathOrder(machineRecipe.tech)])];
 put(seller,'PRD-E14',1,300);const machine=worldInstallConstructionMachine(S,seller.id,seller.plants[0].id);
 const unusedMachine=phase8InfrastructureMoves(S,seller).some(m=>m.id===machine.id&&m.constructionMachine===true);
 const close=async()=>{
  const m=S.monthCommitted;await runMonth();
  if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 };
 let cargo;
 if(viaOrder){
  const order=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:3,unitPrice:10,maxFreight:1000000});
  worldActOnDomesticOrder(S,seller.id,order.id,'approve');await close();worldResolveDomesticOrders(S,[]);
  cargo=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);
 }else{
  cargo=worldDispatchDomesticShipment(S,route.id,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,'PRD-R19',3,10);
 }
 if(cargo?.status!=='IN_TRANSIT')throw Error('Cargo did not dispatch');
 let pendingId=null,pendingSupported=false;
 const getCargo=s=>s.worldExpansion.domesticShipments.find(t=>t.id===cargo.id);
 const consignee=company(buyer.id,S);consignee.plants[0].paused=true;syncPlant(consignee);
 const deny=fn=>{try{fn();return false;}catch{return true;}};
 const noSelf=deny(()=>startGroupMerger(S,root.id,seller.id,buyer.id));
 const merge=async(from,to)=>{
  const plan=startGroupMerger(S,root.id,from.id,to.id);
  for(let i=0;i<plan.duration;i++){
   if(from.id===seller.id&&i===plan.duration-1){
    const f=company(buyer.id,S);f.plants[0].paused=false;syncPlant(f);
    const pending=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:1,unitPrice:10,maxFreight:1000000});
    if(!refund&&!viaOrder){
     const trial=structuredClone(S);
     const order=worldPlaceDomesticOrder(trial,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:1,
      unitPrice:10,maxFreight:1000000,orderDay:1,paymentDays:0,agreement:worldFreightTerms(2,1,2)});
     worldActOnDomesticOrder(trial,seller.id,order.id,'approve');worldResolveDomesticOrders(trial,[]);
     if(order.status!=='FILLED')throw Error('rolling dispatch '+order.result);
     processGroupMergers(trial,[]);
     const next=parsePayload(savePayload(trial)),w=next.worldExpansion;
     if(++next.month===13){next.month=1;next.year++;}
     worldRenewFreight(next,false,[]);
     const child=w.domesticOrders.find(o=>o.agreement?.previous===order.id);
     if(!child||child.sellerId!==first.id||child.buyerId!==buyer.id||child.agreement.months!==1||child.agreement.quality!==1||child.agreement.maxTransit!==2)
      throw Error('継続輸送の残期間を承継できません');
     worldValidateFreightAgreements(next,w.domesticOrders,w.domesticShipments);
     child.sellerId=seller.id;
     if(!deny(()=>worldValidateFreightAgreements(next,w.domesticOrders,w.domesticShipments)))throw Error('旧契約先への改変');
    }
    pendingId=pending.id;pendingSupported=phase8LogisticsOrderMoves(S,company(seller.id,S),company(first.id,S))?.some(m=>m.id===pendingId&&m.role==='seller');
    f.plants[0].paused=true;syncPlant(f);
   }
   await close();
  }
  const done=groupMergerPlans(S).find(p=>p.id===plan.id);
  if(done.status!=='completed')throw Error(done.issue);
  return done;
 };
 const a=await merge(seller,first);
 S=parsePayload(savePayload(S));
 const pending=S.worldExpansion.domesticOrders.find(o=>o.id===pendingId);
 const pendingMoved=pending?.status==='OPEN'&&a.succession.logisticsOrderMoves?.some(m=>m.id===pendingId&&m.role==='seller')&&phase8LogisticsOrderPartyAt(S,pending,'seller')===first.id;
 worldActOnDomesticOrder(S,first.id,pendingId,'reject');
 const b=await merge(first,second),current=getCargo(S),active=company(second.id,S);
 const moves=[a,b].every(p=>p.succession.cargoSellerMoves.some(m=>m.id===current.id&&m.policyId===null&&m.premium===0));
 const chain=current.sellerId===seller.id&&phase8CargoSellerAt(S,current,a.succession.sourceJournal)===seller.id
  &&phase8CargoSellerAt(S,current,b.succession.sourceJournal)===first.id&&phase8CargoSellerAt(S,current)===second.id;
 const balances=acc(active,'worldShipmentStock')===current.bookCost&&-acc(active,'worldCustomerAdvances')===current.prepaid
  &&[seller,first].every(f=>!acc(company(f.id,S),'worldShipmentStock')&&!acc(company(f.id,S),'worldCustomerAdvances'));
 const badChange=mutate=>{
  const bad=structuredClone(S),p=groupMergerPlans(bad).find(p=>p.id===b.id);mutate(p);
  return deny(()=>parsePayload(savePayload(bad)));
 };
 const guards=[p=>p.toId=seller.id,p=>p.succession.cargoSellerMoves.push({...p.succession.cargoSellerMoves[0]}),
  p=>p.succession.cargoSellerMoves[0].policyId='WIN-0'].every(badChange);
 S=parsePayload(savePayload(S));
 const restored=phase8CargoSellerAt(S,getCargo(S))===second.id&&S.worldExpansion.domesticRoutes[route.id].ownerCompanyId===second.id
  &&!check(S).length&&!consolidate(S).errors.length;
 if(refund)worldRefundDomesticShipment(S,cargo.id);
 else{const f=company(buyer.id,S);f.plants[0].paused=false;syncPlant(f);await close();}
 const final=getCargo(S),f=company(second.id,S);
 const settlement=final.status===(refund?'REFUNDED':'DELIVERED')&&!acc(f,'worldShipmentStock')&&!acc(f,'worldCustomerAdvances')
  &&!acc(company(buyer.id,S),'worldSupplierAdvances')&&f.journals.some(j=>j.id===final.accounting.terminal);
 const machineMoved=[a,b].every(p=>p.succession.infrastructureMoves?.some(m=>m.id===machine.id&&m.constructionMachine===true))
  &&S.worldExpansion.constructionMachines[machine.plantId].ownerCompanyId===second.id;
 return {noSelf,moves,chain,balances,guards,restored,settlement,idleRoute,idleWarehouse,unusedMachine,pendingSupported,pendingMoved,machineMoved,
  noInsurance:!(S.worldExpansion.cargoInsurance??[]).some(p=>p.shipmentId===cargo.id)&&!acc(f,'worldInsurancePrepaid'),
  clean:!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length};
}""", [refund, via_order])
            assert len(uninsured) == 15 and all(uninsured.values()), (refund, via_order, uninsured)
        print("PASS Phase 8 uninsured domestic freight and idle equipment and pending order succession: 60/60")
        for cargo_loss, cargo_ordered in ((False, False), (True, False), (False, True), (True, True)):
            cargo_seller_succession=page.evaluate("""async([loss,ordered])=>{S=newWorldGame({country:'JP',name:'Insured cargo seller succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const seller=add('Insured carrier'),buyer=add('Cargo receiver'),source=add('Original insurer'),target=add('Successor insurer');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,buyer,source,target])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,seller,buyer,source,target]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 buyer.plants[0].siteId='JP-YOK';syncPlant(buyer);syncWorldIdentities(S);
 for(const f of [seller,buyer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(seller,'PRD-E16',1,1200);put(seller,'PRD-E17',1,300);put(seller,'PRD-R04',8,40);put(seller,'PRD-R19',10,100);
 put(buyer,'PRD-E20',1,120);
 const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
 let cargo;
 if(ordered){
  const order=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:3,unitPrice:10,maxFreight:1000000});
  worldActOnDomesticOrder(S,seller.id,order.id,'approve');
  const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
  worldResolveDomesticOrders(S,[]);
  cargo=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);
  if(!cargo||cargo.status!=='IN_TRANSIT'||!cargo.accounting)throw Error('accepted order did not dispatch');
 }else cargo=worldDispatchDomesticShipment(S,route.id,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,'PRD-R19',3,10);
 const policy=worldBuyCargoInsurance(S,seller.id,source.id,cargo.id,20,3),snapshot=JSON.stringify(policy);
 const receivingFirm=company(buyer.id,S);receivingFirm.plants[0].paused=true;syncPlant(receivingFirm);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8CargoSellerMoves(S,company(seller.id,S),company(target.id,S))?.some(m=>m.id===cargo.id&&m.policyId===policy.id&&m.bookCost===cargo.bookCost&&m.prepaid===cargo.prepaid&&m.premium===3);
 const self=phase8CargoSellerMoves(S,company(seller.id,S),company(buyer.id,S))===null&&phase8CargoSellerMoves(S,company(seller.id,S),company(source.id,S))===null&&reject(()=>startGroupMerger(S,root.id,seller.id,buyer.id))&&reject(()=>startGroupMerger(S,root.id,seller.id,source.id));
 const plan=startGroupMerger(S,root.id,seller.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.cargoInsurance.find(x=>x.id===policy.id),shipment=S.worldExpansion.domesticShipments.find(x=>x.id===cargo.id),a=company(seller.id,S),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&shipment.sellerId===seller.id&&S.worldExpansion.domesticRoutes[route.id].ownerCompanyId===target.id&&b.plants.some(p=>p.id===shipment.sellerPlantId);
 const balance=acc(a,'worldShipmentStock')===0&&acc(a,'worldCustomerAdvances')===0&&acc(a,'worldInsurancePrepaid')===0&&acc(b,'worldShipmentStock')===cargo.bookCost&&-acc(b,'worldCustomerAdvances')===cargo.prepaid&&acc(b,'worldInsurancePrepaid')===3;
 const chain=phase8InsuranceClientAt(S,row,row.journal)===seller.id&&phase8InsuranceClientAt(S,row)===target.id&&phase8CargoSellerAt(S,shipment)===target.id;
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.cargoSellerMoves[0].prepaid++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(p=>p.id===plan.id).succession.cargoSellerMoves;
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const insurer2=add('Second insurer');syncWorldIdentities(S);executeMADeal(S,root.id,insurer2.id,100,2.5);insurer2.auto=false;insurer2.delegate.mode='manual';insurer2.rnd.budgetBase=0;
 const sourceCurrent=company(source.id,S),targetCurrent=company(target.id,S);
 const insurerCandidate=phase8InsuranceMoves(S,sourceCurrent,insurer2)?.some(m=>m.id===policy.id)&&phase8InsuranceMoves(S,sourceCurrent,targetCurrent)===null;
 const insurerPlan=startGroupMerger(S,root.id,source.id,insurer2.id);
 for(let n=0;n<insurerPlan.duration;n++)await close();
 const insurerDone=groupMergerPlans(S).find(p=>p.id===insurerPlan.id);if(insurerDone.status!=='completed')throw Error(insurerDone.issue);
 const both=phase8InsuranceClientAt(S,row)===target.id&&phase8InsuranceProviderAt(S,row)===insurer2.id&&acc(company(insurer2.id,S),'worldInsuranceReserve')===20&&-acc(company(insurer2.id,S),'worldInsuranceUnearned')===3;
 S=parsePayload(savePayload(S));
 const receiver=company(buyer.id,S),successor=company(target.id,S),cashBefore=acc(successor,'cash'),buyerCash=acc(receiver,'cash');
 if(loss){worldRefundDomesticShipment(S,cargo.id)}else{receiver.plants[0].paused=false;syncPlant(receiver);await close();}
 const final=S.worldExpansion.cargoInsurance.find(x=>x.id===policy.id),f=company(target.id,S),sh=S.worldExpansion.domesticShipments.find(x=>x.id===cargo.id);
 const settled=final.closedAt!==null&&final.payout===(loss?20:0)&&acc(f,'worldShipmentStock')===0&&acc(f,'worldCustomerAdvances')===0&&acc(f,'worldInsurancePrepaid')===0&&acc(company(buyer.id,S),'worldSupplierAdvances')===0&&sh.status===(loss?'REFUNDED':'DELIVERED');
 const cash=loss?acc(f,'cash')===cashBefore-cargo.prepaid+20&&acc(company(buyer.id,S),'cash')===buyerCash+cargo.prepaid:company(buyer.id,S).stock['PRD-R19'].q===3;
 const history=final.clientId===seller.id&&phase8InsuranceClientAt(S,final,final.closeJournal)===target.id&&worldServiceActivity(S,'PRD-S07').find(x=>x.ref===policy.id)?.customerId===target.id&&f.journals.some(j=>j.id===sh.accounting.terminal)&&f.journals.some(j=>j.id===final.closeJournal);
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const insurerSettled=acc(company(insurer2.id,S),'worldInsuranceReserve')===0&&acc(company(insurer2.id,S),'worldInsuranceUnearned')===0&&phase8InsuranceProviderAt(S,final,final.closeJournal)===insurer2.id&&final.providerId===source.id;
 const saleBuyer=add('Route purchaser');syncWorldIdentities(S);executeMADeal(S,root.id,saleBuyer.id,100,2.5);post(saleBuyer,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);
 if(!saleBuyer.research.tree.done.includes('production-1'))saleBuyer.research.tree.done.push('production-1');
 worldTransferDomesticAsset(S,{kind:'route',assetId:route.id,fromCompanyId:target.id,toCompanyId:saleBuyer.id,toPlantId:saleBuyer.plants[0].id});
 const sold=S.worldExpansion.domesticRoutes[route.id].ownerCompanyId===saleBuyer.id&&worldDomesticAssetOwnerAt(S.worldExpansion.domesticRoutes[route.id],S.worldExpansion.domesticAssetTransfers,sh.id,S)===seller.id&&phase8CargoSellerAt(S,sh,sh.accounting.terminal)===target.id;
 const soldClean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return {candidate,self,inherited,balance,chain,bad,rejectMissing,saved,settled,cash,history,clean,insurerCandidate,both,insurerSettled,sold,soldClean};
}""", [cargo_loss, cargo_ordered])
            assert len(cargo_seller_succession)==17 and all(cargo_seller_succession.values()),cargo_seller_succession
        print("PASS Phase 8 insured cargo seller succession: 68/68")
        for buyer_loss in (False, True):
            for buyer_ordered in (False, True):
                for buyer_insured in (False, True):
                    cargo_buyer_succession=page.evaluate("""async([loss,ordered,insured])=>{S=newWorldGame({country:'JP',name:'Domestic cargo buyer succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const seller=add('Insured carrier'),buyer=add('Cargo receiver'),source=add('Original insurer'),target=add('Successor insurer');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,buyer,source,target])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,seller,buyer,source,target]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 buyer.plants[0].siteId='JP-YOK';syncPlant(buyer);syncWorldIdentities(S);
 for(const f of [seller,buyer])if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(seller,'PRD-E16',1,1200);put(seller,'PRD-E17',1,300);put(seller,'PRD-R04',8,40);put(seller,'PRD-R19',10,100);
 put(buyer,'PRD-E20',1,120);
 const route=worldRegisterDomesticRoute(S,seller.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=worldInstallDomesticWarehouse(S,buyer.id,buyer.plants[0].id,'JP-YOKOHAMA-SHINKO');
 let cargo;
 if(ordered){
  const order=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:3,unitPrice:10,maxFreight:1000000});
  worldActOnDomesticOrder(S,seller.id,order.id,'approve');
  const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
  worldResolveDomesticOrders(S,[]);
  cargo=S.worldExpansion.domesticShipments.find(t=>t.orderId===order.id);
  if(!cargo||cargo.status!=='IN_TRANSIT'||!cargo.accounting)throw Error('accepted order did not dispatch');
 }else cargo=worldDispatchDomesticShipment(S,route.id,seller.id,seller.plants[0].id,buyer.id,buyer.plants[0].id,'PRD-R19',3,10);
 const policy=insured?worldBuyCargoInsurance(S,seller.id,source.id,cargo.id,20,3):null;
 const snapshot=JSON.stringify(cargo);
 const receivingFirm=company(buyer.id,S);receivingFirm.plants[0].paused=true;syncPlant(receivingFirm);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const from=company(buyer.id,S),to=company(target.id,S),currentSeller=company(seller.id,S);
 const candidate=phase8CargoBuyerMoves(S,from,to)?.some(m=>m.id===cargo.id&&m.warehouseId===warehouse.id&&m.prepaid===cargo.prepaid&&m.quantity===cargo.quantity);
 const self=phase8CargoBuyerMoves(S,from,currentSeller)===null&&reject(()=>startGroupMerger(S,root.id,buyer.id,seller.id));
 const plan=startGroupMerger(S,root.id,buyer.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 let pendingId=null;
 for(let n=0;n<plan.duration;n++){
  if(n===plan.duration-1){
   const f=company(buyer.id,S);f.plants[0].paused=false;syncPlant(f);
   pendingId=worldPlaceDomesticOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:1,unitPrice:10,maxFreight:1000000}).id;
   f.plants[0].paused=true;syncPlant(f);
  }
  await close();
 }
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const pending=S.worldExpansion.domesticOrders.find(o=>o.id===pendingId);
 const pendingMoved=pending.status==='OPEN'&&done.succession.logisticsOrderMoves?.some(m=>m.id===pending.id&&m.role==='buyer')&&phase8LogisticsOrderPartyAt(S,pending,'buyer')===target.id;
 worldActOnDomesticOrder(S,target.id,pendingId,'cancel');
 const sh=S.worldExpansion.domesticShipments.find(t=>t.id===cargo.id),a=company(buyer.id,S),b=company(target.id,S),depot=S.worldExpansion.domesticWarehouses[warehouse.id];
 const inherited=sh.buyerId===buyer.id&&depot.ownerCompanyId===target.id&&b.plants.some(p=>p.id===sh.buyerPlantId)&&worldDomesticWarehouseReservations(S.worldExpansion,warehouse.id)===cargo.quantity;
 const balance=acc(a,'worldSupplierAdvances')===0&&acc(b,'worldSupplierAdvances')===cargo.prepaid&&acc(company(seller.id,S),'worldShipmentStock')===cargo.bookCost;
 const chain=phase8CargoBuyerAt(S,sh,sh.accounting.dispatch)===buyer.id&&phase8CargoBuyerAt(S,sh)===target.id;
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.cargoBuyerMoves[0].quantity++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(p=>p.id===plan.id).succession.cargoBuyerMoves;
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const receiver2=add('Second receiver');syncWorldIdentities(S);executeMADeal(S,root.id,receiver2.id,100,2.5);receiver2.auto=false;receiver2.delegate.mode='manual';receiver2.rnd.budgetBase=0;
 const receiverPlan=startGroupMerger(S,root.id,target.id,receiver2.id);
 for(let n=0;n<receiverPlan.duration;n++)await close();
 const receiverDone=groupMergerPlans(S).find(p=>p.id===receiverPlan.id);if(receiverDone.status!=='completed')throw Error(receiverDone.issue);
 const secondChain=phase8CargoBuyerAt(S,sh,done.succession.targetJournal+1)===target.id&&phase8CargoBuyerAt(S,sh)===receiver2.id;
 const secondBalance=acc(company(target.id,S),'worldSupplierAdvances')===0&&acc(company(receiver2.id,S),'worldSupplierAdvances')===cargo.prepaid&&S.worldExpansion.domesticWarehouses[warehouse.id].ownerCompanyId===receiver2.id;
 let senderId=seller.id;
 if(insured){
  const sender2=add('Second sender');syncWorldIdentities(S);executeMADeal(S,root.id,sender2.id,100,2.5);sender2.auto=false;sender2.delegate.mode='manual';sender2.rnd.budgetBase=0;
  const senderPlan=startGroupMerger(S,root.id,seller.id,sender2.id);
  for(let n=0;n<senderPlan.duration;n++)await close();
  const senderDone=groupMergerPlans(S).find(p=>p.id===senderPlan.id);if(senderDone.status!=='completed')throw Error(senderDone.issue);
  senderId=sender2.id;
 }
 const current=S.worldExpansion.domesticShipments.find(t=>t.id===cargo.id);
 const parties=phase8CargoBuyerAt(S,current)===receiver2.id&&phase8CargoSellerAt(S,current)===senderId;
 const receiver=company(receiver2.id,S),buyerCash=acc(receiver,'cash');
 if(loss){worldRefundDomesticShipment(S,cargo.id)}else{const p=receiver.plants.find(p=>p.id===current.buyerPlantId);p.paused=false;syncPlant(receiver);await close();}
 const final=S.worldExpansion.domesticShipments.find(t=>t.id===cargo.id),f=company(receiver2.id,S);
 const settled=acc(f,'worldSupplierAdvances')===0&&acc(company(senderId,S),'worldShipmentStock')===0&&acc(company(senderId,S),'worldCustomerAdvances')===0&&final.status===(loss?'REFUNDED':'DELIVERED')&&worldDomesticWarehouseReservations(S.worldExpansion,warehouse.id)===0;
 const cash=loss?acc(f,'cash')===buyerCash+cargo.prepaid:f.stock['PRD-R19'].q===cargo.quantity;
 const history=final.buyerId===buyer.id&&phase8CargoBuyerAt(S,final,final.accounting.terminal)===receiver2.id&&f.journals.some(j=>j.id===final.accounting.terminal+(loss?1:2))&&(loss||worldServiceActivity(S,'PRD-S03').find(x=>x.ref===cargo.id)?.customerId===receiver2.id);
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const depotPurchaser=add('Warehouse purchaser');syncWorldIdentities(S);executeMADeal(S,root.id,depotPurchaser.id,100,2.5);post(depotPurchaser,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);
 depotPurchaser.plants[0].siteId='JP-YOK';syncPlant(depotPurchaser);syncWorldIdentities(S);
 if(!depotPurchaser.research.tree.done.includes('production-1'))depotPurchaser.research.tree.done.push('production-1');
 worldTransferDomesticAsset(S,{kind:'warehouse',assetId:warehouse.id,fromCompanyId:receiver2.id,toCompanyId:depotPurchaser.id,toPlantId:depotPurchaser.plants[0].id});
 const depotSold=S.worldExpansion.domesticWarehouses[warehouse.id].ownerCompanyId===depotPurchaser.id&&worldDomesticAssetOwnerAt(S.worldExpansion.domesticWarehouses[warehouse.id],S.worldExpansion.domesticAssetTransfers,final.id,S)===buyer.id&&phase8CargoBuyerAt(S,final,final.accounting.terminal)===receiver2.id;
 const soldClean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return {pendingMoved,candidate,self,inherited,balance,chain,bad,rejectMissing,saved,parties,settled,cash,history,clean,secondChain,secondBalance,depotSold,soldClean};
}""", [buyer_loss, buyer_ordered, buyer_insured])
                    assert len(cargo_buyer_succession)==18 and all(cargo_buyer_succession.values()),cargo_buyer_succession
        print("PASS Phase 8 domestic cargo buyer and open order succession: 144/144")
        for medical_cancel in (False, True):
            medical_succession=page.evaluate("""async(cancel)=>{S=newWorldGame({country:'JP',name:'Medical client succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Patient firm'),target=add('Successor'),provider=add('Clinic');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [source,target,provider])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,target,provider]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;f.staff.sales=5;f.staffTarget.sales=5;}
 for(const tech of ['production-1','energy-1'])if(!provider.research.tree.done.includes(tech))provider.research.tree.done.push(tech);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(provider,'PRD-E27',1,1500);put(provider,'PRD-E04',1,300);put(provider,'PRD-R04',10,900);
 worldInstallGenerator(S,provider.id,provider.plants[0].id);
 const clinic=worldInstallMedicalClinic(S,provider.id,provider.plants[0].id,2);
 worldGeneratePower(S,provider.id,clinic.plantId,1);
 const request=worldRequestMedicalService(S,source.id,clinic.id,source.plants[0].id,3);
 const first=worldPerformMedicalService(S,provider.id,request.id,1),snapshot=JSON.stringify(request);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8MedicalClientMoves(S,source,target)?.some(m=>m.id===request.id&&m.remaining===2);
 const self=reject(()=>startGroupMerger(S,root.id,source.id,provider.id));
 const guard=reject(()=>startGroupMerger(S,root.id,provider.id,source.id));
 const plan=startGroupMerger(S,root.id,source.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.medicalRequests.find(r=>r.id===request.id),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&done.succession.medicalClientMoves[0].remaining===2&&b.plants.some(p=>p.id===row.plantId);
 const chain=phase8MedicalClientAt(S,row,first.journal)===source.id&&phase8MedicalClientAt(S,row)===target.id;
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.medicalClientMoves[0].remaining++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(p=>p.id===plan.id).succession.medicalClientMoves;
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const client=company(target.id,S),pre=acc(client,'cash'),p=company(provider.id,S);
 const oldDenied=reject(()=>worldCancelMedicalRequest(S,source.id,request.id));
 if(cancel)worldCancelMedicalRequest(S,target.id,request.id);
 else {put(p,'PRD-R04',1,90);worldGeneratePower(S,p.id,clinic.plantId,1);worldPerformMedicalService(S,p.id,request.id,2);}
 const final=S.worldExpansion.medicalRequests.find(r=>r.id===request.id);
 const activity=worldServiceActivity(S,'PRD-S08'),old=activity.find(t=>t.ref===first.id);
 const settled=cancel?final.status==='CANCELLED'&&final.cancelledBy===target.id&&acc(client,'cash')===pre&&activity.length===1:final.status==='COMPLETE'&&final.performedQuantity===3&&acc(client,'cash')===pre-2*final.unitFee&&activity.some(t=>t.customerId===target.id&&t.quantity===2);
 const history=final.clientId===source.id&&old?.customerId===source.id&&old.quantity===1;
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return {candidate,self,guard,inherited,chain,bad,rejectMissing,saved,oldDenied,settled,history,clean};
}""", medical_cancel)
            assert len(medical_succession)==12 and all(medical_succession.values()),medical_succession
        print("PASS Phase 8 partial medical request client succession: 24/24")
        for medical_provider_cancel in (False, True):
            medical_provider_succession=page.evaluate("""async(cancel)=>{S=newWorldGame({country:'JP',name:'Medical provider succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Patient firm'),target=add('Successor'),provider=add('Clinic');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [source,target,provider])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,target,provider]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;f.staff.sales=5;f.staffTarget.sales=5;}
 for(const tech of ['production-1','energy-1'])if(!provider.research.tree.done.includes(tech))provider.research.tree.done.push(tech);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(provider,'PRD-E27',1,1500);put(provider,'PRD-E04',1,300);put(provider,'PRD-R04',10,900);
 worldInstallGenerator(S,provider.id,provider.plants[0].id);
 const clinic=worldInstallMedicalClinic(S,provider.id,provider.plants[0].id,2);
 worldGeneratePower(S,provider.id,clinic.plantId,1);
 const request=worldRequestMedicalService(S,source.id,clinic.id,source.plants[0].id,3);
 const first=worldPerformMedicalService(S,provider.id,request.id,1),snapshot=JSON.stringify(request);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8InfrastructureMoves(S,provider).some(m=>m.id===clinic.id&&m.directMedical===true);
 const self=reject(()=>startGroupMerger(S,root.id,provider.id,source.id));
 const plan=startGroupMerger(S,root.id,provider.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.medicalRequests.find(r=>r.id===request.id),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&done.succession.infrastructureMoves.some(m=>m.id===clinic.id&&m.directMedical===true)&&b.plants.some(p=>p.id===clinic.plantId)&&S.worldExpansion.medicalClinics[clinic.id].ownerCompanyId===target.id;
 const chain=phase8MedicalProviderAt(S,row,first.journal)===provider.id&&phase8MedicalProviderAt(S,row)===target.id;
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.infrastructureMoves.find(m=>m.id===clinic.id).gross++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);const plan2=groupMergerPlans(missing).find(p=>p.id===plan.id);plan2.succession.infrastructureMoves=plan2.succession.infrastructureMoves.filter(m=>m.id!==clinic.id);
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const client=company(source.id,S),pre=acc(client,'cash'),p=company(target.id,S);
 const oldDenied=reject(()=>worldPerformMedicalService(S,provider.id,request.id,1));
 if(cancel)worldCancelMedicalRequest(S,source.id,request.id);
 else {put(p,'PRD-R04',1,90);worldGeneratePower(S,p.id,clinic.plantId,1);worldPerformMedicalService(S,p.id,request.id,2);}
 const final=S.worldExpansion.medicalRequests.find(r=>r.id===request.id);
 const activity=worldServiceActivity(S,'PRD-S08'),old=activity.find(t=>t.ref===first.id);
 const settled=cancel?final.status==='CANCELLED'&&final.cancelledBy===source.id&&acc(client,'cash')===pre&&activity.length===1:final.status==='COMPLETE'&&final.performedQuantity===3&&acc(client,'cash')===pre-2*final.unitFee&&activity.some(t=>t.providerId===target.id&&t.quantity===2);
 const history=final.providerId===provider.id&&old?.providerId===provider.id&&old.quantity===1;
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const next=add('Second successor');syncWorldIdentities(S);executeMADeal(S,root.id,next.id,100,2.5);next.auto=false;next.delegate.mode='manual';next.rnd.budgetBase=0;
 if(cancel)worldRetireDomesticAsset(S,target.id,'medical',clinic.id);
 const candidate2=phase8InfrastructureMoves(S,company(target.id,S)).find(m=>m.id===clinic.id);
 const plan2nd=startGroupMerger(S,root.id,target.id,next.id);
 for(let n=0;n<plan2nd.duration;n++)await close();
 const done2=groupMergerPlans(S).find(p=>p.id===plan2nd.id);if(done2.status!=='completed')throw Error(done2.issue);
 const latest=S.worldExpansion.medicalClinics[clinic.id],move=done2.succession.infrastructureMoves.find(m=>m.id===clinic.id);
 const second=latest.ownerCompanyId===next.id&&phase8MedicalProviderAt(S,final,first.journal)===provider.id&&phase8MedicalProviderAt(S,final)===next.id;
 const basis=cancel?candidate2.gross===0&&candidate2.dep===0&&move.gross===0&&move.dep===0&&Number.isSafeInteger(move.retirementJournal):move.gross===latest.assetValue;
 const restored=!!parsePayload(savePayload(S))&&!check(S).length&&!consolidate(S).errors.length;
 return {candidate,self,inherited,chain,bad,rejectMissing,saved,oldDenied,settled,history,clean,second,basis,restored};
}""", medical_provider_cancel)
            assert len(medical_provider_succession)==14 and all(medical_provider_succession.values()),medical_provider_succession
        print("PASS Phase 8 medical provider succession: 28/28")
        storage_provider_succession=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Storage succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Depositor'),target=add('Successor'),provider=add('Warehouse');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [source,target,provider])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,target,provider]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [source,provider]){f.plants[0].siteId='JP-YOK';if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');syncPlant(f);}
 syncWorldIdentities(S);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(provider,'PRD-E20',1,120);put(source,'PRD-R19',10,100);
 const depot=worldInstallDomesticWarehouse(S,provider.id,provider.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const t=worldStartStorageService(S,source.id,source.plants[0].id,depot.id,'PRD-R19',5,12,12),snapshot=JSON.stringify(t);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8StorageProviderMoves(S,provider,target)?.some(m=>m.id===t.id&&m.warehouseId===depot.id);
 const self=reject(()=>startGroupMerger(S,root.id,source.id,provider.id));
 const guard=reject(()=>startGroupMerger(S,root.id,provider.id,source.id));
 const plan=startGroupMerger(S,root.id,provider.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.storageServices.find(x=>x.id===t.id),a=company(provider.id,S),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&acc(company(source.id,S),'worldStoredStock')===t.cost&&acc(b,'worldStoredStock')===0&&done.succession.storageProviderMoves[0].id===t.id&&S.worldExpansion.domesticWarehouses[depot.id].ownerCompanyId===target.id;
 const chain=phase8StorageProviderAt(S,row,row.journal)===provider.id&&phase8StorageProviderAt(S,row)===target.id;
 const cap=worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===5;
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.storageProviderMoves[0].warehouseId='DW-invalid';
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(p=>p.id===plan.id).succession.storageProviderMoves;
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 const duplicate=structuredClone(S),dup=groupMergerPlans(duplicate).find(p=>p.id===plan.id);dup.succession.storageProviderMoves.push({...dup.succession.storageProviderMoves[0]});
 const rejectDuplicate=reject(()=>parsePayload(savePayload(duplicate)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const due=row.dueAt;while(ym(S.year,S.month)<=due)await close();
 const final=S.worldExpansion.storageServices.find(x=>x.id===t.id),f=company(target.id,S);
 const settled=final.closedAt===due&&f.journals.some(j=>j.id===final.closeJournal+2&&journalAccountFlow(j,'serviceRevenue')===-t.quantity*t.months*t.unitFee)&&acc(company(source.id,S),'worldStoredStock')===0;
 const history=final.providerId===provider.id&&phase8StorageProviderAt(S,final,final.closeJournal)===target.id&&worldServiceActivity(S,'PRD-S04').find(x=>x.ref===t.id)?.providerId===target.id;
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length&&worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===0;
 return {candidate,self,guard,inherited,chain,cap,bad,rejectMissing,rejectDuplicate,saved,settled,history,clean};
}""")
        assert len(storage_provider_succession)==13 and all(storage_provider_succession.values()),storage_provider_succession
        print("PASS Phase 8 open storage provider succession: 13/13")
        storage_succession=page.evaluate("""async()=>{S=newWorldGame({country:'JP',name:'Storage succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Depositor'),target=add('Successor'),provider=add('Warehouse');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [source,target,provider])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,target,provider]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;}
 for(const f of [source,provider]){f.plants[0].siteId='JP-YOK';if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');syncPlant(f);}
 syncWorldIdentities(S);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(provider,'PRD-E20',1,120);put(source,'PRD-R19',10,100);
 const depot=worldInstallDomesticWarehouse(S,provider.id,provider.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const t=worldStartStorageService(S,source.id,source.plants[0].id,depot.id,'PRD-R19',5,12,12),snapshot=JSON.stringify(t);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8StorageMoves(S,source,target)?.some(m=>m.id===t.id&&m.cost===t.cost);
 const self=reject(()=>startGroupMerger(S,root.id,source.id,provider.id));
 const guard=reject(()=>startGroupMerger(S,root.id,provider.id,source.id));
 const plan=startGroupMerger(S,root.id,source.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.storageServices.find(x=>x.id===t.id),a=company(source.id,S),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&acc(a,'worldStoredStock')===0&&acc(b,'worldStoredStock')===t.cost&&done.succession.storageMoves[0].id===t.id;
 const chain=phase8StorageClientAt(S,row,row.journal)===source.id&&phase8StorageClientAt(S,row)===target.id;
 const cap=worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===5;
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.storageMoves[0].cost++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(p=>p.id===plan.id).succession.storageMoves;
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 const duplicate=structuredClone(S),dup=groupMergerPlans(duplicate).find(p=>p.id===plan.id);dup.succession.storageMoves.push({...dup.succession.storageMoves[0]});
 const rejectDuplicate=reject(()=>parsePayload(savePayload(duplicate)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const due=row.dueAt;while(ym(S.year,S.month)<=due)await close();
 const final=S.worldExpansion.storageServices.find(x=>x.id===t.id),f=company(target.id,S);
 const settled=final.closedAt===due&&f.journals.some(j=>j.id===final.closeJournal&&journalAccountFlow(j,'worldStoredStock')===-t.cost)&&acc(f,'worldStoredStock')===0;
 const history=final.clientId===source.id&&phase8StorageClientAt(S,final,final.closeJournal)===target.id&&worldServiceActivity(S,'PRD-S04').find(x=>x.ref===t.id)?.customerId===target.id;
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length&&worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===0;
 return {candidate,self,guard,inherited,chain,cap,bad,rejectMissing,rejectDuplicate,saved,settled,history,clean};
}""")
        assert len(storage_succession)==13 and all(storage_succession.values()),storage_succession
        print("PASS Phase 8 open storage customer succession: 13/13")
        bank_succession=page.evaluate("""async()=>{const s=newWorldGame({country:'JP',name:'Bank loan succession'}),root=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Parent',country:'JP',industry:'service',seedBase:2000000,publicOwnership:true});
 const target=initFirm(s,{name:'Minority debtor',country:'JP',industry:'service',seedBase:450000,publicOwnership:true});
 const bank=initFirm(s,{name:'Independent creditor',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);ensureMAState(s);
 post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,buyer.id,100,2.5);
 for(const f of [buyer,bank])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,target.id,70,2.5);
 const loan=phase7IssueBankLoan(s,bank.id,target.id,360000,12),id=loan.id;
 const restricted=phase7RestrictedCash(s,target),buyerRestricted=phase7RestrictedCash(s,buyer),safe=phase8MergerSettlementSafe(s,buyer,target);
 const mixed=structuredClone(s),debtor=company(target.id,mixed),origin=ym(mixed.year,mixed.month);
 const own=phase7IssueBankLoan(mixed,bank.id,buyer.id,180000,24);
 const externalJournal=mixed.seq;
 post(debtor,{cash:720000},{debt:720000},'銀行借入','financing',mixed);
 const external={id:'L'+mixed.seq++,outstanding:720000,rate:.03,due:origin+36,repayment:phase7LoanSchedule(720000,origin,36)};
 debtor.loans.push(external);
 const receipt={id:external.id,borrowerId:target.id,principal:720000,month:origin,due:external.due,journal:externalJournal,repaymentMode:'fixedPrincipal'};
 (mixed.worldExpansion.externalLoanReceipts??=[]).push(receipt);
 const mixedPlan=startGroupMerger(mixed,buyer.id,target.id,buyer.id);
 const plan=startGroupMerger(s,buyer.id,target.id,buyer.id);
 const advance=st=>{const m=ym(st.year,st.month)+1;st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);syncWorldIdentities(st);};
 const finance=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}financeMonthly(st,[])};
 for(let n=0;n<mixedPlan.duration;n++){advance(mixed);processGroupMergers(mixed,[]);}
 const next=parsePayload(savePayload(mixed)),successor=company(buyer.id,next);
 const mixedDebt=[own.id,external.id,id].every(k=>successor.loans.some(l=>l.id===k))&&
   phase8ExternalBorrowerAt(next,receipt)===buyer.id&&phase8ExternalBorrowerAt(next,receipt,externalJournal)===target.id;
 advance(next);finance(next);
 const paidExternal=successor.loans.find(l=>l.id===external.id)?.outstanding<720000&&!check(parsePayload(savePayload(next))).length;
 advance(s);finance(s);const oldPay=loan.payments.length,remaining=loan.remaining,terms=JSON.stringify(target.loans[0].repayment);
 const pre=phase7RestrictedCash(s,target),preBuyer=phase7RestrictedCash(s,buyer);
 for(let n=0;n<plan.duration;n++){advance(s);processGroupMergers(s,[]);}
 const done=groupMergerPlans(s).find(p=>p.id===plan.id),b=company(buyer.id,s),t=company(target.id,s),r=s.worldExpansion.bankLoans.find(x=>x.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const inherited=b.loans.find(x=>x.id===id),original=r.borrowerId===t.id&&r.payments.length===oldPay;
 const debt=acc(b,'debt')===-remaining&&!acc(t,'debt')&&!t.loans.length&&inherited.outstanding===remaining&&JSON.stringify(inherited.repayment)===terms;
 const funding=phase7RestrictedCash(s,b)===preBuyer+pre&&phase7RestrictedCash(s,t)===0;
 const restored=parsePayload(savePayload(s));advance(restored);finance(restored);
 const rr=restored.worldExpansion.bankLoans.find(x=>x.id===id),rb=company(b.id,restored),credit=company(bank.id,restored);
 const payment=rr.remaining<remaining&&rr.payments.length>oldPay&&rr.payments.slice(oldPay).every(p=>rb.journals.some(j=>j.id===p.borrowerJournal))&&acc(credit,'loanrec')===rr.remaining;
 const saved=!check(restored).length&&!check(parsePayload(savePayload(restored))).length;
 S=structuredClone(restored);advance(S);VIEW_FIRM=S.playerId;saveAuto=async()=>true;
 const prev=S.monthCommitted;await runMonth();
 const monthly=S.monthCommitted===prev+1&&!LAST_MONTH_DIAGNOSTIC;
 const monthlyRecord=S.worldExpansion.bankLoans.find(x=>x.id===id),monthlyBalance=monthlyRecord.remaining<rr.remaining&&acc(company(bank.id,S),'loanrec')===monthlyRecord.remaining&&!check(S).length;
 const monthlySave=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const rejects=mut=>{const x=structuredClone(restored);mut(x,groupMergerPlans(x).find(p=>p.id===plan.id));try{parsePayload(savePayload(x));return false}catch(e){return true}};
 return {mixedDebt,paidExternal,monthly,monthlyBalance,monthlySave,safe,restricted:restricted===360000&&buyerRestricted===0,original,debt,funding,payment,saved,duplicate:rejects((x,p)=>p.succession.loanMoves.push({...p.succession.loanMoves[0]})),wrongPrincipal:rejects((x,p)=>p.succession.loanMoves[0].principal++),missing:rejects((x,p)=>delete p.succession),wrongFunding:rejects((x,p)=>p.succession.restricted++),wrongJournal:rejects((x,p)=>company(p.toId,x).journals.find(j=>j.id===p.succession.targetJournal).mergerRestrictedCash++)};
}""")
        assert len(bank_succession)==17 and all(bank_succession.values()),bank_succession
        print("PASS Phase 8 mixed bank borrower succession: 17/17")

        lender_succession=page.evaluate("""async()=>{const s=newWorldGame({country:'JP',name:'Bank lender succession'}),root=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Parent bank',country:'JP',industry:'service',seedBase:2000000,publicOwnership:true});
 const bank=initFirm(s,{name:'Subsidiary lender',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);ensureMAState(s);
 post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,buyer.id,100,2.5);
 for(const f of [buyer,bank])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,bank.id,70,2.5);
 const loan=phase7IssueBankLoan(s,bank.id,root.id,360000,12),id=loan.id;
 const plan=startGroupMerger(s,buyer.id,bank.id,buyer.id);
 const advance=st=>{const m=ym(st.year,st.month)+1;st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);syncWorldIdentities(st);};
 const finance=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}financeMonthly(st,[])};
 advance(s);finance(s);const oldPay=loan.payments.length,remaining=loan.remaining,tax=-acc(company(bank.id,s),'taxDue');
 for(let n=0;n<plan.duration;n++){advance(s);processGroupMergers(s,[]);}
 const done=groupMergerPlans(s).find(p=>p.id===plan.id),b=company(buyer.id,s),t=company(bank.id,s),r=s.worldExpansion.bankLoans.find(x=>x.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const active=company(root.id,s).loans.find(l=>l.id===id);
 const original=r.bankId===t.id&&r.payments.length===oldPay&&phase8LoanLenderAt(s,r,r.fromJournal)===t.id;
 const claims=acc(b,'loanrec')===remaining&&!acc(t,'loanrec')&&active.parent===b.id&&active.outstanding===remaining&&phase8LoanLenderAt(s,r)===b.id;
 const taxMoved=tax>0&&acc(t,'taxDue')===0&&b.payables.some(p=>p.account==='taxDue'&&p.amount===tax)&&-acc(b,'taxDue')>=tax;
 const restored=parsePayload(savePayload(s));advance(restored);finance(restored);
 const rr=restored.worldExpansion.bankLoans.find(x=>x.id===id),rb=company(b.id,restored);
 const payment=rr.remaining<remaining&&rr.payments.length>oldPay&&rr.payments.slice(oldPay).every(p=>rb.journals.some(j=>j.id===p.bankJournal))&&acc(rb,'loanrec')===rr.remaining;
 const saved=!check(restored).length&&!check(parsePayload(savePayload(restored))).length&&!consolidate(restored).errors.length;
 const rejects=mut=>{const x=structuredClone(restored);mut(x,groupMergerPlans(x).find(p=>p.id===plan.id));try{parsePayload(savePayload(x));return false}catch(e){return true}};
 return {original,claims,taxMoved,payment,saved,duplicate:rejects((x,p)=>p.succession.lenderMoves.push({...p.succession.lenderMoves[0]})),wrongPrincipal:rejects((x,p)=>p.succession.lenderMoves[0].principal++),missing:rejects((x,p)=>delete p.succession.lenderMoves),wrongLender:rejects((x,p)=>company(root.id,x).loans.find(l=>l.id===id).parent=p.fromId)};
}""")
        assert len(lender_succession)==9 and all(lender_succession.values()),lender_succession
        print("PASS Phase 8 ordinary bank lender succession: 9/9")

        lender_allowance=page.evaluate("""async()=>{const s=newWorldGame({country:'JP',name:'Bank lender succession'}),root=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Parent bank',country:'JP',industry:'service',seedBase:2000000,publicOwnership:true});
 const bank=initFirm(s,{name:'Subsidiary lender',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);ensureMAState(s);
 post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,buyer.id,100,2.5);
 for(const f of [buyer,bank])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,bank.id,70,2.5);
 const loan=phase7IssueBankLoan(s,bank.id,root.id,360000,12),id=loan.id;
 const plan=startGroupMerger(s,buyer.id,bank.id,buyer.id);
 const advance=st=>{const m=ym(st.year,st.month)+1;st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);syncWorldIdentities(st);};
 const finance=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}financeMonthly(st,[])};
 advance(s);finance(s);const oldPay=loan.payments.length,remaining=loan.remaining,tax=-acc(company(bank.id,s),'taxDue');
 advance(s);phase7UpdateBankCreditLosses(s);const allowance=loan.allowance;for(let n=0;n<plan.duration;n++){advance(s);processGroupMergers(s,[]);}
 const done=groupMergerPlans(s).find(p=>p.id===plan.id),b=company(buyer.id,s),t=company(bank.id,s),r=s.worldExpansion.bankLoans.find(x=>x.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const active=company(root.id,s).loans.find(l=>l.id===id);
 const original=r.bankId===t.id&&r.payments.length===oldPay&&phase8LoanLenderAt(s,r,r.fromJournal)===t.id;
 const claims=acc(b,'loanrec')===remaining&&!acc(t,'loanrec')&&active.parent===b.id&&active.outstanding===remaining&&phase8LoanLenderAt(s,r)===b.id;
 const allowanceMoved=allowance>0&&acc(t,'bankLoanAllowance')===0&&acc(b,'bankLoanAllowance')===-allowance&&r.allowance===allowance;
 const taxMoved=tax>0&&acc(t,'taxDue')===0&&b.payables.some(p=>p.account==='taxDue'&&p.amount===tax)&&-acc(b,'taxDue')>=tax;
 const restored=parsePayload(savePayload(s));advance(restored);finance(restored);
 const rr=restored.worldExpansion.bankLoans.find(x=>x.id===id),rb=company(b.id,restored);
 const payment=rr.remaining<remaining&&rr.payments.length>oldPay&&rr.payments.slice(oldPay).every(p=>rb.journals.some(j=>j.id===p.bankJournal))&&acc(rb,'loanrec')===rr.remaining;
 const saved=!check(restored).length&&!check(parsePayload(savePayload(restored))).length&&!consolidate(restored).errors.length;
 const rejects=mut=>{const x=structuredClone(restored);mut(x,groupMergerPlans(x).find(p=>p.id===plan.id));try{parsePayload(savePayload(x));return false}catch(e){return true}};
 return {original,claims,allowanceMoved,taxMoved,payment,saved,duplicate:rejects((x,p)=>p.succession.lenderMoves.push({...p.succession.lenderMoves[0]})),wrongPrincipal:rejects((x,p)=>p.succession.lenderMoves[0].principal++),missing:rejects((x,p)=>delete p.succession.lenderMoves),wrongAllowance:rejects((x,p)=>p.succession.lenderMoves[0].allowance++),wrongLender:rejects((x,p)=>company(root.id,x).loans.find(l=>l.id===id).parent=p.fromId)};
}""")
        assert len(lender_allowance)==11 and all(lender_allowance.values()),lender_allowance
        print("PASS Phase 8 bank lender allowance succession: 11/11")

        lender_interest=page.evaluate("""async()=>{const s=newWorldGame({country:'JP',name:'Bank lender succession'}),root=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Parent bank',country:'JP',industry:'service',seedBase:2000000,publicOwnership:true});
 const bank=initFirm(s,{name:'Subsidiary lender',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);ensureMAState(s);
 post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,buyer.id,100,2.5);
 for(const f of [buyer,bank])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,bank.id,70,2.5);
 const loan=phase7IssueBankLoan(s,bank.id,root.id,360000,12),id=loan.id;
 const scheduled=17000;post(bank,{ar:scheduled},{otherRevenue:scheduled},'検証用外部売掛金','operating',s);bank.receivables.push({amount:scheduled,due:ym(s.year,s.month)+30,note:'外部売掛金'});
 const plan=startGroupMerger(s,buyer.id,bank.id,buyer.id);
 const advance=st=>{const m=ym(st.year,st.month)+1;st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);syncWorldIdentities(st);};
 const finance=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}financeMonthly(st,[])};
 const cash=acc(root,'cash');post(root,{otherExpense:cash},{cash},'検証用現金支出','operating',s);
 advance(s);finance(s);const unpaid=root.loans.find(l=>l.id===id).interestOutstanding;
 const bad=structuredClone(s);company(root.id,bad).loans.find(l=>l.id===id).parentInterestRemaining++;
 const mismatched=phase8BankLenderMoves(bad,company(bank.id,bad),company(buyer.id,bad))===null;
 const oldPay=loan.payments.length,remaining=loan.remaining,tax=-acc(company(bank.id,s),'taxDue');
 for(let n=0;n<plan.duration;n++){advance(s);processGroupMergers(s,[]);}
 const done=groupMergerPlans(s).find(p=>p.id===plan.id),b=company(buyer.id,s),t=company(bank.id,s),r=s.worldExpansion.bankLoans.find(x=>x.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const active=company(root.id,s).loans.find(l=>l.id===id);
 const original=r.bankId===t.id&&r.payments.length===oldPay&&phase8LoanLenderAt(s,r,r.fromJournal)===t.id;
 const claims=acc(b,'loanrec')===remaining&&!acc(t,'loanrec')&&active.parent===b.id&&active.outstanding===remaining&&phase8LoanLenderAt(s,r)===b.id;
 const taxMoved=tax>0&&acc(t,'taxDue')===0&&b.payables.some(p=>p.account==='taxDue'&&p.amount===tax)&&-acc(b,'taxDue')>=tax;
 const interestMoved=unpaid>0&&acc(t,'ar')===0&&acc(b,'ar')===unpaid+scheduled&&done.succession.lenderMoves[0].interest===unpaid&&done.succession.lenderScheduledAr===scheduled;
 const restored=parsePayload(savePayload(s));post(company(root.id,restored),{cash:1000000},{capital:1000000},'検証用資本','financing',restored);advance(restored);finance(restored);
 const rr=restored.worldExpansion.bankLoans.find(x=>x.id===id),rb=company(b.id,restored);
 const payment=rr.remaining<remaining&&rr.payments.length>oldPay&&rr.payments.slice(oldPay).every(p=>rb.journals.some(j=>j.id===p.bankJournal))&&acc(rb,'loanrec')===rr.remaining;
 const paidInterest=rr.payments.slice(oldPay).some(p=>p.kind==='interest'&&p.amount>=unpaid)&&acc(rb,'ar')===scheduled;
 const saved=!check(restored).length&&!check(parsePayload(savePayload(restored))).length&&!consolidate(restored).errors.length;
 const rejects=mut=>{const x=structuredClone(restored);mut(x,groupMergerPlans(x).find(p=>p.id===plan.id));try{parsePayload(savePayload(x));return false}catch(e){return true}};
 return {original,claims,mismatched,interestMoved,paidInterest,payment,saved,wrongInterest:rejects((x,p)=>p.succession.lenderMoves[0].interest++),wrongScheduled:rejects((x,p)=>p.succession.lenderScheduledAr++),duplicate:rejects((x,p)=>p.succession.lenderMoves.push({...p.succession.lenderMoves[0]})),wrongPrincipal:rejects((x,p)=>p.succession.lenderMoves[0].principal++),missing:rejects((x,p)=>delete p.succession.lenderMoves),wrongLender:rejects((x,p)=>company(root.id,x).loans.find(l=>l.id===id).parent=p.fromId)};
}""")
        assert len(lender_interest)==13 and all(lender_interest.values()),lender_interest
        print("PASS Phase 8 bank lender overdue interest succession: 13/13")

        deposit_succession=page.evaluate("""()=>{const result={};
 for(const role of ['client','bank']){
  const s=newWorldGame({country:'JP',name:'Deposit '+role+' succession'}),root=company(s.playerId,s);
  const add=name=>initFirm(s,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
  const buyer=add('Survivor'),target=add('Source'),other=add('Counterparty');
  syncWorldIdentities(s);ensureMAState(s);post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
  for(const f of [buyer,other])executeMADeal(s,root.id,f.id,100,2.5);
  post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
  executeMADeal(s,buyer.id,target.id,100,2.5);
  for(const f of [target,other])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
  const deny=fn=>{try{fn();return false}catch{return true}};
  const self=worldOpenBankDeposit(s,target.id,buyer.id,1000);
  result[role+'SelfBlocked']=deny(()=>startGroupMerger(s,buyer.id,target.id,buyer.id));
  worldWithdrawBankDeposit(s,target.id,self.id);
  const principal=80000,restricted=50000;
  if(role==='client')phase7IssueBankLoan(s,other.id,target.id,restricted,12);
  const receipt=role==='client'?worldOpenBankDeposit(s,target.id,other.id,principal):worldOpenBankDeposit(s,other.id,target.id,principal);
  const plan=startGroupMerger(s,buyer.id,target.id,buyer.id);
  for(let n=0;n<plan.duration;n++){const m=ym(s.year,s.month)+1;s.year=Math.floor(m/12);s.month=m%12+1;s.monthCommitted=m-1;applyWorldHistory(s);syncWorldIdentities(s);processGroupMergers(s,[]);}
  const done=groupMergerPlans(s).find(p=>p.id===plan.id),b=company(buyer.id,s),t=company(target.id,s),r=s.worldExpansion.bankDeposits.find(r=>r.id===receipt.id);
  if(done.status!=='completed')throw Error(done.issue);
  result[role+'Original']=phase8DepositPartyAt(s,r,role,r.journal)===t.id&&phase8DepositPartyAt(s,r,role)===b.id;
  result[role+'Balances']=role==='client'?acc(b,'worldBankDeposits')===principal&&!acc(t,'worldBankDeposits'):acc(b,'worldBankReserve')===principal&&acc(b,'worldDemandDeposits')===-principal&&!acc(t,'worldBankReserve')&&!acc(t,'worldDemandDeposits');
  result[role+'Consolidated']=!consolidate(s).errors.length&&consolidate(s).adjustments.bankDepositsEliminated===principal;
  const restored=parsePayload(savePayload(s)),p=groupMergerPlans(restored).find(p=>p.id===plan.id),holder=company(role==='client'?buyer.id:other.id,restored),bank=company(role==='client'?other.id:buyer.id,restored),before=phase7RestrictedCash(restored,holder);
  result[role+'Saved']=!check(restored).length;
  if(role==='client')result.clientRestricted=p.succession.depositMoves[0].restricted===restricted&&deny(()=>worldWithdrawBankDeposit(restored,target.id,receipt.id));
  worldReturnClosedBankDeposits(restored,[]);
  result[role+'NotAutoReturned']=restored.worldExpansion.bankDeposits.find(r=>r.id===receipt.id).returnedAt===null;
  worldWithdrawBankDeposit(restored,holder.id,receipt.id);
  result[role+'Refund']=!acc(holder,'worldBankDeposits')&&!acc(bank,'worldBankReserve')&&!acc(bank,'worldDemandDeposits')&&(role!=='client'||phase7RestrictedCash(restored,holder)===before+restricted);
  result[role+'RefundSaved']=!check(parsePayload(savePayload(restored))).length&&!consolidate(restored).errors.length;
  const rejects=mut=>{const x=structuredClone(restored);mut(x,groupMergerPlans(x).find(p=>p.id===plan.id));return deny(()=>parsePayload(savePayload(x)));};
  result[role+'Missing']=rejects((x,p)=>delete p.succession.depositMoves);
  result[role+'Principal']=rejects((x,p)=>p.succession.depositMoves[0].principal++);
  if(role==='client')result.clientForgery=rejects((x,p)=>p.succession.depositMoves[0].restricted++);
 }
 return result;}""")
        assert len(deposit_succession)==22 and all(deposit_succession.values()),deposit_succession
        print("PASS Phase 8 segregated bank deposit succession: 22/22")

        scheduled_claims=page.evaluate("""()=>{const s=newWorldGame({country:'JP',name:'Scheduled external claims succession',era:2020}),buyer=initFirm(s,{name:'Parent',country:'JP',industry:'service',seedBase:2000000}),target=initFirm(s,{name:'Minority',country:'JP',industry:'service',seedBase:450000});
 syncWorldIdentities(s);ensureMAState(s);post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 buyer.monthly.profit=20000;target.monthly.profit=100;executeMADeal(s,buyer.id,target.id,70,2.5,'ai');
 const pmi=s.maPlans.find(x=>x.buyer===buyer.id&&x.target===target.id);pmi.done=true;pmi.mode='completed';pmi.months=pmi.duration;pmi.progress=100;
 const due=ym(s.year,s.month)+15,ar=17000,payable=11000;
 post(target,{ar},{otherRevenue:ar},'検証用外部売掛金','operating',s);
 post(target,{otherExpense:payable},{payable},'検証用外部未払金','operating',s);
 target.receivables.push({amount:ar,due,note:'外部売掛金'});target.payables.push({amount:payable,due,note:'外部未払金',account:'payable'});
 const site=target.plants[0].id;
 ensureFactoryV21(target);
 target.research.tree.done.push(...techPathOrder('production-1'));
 post(target,{materials:400},{cash:400},'専用機械仕入','operating',s);
 target.stock['PRD-E09']={q:1,v:400};
 const machine=worldCapitalizeManufacturingTool(s,target,target.plants[0],'PRD-E09');
 post(target,{materials:600},{cash:600},'専門部品仕入','operating',s);
 target.stock.moduleEngine={q:3,v:600};target.factoryOps.siteModules[site].moduleEngine=3;
 const safe=phase8MergerSettlementSafe(s,buyer,target);
 const bad=structuredClone(s),bt=company(target.id,bad),bb=company(buyer.id,bad);
 bt.receivables[0].counterpartyId='C-unknown';const unknown=!phase8MergerSettlementSafe(bad,bb,bt);
 delete bt.receivables[0].counterpartyId;bt.receivables[0].amount--;const mismatch=!phase8MergerSettlementSafe(bad,bb,bt);
 const plans=phase8PlanWhollyOwnedMergers(s,[]);if(plans.length!==1)throw Error('no plan');
 const plan=plans[0],saved=parsePayload(savePayload(s));
 for(let n=0;n<plan.duration;n++){const m=ym(saved.year,saved.month)+1;saved.year=Math.floor(m/12);saved.month=m%12+1;saved.monthCommitted=m-1;applyWorldHistory(saved);processGroupMergers(saved,[]);}
 const b=company(buyer.id,saved),t=company(target.id,saved),done=groupMergerPlans(saved).find(p=>p.id===plan.id);
 if(done.status!=='completed')throw Error(done.issue);
 const transferred=acc(b,'ar')===ar&&acc(b,'payable')===-payable&&!acc(t,'ar')&&!acc(t,'payable')&&b.receivables[0].due===due&&b.payables[0].due===due&&!t.receivables.length&&!t.payables.length;
 const corrupt=structuredClone(saved),receipt=groupMergerPlans(corrupt).find(p=>p.id===plan.id).succession.obligations;
 receipt.payables[0].due++;
 let rejected=false;try{parsePayload(savePayload(corrupt))}catch{rejected=true}
 const audited=rejected&&saved.worldExpansion.manufacturingTools[machine.id].ownerCompanyId===b.id&&b.factoryOps.siteModules[site].moduleEngine===3&&b.stock.moduleEngine.v===600&&
  done.succession.obligations.siteModules[site].moduleEngine===3&&done.succession.obligations.receivables[0].due===due&&done.succession.obligations.plants.every(id=>b.plants.some(p=>p.id===id));
 const restored=parsePayload(savePayload(saved)),rb=company(b.id,restored),cash=acc(rb,'cash');
 restored.year=Math.floor(due/12);restored.month=due%12+1;restored.monthCommitted=due-1;applyWorldHistory(restored);syncWorldIdentities(restored);settleScheduled(rb,restored);
 const paid=acc(rb,'cash')===cash+ar-payable&&!acc(rb,'ar')&&!acc(rb,'payable')&&!rb.receivables.length&&!rb.payables.length;
 return {audited,safe,unknown,mismatch,transferred,paid,clean:!check(restored).length&&!check(parsePayload(savePayload(restored))).length};
}""")
        assert len(scheduled_claims)==7 and all(scheduled_claims.values()),scheduled_claims
        print("PASS Phase 8 scheduled claims succession: 7/7")

        international_inventory_succession=page.evaluate("""async()=>{
 S=newWorldGame({country:'UK',name:'International inventory profit succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
 const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
 const seller=make('Exporter','FR'),buyer=make('Importer','UK'),successor=make('Importer successor','UK');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [seller,buyer,successor])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,seller,buyer,successor]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
 seller.plants[0].siteId='FR-PAR';seller.plants[0].siteCountry='FR';buyer.plants[0].siteId='UK-LON';buyer.plants[0].siteCountry='UK';syncWorldIdentities(S);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用調達','operating',S);f.stock[id]={q,v}};
 put(seller,'PRD-E15',1,2500);put(seller,'PRD-M16',30,300);put(seller,'PRD-R19',12,600);put(buyer,'PRD-E20',1,200);put(successor,'PRD-R19',3,90);
 const profile='FR-UK-CHANNEL-1994',route=worldInternationalRegisterRoute(S,seller.id,profile),warehouse=worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile);
 const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:2,unitPriceSeller:100,maxPaymentBuyer:100000,paymentDays:0});worldInternationalActOrder(S,seller.id,o.id,'approve');
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const cargo=()=>S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id);
 for(let i=0;i<6&&cargo()?.status!=='DELIVERED';i++)await close();
 const t=cargo();if(!t||t.status!=='DELIVERED'||worldInternationalShipmentOutstanding(t))throw Error('shipment fixture missing');
 const snapshot=JSON.stringify(t),fromId=buyer.id,toId=successor.id;
 const sourceStock=structuredClone(company(fromId,S).stock[t.productId]),targetStock=structuredClone(company(toId,S).stock[t.productId]);
 const initial=sourceStock.internationalCostLayers?.[t.id]===worldInternationalMargin(t)&&worldInternationalMargin(t)>0;
 const pre=consolidate(S).adjustments.internationalInventoryProfit;
 worldRetireInternationalAsset(S,fromId,warehouse.id);
 const p=startGroupMerger(S,root.id,fromId,toId);
 for(let i=0;i<p.duration;i++)await close();
 const done=groupMergerPlans(S).find(x=>x.id===p.id),after=company(toId,S).stock[t.productId],g=consolidate(S);
 const restored=parsePayload(savePayload(S)),restoredStock=company(toId,restored).stock[t.productId],restoredGroup=consolidate(restored);
 return {done:done.status==='completed',initial,consolidated:pre>0&&g.adjustments.internationalInventoryProfit===pre,combined:after.q===sourceStock.q+targetStock.q&&after.v===sourceStock.v+targetStock.v,layer:JSON.stringify(after.internationalCostLayers)===JSON.stringify(sourceStock.internationalCostLayers),sourceEmpty:!company(fromId,S).stock[t.productId].q&&!company(fromId,S).stock[t.productId].internationalCostLayers,history:JSON.stringify(cargo())===snapshot,saved:!check(S).length&&!check(restored).length&&!g.errors.length&&!restoredGroup.errors.length,restored:JSON.stringify(restoredStock)===JSON.stringify(after)&&restoredGroup.adjustments.internationalInventoryProfit===pre};
}""")
        assert len(international_inventory_succession)==9 and all(international_inventory_succession.values()),international_inventory_succession
        print("PASS Phase 8 international inventory provenance and consolidation succession: 9/9")

        for coexist in (False, True):
            for stage in ("prepaid", "unpaid", "claims", "refund", "bank", "bank_refund"):
                for role in ("seller", "buyer", "both"):
                    international_cargo_succession=page.evaluate("""([role,stage,coexist])=>{
     S=newWorldGame({country:'UK',name:'International cargo legal succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
     const root=company(S.playerId,S);VIEW_FIRM=root.id;
     const bank=stage==='bank'||stage==='bank_refund';
     S.year=bank?1913:2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
     const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
     const seller=make('Exporter',bank?'NZ':'FR'),buyer=make('Importer','UK'),sellerNext=role!=='buyer'?make('Exporter successor',seller.country):null,buyerNext=role!=='seller'?make('Importer successor','UK'):null;
     const firms=[seller,buyer,sellerNext,buyerNext].filter(Boolean);
     syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
     for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
     for(const f of [root,...firms]){const c=localFromBase(10000000,f.country,S);post(f,{cash:c},{capital:c},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
     seller.plants[0].siteId=bank?'NZ-WLG':'FR-PAR';seller.plants[0].siteCountry=seller.country;buyer.plants[0].siteId='UK-LON';buyer.plants[0].siteCountry='UK';syncWorldIdentities(S);
     const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用調達','operating',S);f.stock[id]={q,v}};
     const product=bank?'PRD-R21':'PRD-R19';
     if(bank){put(seller,'PRD-E18',1,2400);put(seller,'PRD-R04',100,1000);put(buyer,'PRD-E21',1,900);}
     else{put(seller,'PRD-E15',1,2500);put(seller,'PRD-M16',30,300);}
     put(seller,product,12,bank?60:600);put(buyer,'PRD-E20',1,200);
     const profile=bank?'NZ-UK-WELLINGTON-WOOL':'FR-UK-CHANNEL-1994',route=worldInternationalRegisterRoute(S,seller.id,profile),warehouse=worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile);
     const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:2,...(bank?{cargoLitres:8}:{}),unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:bank?30:['prepaid','refund'].includes(stage)?0:90});worldInternationalActOrder(S,seller.id,o.id,'approve');
     const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
     const cargo=()=>S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id),denied=fn=>{try{fn();return false}catch{return true}};
     advance();worldInternationalResolveOrders(S);
     const t=cargo();if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch missing: '+JSON.stringify(S.worldExpansion.internationalOrders));
     if(bank){advance();worldInternationalSettleCredit(S);if(!t.credit.remittance.sentJournal||t.credit.paidAt!==null)throw Error('remittance fixture');}
     if(stage==='claims'){while(ym(S.year,S.month)<t.dueAt)advance();worldInternationalReceiveShipments(S);if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error('claim fixture');}
     if(stage==='refund'){while(ym(S.year,S.month)<=t.dueAt)advance();const f=company(seller.id,S),cash=acc(f,'cash');post(f,{ppe:cash},{cash},'返金資金不足の検証','investing',S);worldInternationalRefundShipment(S,t.id);if(t.status!=='REFUND_PENDING')throw Error('refund fixture');}
     const pending=coexist?worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:1,...(bank?{cargoLitres:4}:{}),unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:0}):null;
     const before=JSON.stringify(t),participants=[...(sellerNext?[{role:'seller',from:seller.id,to:sellerNext.id,assetId:route.id}]:[]),...(buyerNext?[{role:'buyer',from:buyer.id,to:buyerNext.id,assetId:warehouse.id}]:[])],expected=participants.map(p=>phase8InternationalCargoAccountsAt(t,p.role)),beforeGroup=consolidate(S);
     if(check(S).length||beforeGroup.errors.length)throw Error('precheck '+JSON.stringify([...check(S),...beforeGroup.errors]));
     const plans=participants.map(p=>startGroupMerger(S,root.id,p.from,p.to));
     for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
     const done=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(done.some(p=>p.status!=='completed'))throw Error('merger: '+JSON.stringify(done.map(p=>p.issue)));
     const accounts=participants.every((p,i)=>Object.entries(expected[i]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
     const evidence=participants.every((p,i)=>JSON.stringify(done[i].succession.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expected[i]}])&&done[i].succession.infrastructureMoves.some(m=>m.id===p.assetId&&m.directInternationalCargo===true));
     const parties=participants.every(p=>phase8InternationalCargoPartyAt(S,cargo(),p.role)===p.to&&phase8InternationalCargoPartyAt(S,cargo(),p.role,t.journals.dispatch)===p.from);
     const unchanged=JSON.stringify(cargo())===before;
     const simultaneous=!pending||participants.every((p,i)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&done[i].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role&&m.assetId===p.assetId));
     const orderBad=!pending||participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.logisticsOrderMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;return denied(()=>parsePayload(savePayload(x)));});
     const bad=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
     const forged=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);m.succession.internationalCargoMoves[0].accounts.worldShipmentStock=123;return denied(()=>parsePayload(savePayload(x)));});
     const activeSeller=sellerNext?.id??seller.id,activeBuyer=buyerNext?.id??buyer.id,afterGroup=consolidate(S);
     const consolidation=!afterGroup.errors.length&&afterGroup.adjustments.internationalCreditEliminated===beforeGroup.adjustments.internationalCreditEliminated&&afterGroup.adjustments.internationalInventoryProfit===beforeGroup.adjustments.internationalInventoryProfit;
     S=parsePayload(savePayload(S));const held=!check(S).length&&participants.every(p=>worldInternationalTradePanel(company(p.to,S),true).includes(t.id));
     while(ym(S.year,S.month)<=cargo().dueAt||ym(S.year,S.month)<(cargo().credit?.dueMonth??0))advance();
     if(stage==='bank_refund'){worldInternationalRefundShipment(S,t.id);}
     else if(stage==='refund'){const f=company(activeSeller,S);post(f,{cash:t.prepaidSeller},{capital:t.prepaidSeller},'返金資金補充','financing',S);worldInternationalSettleCredit(S);}
     else{worldInternationalSettleCredit(S);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);}
     const final=cargo();const terminal=['refund','bank_refund'].includes(stage)?final.status==='REFUNDED':final.status==='DELIVERED'&&worldInternationalAdvanceFunded(final);
     const cleared=[activeSeller,activeBuyer].every(id=>PHASE8_INTL_CARGO_ACCOUNTS.every(k=>!acc(company(id,S),k)));
     const cancelled=!pending||((!buyerNext||denied(()=>worldInternationalActOrder(S,buyer.id,pending.id,'cancel')))&&worldInternationalActOrder(S,activeBuyer,pending.id,'cancel').status==='CANCELLED');
     const restored=parsePayload(savePayload(S)),valid=!check(restored).length&&!consolidate(restored).errors.length;
     return {accounts,evidence,parties,unchanged,bad,forged,consolidation,held,terminal,cleared,valid,...(coexist?{simultaneous,orderBad,cancelled}:{})};
    }""", [role, stage, coexist])
                    expected_count = 14 if coexist else 11
                    assert len(international_cargo_succession)==expected_count and all(international_cargo_succession.values()), (stage, role, coexist, international_cargo_succession)
                    label = "international cargo and open order succession" if coexist else "international cargo succession"
                    print(f"PASS Phase 8 {label} {stage} {role}: {expected_count}/{expected_count}")

        for sold in (False, True):
            for coexist in (False, True):
                for stage in ("prepaid", "dwell", "boarded", "claims", "refund"):
                    for role in ("seller", "buyer", "both"):
                        transfer_cargo_succession=page.evaluate("""([role,stage,coexist,sold])=>{
     S=newWorldGame({country:'UK',name:'International cargo legal succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
     const root=company(S.playerId,S);VIEW_FIRM=root.id;
     const bank=false;
     S.year=1920;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
     const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
     const seller=make('Exporter','JP'),buyer=make('Importer','US'),sellerNext=role!=='buyer'?make('Exporter successor',seller.country):null,buyerNext=role!=='seller'?make('Importer successor','US'):null;
     const previous=sold?make('Former depot owner','JP'):null; const firms=[seller,buyer,sellerNext,buyerNext,previous].filter(Boolean);
     syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
     for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
     for(const f of [root,...firms]){const c=localFromBase(10000000,f.country,S);post(f,{cash:c},{capital:c},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
     seller.plants[0].siteId='JP-TOK';seller.plants[0].siteCountry=seller.country;buyer.plants[0].siteId='US-SEA';buyer.plants[0].siteCountry='US';syncWorldIdentities(S);
     const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用調達','operating',S);f.stock[id]={q,v}};
     const product='PRD-M14';
     if(bank){put(seller,'PRD-E18',1,2400);put(seller,'PRD-R04',100,1000);put(buyer,'PRD-E21',1,900);}
     else{for(const id of ['PRD-E16','PRD-E17','PRD-E18','PRD-E20'])put(seller,id,1,1000);put(seller,'PRD-R04',100,1000);put(buyer,'PRD-E21',1,1000);}
     put(seller,product,12,bank?60:600);put(buyer,'PRD-E20',1,200);
     const terminalPlant={id:'P'+S.seq++,name:'Transfer depot plant',siteId:'JP-YOK',siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
 const cost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP',S);post(seller,{ppe:cost},{cash:cost},'試験用の有償荷役拠点','investing',S);seller.plants.push(terminalPlant);syncPlant(seller);syncWorldIdentities(S);
 let depot;if(sold){previous.plants[0].siteId='JP-YOK';previous.plants[0].siteCountry='JP';syncWorldIdentities(S);put(previous,'PRD-E20',1,1000);depot=worldInstallDomesticWarehouse(S,previous.id,previous.plants[0].id,'JP-YOKOHAMA-SHINKO');worldTransferDomesticAsset(S,{kind:'warehouse',assetId:depot.id,fromCompanyId:previous.id,toCompanyId:seller.id,toPlantId:terminalPlant.id});}else depot=worldInstallDomesticWarehouse(S,seller.id,terminalPlant.id,'JP-YOKOHAMA-SHINKO');
 const profile='JP-US-YOKOHAMA-TRANSFER',route=worldInternationalRegisterRoute(S,seller.id,profile),warehouse=worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile);
     const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:2,cargoLitres:8,unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:bank?30:['prepaid','refund'].includes(stage)?0:90});worldInternationalActOrder(S,seller.id,o.id,'approve');
     const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
     const cargo=()=>S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id),denied=fn=>{try{fn();return false}catch{return true}};
     advance();worldInternationalResolveOrders(S);
     const t=cargo();if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch missing: '+JSON.stringify(S.worldExpansion.internationalOrders));
     if(bank){advance();worldInternationalSettleCredit(S);if(!t.credit.remittance.sentJournal||t.credit.paidAt!==null)throw Error('remittance fixture');}
     
     if(stage==='refund'){while(ym(S.year,S.month)<=t.dueAt)advance();const f=company(seller.id,S),cash=acc(f,'cash');post(f,{ppe:cash},{cash},'返金資金不足の検証','investing',S);worldInternationalRefundShipment(S,t.id);if(t.status!=='REFUND_PENDING')throw Error('refund fixture');}
     const pending=coexist?worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:1,cargoLitres:4,unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:0}):null;
     if(stage==='dwell'||stage==='boarded'||stage==='claims'){advance();worldInternationalReceiveShipments(S);if(t.transfer.arrivedAt===null)throw Error('arrival fixture');}
 if(stage==='boarded'||stage==='claims'){advance();worldInternationalReceiveShipments(S);if(t.transfer.boardedAt===null)throw Error('boarded fixture');}
 if(stage==='claims'){while(ym(S.year,S.month)<t.dueAt)advance();worldInternationalReceiveShipments(S);if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error('claim fixture');}
 const before=JSON.stringify(t),participants=[...(sellerNext?[{role:'seller',from:seller.id,to:sellerNext.id,assetId:route.id}]:[]),...(buyerNext?[{role:'buyer',from:buyer.id,to:buyerNext.id,assetId:warehouse.id}]:[])],expected=participants.map(p=>phase8InternationalCargoAccountsAt(t,p.role)),beforeGroup=consolidate(S);
     if(check(S).length||beforeGroup.errors.length)throw Error('precheck '+JSON.stringify([...check(S),...beforeGroup.errors]));
     const plans=participants.map(p=>startGroupMerger(S,root.id,p.from,p.to));
     for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
     const done=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(done.some(p=>p.status!=='completed'))throw Error('merger: '+JSON.stringify(done.map(p=>p.issue)));
     const accounts=participants.every((p,i)=>Object.entries(expected[i]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
     const evidence=participants.every((p,i)=>JSON.stringify(done[i].succession.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expected[i]}])&&done[i].succession.infrastructureMoves.some(m=>m.id===p.assetId&&(p.role==='seller'?m.direct===true:m.directInternationalCargo===true))&&(p.role!=='seller'||done[i].succession.infrastructureMoves.some(m=>m.id===depot.id&&(sold?typeof m.saleId==='string':m.direct===true))));
     const parties=participants.every(p=>phase8InternationalCargoPartyAt(S,cargo(),p.role)===p.to&&phase8InternationalCargoPartyAt(S,cargo(),p.role,t.journals.dispatch)===p.from);
     const unchanged=JSON.stringify(cargo())===before;
     const simultaneous=!pending||participants.every((p,i)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&done[i].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role&&m.assetId===p.assetId));
     const orderBad=!pending||participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.logisticsOrderMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;return denied(()=>parsePayload(savePayload(x)));});
     const bad=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
     const forged=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);m.succession.internationalCargoMoves[0].accounts.worldShipmentStock=123;return denied(()=>parsePayload(savePayload(x)));});
     const activeSeller=sellerNext?.id??seller.id,activeBuyer=buyerNext?.id??buyer.id,afterGroup=consolidate(S);
     const consolidation=!afterGroup.errors.length&&afterGroup.adjustments.internationalCreditEliminated===beforeGroup.adjustments.internationalCreditEliminated&&afterGroup.adjustments.internationalInventoryProfit===beforeGroup.adjustments.internationalInventoryProfit;
     S=parsePayload(savePayload(S));const held=!check(S).length&&participants.every(p=>worldInternationalTradePanel(company(p.to,S),true).includes(t.id));
     while(ym(S.year,S.month)<=cargo().dueAt||ym(S.year,S.month)<(cargo().credit?.dueMonth??0))advance();
     if(stage==='bank_refund'){worldInternationalRefundShipment(S,t.id);}
     else if(stage==='refund'){const f=company(activeSeller,S);post(f,{cash:t.prepaidSeller},{capital:t.prepaidSeller},'返金資金補充','financing',S);worldInternationalSettleCredit(S);}
     else{for(let i=0;i<12&&cargo().status==='IN_TRANSIT';i++){worldInternationalSettleCredit(S);worldInternationalReceiveShipments(S);if(cargo().status==='IN_TRANSIT')advance();}worldInternationalSettleCredit(S);}
     const final=cargo();const terminal=['refund','bank_refund'].includes(stage)?final.status==='REFUNDED':final.status==='DELIVERED'&&worldInternationalAdvanceFunded(final);
     const cleared=[activeSeller,activeBuyer].every(id=>PHASE8_INTL_CARGO_ACCOUNTS.every(k=>!acc(company(id,S),k)));
     const cancelled=!pending||((!buyerNext||denied(()=>worldInternationalActOrder(S,buyer.id,pending.id,'cancel')))&&worldInternationalActOrder(S,activeBuyer,pending.id,'cancel').status==='CANCELLED');
     const restored=parsePayload(savePayload(S)),valid=!check(restored).length&&!consolidate(restored).errors.length;
     return {accounts,evidence,parties,unchanged,bad,forged,consolidation,held,terminal,cleared,valid,...(coexist?{simultaneous,orderBad,cancelled}:{})};
    }""", [role, stage, coexist, sold])
                        expected_count = 14 if coexist else 11
                        assert len(transfer_cargo_succession)==expected_count and all(transfer_cargo_succession.values()), (stage, role, coexist, sold, transfer_cargo_succession)
                        print(f"PASS Phase 8 established transfer cargo succession sold={sold} coexist={coexist} {stage} {role}: {expected_count}/{expected_count}")

        for acquisition in ("cash", "loan", "grant", "grant_loan"):
            for coexist in (False, True):
                for stage in ("prepaid", "unpaid", "claims", "refund"):
                    for role in ("seller", "buyer", "both"):
                        constructed_cargo_succession=page.evaluate("""async ([role,stage,coexist,acquisition])=>{
 const international=true,orderTerm=['prepaid','refund'].includes(stage)?'ship':'credit',bank=false;
 const transfer=acquisition==='transfer'||acquisition==='transfer_sale',transferSale=acquisition==='transfer_sale';
 S=newWorldGame({country:transfer?'JP':international?'UK':'JP',name:'Logistics order succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
 const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
 const seller=make('Order seller',transfer?'JP':international?'FR':'JP'),buyer=make('Order buyer',transfer?'US':international?'UK':'JP');
 const sellerNext=role!=='buyer'?make('Order seller successor',seller.country):null,buyerNext=role!=='seller'?make('Order buyer successor',buyer.country):null;
 const build=['cash','loan','grant','grant_loan'].includes(acquisition),wantLoan=['loan','grant_loan'].includes(acquisition),wantGrant=['grant','grant_loan'].includes(acquisition);
 const routeBuilder=build&&sellerNext?make('Route builder',seller.country):null,warehouseBuilder=build&&buyerNext?make('Warehouse builder',buyer.country):null;
 const routeBank=wantLoan&&routeBuilder?make('Route lender',seller.country):null,warehouseBank=wantLoan&&warehouseBuilder?make('Warehouse lender',buyer.country):null;
 const depotSeller=transferSale?make('Previous depot owner','JP'):null;
 const firms=[seller,buyer,sellerNext,buyerNext,routeBuilder,warehouseBuilder,routeBank,warehouseBank,depotSeller].filter(Boolean);
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
 S.year=transfer?1920:wantGrant&&international?2005:2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,...firms]){
  const capital=transfer?localFromBase(10000000,f.country,S):1000000000;
  post(f,{cash:capital},{capital},'試験用資本','financing',S);
  f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  for(const model of f.models)f.plans[model.id]=0;
 }
 seller.plants[0].siteId=transfer?'JP-TOK':international?'FR-PAR':'JP-TOK';seller.plants[0].siteCountry=seller.country;
 buyer.plants[0].siteId=transfer?'US-SEA':international?'UK-LON':'JP-YOK';buyer.plants[0].siteCountry=buyer.country;
 const routeOwner=acquisition==='sale'&&sellerNext?sellerNext:seller,warehouseOwner=acquisition==='sale'&&buyerNext?buyerNext:buyer;
 for(const f of [routeOwner,routeBuilder].filter(Boolean)){f.plants[0].siteId=seller.plants[0].siteId;f.plants[0].siteCountry=seller.country;}
 for(const f of [warehouseOwner,warehouseBuilder].filter(Boolean)){f.plants[0].siteId=buyer.plants[0].siteId;f.plants[0].siteCountry=buyer.country;}
 syncWorldIdentities(S);
 const put=(f,id,q,v)=>{f=company(f.id,S);post(f,{materials:v},{cash:v},'試験用調達','operating',S);const old=f.stock[id]??{q:0,v:0};f.stock[id]={q:old.q+q,v:old.v+v};};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const contracts=[];
 const fundTax=()=>{if(wantGrant)for(const f of [routeBuilder,warehouseBuilder].filter(Boolean)){
  const payer=company(f.id,S),tax=20000000;post(payer,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);payer.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});
 }};
 if(wantGrant){fundTax();await close();}
 const startBuild=(builder,customer,kind,profileId,bank)=>{
  builder=company(builder.id,S);customer=company(customer.id,S);
  const terms=worldConstructionTerms(S,kind,profileId);
  builder.staff.production=15;builder.staffTarget.production=15;
  put(builder,'PRD-E14',1,300);
  for(const key of terms.equipment)put(builder,key,1,400);
  put(builder,'PRD-M03',4,80);put(builder,'PRD-M09',4,40);
  worldInstallConstructionMachine(S,builder.id,builder.plants[0].id);
  const c=worldPlaceConstructionContract(S,customer.id,{kind,profileId,buyerPlantId:customer.plants[0].id,sellerId:builder.id,sellerPlantId:builder.plants[0].id,feeBase:40000,...(wantLoan||wantGrant?{grantRequested:wantGrant,bankId:bank?.id??null,loanBase:wantLoan?10000:0}:{})});
  worldAcceptConstructionContract(S,builder.id,c.id);contracts.push(c);return c;
 };
 const rc=routeBuilder?startBuild(routeBuilder,seller,international?'IR':'DR',international?'FR-UK-CHANNEL-1994':'JP-SHIMBASHI-YOKOHAMA',routeBank):null;
 const wc=warehouseBuilder?startBuild(warehouseBuilder,buyer,international?'IW':'DW',international?'FR-UK-CHANNEL-1994':'JP-YOKOHAMA-SHINKO',warehouseBank):null;
 if(contracts.length){await close();await close();if(contracts.some(c=>S.worldExpansion.constructionContracts.find(x=>x.id===c.id).status!=='COMPLETE'))throw Error('construction incomplete');}
 const built=c=>phase8InfrastructureAssetById(S,S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId);
 if(transfer){for(const id of ['PRD-E16','PRD-E17','PRD-E18','PRD-E20'])put(seller,id,1,1000);put(seller,'PRD-R04',100,1000);put(seller,'PRD-M14',20,2000);put(buyer,'PRD-E21',1,1000);}
 else if(international){if(!rc)put(routeOwner,'PRD-E15',1,2500);put(seller,'PRD-M16',30,300);}
 else{if(!rc){put(routeOwner,'PRD-E16',1,1200);put(routeOwner,'PRD-E17',1,300);}put(seller,'PRD-R04',100,500);}
 put(seller,'PRD-R19',12,600);if(!wc)put(warehouseOwner,'PRD-E20',1,200);
 let depot=null,depotSale=null;
 if(transfer){
  const f=company(seller.id,S),terminal={id:'P'+S.seq++,name:'Transfer depot plant',siteId:'JP-YOK',siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
  const cost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP',S);
  post(f,{ppe:cost},{cash:cost},'試験用の有償荷役拠点','investing',S);f.plants.push(terminal);syncPlant(f);syncWorldIdentities(S);
  if(transferSale){
   const old=company(depotSeller.id,S);old.plants[0].siteId='JP-YOK';old.plants[0].siteCountry='JP';syncWorldIdentities(S);
   put(old,'PRD-E20',1,1000);
   depot=worldInstallDomesticWarehouse(S,old.id,old.plants[0].id,'JP-YOKOHAMA-SHINKO');
   depotSale=worldTransferDomesticAsset(S,{kind:'warehouse',assetId:depot.id,fromCompanyId:old.id,toCompanyId:f.id,toPlantId:terminal.id});
  }else depot=worldInstallDomesticWarehouse(S,f.id,terminal.id,'JP-YOKOHAMA-SHINKO');
  if(role==='both'){
   const b=company(buyer.id,S),p={...terminal,id:'P'+S.seq++,name:'Second buyer plant',siteId:'US-SEA',siteCountry:'US'};
   post(b,{ppe:localFromBase(siteInvestmentQuote('US-SEA','small','assembly',S),'US',S)},{cash:localFromBase(siteInvestmentQuote('US-SEA','small','assembly',S),'US',S)},'試験用の有償受入拠点','investing',S);
   b.plants.push(p);syncPlant(b);syncWorldIdentities(S);
  }
 }
 const profile=transfer?'JP-US-YOKOHAMA-TRANSFER':'FR-UK-CHANNEL-1994';
 const route=rc?built(rc):international?worldInternationalRegisterRoute(S,seller.id,profile):worldRegisterDomesticRoute(S,routeOwner.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=wc?built(wc):international?worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile):worldInstallDomesticWarehouse(S,warehouseOwner.id,warehouseOwner.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const saleRows=[];
 if(routeOwner!==seller)saleRows.push(worldTransferDomesticAsset(S,{kind:'route',assetId:route.id,fromCompanyId:routeOwner.id,toCompanyId:seller.id,toPlantId:seller.plants[0].id}));
 if(warehouseOwner!==buyer)saleRows.push(worldTransferDomesticAsset(S,{kind:'warehouse',assetId:warehouse.id,fromCompanyId:warehouseOwner.id,toCompanyId:buyer.id,toPlantId:buyer.plants[0].id}));
 const sid=seller.id,bid=buyer.id,rootId=root.id;
 const participants=[...(sellerNext?[{role:'seller',from:sid,to:sellerNext.id,assetId:route.id}]:[]),...(buyerNext?[{role:'buyer',from:bid,to:buyerNext.id,assetId:warehouse.id}]:[])];
 const place=()=>international?worldInternationalPlaceOrder(S,bid,{routeId:route.id,warehouseId:warehouse.id,productId:transfer?'PRD-M14':'PRD-R19',quantity:2,...(transfer?{cargoLitres:8}:{}),unitPriceSeller:100,maxPaymentBuyer:100000,paymentDays:orderTerm==='credit'?90:0}):worldPlaceDomesticOrder(S,bid,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:2,unitPrice:100,maxFreight:100000});
 const act=(actor,id,action)=>international?worldInternationalActOrder(S,actor,id,action):worldActOnDomesticOrder(S,actor,id,action);
 const row=id=>(international?S.worldExpansion.internationalOrders:S.worldExpansion.domesticOrders).find(o=>o.id===id);
 const cargo=id=>(international?S.worldExpansion.internationalShipments:S.worldExpansion.domesticShipments).find(t=>t.orderId===id);
 const denied=fn=>{try{fn();return false;}catch{return true}};
 let order=place();

 const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 act(sid,order.id,'approve');advance();worldInternationalResolveOrders(S);const shipment=()=>cargo(order.id),t=shipment();if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch missing '+JSON.stringify(row(order.id)));
 const product='PRD-R19';
     if(stage==='claims'){while(ym(S.year,S.month)<t.dueAt)advance();worldInternationalReceiveShipments(S);if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error('claim fixture');}
     if(stage==='refund'){while(ym(S.year,S.month)<=t.dueAt)advance();const f=company(seller.id,S),cash=acc(f,'cash');post(f,{ppe:cash},{cash},'返金資金不足の検証','investing',S);worldInternationalRefundShipment(S,t.id);if(t.status!=='REFUND_PENDING')throw Error('refund fixture');}
     const pending=coexist?worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:1,...(bank?{cargoLitres:4}:{}),unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:0}):null;
     const before=JSON.stringify(t),expected=participants.map(p=>phase8InternationalCargoAccountsAt(t,p.role)),beforeGroup=consolidate(S);
     if(check(S).length||beforeGroup.errors.length)throw Error('precheck '+JSON.stringify([...check(S),...beforeGroup.errors]));
     const plans=participants.map(p=>startGroupMerger(S,root.id,p.from,p.to));
     for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
     const done=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(done.some(p=>p.status!=='completed'))throw Error('merger: '+JSON.stringify(done.map(p=>p.issue)));
     const accounts=participants.every((p,i)=>Object.entries(expected[i]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
     const evidence=participants.every((p,i)=>JSON.stringify(done[i].succession.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expected[i]}])&&done[i].succession.infrastructureMoves.some(m=>m.id===p.assetId&&(wantLoan?m.loanId===S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId)?.funding?.loanId:m.cashConstructionReceiptId===S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId)?.id)));
     const parties=participants.every(p=>phase8InternationalCargoPartyAt(S,shipment(),p.role)===p.to&&phase8InternationalCargoPartyAt(S,shipment(),p.role,t.journals.dispatch)===p.from);
     const unchanged=JSON.stringify(shipment())===before;
     const simultaneous=!pending||participants.every((p,i)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&done[i].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role&&m.assetId===p.assetId));
     const orderBad=!pending||participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.logisticsOrderMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;return denied(()=>parsePayload(savePayload(x)));});
     const bad=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
     const forged=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);m.succession.internationalCargoMoves[0].accounts.worldShipmentStock=123;return denied(()=>parsePayload(savePayload(x)));});
     const activeSeller=sellerNext?.id??seller.id,activeBuyer=buyerNext?.id??buyer.id,afterGroup=consolidate(S);
     const consolidation=!afterGroup.errors.length&&afterGroup.adjustments.internationalCreditEliminated===beforeGroup.adjustments.internationalCreditEliminated&&afterGroup.adjustments.internationalInventoryProfit===beforeGroup.adjustments.internationalInventoryProfit;
     S=parsePayload(savePayload(S));const held=!check(S).length&&participants.every(p=>worldInternationalTradePanel(company(p.to,S),true).includes(t.id));
     while(ym(S.year,S.month)<=shipment().dueAt||ym(S.year,S.month)<(shipment().credit?.dueMonth??0))advance();
     if(stage==='bank_refund'){worldInternationalRefundShipment(S,t.id);}
     else if(stage==='refund'){const f=company(activeSeller,S);post(f,{cash:t.prepaidSeller},{capital:t.prepaidSeller},'返金資金補充','financing',S);worldInternationalSettleCredit(S);}
     else{worldInternationalSettleCredit(S);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);}
     const final=shipment();const terminal=['refund','bank_refund'].includes(stage)?final.status==='REFUNDED':final.status==='DELIVERED'&&worldInternationalAdvanceFunded(final);
     const cleared=[activeSeller,activeBuyer].every(id=>PHASE8_INTL_CARGO_ACCOUNTS.every(k=>!acc(company(id,S),k)));
     const cancelled=!pending||((!buyerNext||denied(()=>worldInternationalActOrder(S,buyer.id,pending.id,'cancel')))&&worldInternationalActOrder(S,activeBuyer,pending.id,'cancel').status==='CANCELLED');
     const origin=participants.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),asset=phase8InfrastructureAssetById(S,p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId);return asset.ownerCompanyId===p.to&&worldInfrastructurePublicLock(S,asset)===wantGrant&&(wantLoan?phase8InfrastructureLenderEligible(S,loan)&&phase8LoanBorrowerAt(S,loan)===p.to:phase8CashConstructionOrigin(S,asset,r,r.amount));});
 const funding=participants.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId);return (wantGrant?!!r.funding?.grant:!r.funding?.grant)&&(wantLoan?!!loan&&loan.borrowerId===p.from&&phase8LoanBorrowerAt(S,loan)===p.to&&company(p.to,S).loans.some(l=>l.id===loan.id&&l.outstanding===loan.remaining):!loan);});
 const fundingBad=participants.every(p=>{const x=structuredClone(S),r=x.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId);if(wantLoan)r.funding.loanId='BL-1';else if(wantGrant)r.funding.grant++;else r.amount++;return denied(()=>parsePayload(savePayload(x)));});
 await close();
 const continuation=participants.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId);return wantLoan?loan.payments.some(x=>company(p.to,S).journals.some(j=>j.id===x.borrowerJournal)):!loan;});
 const restored=parsePayload(savePayload(S)),valid=!check(restored).length&&!consolidate(restored).errors.length;
     return {accounts,evidence,parties,unchanged,bad,forged,consolidation,held,terminal,cleared,valid,origin,funding,fundingBad,continuation,...(coexist?{simultaneous,orderBad,cancelled}:{})};
    }""", [role, stage, coexist, acquisition])
                        expected_count = 18 if coexist else 15
                        assert len(constructed_cargo_succession)==expected_count and all(constructed_cargo_succession.values()), (stage, role, coexist, acquisition, constructed_cargo_succession)
                        print(f"PASS Phase 8 constructed international cargo succession {acquisition} coexist={coexist} {stage} {role}: {expected_count}/{expected_count}")

        for hops in (2, 3):
            for coexist in (False, True):
                for stage in ('prepaid', 'unpaid', 'claims', 'refund', 'bank', 'bank_refund'):
                    for role in ('seller', 'buyer', 'both'):
                        chain_direct = page.evaluate("""([role,stage,coexist,hops])=>{
     S=newWorldGame({country:'UK',name:'International cargo legal succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
     const root=company(S.playerId,S);VIEW_FIRM=root.id;
     const bank=stage==='bank'||stage==='bank_refund';
     S.year=bank?1913:2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
     const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
     const seller=make('Exporter',bank?'NZ':'FR'),buyer=make('Importer','UK'),sellerNext=role!=='buyer'?make('Exporter successor',seller.country):null,buyerNext=role!=='seller'?make('Importer successor','UK'):null;
     const sellerChain=sellerNext?Array.from({length:hops-1},(_,i)=>make('Exporter successor '+(i+2),seller.country)):[],buyerChain=buyerNext?Array.from({length:hops-1},(_,i)=>make('Importer successor '+(i+2),buyer.country)):[];
 const firms=[...sellerChain,...buyerChain,seller,buyer,sellerNext,buyerNext].filter(Boolean);
     syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
     for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
     for(const f of [root,...firms]){const c=localFromBase(10000000,f.country,S);post(f,{cash:c},{capital:c},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
     seller.plants[0].siteId=bank?'NZ-WLG':'FR-PAR';seller.plants[0].siteCountry=seller.country;buyer.plants[0].siteId='UK-LON';buyer.plants[0].siteCountry='UK';syncWorldIdentities(S);
     const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用調達','operating',S);f.stock[id]={q,v}};
     const product=bank?'PRD-R21':'PRD-R19';
     if(bank){put(seller,'PRD-E18',1,2400);put(seller,'PRD-R04',100,1000);put(buyer,'PRD-E21',1,900);}
     else{put(seller,'PRD-E15',1,2500);put(seller,'PRD-M16',30,300);}
     put(seller,product,12,bank?60:600);put(buyer,'PRD-E20',1,200);
     const profile=bank?'NZ-UK-WELLINGTON-WOOL':'FR-UK-CHANNEL-1994',route=worldInternationalRegisterRoute(S,seller.id,profile),warehouse=worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile);
     const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:2,...(bank?{cargoLitres:8}:{}),unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:bank?30:['prepaid','refund'].includes(stage)?0:90});worldInternationalActOrder(S,seller.id,o.id,'approve');
     const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
     const cargo=()=>S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id),denied=fn=>{try{fn();return false}catch{return true}};
     advance();worldInternationalResolveOrders(S);
     const t=cargo();if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch missing: '+JSON.stringify(S.worldExpansion.internationalOrders));
     if(bank){advance();worldInternationalSettleCredit(S);if(!t.credit.remittance.sentJournal||t.credit.paidAt!==null)throw Error('remittance fixture');}
     if(stage==='claims'){while(ym(S.year,S.month)<t.dueAt)advance();worldInternationalReceiveShipments(S);if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error('claim fixture');}
     if(stage==='refund'){while(ym(S.year,S.month)<=t.dueAt)advance();const f=company(seller.id,S),cash=acc(f,'cash');post(f,{ppe:cash},{cash},'返金資金不足の検証','investing',S);worldInternationalRefundShipment(S,t.id);if(t.status!=='REFUND_PENDING')throw Error('refund fixture');}
     const pending=coexist?worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:1,...(bank?{cargoLitres:4}:{}),unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:0}):null;
     const before=JSON.stringify(t),participants=[...(sellerNext?[{role:'seller',from:seller.id,to:sellerNext.id,assetId:route.id}]:[]),...(buyerNext?[{role:'buyer',from:buyer.id,to:buyerNext.id,assetId:warehouse.id}]:[])],expected=participants.map(p=>phase8InternationalCargoAccountsAt(t,p.role)),beforeGroup=consolidate(S);
     if(check(S).length||beforeGroup.errors.length)throw Error('precheck '+JSON.stringify([...check(S),...beforeGroup.errors]));
     const plans=participants.map(p=>startGroupMerger(S,root.id,p.from,p.to));
     for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
     const done=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(done.some(p=>p.status!=='completed'))throw Error('merger: '+JSON.stringify(done.map(p=>p.issue)));
     const accounts=participants.every((p,i)=>Object.entries(expected[i]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
     const evidence=participants.every((p,i)=>JSON.stringify(done[i].succession.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expected[i]}])&&done[i].succession.infrastructureMoves.some(m=>m.id===p.assetId&&m.directInternationalCargo===true));
     const parties=participants.every(p=>phase8InternationalCargoPartyAt(S,cargo(),p.role)===p.to&&phase8InternationalCargoPartyAt(S,cargo(),p.role,t.journals.dispatch)===p.from);
     const unchanged=JSON.stringify(cargo())===before;
     const simultaneous=!pending||participants.every((p,i)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&done[i].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role&&m.assetId===p.assetId));
     const orderBad=!pending||participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.logisticsOrderMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;return denied(()=>parsePayload(savePayload(x)));});
     const bad=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
     const forged=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);m.succession.internationalCargoMoves[0].accounts.worldShipmentStock=123;return denied(()=>parsePayload(savePayload(x)));});
     let activeSeller=sellerNext?.id??seller.id,activeBuyer=buyerNext?.id??buyer.id;const afterGroup=consolidate(S);
     const consolidation=!afterGroup.errors.length&&afterGroup.adjustments.internationalCreditEliminated===beforeGroup.adjustments.internationalCreditEliminated&&afterGroup.adjustments.internationalInventoryProfit===beforeGroup.adjustments.internationalInventoryProfit;
     S=parsePayload(savePayload(S));const held=!check(S).length&&participants.every(p=>worldInternationalTradePanel(company(p.to,S),true).includes(t.id));
     
 const chainChecks={chainEvidence:true,chainBalances:true,chainMissing:true,chainInvariant:true,chainRestore:true,chainOrder:true};
 for(let i=0;i<hops-1;i++){
  const next=[...(sellerChain[i]?[{role:'seller',from:activeSeller,to:sellerChain[i].id,assetId:route.id}]:[]),...(buyerChain[i]?[{role:'buyer',from:activeBuyer,to:buyerChain[i].id,assetId:warehouse.id}]:[])];
  const originalCargo=JSON.stringify(cargo()),expectedNext=next.map(p=>phase8InternationalCargoAccountsAt(cargo(),p.role)),priorGroup=consolidate(S);
  const pp=next.map(p=>startGroupMerger(S,root.id,p.from,p.to));
  for(let j=0;j<Math.max(...pp.map(p=>p.duration));j++){advance();processGroupMergers(S,[]);}
  const dd=pp.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(dd.some(p=>p.status!=='completed'))throw Error('chain merger '+JSON.stringify(dd.map(p=>p.issue)));
  chainChecks.chainEvidence&&=next.every((p,j)=>{const asset=phase8InfrastructureAssetById(S,p.assetId),sales=(S.worldExpansion.domesticAssetTransfers??[]).filter(x=>x.assetId===asset.id),m=dd[j].succession;
   return JSON.stringify(m.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expectedNext[j]}])&&m.infrastructureMoves.some(x=>x.id===asset.id)&&phase8InternationalCargoPartyAt(S,cargo(),p.role,m.sourceJournal)===p.from&&phase8InternationalCargoPartyAt(S,cargo(),p.role,m.targetJournal+1)===p.to&&worldDomesticAssetOwnerAt(asset,sales,'J-'+m.sourceJournal,S)===p.from&&worldDomesticAssetOwnerAt(asset,sales,'J-'+m.targetJournal,S)===p.to;});
  chainChecks.chainBalances&&=next.every((p,j)=>Object.entries(expectedNext[j]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
  chainChecks.chainMissing&&=next.every((p,j)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===pp[j].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(q=>q.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
  if(pending)chainChecks.chainOrder&&=next.every((p,j)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&dd[j].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role)&&denied(()=>worldInternationalActOrder(S,p.from,pending.id,p.role==='seller'?'reject':'cancel')));
  if(sellerChain[i])activeSeller=sellerChain[i].id;if(buyerChain[i])activeBuyer=buyerChain[i].id;
  const g=consolidate(S);chainChecks.chainInvariant&&=JSON.stringify(cargo())===originalCargo&&!g.errors.length&&g.adjustments.internationalCreditEliminated===priorGroup.adjustments.internationalCreditEliminated&&g.adjustments.internationalInventoryProfit===priorGroup.adjustments.internationalInventoryProfit;
  S=parsePayload(savePayload(S));chainChecks.chainRestore&&=!check(S).length&&next.every(p=>phase8InternationalCargoPartyAt(S,cargo(),p.role)===p.to);
 }
 while(ym(S.year,S.month)<=cargo().dueAt||ym(S.year,S.month)<(cargo().credit?.dueMonth??0))advance();
     if(stage==='bank_refund'){worldInternationalRefundShipment(S,t.id);}
     else if(stage==='refund'){const f=company(activeSeller,S);post(f,{cash:t.prepaidSeller},{capital:t.prepaidSeller},'返金資金補充','financing',S);worldInternationalSettleCredit(S);}
     else{worldInternationalSettleCredit(S);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);}
     const final=cargo();const terminal=['refund','bank_refund'].includes(stage)?final.status==='REFUNDED':final.status==='DELIVERED'&&worldInternationalAdvanceFunded(final);
     const cleared=[activeSeller,activeBuyer].every(id=>PHASE8_INTL_CARGO_ACCOUNTS.every(k=>!acc(company(id,S),k)));
     const cancelled=!pending||((!buyerNext||denied(()=>worldInternationalActOrder(S,buyer.id,pending.id,'cancel')))&&worldInternationalActOrder(S,activeBuyer,pending.id,'cancel').status==='CANCELLED');
     const restored=parsePayload(savePayload(S)),valid=!check(restored).length&&!consolidate(restored).errors.length;
     return {accounts,evidence,parties,unchanged,bad,forged,consolidation,held,terminal,cleared,valid,...Object.fromEntries(Object.entries(chainChecks).filter(([k])=>pending||k!=='chainOrder')),...(coexist?{simultaneous,orderBad,cancelled}:{})};
    }""", [role, stage, coexist, hops])
                        expected_count = 20 if coexist else 16
                        assert len(chain_direct)==expected_count and all(chain_direct.values()), (hops, stage, role, coexist, chain_direct)
                        print(f"PASS Phase 8 direct international cargo multi-stage succession hops={hops} coexist={coexist} {stage} {role}: {expected_count}/{expected_count}")

        for hops in (2, 3):
            for coexist in (False, True):
                for stage in ('prepaid', 'dwell', 'boarded', 'claims', 'refund'):
                    for role in ('seller', 'buyer', 'both'):
                        for sold in (False, True):
                            chain_transfer = page.evaluate("""([role,stage,coexist,sold,hops])=>{
     S=newWorldGame({country:'UK',name:'International cargo legal succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
     const root=company(S.playerId,S);VIEW_FIRM=root.id;
     const bank=false;
     S.year=1920;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
     const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
     const seller=make('Exporter','JP'),buyer=make('Importer','US'),sellerNext=role!=='buyer'?make('Exporter successor',seller.country):null,buyerNext=role!=='seller'?make('Importer successor','US'):null;
     const previous=sold?make('Former depot owner','JP'):null; const sellerChain=sellerNext?Array.from({length:hops-1},(_,i)=>make('Exporter successor '+(i+2),seller.country)):[],buyerChain=buyerNext?Array.from({length:hops-1},(_,i)=>make('Importer successor '+(i+2),buyer.country)):[];
 const firms=[...sellerChain,...buyerChain,seller,buyer,sellerNext,buyerNext,previous].filter(Boolean);
     syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
     for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
     for(const f of [root,...firms]){const c=localFromBase(10000000,f.country,S);post(f,{cash:c},{capital:c},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');for(const m of f.models)f.plans[m.id]=0;}
     seller.plants[0].siteId='JP-TOK';seller.plants[0].siteCountry=seller.country;buyer.plants[0].siteId='US-SEA';buyer.plants[0].siteCountry='US';syncWorldIdentities(S);
     const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用調達','operating',S);f.stock[id]={q,v}};
     const product='PRD-M14';
     if(bank){put(seller,'PRD-E18',1,2400);put(seller,'PRD-R04',100,1000);put(buyer,'PRD-E21',1,900);}
     else{for(const id of ['PRD-E16','PRD-E17','PRD-E18','PRD-E20'])put(seller,id,1,1000);put(seller,'PRD-R04',100,1000);put(buyer,'PRD-E21',1,1000);}
     put(seller,product,12,bank?60:600);put(buyer,'PRD-E20',1,200);
     const terminalPlant={id:'P'+S.seq++,name:'Transfer depot plant',siteId:'JP-YOK',siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
 const cost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP',S);post(seller,{ppe:cost},{cash:cost},'試験用の有償荷役拠点','investing',S);seller.plants.push(terminalPlant);syncPlant(seller);syncWorldIdentities(S);
 let depot;if(sold){previous.plants[0].siteId='JP-YOK';previous.plants[0].siteCountry='JP';syncWorldIdentities(S);put(previous,'PRD-E20',1,1000);depot=worldInstallDomesticWarehouse(S,previous.id,previous.plants[0].id,'JP-YOKOHAMA-SHINKO');worldTransferDomesticAsset(S,{kind:'warehouse',assetId:depot.id,fromCompanyId:previous.id,toCompanyId:seller.id,toPlantId:terminalPlant.id});}else depot=worldInstallDomesticWarehouse(S,seller.id,terminalPlant.id,'JP-YOKOHAMA-SHINKO');
 const profile='JP-US-YOKOHAMA-TRANSFER',route=worldInternationalRegisterRoute(S,seller.id,profile),warehouse=worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile);
     const o=worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:2,cargoLitres:8,unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:bank?30:['prepaid','refund'].includes(stage)?0:90});worldInternationalActOrder(S,seller.id,o.id,'approve');
     const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
     const cargo=()=>S.worldExpansion.internationalShipments.find(t=>t.orderId===o.id),denied=fn=>{try{fn();return false}catch{return true}};
     advance();worldInternationalResolveOrders(S);
     const t=cargo();if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch missing: '+JSON.stringify(S.worldExpansion.internationalOrders));
     if(bank){advance();worldInternationalSettleCredit(S);if(!t.credit.remittance.sentJournal||t.credit.paidAt!==null)throw Error('remittance fixture');}
     
     if(stage==='refund'){while(ym(S.year,S.month)<=t.dueAt)advance();const f=company(seller.id,S),cash=acc(f,'cash');post(f,{ppe:cash},{cash},'返金資金不足の検証','investing',S);worldInternationalRefundShipment(S,t.id);if(t.status!=='REFUND_PENDING')throw Error('refund fixture');}
     const pending=coexist?worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:1,cargoLitres:4,unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:0}):null;
     if(stage==='dwell'||stage==='boarded'||stage==='claims'){advance();worldInternationalReceiveShipments(S);if(t.transfer.arrivedAt===null)throw Error('arrival fixture');}
 if(stage==='boarded'||stage==='claims'){advance();worldInternationalReceiveShipments(S);if(t.transfer.boardedAt===null)throw Error('boarded fixture');}
 if(stage==='claims'){while(ym(S.year,S.month)<t.dueAt)advance();worldInternationalReceiveShipments(S);if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error('claim fixture');}
 const before=JSON.stringify(t),participants=[...(sellerNext?[{role:'seller',from:seller.id,to:sellerNext.id,assetId:route.id}]:[]),...(buyerNext?[{role:'buyer',from:buyer.id,to:buyerNext.id,assetId:warehouse.id}]:[])],expected=participants.map(p=>phase8InternationalCargoAccountsAt(t,p.role)),beforeGroup=consolidate(S);
     if(check(S).length||beforeGroup.errors.length)throw Error('precheck '+JSON.stringify([...check(S),...beforeGroup.errors]));
     const plans=participants.map(p=>startGroupMerger(S,root.id,p.from,p.to));
     for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
     const done=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(done.some(p=>p.status!=='completed'))throw Error('merger: '+JSON.stringify(done.map(p=>p.issue)));
     const accounts=participants.every((p,i)=>Object.entries(expected[i]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
     const evidence=participants.every((p,i)=>JSON.stringify(done[i].succession.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expected[i]}])&&done[i].succession.infrastructureMoves.some(m=>m.id===p.assetId&&(p.role==='seller'?m.direct===true:m.directInternationalCargo===true))&&(p.role!=='seller'||done[i].succession.infrastructureMoves.some(m=>m.id===depot.id&&(sold?typeof m.saleId==='string':m.direct===true))));
     const parties=participants.every(p=>phase8InternationalCargoPartyAt(S,cargo(),p.role)===p.to&&phase8InternationalCargoPartyAt(S,cargo(),p.role,t.journals.dispatch)===p.from);
     const unchanged=JSON.stringify(cargo())===before;
     const simultaneous=!pending||participants.every((p,i)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&done[i].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role&&m.assetId===p.assetId));
     const orderBad=!pending||participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.logisticsOrderMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;return denied(()=>parsePayload(savePayload(x)));});
     const bad=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
     const forged=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);m.succession.internationalCargoMoves[0].accounts.worldShipmentStock=123;return denied(()=>parsePayload(savePayload(x)));});
     let activeSeller=sellerNext?.id??seller.id,activeBuyer=buyerNext?.id??buyer.id;const afterGroup=consolidate(S);
     const consolidation=!afterGroup.errors.length&&afterGroup.adjustments.internationalCreditEliminated===beforeGroup.adjustments.internationalCreditEliminated&&afterGroup.adjustments.internationalInventoryProfit===beforeGroup.adjustments.internationalInventoryProfit;
     S=parsePayload(savePayload(S));const held=!check(S).length&&participants.every(p=>worldInternationalTradePanel(company(p.to,S),true).includes(t.id));
     
 const chainChecks={chainEvidence:true,chainBalances:true,chainMissing:true,chainInvariant:true,chainRestore:true,chainOrder:true};
 for(let i=0;i<hops-1;i++){
  const next=[...(sellerChain[i]?[{role:'seller',from:activeSeller,to:sellerChain[i].id,assetId:route.id}]:[]),...(buyerChain[i]?[{role:'buyer',from:activeBuyer,to:buyerChain[i].id,assetId:warehouse.id}]:[])];
  const originalCargo=JSON.stringify(cargo()),expectedNext=next.map(p=>phase8InternationalCargoAccountsAt(cargo(),p.role)),priorGroup=consolidate(S);
  const pp=next.map(p=>startGroupMerger(S,root.id,p.from,p.to));
  for(let j=0;j<Math.max(...pp.map(p=>p.duration));j++){advance();processGroupMergers(S,[]);}
  const dd=pp.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(dd.some(p=>p.status!=='completed'))throw Error('chain merger '+JSON.stringify(dd.map(p=>p.issue)));
  chainChecks.chainEvidence&&=next.every((p,j)=>{const asset=phase8InfrastructureAssetById(S,p.assetId),sales=(S.worldExpansion.domesticAssetTransfers??[]).filter(x=>x.assetId===asset.id),m=dd[j].succession;
   return JSON.stringify(m.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expectedNext[j]}])&&m.infrastructureMoves.some(x=>x.id===asset.id)&&phase8InternationalCargoPartyAt(S,cargo(),p.role,m.sourceJournal)===p.from&&phase8InternationalCargoPartyAt(S,cargo(),p.role,m.targetJournal+1)===p.to&&worldDomesticAssetOwnerAt(asset,sales,'J-'+m.sourceJournal,S)===p.from&&worldDomesticAssetOwnerAt(asset,sales,'J-'+m.targetJournal,S)===p.to;});
  chainChecks.chainBalances&&=next.every((p,j)=>Object.entries(expectedNext[j]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
  chainChecks.chainMissing&&=next.every((p,j)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===pp[j].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(q=>q.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
  if(pending)chainChecks.chainOrder&&=next.every((p,j)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&dd[j].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role)&&denied(()=>worldInternationalActOrder(S,p.from,pending.id,p.role==='seller'?'reject':'cancel')));
  if(sellerChain[i])activeSeller=sellerChain[i].id;if(buyerChain[i])activeBuyer=buyerChain[i].id;
  const g=consolidate(S);chainChecks.chainInvariant&&=JSON.stringify(cargo())===originalCargo&&!g.errors.length&&g.adjustments.internationalCreditEliminated===priorGroup.adjustments.internationalCreditEliminated&&g.adjustments.internationalInventoryProfit===priorGroup.adjustments.internationalInventoryProfit;
  S=parsePayload(savePayload(S));chainChecks.chainRestore&&=!check(S).length&&next.every(p=>phase8InternationalCargoPartyAt(S,cargo(),p.role)===p.to);
 }
 while(ym(S.year,S.month)<=cargo().dueAt||ym(S.year,S.month)<(cargo().credit?.dueMonth??0))advance();
     if(stage==='bank_refund'){worldInternationalRefundShipment(S,t.id);}
     else if(stage==='refund'){const f=company(activeSeller,S);post(f,{cash:t.prepaidSeller},{capital:t.prepaidSeller},'返金資金補充','financing',S);worldInternationalSettleCredit(S);}
     else{for(let i=0;i<12&&cargo().status==='IN_TRANSIT';i++){worldInternationalSettleCredit(S);worldInternationalReceiveShipments(S);if(cargo().status==='IN_TRANSIT')advance();}worldInternationalSettleCredit(S);}
     const final=cargo();const terminal=['refund','bank_refund'].includes(stage)?final.status==='REFUNDED':final.status==='DELIVERED'&&worldInternationalAdvanceFunded(final);
     const cleared=[activeSeller,activeBuyer].every(id=>PHASE8_INTL_CARGO_ACCOUNTS.every(k=>!acc(company(id,S),k)));
     const cancelled=!pending||((!buyerNext||denied(()=>worldInternationalActOrder(S,buyer.id,pending.id,'cancel')))&&worldInternationalActOrder(S,activeBuyer,pending.id,'cancel').status==='CANCELLED');
     const restored=parsePayload(savePayload(S)),valid=!check(restored).length&&!consolidate(restored).errors.length;
     return {accounts,evidence,parties,unchanged,bad,forged,consolidation,held,terminal,cleared,valid,...Object.fromEntries(Object.entries(chainChecks).filter(([k])=>pending||k!=='chainOrder')),...(coexist?{simultaneous,orderBad,cancelled}:{})};
    }""", [role, stage, coexist, sold, hops])
                            expected_count = 20 if coexist else 16
                            assert len(chain_transfer)==expected_count and all(chain_transfer.values()), (hops, stage, role, coexist, sold, chain_transfer)
                            print(f"PASS Phase 8 transfer international cargo multi-stage succession hops={hops} coexist={coexist} {stage} {role} {sold}: {expected_count}/{expected_count}")

        for hops in (2, 3):
            for coexist in (False, True):
                for stage in ('prepaid', 'unpaid', 'claims', 'refund'):
                    for role in ('seller', 'buyer', 'both'):
                        for acquisition in ('cash', 'loan', 'grant', 'grant_loan'):
                            chain_constructed = page.evaluate("""async ([role,stage,coexist,acquisition,hops])=>{
 const international=true,orderTerm=['prepaid','refund'].includes(stage)?'ship':'credit',bank=false;
 const transfer=acquisition==='transfer'||acquisition==='transfer_sale',transferSale=acquisition==='transfer_sale';
 S=newWorldGame({country:transfer?'JP':international?'UK':'JP',name:'Logistics order succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
 const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
 const seller=make('Order seller',transfer?'JP':international?'FR':'JP'),buyer=make('Order buyer',transfer?'US':international?'UK':'JP');
 const sellerNext=role!=='buyer'?make('Order seller successor',seller.country):null,buyerNext=role!=='seller'?make('Order buyer successor',buyer.country):null;
 const build=['cash','loan','grant','grant_loan'].includes(acquisition),wantLoan=['loan','grant_loan'].includes(acquisition),wantGrant=['grant','grant_loan'].includes(acquisition);
 const routeBuilder=build&&sellerNext?make('Route builder',seller.country):null,warehouseBuilder=build&&buyerNext?make('Warehouse builder',buyer.country):null;
 const routeBank=wantLoan&&routeBuilder?make('Route lender',seller.country):null,warehouseBank=wantLoan&&warehouseBuilder?make('Warehouse lender',buyer.country):null;
 const depotSeller=transferSale?make('Previous depot owner','JP'):null;
 const sellerChain=sellerNext?Array.from({length:hops-1},(_,i)=>make('Exporter successor '+(i+2),seller.country)):[],buyerChain=buyerNext?Array.from({length:hops-1},(_,i)=>make('Importer successor '+(i+2),buyer.country)):[];
 const firms=[...sellerChain,...buyerChain,seller,buyer,sellerNext,buyerNext,routeBuilder,warehouseBuilder,routeBank,warehouseBank,depotSeller].filter(Boolean);
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
 S.year=transfer?1920:wantGrant&&international?2005:2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,...firms]){
  const capital=transfer?localFromBase(10000000,f.country,S):1000000000;
  post(f,{cash:capital},{capital},'試験用資本','financing',S);
  f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  for(const model of f.models)f.plans[model.id]=0;
 }
 seller.plants[0].siteId=transfer?'JP-TOK':international?'FR-PAR':'JP-TOK';seller.plants[0].siteCountry=seller.country;
 buyer.plants[0].siteId=transfer?'US-SEA':international?'UK-LON':'JP-YOK';buyer.plants[0].siteCountry=buyer.country;
 const routeOwner=acquisition==='sale'&&sellerNext?sellerNext:seller,warehouseOwner=acquisition==='sale'&&buyerNext?buyerNext:buyer;
 for(const f of [routeOwner,routeBuilder].filter(Boolean)){f.plants[0].siteId=seller.plants[0].siteId;f.plants[0].siteCountry=seller.country;}
 for(const f of [warehouseOwner,warehouseBuilder].filter(Boolean)){f.plants[0].siteId=buyer.plants[0].siteId;f.plants[0].siteCountry=buyer.country;}
 syncWorldIdentities(S);
 const put=(f,id,q,v)=>{f=company(f.id,S);post(f,{materials:v},{cash:v},'試験用調達','operating',S);const old=f.stock[id]??{q:0,v:0};f.stock[id]={q:old.q+q,v:old.v+v};};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const contracts=[];
 const fundTax=()=>{if(wantGrant)for(const f of [routeBuilder,warehouseBuilder].filter(Boolean)){
  const payer=company(f.id,S),tax=20000000;post(payer,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);payer.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});
 }};
 if(wantGrant){fundTax();await close();}
 const startBuild=(builder,customer,kind,profileId,bank)=>{
  builder=company(builder.id,S);customer=company(customer.id,S);
  const terms=worldConstructionTerms(S,kind,profileId);
  builder.staff.production=15;builder.staffTarget.production=15;
  put(builder,'PRD-E14',1,300);
  for(const key of terms.equipment)put(builder,key,1,400);
  put(builder,'PRD-M03',4,80);put(builder,'PRD-M09',4,40);
  worldInstallConstructionMachine(S,builder.id,builder.plants[0].id);
  const c=worldPlaceConstructionContract(S,customer.id,{kind,profileId,buyerPlantId:customer.plants[0].id,sellerId:builder.id,sellerPlantId:builder.plants[0].id,feeBase:40000,...(wantLoan||wantGrant?{grantRequested:wantGrant,bankId:bank?.id??null,loanBase:wantLoan?10000:0}:{})});
  worldAcceptConstructionContract(S,builder.id,c.id);contracts.push(c);return c;
 };
 const rc=routeBuilder?startBuild(routeBuilder,seller,international?'IR':'DR',international?'FR-UK-CHANNEL-1994':'JP-SHIMBASHI-YOKOHAMA',routeBank):null;
 const wc=warehouseBuilder?startBuild(warehouseBuilder,buyer,international?'IW':'DW',international?'FR-UK-CHANNEL-1994':'JP-YOKOHAMA-SHINKO',warehouseBank):null;
 if(contracts.length){await close();await close();if(contracts.some(c=>S.worldExpansion.constructionContracts.find(x=>x.id===c.id).status!=='COMPLETE'))throw Error('construction incomplete');}
 const built=c=>phase8InfrastructureAssetById(S,S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId);
 if(transfer){for(const id of ['PRD-E16','PRD-E17','PRD-E18','PRD-E20'])put(seller,id,1,1000);put(seller,'PRD-R04',100,1000);put(seller,'PRD-M14',20,2000);put(buyer,'PRD-E21',1,1000);}
 else if(international){if(!rc)put(routeOwner,'PRD-E15',1,2500);put(seller,'PRD-M16',30,300);}
 else{if(!rc){put(routeOwner,'PRD-E16',1,1200);put(routeOwner,'PRD-E17',1,300);}put(seller,'PRD-R04',100,500);}
 put(seller,'PRD-R19',12,600);if(!wc)put(warehouseOwner,'PRD-E20',1,200);
 let depot=null,depotSale=null;
 if(transfer){
  const f=company(seller.id,S),terminal={id:'P'+S.seq++,name:'Transfer depot plant',siteId:'JP-YOK',siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
  const cost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP',S);
  post(f,{ppe:cost},{cash:cost},'試験用の有償荷役拠点','investing',S);f.plants.push(terminal);syncPlant(f);syncWorldIdentities(S);
  if(transferSale){
   const old=company(depotSeller.id,S);old.plants[0].siteId='JP-YOK';old.plants[0].siteCountry='JP';syncWorldIdentities(S);
   put(old,'PRD-E20',1,1000);
   depot=worldInstallDomesticWarehouse(S,old.id,old.plants[0].id,'JP-YOKOHAMA-SHINKO');
   depotSale=worldTransferDomesticAsset(S,{kind:'warehouse',assetId:depot.id,fromCompanyId:old.id,toCompanyId:f.id,toPlantId:terminal.id});
  }else depot=worldInstallDomesticWarehouse(S,f.id,terminal.id,'JP-YOKOHAMA-SHINKO');
  if(role==='both'){
   const b=company(buyer.id,S),p={...terminal,id:'P'+S.seq++,name:'Second buyer plant',siteId:'US-SEA',siteCountry:'US'};
   post(b,{ppe:localFromBase(siteInvestmentQuote('US-SEA','small','assembly',S),'US',S)},{cash:localFromBase(siteInvestmentQuote('US-SEA','small','assembly',S),'US',S)},'試験用の有償受入拠点','investing',S);
   b.plants.push(p);syncPlant(b);syncWorldIdentities(S);
  }
 }
 const profile=transfer?'JP-US-YOKOHAMA-TRANSFER':'FR-UK-CHANNEL-1994';
 const route=rc?built(rc):international?worldInternationalRegisterRoute(S,seller.id,profile):worldRegisterDomesticRoute(S,routeOwner.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=wc?built(wc):international?worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile):worldInstallDomesticWarehouse(S,warehouseOwner.id,warehouseOwner.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const saleRows=[];
 if(routeOwner!==seller)saleRows.push(worldTransferDomesticAsset(S,{kind:'route',assetId:route.id,fromCompanyId:routeOwner.id,toCompanyId:seller.id,toPlantId:seller.plants[0].id}));
 if(warehouseOwner!==buyer)saleRows.push(worldTransferDomesticAsset(S,{kind:'warehouse',assetId:warehouse.id,fromCompanyId:warehouseOwner.id,toCompanyId:buyer.id,toPlantId:buyer.plants[0].id}));
 const sid=seller.id,bid=buyer.id,rootId=root.id;
 const participants=[...(sellerNext?[{role:'seller',from:sid,to:sellerNext.id,assetId:route.id}]:[]),...(buyerNext?[{role:'buyer',from:bid,to:buyerNext.id,assetId:warehouse.id}]:[])];
 const place=()=>international?worldInternationalPlaceOrder(S,bid,{routeId:route.id,warehouseId:warehouse.id,productId:transfer?'PRD-M14':'PRD-R19',quantity:2,...(transfer?{cargoLitres:8}:{}),unitPriceSeller:100,maxPaymentBuyer:100000,paymentDays:orderTerm==='credit'?90:0}):worldPlaceDomesticOrder(S,bid,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:2,unitPrice:100,maxFreight:100000});
 const act=(actor,id,action)=>international?worldInternationalActOrder(S,actor,id,action):worldActOnDomesticOrder(S,actor,id,action);
 const row=id=>(international?S.worldExpansion.internationalOrders:S.worldExpansion.domesticOrders).find(o=>o.id===id);
 const cargo=id=>(international?S.worldExpansion.internationalShipments:S.worldExpansion.domesticShipments).find(t=>t.orderId===id);
 const denied=fn=>{try{fn();return false;}catch{return true}};
 let order=place();

 const advance=()=>{const m=ym(S.year,S.month)+1;S.year=Math.floor(m/12);S.month=m%12+1;S.monthCommitted=m-1;applyWorldHistory(S);syncWorldIdentities(S);};
 act(sid,order.id,'approve');advance();worldInternationalResolveOrders(S);const shipment=()=>cargo(order.id),t=shipment();if(!t||t.status!=='IN_TRANSIT')throw Error('dispatch missing '+JSON.stringify(row(order.id)));
 const product='PRD-R19';
     if(stage==='claims'){while(ym(S.year,S.month)<t.dueAt)advance();worldInternationalReceiveShipments(S);if(t.status!=='DELIVERED'||t.credit.paidAt!==null)throw Error('claim fixture');}
     if(stage==='refund'){while(ym(S.year,S.month)<=t.dueAt)advance();const f=company(seller.id,S),cash=acc(f,'cash');post(f,{ppe:cash},{cash},'返金資金不足の検証','investing',S);worldInternationalRefundShipment(S,t.id);if(t.status!=='REFUND_PENDING')throw Error('refund fixture');}
     const pending=coexist?worldInternationalPlaceOrder(S,buyer.id,{routeId:route.id,warehouseId:warehouse.id,productId:product,quantity:1,...(bank?{cargoLitres:4}:{}),unitPriceSeller:bank?12:100,maxPaymentBuyer:100000,paymentDays:0}):null;
     const before=JSON.stringify(t),expected=participants.map(p=>phase8InternationalCargoAccountsAt(t,p.role)),beforeGroup=consolidate(S);
     if(check(S).length||beforeGroup.errors.length)throw Error('precheck '+JSON.stringify([...check(S),...beforeGroup.errors]));
     const plans=participants.map(p=>startGroupMerger(S,root.id,p.from,p.to));
     for(let i=0;i<Math.max(...plans.map(p=>p.duration));i++){advance();processGroupMergers(S,[]);}
     const done=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(done.some(p=>p.status!=='completed'))throw Error('merger: '+JSON.stringify(done.map(p=>p.issue)));
     const accounts=participants.every((p,i)=>Object.entries(expected[i]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
     const evidence=participants.every((p,i)=>JSON.stringify(done[i].succession.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expected[i]}])&&done[i].succession.infrastructureMoves.some(m=>m.id===p.assetId&&(wantLoan?m.loanId===S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId)?.funding?.loanId:m.cashConstructionReceiptId===S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId)?.id)));
     const parties=participants.every(p=>phase8InternationalCargoPartyAt(S,shipment(),p.role)===p.to&&phase8InternationalCargoPartyAt(S,shipment(),p.role,t.journals.dispatch)===p.from);
     const unchanged=JSON.stringify(shipment())===before;
     const simultaneous=!pending||participants.every((p,i)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&done[i].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role&&m.assetId===p.assetId));
     const orderBad=!pending||participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.logisticsOrderMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;return denied(()=>parsePayload(savePayload(x)));});
     const bad=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(j=>j.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
     const forged=participants.every((p,i)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===plans[i].id);m.succession.internationalCargoMoves[0].accounts.worldShipmentStock=123;return denied(()=>parsePayload(savePayload(x)));});
     let activeSeller=sellerNext?.id??seller.id,activeBuyer=buyerNext?.id??buyer.id;const afterGroup=consolidate(S);
     const consolidation=!afterGroup.errors.length&&afterGroup.adjustments.internationalCreditEliminated===beforeGroup.adjustments.internationalCreditEliminated&&afterGroup.adjustments.internationalInventoryProfit===beforeGroup.adjustments.internationalInventoryProfit;
     S=parsePayload(savePayload(S));const held=!check(S).length&&participants.every(p=>worldInternationalTradePanel(company(p.to,S),true).includes(t.id));
const chainChecks={chainEvidence:true,chainBalances:true,chainMissing:true,chainInvariant:true,chainRestore:true,chainOrder:true,chainFunding:true,chainGrant:true};
 for(let i=0;i<hops-1;i++){
  const next=[...(sellerChain[i]?[{role:'seller',from:activeSeller,to:sellerChain[i].id,assetId:route.id}]:[]),...(buyerChain[i]?[{role:'buyer',from:activeBuyer,to:buyerChain[i].id,assetId:warehouse.id}]:[])];
  const originalCargo=JSON.stringify(shipment()),expectedNext=next.map(p=>phase8InternationalCargoAccountsAt(shipment(),p.role)),priorGroup=consolidate(S);
  const pp=next.map(p=>startGroupMerger(S,root.id,p.from,p.to));
  for(let j=0;j<Math.max(...pp.map(p=>p.duration));j++){advance();processGroupMergers(S,[]);}
  const dd=pp.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));if(dd.some(p=>p.status!=='completed'))throw Error('chain merger '+JSON.stringify(dd.map(p=>p.issue)));
  chainChecks.chainEvidence&&=next.every((p,j)=>{const asset=phase8InfrastructureAssetById(S,p.assetId),sales=(S.worldExpansion.domesticAssetTransfers??[]).filter(x=>x.assetId===asset.id),m=dd[j].succession;
   return JSON.stringify(m.internationalCargoMoves)===JSON.stringify([{id:t.id,role:p.role,assetId:p.assetId,accounts:expectedNext[j]}])&&m.infrastructureMoves.some(x=>x.id===asset.id)&&phase8InternationalCargoPartyAt(S,shipment(),p.role,m.sourceJournal)===p.from&&phase8InternationalCargoPartyAt(S,shipment(),p.role,m.targetJournal+1)===p.to&&worldDomesticAssetOwnerAt(asset,sales,'J-'+m.sourceJournal,S)===p.from&&worldDomesticAssetOwnerAt(asset,sales,'J-'+m.targetJournal,S)===p.to;});
  chainChecks.chainFunding&&=next.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),l=(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId);return wantLoan?phase8LoanBorrowerAt(S,l)===p.to&&company(p.to,S).loans.some(q=>q.id===l.id&&q.outstanding===l.remaining):!l;});
  chainChecks.chainGrant&&=next.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),a=phase8InfrastructureAssetById(S,p.assetId);return worldInfrastructurePublicLock(S,a)===(!!r.funding?.grant&&ym(S.year,S.month)<r.month+36);});
  chainChecks.chainBalances&&=next.every((p,j)=>Object.entries(expectedNext[j]).every(([k,v])=>acc(company(p.from,S),k)===0&&acc(company(p.to,S),k)===v));
  chainChecks.chainMissing&&=next.every((p,j)=>{const x=structuredClone(S),m=groupMergerPlans(x).find(q=>q.id===pp[j].id);delete m.succession.internationalCargoMoves;delete company(p.to,x).journals.find(q=>q.id===m.succession.targetJournal).mergerInternationalCargo;return denied(()=>parsePayload(savePayload(x)));});
  if(pending)chainChecks.chainOrder&&=next.every((p,j)=>phase8LogisticsOrderPartyAt(S,pending,p.role)===p.to&&dd[j].succession.logisticsOrderMoves.some(m=>m.id===pending.id&&m.role===p.role)&&denied(()=>worldInternationalActOrder(S,p.from,pending.id,p.role==='seller'?'reject':'cancel')));
  if(sellerChain[i])activeSeller=sellerChain[i].id;if(buyerChain[i])activeBuyer=buyerChain[i].id;
  const g=consolidate(S);chainChecks.chainInvariant&&=JSON.stringify(shipment())===originalCargo&&!g.errors.length&&g.adjustments.internationalCreditEliminated===priorGroup.adjustments.internationalCreditEliminated&&g.adjustments.internationalInventoryProfit===priorGroup.adjustments.internationalInventoryProfit;
  S=parsePayload(savePayload(S));chainChecks.chainRestore&&=!check(S).length&&next.every(p=>phase8InternationalCargoPartyAt(S,shipment(),p.role)===p.to);
 }
      while(ym(S.year,S.month)<=shipment().dueAt||ym(S.year,S.month)<(shipment().credit?.dueMonth??0))advance();
     if(stage==='bank_refund'){worldInternationalRefundShipment(S,t.id);}
     else if(stage==='refund'){const f=company(activeSeller,S);post(f,{cash:t.prepaidSeller},{capital:t.prepaidSeller},'返金資金補充','financing',S);worldInternationalSettleCredit(S);}
     else{worldInternationalSettleCredit(S);worldInternationalReceiveShipments(S);worldInternationalSettleCredit(S);}
     const final=shipment();const terminal=['refund','bank_refund'].includes(stage)?final.status==='REFUNDED':final.status==='DELIVERED'&&worldInternationalAdvanceFunded(final);
     const cleared=[activeSeller,activeBuyer].every(id=>PHASE8_INTL_CARGO_ACCOUNTS.every(k=>!acc(company(id,S),k)));
     const cancelled=!pending||((!buyerNext||denied(()=>worldInternationalActOrder(S,buyer.id,pending.id,'cancel')))&&worldInternationalActOrder(S,activeBuyer,pending.id,'cancel').status==='CANCELLED');
     const origin=participants.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),asset=phase8InfrastructureAssetById(S,p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId);return asset.ownerCompanyId===(p.role==='seller'?activeSeller:activeBuyer)&&worldInfrastructurePublicLock(S,asset)===(wantGrant&&ym(S.year,S.month)<r.month+36)&&(wantLoan?phase8InfrastructureLenderEligible(S,loan)&&phase8LoanBorrowerAt(S,loan)===(p.role==='seller'?activeSeller:activeBuyer):phase8CashConstructionOrigin(S,asset,r,r.amount));});
 const funding=participants.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId);return (wantGrant?!!r.funding?.grant:!r.funding?.grant)&&(wantLoan?!!loan&&loan.borrowerId===p.from&&phase8LoanBorrowerAt(S,loan)===(p.role==='seller'?activeSeller:activeBuyer)&&company(p.role==='seller'?activeSeller:activeBuyer,S).loans.some(l=>l.id===loan.id&&l.outstanding===loan.remaining):!loan);});
 const fundingBad=participants.every(p=>{const x=structuredClone(S),r=x.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId);if(wantLoan)r.funding.loanId='BL-1';else if(wantGrant)r.funding.grant++;else r.amount++;return denied(()=>parsePayload(savePayload(x)));});
 await close();
 const continuation=participants.every(p=>{const r=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId);return wantLoan?loan.payments.some(x=>company(p.role==='seller'?activeSeller:activeBuyer,S).journals.some(j=>j.id===x.borrowerJournal)):!loan;});
 const restored=parsePayload(savePayload(S)),valid=!check(restored).length&&!consolidate(restored).errors.length;
     return {accounts,evidence,parties,unchanged,bad,forged,consolidation,held,terminal,cleared,valid,origin,funding,fundingBad,continuation,...Object.fromEntries(Object.entries(chainChecks).filter(([k])=>pending||k!=='chainOrder')),...(coexist?{simultaneous,orderBad,cancelled}:{})};
    }""", [role, stage, coexist, acquisition, hops])
                            expected_count = 26 if coexist else 22
                            assert len(chain_constructed)==expected_count and all(chain_constructed.values()), (hops, stage, role, coexist, acquisition, chain_constructed)
                            print(f"PASS Phase 8 constructed international cargo multi-stage succession hops={hops} coexist={coexist} {stage} {role} {acquisition}: {expected_count}/{expected_count}")

        for international, acquisition in ((False, 'direct'), (True, 'direct'), (False, 'sale'), (False, 'cash'), (True, 'cash'), (False, 'loan'), (True, 'loan'), (False, 'grant'), (True, 'grant'), (False, 'grant_loan'), (True, 'grant_loan'), (True, 'transfer'), (True, 'transfer_sale')):
            for role in ("seller", "buyer", "both"):
                for terminal in (("ship", "cancel", "reject", "credit") if international else ("ship", "cancel", "reject")):
                    order_succession = page.evaluate("""async ([international,role,terminal,acquisition='direct'])=>{
 const transfer=acquisition==='transfer'||acquisition==='transfer_sale',transferSale=acquisition==='transfer_sale';
 S=newWorldGame({country:transfer?'JP':international?'UK':'JP',name:'Logistics order succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;
 const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const make=(name,country)=>initFirm(S,{name,country,industry:'service',seedBase:650000,publicOwnership:true});
 const seller=make('Order seller',transfer?'JP':international?'FR':'JP'),buyer=make('Order buyer',transfer?'US':international?'UK':'JP');
 const sellerNext=role!=='buyer'?make('Order seller successor',seller.country):null,buyerNext=role!=='seller'?make('Order buyer successor',buyer.country):null;
 const build=['cash','loan','grant','grant_loan'].includes(acquisition),wantLoan=['loan','grant_loan'].includes(acquisition),wantGrant=['grant','grant_loan'].includes(acquisition);
 const routeBuilder=build&&sellerNext?make('Route builder',seller.country):null,warehouseBuilder=build&&buyerNext?make('Warehouse builder',buyer.country):null;
 const routeBank=wantLoan&&routeBuilder?make('Route lender',seller.country):null,warehouseBank=wantLoan&&warehouseBuilder?make('Warehouse lender',buyer.country):null;
 const depotSeller=transferSale?make('Previous depot owner','JP'):null;
 const firms=[seller,buyer,sellerNext,buyerNext,routeBuilder,warehouseBuilder,routeBank,warehouseBank,depotSeller].filter(Boolean);
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of firms)executeMADeal(S,root.id,f.id,100,2.5);
 S.year=transfer?1920:wantGrant&&international?2005:2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,...firms]){
  const capital=transfer?localFromBase(10000000,f.country,S):1000000000;
  post(f,{cash:capital},{capital},'試験用資本','financing',S);
  f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;
  if(!f.research.tree.done.includes('production-1'))f.research.tree.done.push('production-1');
  for(const model of f.models)f.plans[model.id]=0;
 }
 seller.plants[0].siteId=transfer?'JP-TOK':international?'FR-PAR':'JP-TOK';seller.plants[0].siteCountry=seller.country;
 buyer.plants[0].siteId=transfer?'US-SEA':international?'UK-LON':'JP-YOK';buyer.plants[0].siteCountry=buyer.country;
 const routeOwner=acquisition==='sale'&&sellerNext?sellerNext:seller,warehouseOwner=acquisition==='sale'&&buyerNext?buyerNext:buyer;
 for(const f of [routeOwner,routeBuilder].filter(Boolean)){f.plants[0].siteId=seller.plants[0].siteId;f.plants[0].siteCountry=seller.country;}
 for(const f of [warehouseOwner,warehouseBuilder].filter(Boolean)){f.plants[0].siteId=buyer.plants[0].siteId;f.plants[0].siteCountry=buyer.country;}
 syncWorldIdentities(S);
 const put=(f,id,q,v)=>{f=company(f.id,S);post(f,{materials:v},{cash:v},'試験用調達','operating',S);const old=f.stock[id]??{q:0,v:0};f.stock[id]={q:old.q+q,v:old.v+v};};
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 const contracts=[];
 const fundTax=()=>{if(wantGrant)for(const f of [routeBuilder,warehouseBuilder].filter(Boolean)){
  const payer=company(f.id,S),tax=20000000;post(payer,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);payer.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});
 }};
 if(wantGrant){fundTax();await close();}
 const startBuild=(builder,customer,kind,profileId,bank)=>{
  builder=company(builder.id,S);customer=company(customer.id,S);
  const terms=worldConstructionTerms(S,kind,profileId);
  builder.staff.production=15;builder.staffTarget.production=15;
  put(builder,'PRD-E14',1,300);
  for(const key of terms.equipment)put(builder,key,1,400);
  put(builder,'PRD-M03',4,80);put(builder,'PRD-M09',4,40);
  worldInstallConstructionMachine(S,builder.id,builder.plants[0].id);
  const c=worldPlaceConstructionContract(S,customer.id,{kind,profileId,buyerPlantId:customer.plants[0].id,sellerId:builder.id,sellerPlantId:builder.plants[0].id,feeBase:40000,...(wantLoan||wantGrant?{grantRequested:wantGrant,bankId:bank?.id??null,loanBase:wantLoan?10000:0}:{})});
  worldAcceptConstructionContract(S,builder.id,c.id);contracts.push(c);return c;
 };
 const rc=routeBuilder?startBuild(routeBuilder,seller,international?'IR':'DR',international?'FR-UK-CHANNEL-1994':'JP-SHIMBASHI-YOKOHAMA',routeBank):null;
 const wc=warehouseBuilder?startBuild(warehouseBuilder,buyer,international?'IW':'DW',international?'FR-UK-CHANNEL-1994':'JP-YOKOHAMA-SHINKO',warehouseBank):null;
 if(contracts.length){await close();await close();if(contracts.some(c=>S.worldExpansion.constructionContracts.find(x=>x.id===c.id).status!=='COMPLETE'))throw Error('construction incomplete');}
 const built=c=>phase8InfrastructureAssetById(S,S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id).assetId);
 if(transfer){for(const id of ['PRD-E16','PRD-E17','PRD-E18','PRD-E20'])put(seller,id,1,1000);put(seller,'PRD-R04',100,1000);put(seller,'PRD-M14',20,2000);put(buyer,'PRD-E21',1,1000);}
 else if(international){if(!rc)put(routeOwner,'PRD-E15',1,2500);put(seller,'PRD-M16',30,300);}
 else{if(!rc){put(routeOwner,'PRD-E16',1,1200);put(routeOwner,'PRD-E17',1,300);}put(seller,'PRD-R04',100,500);}
 put(seller,'PRD-R19',12,600);if(!wc)put(warehouseOwner,'PRD-E20',1,200);
 let depot=null,depotSale=null;
 if(transfer){
  const f=company(seller.id,S),terminal={id:'P'+S.seq++,name:'Transfer depot plant',siteId:'JP-YOK',siteCountry:'JP',capacity:15,kind:'assembly',scale:'small',condition:100,focus:'all',construction:null,lastProduced:0,lastUtilization:0};
  const cost=localFromBase(siteInvestmentQuote('JP-YOK','small','assembly',S),'JP',S);
  post(f,{ppe:cost},{cash:cost},'試験用の有償荷役拠点','investing',S);f.plants.push(terminal);syncPlant(f);syncWorldIdentities(S);
  if(transferSale){
   const old=company(depotSeller.id,S);old.plants[0].siteId='JP-YOK';old.plants[0].siteCountry='JP';syncWorldIdentities(S);
   put(old,'PRD-E20',1,1000);
   depot=worldInstallDomesticWarehouse(S,old.id,old.plants[0].id,'JP-YOKOHAMA-SHINKO');
   depotSale=worldTransferDomesticAsset(S,{kind:'warehouse',assetId:depot.id,fromCompanyId:old.id,toCompanyId:f.id,toPlantId:terminal.id});
  }else depot=worldInstallDomesticWarehouse(S,f.id,terminal.id,'JP-YOKOHAMA-SHINKO');
  if(role==='both'){
   const b=company(buyer.id,S),p={...terminal,id:'P'+S.seq++,name:'Second buyer plant',siteId:'US-SEA',siteCountry:'US'};
   post(b,{ppe:localFromBase(siteInvestmentQuote('US-SEA','small','assembly',S),'US',S)},{cash:localFromBase(siteInvestmentQuote('US-SEA','small','assembly',S),'US',S)},'試験用の有償受入拠点','investing',S);
   b.plants.push(p);syncPlant(b);syncWorldIdentities(S);
  }
 }
 const profile=transfer?'JP-US-YOKOHAMA-TRANSFER':'FR-UK-CHANNEL-1994';
 const route=rc?built(rc):international?worldInternationalRegisterRoute(S,seller.id,profile):worldRegisterDomesticRoute(S,routeOwner.id,'JP-TOK','JP-YOK',29,'VERIFIED','JP-SHIMBASHI-YOKOHAMA');
 const warehouse=wc?built(wc):international?worldInternationalInstallWarehouse(S,buyer.id,buyer.plants[0].id,profile):worldInstallDomesticWarehouse(S,warehouseOwner.id,warehouseOwner.plants[0].id,'JP-YOKOHAMA-SHINKO');
 const saleRows=[];
 if(routeOwner!==seller)saleRows.push(worldTransferDomesticAsset(S,{kind:'route',assetId:route.id,fromCompanyId:routeOwner.id,toCompanyId:seller.id,toPlantId:seller.plants[0].id}));
 if(warehouseOwner!==buyer)saleRows.push(worldTransferDomesticAsset(S,{kind:'warehouse',assetId:warehouse.id,fromCompanyId:warehouseOwner.id,toCompanyId:buyer.id,toPlantId:buyer.plants[0].id}));
 const sid=seller.id,bid=buyer.id,rootId=root.id;
 const participants=[...(sellerNext?[{role:'seller',from:sid,to:sellerNext.id,assetId:route.id}]:[]),...(buyerNext?[{role:'buyer',from:bid,to:buyerNext.id,assetId:warehouse.id}]:[])];
 const place=()=>international?worldInternationalPlaceOrder(S,bid,{routeId:route.id,warehouseId:warehouse.id,productId:transfer?'PRD-M14':'PRD-R19',quantity:2,...(transfer?{cargoLitres:8}:{}),unitPriceSeller:100,maxPaymentBuyer:100000,paymentDays:terminal==='credit'?90:0}):worldPlaceDomesticOrder(S,bid,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:2,unitPrice:100,maxFreight:100000});
 const act=(actor,id,action)=>international?worldInternationalActOrder(S,actor,id,action):worldActOnDomesticOrder(S,actor,id,action);
 const row=id=>(international?S.worldExpansion.internationalOrders:S.worldExpansion.domesticOrders).find(o=>o.id===id);
 const cargo=id=>(international?S.worldExpansion.internationalShipments:S.worldExpansion.domesticShipments).find(t=>t.orderId===id);
 const denied=fn=>{try{fn();return false;}catch{return true}};
 let order=place();
 const eligible=participants.every(p=>phase8LogisticsOrderMoves(S,company(p.from,S),company(p.to,S))?.some(m=>m.id===order.id&&m.role===p.role&&m.assetId===p.assetId));
 const selfGuard=participants.every(p=>phase8LogisticsOrderMoves(S,company(p.from,S),company(p.role==='seller'?bid:sid,S))===null);
 const noPrematurePayment=!cargo(order.id)&&!acc(company(bid,S),'worldSupplierAdvances')&&!acc(company(sid,S),'worldCustomerAdvances')&&!acc(company(sid,S),'worldShipmentStock');
 const transferGuards={};
 if(transfer){
  const w=S.worldExpansion,r=w.internationalRoutes[route.id],d=w.domesticWarehouses[depot.id];
  const unavailable=structuredClone(S),ud=unavailable.worldExpansion.domesticWarehouses[d.id];
  ud.retiredAt=ym(S.year,S.month);
  transferGuards.retiredDepot=!phase8TransferOrderNetworkSafe(unavailable.worldExpansion,unavailable.worldExpansion.internationalRoutes[r.id]);
  const foreign=structuredClone(S);foreign.worldExpansion.domesticWarehouses[d.id].ownerCompanyId=bid;
  transferGuards.wrongOwner=!phase8TransferOrderNetworkSafe(foreign.worldExpansion,foreign.worldExpansion.internationalRoutes[r.id]);
  const busy=structuredClone(S);
  worldInternationalActOrder(busy,sid,order.id,'approve');
  const m=ym(busy.year,busy.month)+1;busy.year=Math.floor(m/12);busy.month=m%12+1;
  applyWorldHistory(busy);syncWorldIdentities(busy);worldInternationalResolveOrders(busy);
  transferGuards.outstandingBlocked=busy.worldExpansion.internationalShipments.some(t=>t.routeId===r.id&&t.status==='IN_TRANSIT')&&!phase8TransferOrderNetworkSafe(busy.worldExpansion,busy.worldExpansion.internationalRoutes[r.id]);
 }
 const plans=participants.map(p=>startGroupMerger(S,rootId,p.from,p.to));
 if(plans.some(p=>p.duration!==plans[0].duration))throw Error('fixture merger periods differ '+JSON.stringify(plans));
 for(let n=0;n<plans[0].duration-1;n++){
  await close();const old=row(order.id);
  if(old.status!=='OPEN')throw Error('unexpected early order result '+old.status);
  act(bid,old.id,'cancel');order=place();
 }
 if(international&&role==='both'&&terminal==='credit'&&acquisition==='direct'){
  const trial=structuredClone(S);
  worldInternationalActOrder(trial,bid,order.id,'cancel');
  const rolling=worldInternationalPlaceOrder(trial,bid,{routeId:route.id,warehouseId:warehouse.id,productId:'PRD-R19',quantity:2,
    unitPriceSeller:100,maxPaymentBuyer:100000,orderDay:1,paymentDays:90,agreement:worldFreightTerms(3,1,4)});
  worldInternationalActOrder(trial,sid,rolling.id,'approve');worldInternationalResolveOrders(trial,[]);
  if(rolling.status!=='FILLED')throw Error('継続国際輸送の初回出荷 '+rolling.result);
  processGroupMergers(trial,[]);
  const next=parsePayload(savePayload(trial)),w=next.worldExpansion;
  const ticket=w.internationalShipments.find(t=>t.orderId===rolling.id);
  if(!ticket.credit||ticket.credit.paidAt!==null||participants.some(p=>phase8InternationalCargoPartyAt(next,ticket,p.role)!==p.to))
   throw Error('未決済国際貨物の両社承継');
  next.monthCommitted=ym(next.year,next.month);
  if(++next.month===13){next.month=1;next.year++;}
  applyWorldHistory(next);syncWorldIdentities(next);worldRenewFreight(next,true,[]);
  const child=w.internationalOrders.find(o=>o.agreement?.previous===rolling.id);
  if(!child||participants.some(p=>child[p.role+'Id']!==p.to)||child.agreement.months!==2||child.paymentTerms.paymentDays!==90||child.agreement.maxTransit!==4)
   throw Error('国際輸送の契約期間と決済条件の承継');
  parsePayload(savePayload(next));
 }
 const oid=order.id,original=JSON.parse(JSON.stringify(order));
 if(terminal==='ship')act(sid,oid,'approve');
 await close();
 const completed=plans.map(p=>groupMergerPlans(S).find(x=>x.id===p.id));
 if(completed.some(p=>p.status!=='completed'))throw Error('merger '+completed.map(p=>p.status+' '+p.issue).join(' / '));
 const next=row(oid);
 const carried=participants.every((p,i)=>{
  const move=completed[i].succession.logisticsOrderMoves?.find(x=>x.id===oid&&x.role===p.role),asset=phase8InfrastructureAssetById(S,p.assetId);
  return move?.assetId===p.assetId&&asset.ownerCompanyId===p.to&&next.status==='OPEN';
 });
 const history=participants.every((p,i)=>phase8LogisticsOrderPartyAt(S,next,p.role,completed[i].succession.sourceJournal)===p.from&&phase8LogisticsOrderPartyAt(S,next,p.role,completed[i].succession.targetJournal+1)===p.to);
 const immutable=Object.keys(original).filter(k=>!['sellerDecision','decisionAt'].includes(k)).every(k=>JSON.stringify(next[k])===JSON.stringify(original[k]));
 const approval=terminal==='ship'?next.sellerDecision==='MANUAL'&&next.decisionAt===original.placedAt:next.sellerDecision===null;
 const missing=participants.every((p,i)=>{
  const bad=structuredClone(S),m=groupMergerPlans(bad).find(x=>x.id===plans[i].id);delete m.succession.logisticsOrderMoves;
  return denied(()=>parsePayload(savePayload(bad)));
 });
 const forged=participants.every((p,i)=>{
  const bad=structuredClone(S),m=groupMergerPlans(bad).find(x=>x.id===plans[i].id);m.succession.logisticsOrderMoves[0].assetId='DR-1';
  return denied(()=>parsePayload(savePayload(bad)));
 });
 const acquisitionAudit={};
 if(acquisition==='sale'||build){
  acquisitionAudit.originCount=(build?contracts:saleRows).length===participants.length;
  acquisitionAudit.originEvidence=build?contracts.every(c=>{const r=S.worldExpansion.constructionReceipts.find(x=>x.contractId===c.id);return wantLoan?phase8InfrastructureLenderEligible(S,(S.worldExpansion.bankLoans??[]).find(l=>l.id===r.funding?.loanId)):phase8CashConstructionOrigin(S,phase8InfrastructureAssetById(S,r.assetId),r,r.amount)}):saleRows.every(e=>phase8DomesticSaleEvidence(S,e));
  acquisitionAudit.originBasis=participants.every((p,i)=>{
   const e=build?S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId):saleRows.find(e=>e.assetId===p.assetId),m=completed[i].succession.infrastructureMoves.find(m=>m.id===p.assetId);
   return build?(wantLoan?m?.loanId===e.funding?.loanId:m?.cashConstructionReceiptId===e.id)&&m.gross===e.amount:m?.saleId===e.id&&m.gross===e.net&&worldDomesticAssetOwnerAt(phase8InfrastructureAssetById(S,p.assetId),S.worldExpansion.domesticAssetTransfers.filter(x=>x.assetId===p.assetId),e.id,S)===p.from;
  });
  acquisitionAudit.doubleMissing=participants.every((p,i)=>{
   const bad=structuredClone(S),m=groupMergerPlans(bad).find(x=>x.id===plans[i].id);
   delete m.succession.logisticsOrderMoves;delete company(p.to,bad).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;
   return denied(()=>parsePayload(savePayload(bad)));
  });
 }
 if(wantLoan||wantGrant){
  acquisitionAudit.fundingEvidence=participants.every(p=>{
   const e=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===e?.funding?.loanId);
   return !!e?.funding&&((e.funding.grant>0)===wantGrant)&&worldInfrastructurePublicLock(S,phase8InfrastructureAssetById(S,p.assetId))===wantGrant
    &&(wantLoan?!!loan&&loan.borrowerId===p.from&&phase8LoanBorrowerAt(S,loan)===p.to&&loan.remaining>0&&company(p.to,S).loans.some(l=>l.id===loan.id&&l.outstanding===loan.remaining):!loan&&e.funding.loanId===null);
  });
  acquisitionAudit.fundingTamper=participants.every(p=>{
   const bad=structuredClone(S),r=bad.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId);if(wantLoan)r.funding.loanId='BL-1';else r.funding.grant++;
   return denied(()=>parsePayload(savePayload(bad)));
  });
 }
 if(transfer){
  const d=S.worldExpansion.domesticWarehouses[depot.id],sr=completed[participants.findIndex(p=>p.role==='seller')];
  acquisitionAudit.depotOwner=d.ownerCompanyId===(sellerNext?.id??sid);
  acquisitionAudit.depotLink=S.worldExpansion.internationalRoutes[route.id].transferWarehouseId===d.id;
  acquisitionAudit.depotOrigin=transferSale?phase8DomesticSaleEvidence(S,depotSale)&&phase8DirectTransshipmentOrigin(S,d,depotSale.gross):!!phase8DirectTransshipmentOrigin(S,d,d.assetValue);
  acquisitionAudit.depotEvidence=!sellerNext||sr.succession.infrastructureMoves.some(m=>m.id===d.id&&(transferSale?m.saleId===depotSale.id&&m.gross===depotSale.net:m.direct===true));
  if(transferSale)acquisitionAudit.depotSaleHistory=worldDomesticAssetOwnerAt(d,[depotSale],d.id,S)===depotSeller.id&&worldDomesticAssetOwnerAt(d,[depotSale],depotSale.id,S)===sid;
  acquisitionAudit.orderDoubleMissing=participants.every((p,i)=>{const bad=structuredClone(S),m=groupMergerPlans(bad).find(x=>x.id===plans[i].id);delete m.succession.logisticsOrderMoves;delete company(p.to,bad).journals.find(j=>j.id===m.succession.targetJournal).mergerLogisticsOrders;return denied(()=>parsePayload(savePayload(bad)));});
  acquisitionAudit.depotMissing=!sellerNext||(()=>{const bad=structuredClone(S),m=groupMergerPlans(bad).find(x=>x.id===sr.id);m.succession.infrastructureMoves=m.succession.infrastructureMoves.filter(x=>x.id!==d.id);company(sellerNext.id,bad).journals.find(j=>j.id===m.succession.targetJournal).mergerInfrastructureAssets=m.succession.infrastructureMoves;return denied(()=>parsePayload(savePayload(bad)));})();
 }
 const oldAuth=participants.every(p=>denied(()=>act(p.from,oid,p.role==='seller'?'reject':'cancel')));
 const ui=participants.every(p=>(international?worldInternationalTradePanel(company(p.to,S),true):worldDomesticLogisticsPanel(company(p.to,S),true)).includes(oid));
 const beforeRestore=!check(S).length&&!consolidate(S).errors.length&&!cargo(oid);
 S=parsePayload(savePayload(S));
 const effectiveSeller=sellerNext?.id??sid,effectiveBuyer=buyerNext?.id??bid,shipping=terminal==='ship'||terminal==='credit';
 if(terminal==='credit')act(effectiveSeller,oid,'approve');
 else if(terminal==='cancel')act(effectiveBuyer,oid,'cancel');
 else if(terminal==='reject')act(effectiveSeller,oid,'reject');
 await close();
 const result=row(oid),t=cargo(oid);
 const outcome=shipping?['FILLED','PARTIAL'].includes(result.status)&&t?.sellerId===effectiveSeller&&t?.buyerId===effectiveBuyer:result.status===(terminal==='cancel'?'CANCELLED':'REJECTED')&&!t;
 if(shipping&&!outcome)throw Error('dispatch: '+JSON.stringify(result));
 const closed=Number.isSafeInteger(result.closedSequence)&&completed.every(p=>p.succession.targetJournal<result.closedSequence);
 let delivered=true;const creditAudit={};
 if(terminal==='credit'){
  creditAudit.deferred=!!t.credit&&t.credit.paidAt===null&&t.credit.dueMonth>t.dispatchedAt;
  creditAudit.approvedBySuccessor=result.sellerDecision==='MANUAL'&&result.decisionAt>original.placedAt;
 }
 if(shipping){await close();if(transfer){acquisitionAudit.railArrival=Number.isSafeInteger(cargo(oid)?.transfer?.arrivedAt);for(let n=0;n<7&&cargo(oid)?.status==='IN_TRANSIT';n++)await close();acquisitionAudit.seaBoarded=Number.isSafeInteger(cargo(oid)?.transfer?.boardedAt);acquisitionAudit.depotReleased=worldDomesticWarehouseReservations(S.worldExpansion,depot.id)===0;}delivered=cargo(oid)?.status==='DELIVERED';}
 if(terminal==='credit'){
  const claim=cargo(oid),sellerFirm=company(effectiveSeller,S),buyerFirm=company(effectiveBuyer,S);
  creditAudit.claims=transfer?claim.status==='DELIVERED'&&claim.credit.paidAt!==null&&!acc(sellerFirm,'worldInternationalReceivable')&&!acc(buyerFirm,'worldInternationalPayable')&&!acc(buyerFirm,'worldInternationalDutyPayable'):claim.status==='DELIVERED'&&claim.credit.paidAt===null&&acc(sellerFirm,'worldInternationalReceivable')===claim.prepaidSeller
   &&acc(buyerFirm,'worldInternationalPayable')===-claim.prepaidBuyer&&acc(buyerFirm,'worldInternationalDutyPayable')===-(claim.dutyBuyer??0);
  S=parsePayload(savePayload(S));
  for(let i=0;i<4&&cargo(oid).credit.paidAt===null;i++)await close();
  const paid=cargo(oid),b=company(effectiveBuyer,S),f=company(effectiveSeller,S);
  creditAudit.paid=paid.credit.paidAt!==null&&paid.credit.paidAt>=paid.credit.dueMonth&&!!b.journals.find(j=>j.id===paid.credit.journal)
   &&!acc(f,'worldInternationalReceivable')&&!acc(b,'worldInternationalPayable')&&!acc(b,'worldInternationalDutyPayable');
 }
 const settled=!acc(company(effectiveBuyer,S),'worldSupplierAdvances')&&!acc(company(effectiveSeller,S),'worldCustomerAdvances')&&!acc(company(effectiveSeller,S),'worldShipmentStock');
 if(wantLoan||wantGrant)acquisitionAudit.fundingContinuation=participants.every(p=>{
  const e=S.worldExpansion.constructionReceipts.find(r=>r.assetId===p.assetId),loan=(S.worldExpansion.bankLoans??[]).find(l=>l.id===e?.funding?.loanId);
  return worldInfrastructurePublicLock(S,phase8InfrastructureAssetById(S,p.assetId))===wantGrant&&(wantLoan?!!loan&&phase8LoanBorrowerAt(S,loan)===p.to&&loan.payments.some(x=>company(p.to,S).journals.some(j=>j.id===x.borrowerJournal)):!loan);
 });
 const clean=!check(S).length&&!consolidate(S).errors.length&&!check(parsePayload(savePayload(S))).length;
 return {eligible,selfGuard,noPrematurePayment,carried,history,immutable,approval,missing,forged,oldAuth,ui,beforeRestore,outcome,closed,delivered,settled,clean,...creditAudit,...acquisitionAudit,...transferGuards};
}""", [international, role, terminal, acquisition])
                    expected = (21 if terminal == "credit" else 17) + (0 if acquisition == "direct" else 4) + (3 if acquisition in ("loan", "grant", "grant_loan") else 0)
                    if acquisition in ("transfer", "transfer_sale"):
                        expected = ({"ship": 29, "cancel": 26, "reject": 26, "credit": 33}[terminal]
                                    + (1 if acquisition == "transfer_sale" else 0))
                    assert len(order_succession) == expected and all(order_succession.values()), (international, role, terminal, acquisition, order_succession)
                    print(f"PASS Phase 8 open logistics order {'international' if international else 'domestic'} {role} {terminal}{'' if acquisition == 'direct' else ' ' + acquisition}: {expected}/{expected}")

        eu_regulatory=page.evaluate("""()=>{const result={};
 const rule=phase8MAConcentrationProfile('DE',ym(2004,3));
 result.date=phase8MAConcentrationProfile('DE',ym(2004,2))===null&&rule?.region==='EU'&&phase8MAConcentrationProfile('FR',ym(2004,3))===rule;
 result.other=phase8MAConcentrationProfile('JP',ym(2004,3))===null;
 const held=(h,d)=>phase8ConcentrationHeld(rule,BigInt(h),BigInt(d),0n,1n);
 result.low=!held(999,400);
 result.middle=!held(1000,249)&&held(1000,250)&&!held(2000,249)&&held(2000,250);
 result.high=!held(2001,149)&&held(2001,150);
 result.unchanged=!held(9000,0);
 for(const country of ['DE','FR']){
  const s=newWorldGame({country,name:'EU concentration review'}),buyer=company(s.playerId,s);
  const make=name=>initFirm(s,{name,country,industry:buyer.industry,seedBase:650000,publicOwnership:true});
  const target=make('Target'),peer=make('Peer');syncWorldIdentities(s);
  for(const f of s.firms)f.monthly.sales=0;
  s.year=2004;s.month=3;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
  buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;
  const q=phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000),before=JSON.stringify(s);
  let reject=false;try{maQuote(s,buyer,target,70,2.5)}catch(e){reject=e.message.includes('EUの競争審査')}
  result[country+'_hold']=q.status==='held'&&q.deltaHHI===150&&q.postHHI===6800&&reject&&JSON.stringify(s)===before;
  result[country+'_partial']=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
  peer.monthly.sales=100000;
  result[country+'_screen']=maQuote(s,buyer,target,70,2.5).regulation.status==='screened';
 }
 return result;
}""")
        assert len(eu_regulatory)==12 and all(eu_regulatory.values()),eu_regulatory
        print("PASS Phase 8 DE/FR EU structural competition review: 12/12")
        uk_eu_regulatory = page.evaluate("""()=>{
 const state=newWorldGame({country:'UK',name:'UK EU merger review'}),buyer=company(state.playerId,state);
 const make=name=>initFirm(state,{name,country:'UK',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peer=make('Peer');syncWorldIdentities(state);
 for(const firm of state.firms)firm.monthly.sales=0;
 buyer.monthly.sales=15000;target.monthly.sales=5000;peer.monthly.sales=80000;
 const review=(s,year,month)=>{
  s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);
  return phase8MARegulatoryReview(s,company(buyer.id,s),company(target.id,s),'PUBLIC',700000);
 };
 const before=review(state,2004,2),first=review(state,2004,3),snapshot=JSON.stringify(state);
 let refused=false;
 try{maQuote(state,buyer,target,70,2.5);}catch(e){refused=e.message.includes('EUの競争審査')&&JSON.stringify(state)===snapshot;}
 const transition=review(state,2020,2),december=review(state,2020,12);
 const restored=parsePayload(savePayload(state));
 const after=review(restored,2021,1);
 return {
  before:before.status==='unreviewed',
  first:first.status==='held'&&first.postHHI===6800&&first.deltaHHI===150&&first.source===WORLD_MA_EU_2004.source,
  refused,transition:transition.status==='held',december:december.status==='held',
  after:after.status==='unreviewed',saved:!check(restored).length
 };
}""")
        assert len(uk_eu_regulatory) == 7 and all(uk_eu_regulatory.values()), uk_eu_regulatory
        print("PASS UK historical EU structural competition review: 7/7")
        nz_regulatory=page.evaluate("""()=>{
 const rule=phase8MAConcentrationProfile('NZ',ym(2022,6)),out={};
 out.date=phase8MAConcentrationProfile('NZ',ym(2022,5))===null&&rule?.region==='NZ'&&rule.from===ym(2022,6);
 const held=(m,c,d=1)=>phase8ConcentrationHeld(rule,0n,BigInt(d),BigInt(m),100n,BigInt(c));
 out.lowCR3=!held(39,69)&&held(40,69);
 out.highCR3=!held(19,70)&&held(20,70);
 out.unchanged=!held(50,90,0);
 const s=newWorldGame({country:'NZ',name:'NZ competition review'}),buyer=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'NZ',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peers=Array.from({length:6},(_,i)=>make('Peer '+i));syncWorldIdentities(s);
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 const sales=(b,t,ps)=>{for(const f of s.firms)f.monthly.sales=0;buyer.monthly.sales=b;target.monthly.sales=t;peers.forEach((p,i)=>p.monthly.sales=ps[i]??0);};
 const review=()=>phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);
 set(2022,5);sales(10,10,[40,20,20]);out.before=review().status==='unreviewed';
 set(2022,6);const q=review();out.exactHigh=q.status==='held'&&q.combinedShare===20&&q.top3Share===80&&q.deltaHHI===200&&q.source===rule.source;
 const snapshot=JSON.stringify(s);let refused=false;try{maQuote(s,buyer,target,70,2.5)}catch(e){refused=e.message.includes('ニュージーランドの競争審査')};
 out.atomic=refused&&JSON.stringify(s)===snapshot;
 out.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 sales(9,10,[41,20,20]);out.below20=review().status==='screened'&&review().combinedShare===19;
 sales(19,20,[15,15,11,10,10]);out.below40=review().status==='screened'&&review().top3Share===69&&review().combinedShare===39;
 sales(20,20,[14,15,11,10,10]);out.exact40=review().status==='held'&&review().top3Share===69;
 sales(19,20,[16,15,10,10,10]);out.exact70=review().status==='held'&&review().top3Share===70;
 const restored=parsePayload(savePayload(s));const again=phase8MARegulatoryReview(restored,company(buyer.id,restored),company(target.id,restored),'PUBLIC',700000);
 out.saved=!check(restored).length&&again.status==='held'&&again.top3Share===70;
 sales(0,0,[]);out.noData=review().status==='unreviewed';
 return out;
}""")
        assert len(nz_regulatory)==14 and all(nz_regulatory.values()),nz_regulatory
        print("PASS NZ 2022 concentration review: 14/14")
        sg_regulatory=page.evaluate("""()=>{
 const rule=phase8MAConcentrationProfile('SG',ym(2022,2)),out={};
 out.date=phase8MAConcentrationProfile('SG',ym(2022,1))===null&&rule?.region==='SG'&&rule.from===ym(2022,2);
 const held=(m,c,d=1)=>phase8ConcentrationHeld(rule,0n,BigInt(d),BigInt(m),100n,BigInt(c));
 out.lowCR3=!held(39,69)&&held(40,69);
 out.highCR3=!held(19,70)&&held(20,70);
 out.unchanged=!held(50,90,0);
 const s=newWorldGame({country:'SG',name:'Singapore competition review'}),buyer=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'SG',industry:buyer.industry,seedBase:650000,publicOwnership:true});
 const target=make('Target'),peers=Array.from({length:6},(_,i)=>make('Peer '+i));syncWorldIdentities(s);
 const set=(year,month)=>{s.year=year;s.month=month;s.monthCommitted=ym(year,month)-1;applyWorldHistory(s);syncWorldIdentities(s);};
 const sales=(b,t,ps)=>{for(const f of s.firms)f.monthly.sales=0;buyer.monthly.sales=b;target.monthly.sales=t;peers.forEach((p,i)=>p.monthly.sales=ps[i]??0);};
 const review=()=>phase8MARegulatoryReview(s,buyer,target,'PUBLIC',700000);
 set(2022,1);sales(10,10,[40,20,20]);out.before=review().status==='unreviewed';
 set(2022,2);const q=review();out.exactHigh=q.status==='held'&&q.combinedShare===20&&q.top3Share===80&&q.deltaHHI===200&&q.source===rule.source;
 const snapshot=JSON.stringify(s);let refused=false;try{maQuote(s,buyer,target,70,2.5)}catch(e){refused=e.message.includes('シンガポールの競争審査')};
 out.atomic=refused&&JSON.stringify(s)===snapshot;
 out.partial=maQuote(s,buyer,target,30,2.5).regulation.status==='screened';
 sales(9,10,[41,20,20]);out.below20=review().status==='screened'&&review().combinedShare===19;
 sales(19,20,[15,15,11,10,10]);out.below40=review().status==='screened'&&review().top3Share===69&&review().combinedShare===39;
 sales(20,20,[14,15,11,10,10]);out.exact40=review().status==='held'&&review().top3Share===69;
 sales(19,20,[16,15,10,10,10]);out.exact70=review().status==='held'&&review().top3Share===70;
 const restored=parsePayload(savePayload(s));const again=phase8MARegulatoryReview(restored,company(buyer.id,restored),company(target.id,restored),'PUBLIC',700000);
 out.saved=!check(restored).length&&again.status==='held'&&again.top3Share===70;
 sales(0,0,[]);out.noData=review().status==='unreviewed';
 return out;
}""")
        assert len(sg_regulatory)==14 and all(sg_regulatory.values()),sg_regulatory
        print("PASS Singapore 2022 concentration review: 14/14")

        browser.close()
    print(f"Phase 8 competitive quotes: {len(CASES)}/{len(CASES)} passed")

if __name__ == "__main__":
    main()
