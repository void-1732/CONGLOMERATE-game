"""Phase 9 structural traceability and offline 12-month replay.

This test is not the 174-item final acceptance. It verifies all IDs are
tracked, evidence paths exist and a saved world can be replayed offline.
"""
import argparse
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def audit_matrix(require_accepted=False):
    data = json.loads((ROOT / "docs/WORLD_ECONOMY_ACCEPTANCE.json").read_text(encoding="utf-8"))
    rows = data["items"]
    assert [r["id"] for r in rows] == list(range(1,175))
    counts = {}
    for row in rows:
        status = row["status"]
        assert status in {"OPEN_SCOPE","CANDIDATE_EVIDENCE","UNMAPPED","ACCEPTED"}, row
        counts[status] = counts.get(status,0) + 1
        assert len(row["evidence"]) == len(set(row["evidence"])), row
        for evidence in row["evidence"]:
            assert evidence.startswith("tests/") and (ROOT / evidence).is_file(), row
        if status == "ACCEPTED":
            assert row["evidence"] and row.get("reviewed_sha") and row.get("run_url") and row.get("review_note"), row
    print("TRACEABILITY (not acceptance)", json.dumps(counts), flush=True)
    if require_accepted:
        assert counts.get("ACCEPTED",0) == 174, counts


def test_replay():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,args=["--no-sandbox"])
        context = browser.new_context(offline=True)
        page = context.new_page()
        errors, external = [], []
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda r:external.append(r.url) if r.url.startswith(("http://","https://","ws://","wss://")) else None)
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        opening = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Opening firms'}),r=parsePayload(savePayload(s));
const counts=Object.fromEntries(Object.keys(s.world).map(c=>[c,s.firms.filter(f=>!f.player&&f.country===c).length]));
const extra=s.firms.filter(f=>f.name.includes(' 初期'));
return {count:s.firms.length===58,coverage:Object.values(counts).every(n=>n>0),
  allocation:counts.CN>=2&&counts.RU>=2,paid:extra.length===28&&extra.every(f=>f.journals.some(j=>j.text==='事業設備・施設の取得'&&j.amount>0)&&f.plants.every(p=>p.capacity>0)),
  unique:new Set(s.firms.map(f=>f.id)).size===s.firms.length,
  restore:r.firms.length===s.firms.length&&!check(r).length&&!consolidate(r).errors.length};
}""")
        assert all(opening.values()), opening
        print("PASS initial world firm and facility allocation:", len(opening), flush=True)
        diffusion = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Technology diffusion'}),source=company(s.playerId,s);
const local=s.firms.find(f=>f!==source&&f.country==='JP'),foreign=s.firms.find(f=>f.country==='US');
const tech=TECH_NODES.find(n=>!n.special&&!source.research.tree.done.includes(n.id)
 &&n.prereq.every(id=>source.research.tree.done.includes(id)));
s.year=Math.max(1900,tech.year);s.month=1;
applyWorldHistory(s);syncWorldIdentities(s);
source.research.tree.active=[{id:tech.id,progress:tech.cost-.001}];
source.rnd.budgetBase=10000;
progressTechTree(s,source,[]);
const earned=s.worldExpansion.technologyAdoptions[tech.id].JP.firmId===source.id;
const early=worldTechnologyLearningBoost(s,local,tech)===0;
s.year+=2;
const domestic=worldTechnologyLearningBoost(s,local,tech)===.2;
s.year+=3;
foreign.marketPresence=foreign.marketPresence.filter(code=>code!=='JP');
const disconnected=worldTechnologyLearningBoost(s,foreign,tech)===0;
foreign.marketPresence.push('JP');
const overseas=worldTechnologyLearningBoost(s,foreign,tech)===.1;
const inconsistent=structuredClone(s);
inconsistent.worldExpansion.technologyAdoptions[tech.id].JP.firmId=foreign.id;
let rejectsWrongOrigin=false;
try{worldValidateTechnologyAdoptions(inconsistent)}catch(e){rejectsWrongOrigin=true}
return {earned,early,domestic,disconnected,overseas,rejectsWrongOrigin};
}""")
        assert all(diffusion.values()), diffusion
        print("PASS technology diffusion: actual research completion, domestic and foreign timing, and origin audit")
        macro_inputs = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Macro integration'}),f=company(s.playerId,s);
