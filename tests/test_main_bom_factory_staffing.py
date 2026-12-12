"""Regression for the main-branch BOM factory zero-worker production defect.

Only uses features already shipped on main. Does not depend on STEP 9.
"""
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

HTML = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
        args=["--no-sandbox"],
    )
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.set_content(HTML)

    page.evaluate("""() => {
        saveAuto = async () => true;
        S = newGame({era:1900,country:'JP',difficulty:'normal',
            history:'historical',name:'BOM工場0人回帰'});
        VIEW_FIRM = S.playerId;
        const f = current();
        f.staff.production = 172;
        f.staff.designEngineers = 12;
        for (const m of f.models) f.plans[m.id] = 0;
        submitPartProject(S,f,{family:'electronics',name:'電子部品',
            values:{...PART_FAMILIES.electronics.defaults},parent:null,output:null});
        const project=f.partOperations.engineering.projects.at(-1);
        project.status='APPROVED';
        project.budget=project.estimate;
    }""")
    for _ in range(2):
        previous = page.evaluate("S.monthCommitted")
        page.evaluate("async()=>await runMonth()")
        assert page.evaluate("S.monthCommitted") == previous + 1
        assert not page.evaluate("check(S)"), page.evaluate("check(S)")

    fixture = page.evaluate("""() => {
        const f = current(),spec=S.partEconomy.specs.find(x=>x.family==='electronics');
        if (!spec)throw Error('The BOM electronics specification was not approved');
        const parent=f.plants[0],p={
            ...structuredClone(parent),id:'MAIN-BOM-120',name:'通常版BOM専用工場',
            kind:'components',capacity:120,condition:100,equipmentTier:1,
            construction:null,renovation:null,paused:false,componentLines:[],
            assetTracked:0,lastProduced:0,lastUtilization:0
        };
        f.plants.push(p);
        ensureFactoryV21(f);
        f.factoryOps.mode='detailed';
        f.factoryOps.plans[p.id]=0;
        f.interplant.partPlans[p.id]=0;
        const job=proposeLineJob(S,f,p,'ADD_LINE','',partKey(spec),10);
        approveLineJob(S,f,job);
        syncPlant(f);
        return {id:p.id};
    }""")
    # Respect the real construction/completion lifecycle and its financial ledger.
    for _ in range(4):
        previous = page.evaluate("S.monthCommitted")
        page.evaluate("async()=>await runMonth()")
        assert page.evaluate("S.monthCommitted") == previous + 1
        assert not page.evaluate("check(S)"), page.evaluate("check(S)")

    plan = page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        if(p.componentLines.length!==1)throw Error('BOM line commissioning not complete');
        const line=p.componentLines[0];
        f.partOperations.productionPlans=[{
            plantId:p.id,lineId:line.lineId,quantity:10,
            destinationId:null,managedByLineAI:false
        }];
        const labor=factoryLaborPlanV026(f);
        const assigned=labor.byId[id],capacity=lineOutputPlan(S,f,p)[0];
        const insight=factoryInsightV023(f,p);
        const source=Object.fromEntries(SUPPLY_TYPES.map(type=>[
            type,factoryResourceTargetV026(f,type,S).demand]));
        return {id,required:assigned.required,assigned:assigned.assigned,
            lineRequired:capacity.required,lineAssigned:capacity.assigned,
            linePossible:capacity.possible,lineIssue:capacity.issue,
            alert:insight.reasons.map(x=>x.state),source,
            corporate: labor.records.reduce((sum,x)=>sum+x.assigned,0)};
    }""", fixture["id"])
    assert plan["required"] == 5, plan
    assert plan["assigned"] >= 5, plan
    assert plan["lineRequired"] == 5 and plan["lineAssigned"] == 5, plan
    assert plan["linePossible"] == 10 and not plan["lineIssue"], plan
    assert plan["corporate"] <= 172, plan
    assert "部品生産計画が0" not in plan["alert"], plan
    assert any(q > 0 for q in plan["source"].values()), plan

    # Supply existing paid materials without generating fictional free inventory.
    page.evaluate("""()=>{
        const f=current();
        for(const type of SUPPLY_TYPES){
            const money=2000;
            post(f,{materials:money},{cash:money},'BOM回帰用原材料','operating',S);
            const bin=f.stock[type]??={q:0,v:0};
            bin.q+=200;bin.v+=money;
        }
    }""")
    assert not page.evaluate("check(S)"), page.evaluate("check(S)")
    previous = page.evaluate("S.monthCommitted")
    page.evaluate("async()=>await runMonth()")
    produced = page.evaluate("""id=>{
        const f=current(),plan=f.partOperations.productionPlans.find(x=>x.plantId===id);
        const factory=f.plants.find(x=>x.id===id);
        return {month:S.monthCommitted,last:plan.last,units:factory.lastProduced,
            utilization:factory.lastUtilization,
            lots:f.partOperations.inventoryLots.filter(l=>l.plantId===id)
               .reduce((n,l)=>n+l.quantity,0),
            errors:check(S),group:consolidate(S).errors,cf:consolidate(S).cf.reconciled};
    }""", fixture["id"])
    assert produced["month"] == previous + 1, produced
    assert produced["last"]["good"] > 0 and produced["lots"] > 0, produced
    assert produced["units"] >= produced["last"]["good"] and produced["utilization"] > 0, produced
    assert not produced["errors"] and not produced["group"] and produced["cf"], produced

    # The legacy specialist stage runs *after* BOM manufacturing too. It must
    # not erase the factory's real BOM output and utilization from the UI.
    page.evaluate("""id=>{
        const f=current();
        f.factoryOps.mode='legacy';
        f.interplant.partPlans[id]=0;
    }""", fixture["id"])
    previous = page.evaluate("S.monthCommitted")
    page.evaluate("async()=>await runMonth()")
    legacy = page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        const part=f.partOperations.productionPlans.find(x=>x.plantId===id);
        return {month:S.monthCommitted,good:part.last.good,produced:p.lastProduced,
            utilization:p.lastUtilization,errors:check(S),
            cf:consolidate(S).cf.reconciled};
    }""", fixture["id"])
    assert legacy["month"] == previous + 1 and legacy["good"] > 0, legacy
    assert legacy["produced"] >= legacy["good"] and legacy["utilization"] > 0, legacy
    assert not legacy["errors"] and legacy["cf"], legacy
    page.evaluate("current().factoryOps.mode='detailed'")

    # Simultaneous BOM lines must share real labor, not unassigned site capacity.
    # The second line is an isolated, transient workforce test fixture, not
    # a persisted construction or component ledger.
    allocation = page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        p.componentLines.push({...p.componentLines[0],lineId:'TEMP-BOM-LINE',capacity:6});
        f.partOperations.productionPlans.push({
            plantId:id,lineId:'TEMP-BOM-LINE',quantity:6,destinationId:null,managedByLineAI:false
        });
        const workers=factoryLaborPlanV026(f).byId[id],lines=lineOutputPlan(S,f,p);
        const normal={needed:workers.required,assigned:lines.map(x=>x.assigned),
            possible:lines.map(x=>x.possible)};
        f.factoryOps.staffAssignments[id]=0;
        const blocked=lineOutputPlan(S,f,p).map(x=>x.possible);
        delete f.factoryOps.staffAssignments[id];
        p.componentLines.pop();f.partOperations.productionPlans.pop();
        return {normal,blocked,staffTotal:factoryLaborPlanV026(f).records
            .reduce((n,x)=>n+x.assigned,0)};
    }""", fixture["id"])
    assert allocation["normal"]["needed"] == 8, allocation
    assert allocation["normal"]["assigned"] == [5, 3], allocation
    assert allocation["normal"]["possible"] == [10, 6], allocation
    assert allocation["blocked"] == [0, 0], allocation
    assert allocation["staffTotal"] <= 172, allocation

    # A factory with no assigned work must not claim to be fully staffed.
    page.evaluate("""id=>{
        const f=current();
        f.partOperations.productionPlans=f.partOperations.productionPlans.filter(x=>x.plantId!==id);
    }""", fixture["id"])
    ui = page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        return {status:factoryLaborPlanV026(f).byId[id],
            html:factoryDetailMarkup(f,p,true)};
    }""", fixture["id"])
    assert ui["status"]["required"] == 0, ui["status"]
    assert "生産計画なし" in ui["html"], "Idle factory is incorrectly labelled fully staffed"

    # Reproduce an existing save where neither the BOM line nor the specialist
    # production schedule is active, and fixed-zero workers block production.
    # One explicit UI recovery action must restore a real plan and workforce.
    page.evaluate("""id=>{
        const f=current();
        f.factoryOps.staffAssignments[id]=0;
        f.factoryOps.plans[id]=0;
        f.interplant.partPlans[id]=0;
        f.factoryOps.mode='detailed';
    }""", fixture["id"])
    blocked = page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        return {assigned:staffOfPlantV023(f,p).assigned,
            required:staffOfPlantV023(f,p).recommended,
            diagnostic:factoryInsightV023(f,p).reasons.map(x=>x.state),
            html:factoryDetailMarkup(f,p,true)};
    }""", fixture["id"])
    assert blocked["assigned"] == 0 and blocked["required"] == 0, blocked
    assert "部品生産計画が0" in blocked["diagnostic"], blocked
    assert "startSupportProductionV026" in blocked["html"], blocked
    page.evaluate("id=>startSupportProductionV026(id)", fixture["id"])
    recovered = page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        return {mode:f.factoryOps.mode,plan:f.factoryOps.plans[id],
            assigned:staffOfPlantV023(f,p).assigned,
            fixed:Object.hasOwn(f.factoryOps.staffAssignments,id)};
    }""", fixture["id"])
    assert recovered["mode"] == "detailed", recovered
    assert recovered["plan"] > 0 and recovered["assigned"] > 0, recovered
    assert not recovered["fixed"], recovered
    previous = page.evaluate("S.monthCommitted")
    page.evaluate("async()=>await runMonth()")
    actual = page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        return {month:S.monthCommitted,produced:p.lastProduced,
            utilization:p.lastUtilization,errors:check(S),
            group:consolidate(S).errors,cf:consolidate(S).cf.reconciled};
    }""", fixture["id"])
    assert actual["month"] == previous + 1, actual
    assert actual["produced"] > 0 and actual["utilization"] > 0, actual
    assert not actual["errors"] and not actual["group"] and actual["cf"], actual

    page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        p.condition=55;f.factoryOps.plans[id]=0;
        f.factoryOps.staffAssignments[id]=20;
        for(const type of SUPPLY_TYPES){
            post(f,{materials:2000},{cash:2000},'不良検査用原材料','operating',S);
            f.stock[type].q+=200;f.stock[type].v+=2000;
        }
        f.partOperations.productionPlans.push({plantId:id,lineId:p.componentLines[0].lineId,
            quantity:10,destinationId:null,managedByLineAI:false,defectCarry:99});
        PAGE='facilityProduction';FACTORY_UI.selected=id;BOM_PANEL_OPEN=id;render();
    }""", fixture["id"])
    previous = page.evaluate("S.monthCommitted")
    page.evaluate("async()=>await runMonth()")
    assert page.evaluate("S.monthCommitted") == previous + 1
    inspection = page.evaluate("""id=>{
        const f=current(),j=f.journals.findLast(j=>j.bomInspection?.plantId===id),r=j?.bomInspection;
        if(!r)throw Error(JSON.stringify(f.partOperations.productionPlans.find(p=>p.plantId===id)?.last));
        const lot=f.partOperations.inventoryLots.find(l=>l.lotId===r.goodLotId);
        const saved=parsePayload(savePayload(S)),restored=company(f.id,saved);
        const savedJournal=restored.journals.find(candidate=>candidate.id===j.id);
        savedJournal.bomInspection.bookCost++;
        let denied=false;try{parsePayload(savePayload(saved))}catch(e){denied=e.message.includes('不良検査・廃棄')}
        return {logged:r.rejected>0&&j.when===S.monthCommitted,quantity:lot.initialQty+r.rejected===r.attempted,
            basis:lot.initialCost+r.bookCost===j.amount&&journalAccountFlow(j,'otherExpense')===r.bookCost,
            restored:savedJournal.bomInspection.rejected===r.rejected,denied,clean:!check(S).length};
    }""", fixture["id"])
    assert all(inspection.values()), inspection
    page.evaluate("id=>{PAGE='facilityProduction';FACTORY_UI.selected=id;BOM_PANEL_OPEN=id;render()}", fixture["id"])
    page.locator('[data-factory-view-v026="production"]').click()
    page.locator("#bomInspections > summary").click()
    assert page.locator("#bomInspections tbody tr").first.is_visible()
    print("PASS: actual BOM rejects preserve inspection quantity and write-off cost in the UI and JSON")

    # Explicit opt-in rework: spare line capacity, actual input and cash consumption.
    page.evaluate("""id=>{
        const f=current(),p=f.plants.find(x=>x.id===id);
        p.condition=55;f.factoryOps.plans[id]=0;f.factoryOps.staffAssignments[id]=20;
        for(const type of SUPPLY_TYPES){
            post(f,{materials:2000},{cash:2000},'再加工検証原材料','operating',S);
            f.stock[type].q+=200;f.stock[type].v+=2000;
        }
        const plan=f.partOperations.productionPlans.find(x=>x.plantId===id);
        plan.quantity=3;plan.defectCarry=99;plan.reworkPolicy='once';
        PAGE='facilityProduction';FACTORY_UI.selected=id;BOM_PANEL_OPEN=id;render();
    }""", fixture["id"])
    previous = page.evaluate("S.monthCommitted")
    page.evaluate("async()=>await runMonth()")
    assert page.evaluate("S.monthCommitted") == previous + 1
    rework = page.evaluate("""id=>{
        const f=current(),plan=f.partOperations.productionPlans.find(p=>p.plantId===id);
        const j=f.journals.findLast(j=>j.bomInspection?.plantId===id&&j.bomInspection.rework);
        const r=j?.bomInspection,q=r?.rework;
        if(!q)throw Error(JSON.stringify(plan.last));
        const lot=f.partOperations.inventoryLots.find(l=>l.lotId===r.goodLotId);
        const saved=parsePayload(savePayload(S)),restored=company(f.id,saved);
        const entry=restored.journals.find(k=>k.id===j.id);
        const roundtrip=entry.bomInspection.rework.reworked===q.reworked;
        entry.bomInspection.rework.reworked=q.initialRejected+1;
        let denied=false;try{parsePayload(savePayload(saved))}catch(e){denied=true}
        return {quantity:plan.last.attempted===3&&q.reworked>0&&lot.initialQty+r.rejected===r.attempted,
          cost:q.reworkCost>0&&q.initialCost+q.reworkCost===j.amount&&lot.initialCost+r.bookCost===j.amount,
          scrap:r.bookCost===bomReworkScrap(q.initialCost,r.attempted,q.initialRejected,q.reworked,q.reworkCost,q.reworkRejected),
          load:plan.last.rework.reworked===q.reworked,roundtrip,denied,
          clean:!check(S).length&&!consolidate(S).errors.length&&consolidate(S).cf.reconciled};
    }""", fixture["id"])
    assert all(rework.values()), rework
    page.evaluate("id=>{PAGE='facilityProduction';FACTORY_UI.selected=id;BOM_PANEL_OPEN=id;render()}", fixture["id"])
    page.locator('[data-factory-view-v026="production"]').click()
    assert page.locator("#bomLineRework").count()==1
    print("PASS: actual BOM opt-in rework, conserved quantity and cost, JSON and corruption rejection")

    raw = page.evaluate("savePayload(S)")
    assert page.evaluate("data=>restore(data)", raw)
    assert not page.evaluate("check(S)"), page.evaluate("check(S)")
    assert not errors, errors
    browser.close()

print("PASS: main BOM factory workers, line capacity, production lots, material procurement, UI and saves")
