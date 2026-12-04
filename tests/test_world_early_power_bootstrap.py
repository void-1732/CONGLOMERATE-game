"""Real Chromium: pre-1915 physical generator supply chain without preseeded machinery."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),args=["--no-sandbox"])
        page=browser.new_page(offline=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        result=page.evaluate("""()=>{
 S=newWorldGame({country:'JP',name:'Early physical steam dynamo'});VIEW_FIRM=S.playerId;saveAuto=async()=>true;
 const f=company(S.playerId),p=f.plants[0],out={};
 f.auto=false;f.delegate.mode='manual';f.staff.production=100;f.staffTarget.production=100;f.rnd.budgetBase=0;
 for(const m of f.models)f.plans[m.id]=0;
 const reject=fn=>{const before=JSON.stringify(S);try{fn();return false}catch{return JSON.stringify(S)===before}};
 const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用有償現物調達','operating',S);const t=f.stock[id]??={q:0,v:0};t.q+=q;t.v+=v};
 const advance=()=>{nextMonthDate(S);S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S)};
 const stock=id=>f.stock[id]?.q??0;
 const recipe=id=>WORLD_SUPPLEMENTAL_BY_ID.get(id);
 out.sources=recipe('PRD-E04').year===1900&&recipe('PRD-M31').year===1900&&WORLD_PHASE2L_SOURCES[recipe('PRD-E04').source].startsWith('https://')&&WORLD_GENERATOR_PROFILES.coal.source.startsWith('https://');
 out.initial=stock('PRD-E04')===0&&stock('PRD-M31')===0&&reject(()=>worldInstallGenerator(S,f.id,p.id));
 const done=f.research.tree.done;for(const key of ['energy-1','production-1'])if(!done.includes(key))done.push(key);
 put('copper',20,200);put('PRD-R04',3,90);
 setWireProductionPlan(f,p,4);produceWorldWire(S,[]);
 out.wire=stock('PRD-M06')===4&&stock('copper')===16&&f.stock['PRD-M06'].v>0;
 setWireProductionPlan(f,p,0);advance();
 worldPlanSave(f,p,'PRD-E04',1);const before=JSON.stringify(f.stock);produceWorldSupplemental(S,[]);
 out.noParts=stock('PRD-E04')===0&&JSON.stringify(f.stock)===before;
 worldPlanSave(f,p,'PRD-M31',2);produceWorldSupplemental(S,[]);
 out.parts=stock('PRD-M31')===2&&stock('PRD-M06')===0&&f.stock['PRD-M31'].v>0;
 advance();worldPlanSave(f,p,'PRD-E04',1);produceWorldSupplemental(S,[]);
 const cost=f.stock['PRD-E04']?.v;
 out.manufacture=stock('PRD-E04')===1&&stock('PRD-M31')===0&&cost>0;
 out.fuelTypes=reject(()=>worldInstallGenerator(S,f.id,p.id,'oil'))&&reject(()=>worldInstallGenerator(S,f.id,p.id,'gas'));
 const ppe=acc(f,'ppe'),material=acc(f,'materials'),g=worldInstallGenerator(S,f.id,p.id);
 out.install=g.assetValue===cost&&stock('PRD-E04')===0&&acc(f,'ppe')===ppe+cost&&acc(f,'materials')===material-cost;
 out.stoppage=worldManufacturingPowerLimit(S,p)===0&&reject(()=>worldGeneratePower(S,f.id,p.id,4));
 const r=worldGeneratePower(S,f.id,p.id,1);
 out.generation=r.fuelQty===1&&r.deliveredKwh===9&&stock('PRD-R04')===2&&worldManufacturingPowerLimit(S,p)===9;
 out.duplicate=reject(()=>worldGeneratePower(S,f.id,p.id,1));
 advance();worldPlanSave(f,p,'PRD-E04',0);setWireProductionPlan(f,p,2);
 const blockedStock=JSON.stringify(f.stock);produceWorldWire(S,[]);out.nextBlocked=JSON.stringify(f.stock)===blockedStock;
 worldSetGridPlan(S,f.id,p.id,'fuel',1);worldDispatchGrid(S,[]);produceWorldWire(S,[]);
 const b=S.worldExpansion.powerAllocations[p.id];
 out.realProduction=stock('PRD-M06')===2&&b.usedKwh===2&&stock('PRD-R04')===1&&f.stock['PRD-M06'].v>0;
 const bad=structuredClone(S);bad.worldExpansion.energyReceipts[0].deliveredKwh++;
 out.tamper=reject(()=>parsePayload(savePayload(bad)));
 const restored=parsePayload(savePayload(S));
 out.persist=!check(restored).length&&!consolidate(restored).errors.length&&restored.worldExpansion.energyReceipts.length===2;
 return out;
}""")
        assert all(v is True for v in result.values()),result
        assert not errors,errors
        print("PASS early steam dynamo physical production, installation and real power supply",result)
        browser.close()
if __name__=="__main__":
    main()
