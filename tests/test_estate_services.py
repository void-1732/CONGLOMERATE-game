"""Cash transfer and continued use of telephone, medical and passenger equipment."""
import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        result = page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',era:2020,name:'Service title audit'});
 VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const w=S.worldExpansion,root=S.playerId;
 const service=name=>{
  const f=initFirm(S,{name,country:'JP',industry:'service',seedBase:600000});
  ensureV09Firm(f,S);ensureCompetitionPolicy(f,S);
  f.plants[0].siteId='JP-TOK';f.auto=true;f.staff.sales=6;
  f.research.tree.done=[...new Set([...f.research.tree.done,'electronics-1','energy-1','production-1'])];
  syncPlant(f);return f;
 };
 const a=service('退出サービス'),b=service('取得サービス');
 for(const f of S.firms)f.auto=f===b;
 for(const key of ['PRD-E23','PRD-E27','PRD-E16','PRD-E04','PRD-E14']){
  post(a,{materials:1400},{cash:1400},'現物調達','operating',S);
  a.stock[key]={q:1,v:1400};
 }
 syncWorldIdentities(S);
 S.playerId=a.id;
 const p=a.plants[0].id;
 const old=[worldInstallTelephone(S,a.id,p),worldInstallMedicalClinic(S,a.id,p,2),worldInstallPassengerFleet(S,a.id,p)];
 const generator=worldInstallGenerator(S,a.id,p),machine=worldInstallConstructionMachine(S,a.id,p);
 post(b,{materials:80},{cash:80},'燃料調達','operating',S);b.stock['PRD-R04']={q:2,v:80};
 S.playerId=root;
 a.lifecycle.phase='withdrawn';a.lifecycle.exited=ym(S.year,S.month);
 post(b,{cash:1000000000},{capital:1000000000},'検証出資','financing',S);
 b.monthly.profit=10000;b.competitive.annualCapexBudgetBase=100000000;b.competitive.reserveBase=0;
 const cash=acc(a,'cash'),cost=acc(b,'cash'),basis=acc(b,'ppe');
 processBankruptcyLiquidations(S,[]);
 const estate=S.bankruptcyLiquidations.find(e=>e.firmId===a.id);
 if(estate.toolSales?.length!==2||acc(a,'cash')-cash!==2800||cost-acc(b,'cash')!==2800||
  acc(b,'ppe')-basis!==2800||worldMedicalAssignedWorkers(S,b.id)!==2||worldMedicalAssignedWorkers(S,a.id)!==0)
  throw Error('Paired payment or staffing '+JSON.stringify(estate));
 if(!phase7EstateAssetHistory([estate]).includes('電話交換機'))throw Error('No equipment history');
 const bad=structuredClone(S);
 bad.worldExpansion.medicalClinics[old[1].nextTitle].workers++;
 let rejected=false;
 try{parsePayload(savePayload(bad))}catch{rejected=true}
 if(!rejected)throw Error('Forged clinic title');
 S=parsePayload(savePayload(S));
 const m=S.monthCommitted;
 await runMonth();
 if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const buyer=company(b.id);buyer.monthly.profit=10000;buyer.auto=true;
 buyer.competitive.annualCapexBudgetBase=100000000;buyer.competitive.reserveBase=0;
 processBankruptcyLiquidations(S,[]);
 S=parsePayload(savePayload(S));
 const sold=S.bankruptcyLiquidations.find(e=>e.firmId===a.id);
 const titles=old.map(x=>{
  const assets=S.worldExpansion[ESTATE_EQUIPMENT[x.id.split('-')[0]][0]],src=assets[x.id],dest=assets[src.nextTitle];
  return src.retiredAt!==null&&dest?.ownerCompanyId===b.id&&dest.previousTitle===x.id&&dest.plantId===buyer.plants[0].id;
 });
 const w2=S.worldExpansion,plant=buyer.plants[0].id,g=w2.powerGenerators[plant];
 if(!g||g.previousTitle!==generator.id||w2.powerGenerators[p].nextTitle!==g.id||
    g.ownerCompanyId!==buyer.id||g.assetValue!==generator.assetValue-w2.powerGenerators[p].accumulatedDepreciation)
  throw Error('Generator paid title '+JSON.stringify(sold));
 const invalid=structuredClone(S);
 invalid.worldExpansion.powerGenerators[plant].acquisitionJournal++;
 let mismatch=false;
 try{parsePayload(savePayload(invalid))}catch{mismatch=true}
 if(!mismatch)throw Error('Generator receipt');
 worldGeneratePower(S,buyer.id,plant,1);
 S=parsePayload(savePayload(S));
 if(S.worldExpansion.powerAllocations[plant]?.capacityKwh<=0||company(buyer.id).stock['PRD-R04'].q!==1)
  throw Error('Generator output after title change');
 const count=S.monthCommitted;await runMonth();
 if(S.monthCommitted!==count+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const successor=company(b.id);
 successor.auto=true;successor.monthly.profit=10000;successor.competitive.annualCapexBudgetBase=100000000;
 processBankruptcyLiquidations(S,[]);
 S=parsePayload(savePayload(S));
 if(company(a.id).plants.some(x=>x.id===p)||!company(b.id).plants.some(x=>x.id===p))
  throw Error('Site was not released after all equipment was sold');
 const installed=S.worldExpansion.constructionMachines[plant];
 if(!installed||installed.previousTitle!==machine.id||installed.ownerCompanyId!==b.id||
    installed.assetValue!==machine.assetValue-S.worldExpansion.constructionMachines[p].accumulatedDepreciation)
  throw Error('Construction machine title and accumulated depreciation');
 const clean=check(S).concat(consolidate(S).errors);
 return [titles,sold.toolSales.length,clean];
}""")
        assert result == [[True, True, True], 4, []], result
        assert not errors, errors
        browser.close()
        print("PASS service equipment paid sale, staffing, ledger, title chain, generation and monthly close")


if __name__ == "__main__":
    main()