const before=worldMacroInputs(s),initial=structuredClone(s),q=worldPhase3ConsumerQuote(s,'MKT-14','PRD-C01');
post(f,{rndExpense:1000},{cash:1000},'検証用研究費','operating',s);
post(f,{ppe:2000},{cash:2000},'検証用設備投資','investing',s);
post(f,{taxExpense:300},{taxDue:300},'検証用税費用','operating',s);
const inputs=worldMacroInputs(s),baseInputs=worldMacroInputs(initial);
const a=structuredClone(initial),b=structuredClone(initial);
worldMacroApply(a,baseInputs);worldMacroApply(b,inputs);
const noShock=structuredClone(initial),surplus=structuredClone(initial),deficit=structuredClone(initial),inflow=structuredClone(initial),highRate=structuredClone(initial),highInflation=structuredClone(initial);
const positive=structuredClone(baseInputs),negative=structuredClone(baseInputs),capital=structuredClone(baseInputs);
positive.US.trade+=10000000;negative.US.trade-=10000000;capital.US.capital+=10000000;
highRate.world.US.rate+=.05;highInflation.world.US.inflation+=.05;
worldMacroApply(noShock,baseInputs);worldMacroApply(surplus,positive);worldMacroApply(deficit,negative);worldMacroApply(inflow,capital);worldMacroApply(highRate,baseInputs);worldMacroApply(highInflation,baseInputs);
worldMatchLedgerCurrencyRates(b);
const c=structuredClone(initial);c.world.JP.consumerPriceIndex=2;
const expensive=worldPhase3ConsumerQuote(c,'MKT-14','PRD-C01');
const g=structuredClone(initial);g.world.JP.industrial=1.5;
const bad=structuredClone(b);bad.world.JP.consumerPriceIndex=0;
let rejected=false;try{parsePayload(savePayload(bad))}catch(e){rejected=e.message.includes('消費物価指数')}
const restored=parsePayload(savePayload(b));
return {research:inputs.JP.research-before.JP.research===1000,investment:inputs.JP.investment-before.JP.investment===2000,tax:inputs.JP.tax-before.JP.tax===300,
industry:b.world.JP.industrial>a.world.JP.industrial,priceIndex:b.world.JP.consumerPriceIndex>1,priceDemand:expensive.nationalQuantity<q.nationalQuantity&&expensive.referencePrice>q.referencePrice,
industryDemand:worldPhase3ConsumerQuote(g,'MKT-14','PRD-C01').nationalQuantity>q.nationalQuantity,surplus:surplus.world.US.fx>noShock.world.US.fx,deficit:deficit.world.US.fx<noShock.world.US.fx,capital:inflow.world.US.fx>noShock.world.US.fx,rate:highRate.world.US.fx>noShock.world.US.fx,inflation:highInflation.world.US.fx<noShock.world.US.fx,
currency:WORLD_EURO_MEMBERS.every(code=>!b.world[code]||b.world[code].fx===b.world.FR.fx)&&(!b.world.SA||b.world.SA.fx===b.world.US.fx/3.75),restore:restored.world.JP.consumerPriceIndex===b.world.JP.consumerPriceIndex&&restored.world.JP.industrial===b.world.JP.industrial,rejected,legacy:!check(initial).length};
}""")
        assert all(macro_inputs.values()), macro_inputs
        print("PASS macro flow and price response:", len(macro_inputs), flush=True)
        income = page.evaluate("""async () => {
          S=newWorldGame({country:'JP',name:'International investment income'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='corporateSubsidiaries';render();
          document.querySelector('#subName').value='US income subsidiary';
          document.querySelector('#subCountry').value='US';
          document.querySelector('#subIndustry').value='service';
          document.querySelector('#subCapital').value='650000';
          createSub();
          const parentId=S.playerId, child=S.firms.find(f=>f.name==='US income subsidiary');
          if(!child)throw Error('Foreign subsidiary was not created');
          VIEW_FIRM=parentId;render();
          document.querySelector('#loanSubs').value=child.id;
          document.querySelector('#loanAmount').value='100000';
          groupLoan();
          post(child,{cash:1000000},{otherRevenue:1000000},'検証用の配当原資','operating',S);
          const dividend=phase7PayDividend(S,child.id,100000),leg=dividend.allocations.find(a=>a.ownerId===parentId);
          const payout=phase8PowerJournalAt(child,leg.fromJournal),dividendBase=Math.round(leg.paid*payout.fxAtPost);
          const before=S.monthCommitted;
          const oldSaveAuto=saveAuto;
          saveAuto=async()=>true;
          try {await runMonth();} finally {saveAuto=oldSaveAuto;}
          if(S.monthCommitted!==before+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
          const interest=S.intercompanyTx.find(t=>t.kind==='interestCash'&&t.buyer===child.id);
          if(!interest)throw Error('Monthly close did not settle interest');
          const payment=phase8PowerJournalAt(company(child.id,S),interest.toJournal);
          const interestBase=Math.round(-cashOfJournal(payment)*payment.fxAtPost);
          const restored=parsePayload(savePayload(S));
          const frame=restored.worldExpansion.macroHistory.frames.at(-1);
          const entries=new Map(frame.income.map(r=>[r[0],r.slice(1)]));
          const legacy=structuredClone(restored);
          delete legacy.worldExpansion.macroHistory.frames.at(-1).income;
          const changed=structuredClone(restored);
          changed.worldExpansion.macroHistory.frames.at(-1).income.find(r=>r[0]==='JP')[1]++;
          let rejects=false;
          try {worldValidateMacroHistory(changed);} catch(e) {rejects=e.message.includes('受取・支払');}
          const baseline=structuredClone(restored),withOutflow=structuredClone(restored);
          const inputs=worldMacroInputs(restored),comparison=structuredClone(inputs);
          comparison.US.interestOut+=interestBase;comparison.JP.interestIn+=interestBase;
          worldMacroApply(baseline,inputs);worldMacroApply(withOutflow,comparison);
          const usFlow=frame.flows.find(r=>r[0]==='US'), usExternal=frame.external.find(r=>r[0]==='US');
          return {foreignPaid:interestBase>0&&dividendBase>0,
            balances:JSON.stringify(entries.get('JP'))===JSON.stringify([interestBase,0,dividendBase,0])
              &&JSON.stringify(entries.get('US'))===JSON.stringify([0,interestBase,0,dividendBase]),
            separate:usFlow[6]===usExternal[1]-usExternal[2]+usExternal[3]-usExternal[4]&&usExternal[7]>0,
            fx:withOutflow.world.US.fx<baseline.world.US.fx,
            visible:worldMacroHistoryPanel(restored,'US').includes('国際投資所得'),
            restore:!check(restored).length&&!consolidate(restored).errors.length,
            legacy:!check(parsePayload(savePayload(legacy))).length,rejects};
        }""")
        assert all(income.values()), income
        print("PASS cross-border investment income: actual loan interest, dividends, balanced reporting, FX, legacy saves and validation")
        result = page.evaluate("""async()=>{
          S=newWorldGame({era:1900,country:'JP',difficulty:'normal',history:'historical',name:'Phase9 replay'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
          render=()=>{};saveAuto=async()=>true;
          const initial=savePayload(S),start=S.monthCommitted;
          const capture=()=>JSON.stringify({
            month:S.monthCommitted,rng:S.rng,firms:S.firms,world:S.world,
            expansion:S.worldExpansion,consolidated:S.consoHistory,equity:S.equityLinks
          });
          async function advance(){
            for(let i=0;i<12;i++){
              const before=S.monthCommitted;
              await runMonth();
              if(S.monthCommitted!==before+1||LAST_MONTH_DIAGNOSTIC||MONTH_DIAGNOSTIC_OPEN)
                throw Error('Month failed: '+JSON.stringify(LAST_MONTH_DIAGNOSTIC));
            }
            const c=consolidate(S);
            if(check(S).length||c.errors.length||!c.cf.reconciled||c.spot.checkDifference!==0)
              throw Error('Accounting invariant failed');
            if(S.monthCommitted!==start+12)throw Error('Wrong month count');
            return capture();
          }
          const a=await advance();
          S=parsePayload(initial);
          const b=await advance();
          const saved=parsePayload(savePayload(S));
          const frames=saved.worldExpansion.macroHistory.frames;
          const series=worldMacroSeries(saved,'JP',12);
          const invalid=structuredClone(saved);invalid.worldExpansion.macroHistory.frames[0].rows[0][5]=2;
          let tamper=false;try{parsePayload(savePayload(invalid));}catch(e){tamper=e.message.includes('マクロ統計');}
          const macro=frames.length===12&&frames.every((f,i)=>f.month===start+i+1)
            &&series.length===12&&series.at(-1).month===saved.monthCommitted
            &&series.at(-1).row[4]===Math.round(saved.world.JP.inflation*1000000)/1000000;
          return {replay:a===b,clean:check(saved).length===0,macro,tamper,
            marketCount:WORLD_MARKETS.length,productCount:WORLD_PRODUCTS.length,
            distinctProducts:new Set(WORLD_PRODUCTS.map(p=>p.id)).size,
            technologyCount:TECH_NODES.length,
            months:S.monthCommitted-start};
        }""")
        assert result == {"replay":True,"clean":True,"marketCount":40,"productCount":150,
                          "distinctProducts":150,"technologyCount":800,"months":12,"macro":True,"tamper":True},result
        fault_matrix = page.evaluate("""async()=>{
          S=newWorldGame({country:'JP',name:'Month atomicity matrix'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';render=()=>{};
          const initial=S,baseline=JSON.stringify(initial),month=initial.monthCommitted;
          const stages=[
            ['CHECK_BEFORE','check'],
            ['WORLD','refreshPartContracts'],
            ['SUPPLY_RISK','advanceSupplierRisks'],
            ['FACTORY_JOBS','advanceComponentLines'],
            ['AI_PREPARE','autoOperations'],
            ['PEOPLE','processHumanResources'],
            ['WORLD_INFRA_DEPRECIATION','worldDepreciateInfrastructure'],
            ['RESOURCE_PRODUCTION','worldFulfillLocalSupplyPlans'],
            ['DOMESTIC_WORLD_DELIVERIES','worldFinishPassengerTrips'],
            ['BANKING_SERVICE','worldReturnClosedBankDeposits'],
            ['NPC_PRODUCTION','produceNpcV033'],
            ['PROCUREMENT','procureNetwork'],
            ['NPC_SETTLEMENT','settleNpcMarketV033'],
            ['LEGACY_RECEIPTS','deliverInterplant'],
            ['MODULE_RECEIPTS','deliverModulesV21'],
            ['BOM_RECEIPTS','acceptPartOrders'],
            ['WORLD_GRID_DISPATCH','worldDispatchGrid'],
            ['BOM_PARTS','produceBomParts'],
            ['LEGACY_PARTS','produceSupportParts'],
            ['MODULE_PRODUCTION','produceModulesV21'],
            ['AUTO_LOGISTICS','autoShipModulesV21'],
            ['BOM_DISPATCH','autoDispatchBomParts'],
            ['VEHICLE_PRODUCTION','produceWorldSupplemental'],
            ['WORLD_CONSTRUCTION','worldAdvanceConstructionContracts'],
            ['DOMESTIC_WORLD_ORDERS','worldPlanDomesticPurchases'],
            ['INTERNATIONAL_PAYMENTS','worldInternationalSettleCredit'],
            ['EXPORTS','deliverExports'],
            ['WARRANTIES','processWarrantyMonth'],
            ['SALES','settleRegionalSalesAgentsV035'],
            ['PROPERTY_SERVICES','worldSettlePropertyServices'],
            ['GROUP_ADMIN','chargeGroupAdministration'],
            ['MA','processMAMonth'],
            ['EQUITY','aiCapitalIssuance'],
            ['FINANCE','settlePartClaims'],
            ['GROUP_MERGER','processGroupMergers'],
            ['AI_EVOLUTION','proposeAIComponentLines'],
            ['MARKET_STATS','worldRecordMacroHistory'],
            ['CLOSE','nextMonthDate'],
            ['CHECK_AFTER','check'],
            ['CONSOLIDATION','consolidate'],
          ];
          let saves=0;
          saveAuto=async()=>{saves++;return false};
          const failures=[];
          for(const [stage,fn] of stages){
            const operation=window[fn];
            if(typeof operation!=='function')throw Error('Missing month operation '+fn);
            let fired=false;
            window[fn]=function(...args){
              const result=operation.apply(this,args),trial=args[0];
              // A few helpers also run in other stages or in the diagnostic.
              const atCommitMonth=stage==='CHECK_AFTER'||stage==='CONSOLIDATION';
              if(!fired&&trial!==initial&&(!atCommitMonth||trial?.monthCommitted===month+1)){
                fired=true;
                throw Error('Injected month failure: '+stage);
              }
              return result;
            };
            try{await runMonth()}finally{window[fn]=operation}
            if(!fired||S!==initial||JSON.stringify(S)!==baseline||saves!==0||MONTH_RUNNING
              ||LAST_MONTH_DIAGNOSTIC?.stage!==stage||LAST_MONTH_DIAGNOSTIC.committed
              ||!LAST_MONTH_DIAGNOSTIC.message.includes('Injected month failure'))
              failures.push({stage,fired,actual:LAST_MONTH_DIAGNOSTIC?.stage,detail:LAST_MONTH_DIAGNOSTIC?.message});
          }
          await runMonth();
          const saved=parsePayload(savePayload(S));
          const storageFailure=LAST_MONTH_DIAGNOSTIC?.stage==='AUTOSAVE'&&LAST_MONTH_DIAGNOSTIC.committed
            &&saves===1&&S.monthCommitted===month+1&&saved.history.length===initial.history.length+1
            &&saved.worldExpansion.macroHistory.frames.length===1&&!check(saved).length
            &&!consolidate(saved).errors.length&&consolidate(saved).cf.reconciled;
          return {count:stages.length,failures,storageFailure};
        }""")
        assert fault_matrix == {"count": 40, "failures": [], "storageFailure": True}, fault_matrix
        print("PASS monthly rollback: 40 precommit faults and one committed month after autosave failure")
        assert not errors and not external,(errors,external)
        browser.close()
    print("PASS Phase 9 offline world replay, catalog and accounting")


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--require-accepted",action="store_true")
    args=parser.parse_args()
    audit_matrix(args.require_accepted)
    test_replay()
