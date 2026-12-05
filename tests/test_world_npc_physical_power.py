"""Real Chromium: autonomous manufacturing power purchases and physically funded generation."""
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
 S=newWorldGame({country:'JP',name:'NPC physical power',era:2020});
 for(const f of S.firms)f.auto=false;
 const make=(name,industry)=>initFirm(S,{name,country:'JP',industry,seedBase:6500000,publicOwnership:true});
 const buyer=make('Autonomous factory','auto'),seller=make('Equipment and fuel dealer','trade');
 syncWorldIdentities(S);
 const p=buyer.plants[0],sp=seller.plants[0],w=S.worldExpansion,fuel=WORLD_GENERATOR_PROFILES.coal.fuelProductId;
 if(p.siteId!==sp.siteId)throw Error('fixture must use same physical site');
 buyer.research.tree.done=[...new Set([...buyer.research.tree.done,'energy-1'])];
 buyer.auto=true;seller.auto=true;for(const m of buyer.models)buyer.plans[m.id]=0;
 p.wirePlan=3;
 const out={},events=[];
 const supply=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'検証用現物仕入','operating',S);const x=f.stock[id]??={q:0,v:0};x.q+=q;x.v+=v;};
 out.eligible=worldAiPowerEligible(S,buyer,p)&&worldAiManufacturingPowerDemand(S,buyer,p)>0;
 const saved=S.firms.find(f=>f.player),cash=acc(saved,'cash');
 out.playerGuard=worldAiPowerProcureLocal(S,saved,saved.plants[0],'PRD-E04',1,100000)===0&&acc(saved,'cash')===cash;
 out.noBudget=worldAiPowerProcureLocal(S,buyer,p,'PRD-E04',1,0)===0;
 supply(seller,'PRD-E04',1,1000);supply(seller,fuel,5,500);
 buyer.auto=false;worldPlanAiManufacturingPower(S,events);out.disabled=!w.powerGenerators?.[p.id];
 buyer.auto=true;worldDispatchGrid(S,events);
 const g=w.powerGenerators?.[p.id],receipt=(w.energyReceipts??[]).find(x=>x.plantId===p.id);
 out.installed=!!g&&g.assetValue>0&&g.aiManufacturing===true&&seller.stock['PRD-E04'].q===0;
 out.generated=!!receipt&&receipt.fuelQty>0&&receipt.fuelBookCost>0&&receipt.deliveredKwh>=3;
 const deliveries=(w.physicalDeliveries??[]).filter(x=>x.buyerId===buyer.id&&x.sellerId===seller.id);
 out.physical=deliveries.some(x=>x.productId==='PRD-E04')&&deliveries.some(x=>x.productId===fuel)&&deliveries.every(x=>x.amount>0&&x.bookCost>0);
 const n=(w.energyReceipts??[]).length;worldDispatchGrid(S,events);out.noDuplicate=(w.energyReceipts??[]).length===n;
 out.persist=!check(parsePayload(savePayload(S))).length;
 // Isolated workload fixture: no synthetic contracts are saved or counted
 // as actual service transactions. Exercise the staffing decision itself.
 const trial=structuredClone(S),service=initFirm(trial,{name:'NPC committed service',country:'JP',industry:'service',seedBase:6500000});
 syncWorldIdentities(trial);
 ensureCompetitionPolicy(service,trial);
 const sw=trial.worldExpansion,month=ym(trial.year,trial.month);
 service.staff.production=4;service.staff.sales=6;service.monthly.profit=-1;
 service.marketHistory=[{month:month-1,markets:{JP:{units:0}}}];
 sw.constructionContracts=[{id:'FIX-C',sellerId:service.id,buyerId:buyer.id,status:'ACTIVE',workers:4}];
 sw.propertyContracts=[{id:'FIX-P',providerId:service.id,status:'ACCEPTED',month:month+1,leaseMonths:1,productId:'PRD-S12',quantity:2}];
 sw.medicalClinics={'FIX-M':{ownerCompanyId:service.id,workers:2,retiredAt:null}};
 sw.telephoneExchanges={'FIX-T':{ownerCompanyId:service.id,retiredAt:null}};
 const workload=worldNpcServiceWorkload(trial,service);
 worldNpcServiceStaffing(trial,service,.5,1);
 worldNpcServiceStaffing(trial,service,.5,1);
 out.contractStaffFloor=workload.productionFloor===4&&workload.salesFloor===5&&service.staff.production===4&&service.staff.sales===5;
 service.staff.sales=4;
 const excess=acc(service,'cash');if(excess)post(service,{otherExpense:excess},{cash:excess},'検証用資金制限','operating',trial);
 worldNpcServiceStaffing(trial,service,1,10);
 out.noUnfundedHire=service.staff.sales===4&&worldNpcHireAllowance(trial,service)===0;
 const payroll=worldNpcOperatingReserve(trial,service,3)+3*worldNpcWage(trial,service);
 post(service,{cash:payroll},{capital:payroll},'検証用雇用資金','financing',trial);
 worldNpcServiceStaffing(trial,service,1,10);
 out.fundedContractHire=service.staff.sales===5&&service.staff.production===4;
 return out;
}""")
        assert all(v is True for v in result.values()),result
        assert not errors,errors
        print("PASS autonomous physical power",result)
        browser.close()
if __name__=="__main__":
    main()
