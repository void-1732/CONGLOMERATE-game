"""Real Chromium: mandatory legacy manufacturing electricity, transition and physical supply."""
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
 S=newWorldGame({country:'JP',name:'Legacy factory physical electricity'});VIEW_FIRM=S.playerId;saveAuto=async()=>true;
 S.year=1950;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 const f=company(S.playerId),p=f.plants[0],m=f.models.find(x=>x.status==='active');
 f.auto=false;f.delegate.mode='manual';f.staff.production=200;f.staffTarget.production=200;f.rnd.budgetBase=0;
 f.factoryOps.mode='legacy';for(const x of f.models)f.plans[x.id]=0;f.plans[m.id]=2;
 for(const key of ['energy-1','production-1'])if(!f.research.tree.done.includes(key))f.research.tree.done.push(key);
 const put=(id,q,v)=>{post(f,{materials:v},{cash:v},'検証用調達','operating',S);const st=f.stock[id]??={q:0,v:0};st.q+=q;st.v+=v;};
 for(const key of SUPPLY_TYPES)put(key,200,2000);
 const reject=fn=>{const before=JSON.stringify(S);try{fn();return false}catch{return before===JSON.stringify(S)}};
 const baseline=structuredClone(S),old=company(f.id,baseline),oldp=old.plants[0];
 const baselineStock=JSON.stringify(old.stock),mandatory=worldManufacturingPowerLimit(baseline,oldp)===0&&planFactoryOutput(old,factoryCapacity(old,baseline).possible,baseline).produced===0&&JSON.stringify(old.stock)===baselineStock;
 const historical=structuredClone(S);historical.year=1914;historical.month=12;historical.monthCommitted=ym(1914,12)-1;
 const legacy=worldManufacturingPowerLimit(historical,company(f.id,historical).plants[0])===Infinity;
 historical.year=1915;historical.month=1;const boundary=worldManufacturingPowerLimit(historical,company(f.id,historical).plants[0])===0;
 const panel=worldResourceAndPowerPanel(f,true).includes('実電力必須')&&!worldResourceAndPowerPanel(f,true).includes('data-world-power-enroll="'+p.id+'"');
 const wrong=reject(()=>worldEnrollManufacturingPower(S,f.id,'invalid'))&&reject(()=>worldEnrollManufacturingPower(S,'invalid',p.id));
 worldEnrollManufacturingPower(S,f.id,p.id);
 const enrolled=p.worldPowerRequired===true&&worldManufacturingPowerLimit(S,p)===0&&!worldEnrollManufacturingPower(S,f.id,p.id);
 const stock=JSON.stringify(f.stock);
 const blocked=planFactoryOutput(f,factoryCapacity(f,S).possible,S).produced===0&&JSON.stringify(f.stock)===stock&&p.lastProduced===0;
 const restored=parsePayload(savePayload(S)),rf=company(f.id,restored);
 const persists=rf.plants[0].worldPowerRequired===true&&worldManufacturingPowerLimit(restored,rf.plants[0])===0;
 const noFlag=structuredClone(S);delete company(f.id,noFlag).plants[0].worldPowerRequired;
 const withoutEnrollment=worldManufacturingPowerLimit(noFlag,company(f.id,noFlag).plants[0])===0;
 const bad=structuredClone(S);company(f.id,bad).plants[0].worldPowerRequired='yes';
 let tamper=false;try{parsePayload(savePayload(bad))}catch{tamper=true}
 const fake=structuredClone(S);fake.worldExpansion.powerAllocations[p.id]={plantId:p.id,source:'TEST_FIXTURE',receiptId:'TEST-LEGACY',month:ym(S.year,S.month),capacityKwh:100,usedKwh:0};
 const fixtureDenied=worldManufacturingPowerLimit(fake,company(f.id,fake).plants[0])===0;
 put('PRD-E04',1,300);put('PRD-R04',5,100);worldInstallGenerator(S,f.id,p.id);worldGeneratePower(S,f.id,p.id,5);
 const before=structuredClone(S),b=company(f.id,before),bp=b.plants[0],budget=before.worldExpansion.powerAllocations[p.id];
 const noLabor=structuredClone(S),nl=company(f.id,noLabor);nl.staff.production=0;
 const labor=planFactoryOutput(nl,factoryCapacity(nl,noLabor).possible,noLabor).produced===0&&noLabor.worldExpansion.powerAllocations[p.id].usedKwh===0;
 const noMaterial=structuredClone(S),nm=company(f.id,noMaterial);nm.stock.steel.q=0;
 const material=planFactoryOutput(nm,factoryCapacity(nm,noMaterial).possible,noMaterial).produced===0&&noMaterial.worldExpansion.powerAllocations[p.id].usedKwh===0;
 const output=planFactoryOutput(b,factoryCapacity(b,before).possible,before);
 const resumes=output.produced>0&&output.produced===budget.usedKwh&&budget.manufacturingDraws.every(x=>x.kind==='LEGACY_VEHICLE');
 const next=structuredClone(S);next.month++;const stale=worldManufacturingPowerLimit(next,company(f.id,next).plants[0])===0;
 return {mandatory,legacy,boundary,panel,wrong,enrolled,blocked,persists,withoutEnrollment,tamper,fixtureDenied,labor,material,resumes,stale};
}""")
        assert all(result.values()),result
        assert not errors,errors
        print("PASS legacy factory power commissioning and stoppage",result)
        browser.close()
if __name__=="__main__":
    main()
