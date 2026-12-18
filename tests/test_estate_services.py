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
 const grid=structuredClone(S);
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
 const base=[titles,sold.toolSales.length,clean];
 S=grid;
 const seller=service('退出発電所'),bidder=service('配電網買受先'),src=seller.plants[0].id,dst=bidder.plants[0].id;
 for(const f of [seller,bidder])post(f,{cash:1000000000},{capital:1000000000},'検証出資','financing',S);
 for(const f of S.firms)f.auto=f===bidder;
 const supply=(f,k,q,v)=>{
   f.stock[k]={q,v};post(f,{materials:v},{cash:v},'現物調達','operating',S);
 };
 supply(seller,'PRD-E04',1,5000);supply(seller,'PRD-M06',8,800);
 supply(seller,'PRD-E29',1,600);supply(bidder,'PRD-R04',10,800);
 syncWorldIdentities(S);S.playerId=seller.id;
 const gen=worldInstallGenerator(S,seller.id,src);
 const lines=['JP-TOK','JP-OSA'].map(site=>worldInstallPublicPowerLine(S,seller.id,src,site));
 S.playerId=root;
 const month=ym(S.year,S.month),payer=company(root);
 post(payer,{taxExpense:400000},{taxDue:400000},'試験用法人税債務','operating',S);
 payer.payables.push({amount:400000,due:month,account:'taxDue',note:'法人税'});
 for(const x of [gen,...lines])worldDepreciateAsset(S,x,seller,month,'世界送電線の月次償却');
 seller.lifecycle.phase='withdrawn';seller.lifecycle.exited=month;
 bidder.monthly.profit=10000;bidder.competitive.reserveBase=0;bidder.competitive.annualCapexBudgetBase=100000000;
 const price=[gen,...lines].reduce((sum,a)=>sum+a.assetValue-a.accumulatedDepreciation,0);
 const before=[acc(seller,'cash'),acc(bidder,'cash'),acc(bidder,'ppe')];
 const poor=structuredClone(S),short=company(bidder.id,poor);
 post(short,{otherExpense:before[1]-price+1},{cash:before[1]-price+1},'資金制約','operating',poor);
 processBankruptcyLiquidations(poor,[]);
 if(poor.worldExpansion.powerGenerators[src].retiredAt!=null||Object.values(poor.worldExpansion.publicPowerLines).length!==2)
  throw Error('Partial grid sale below combined price');
 processBankruptcyLiquidations(S,[]);
 const lot=S.bankruptcyLiquidations.find(e=>e.firmId===seller.id);
 if(lot.toolSales?.length!==3||lot.proceedsLocal!==price||acc(seller,'cash')-before[0]!==price||
    before[1]-acc(bidder,'cash')!==price||acc(bidder,'ppe')-before[2]!==price)throw Error('Network cash '+JSON.stringify(lot));
 const successors=lines.map(line=>S.worldExpansion.publicPowerLines[line.nextTitle]);
 for(const [i,t] of successors.entries()){
   if(t.previousTitle!==lines[i].id||t.plantId!==dst||t.ownerCompanyId!==bidder.id||t.cityId!==lines[i].cityId||
     t.wireValue+t.transformValue!==lines[i].assetValue-lines[i].accumulatedDepreciation)throw Error('Grid titles');
 }
 S=parsePayload(savePayload(S));
 for(const field of ['journal','plantId','previousTitle','cityId','wireValue']){
   const bad=structuredClone(S);bad.worldExpansion.publicPowerLines[successors[1].id][field]+='1';
   let denied=false;try{parsePayload(savePayload(bad))}catch{denied=true}
   if(!denied)throw Error('Grid tamper '+field);
 }
 await runMonth();
 if(S.monthCommitted!==month)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const utility=company(bidder.id,S);
 utility.auto=true;utility.monthly.profit=10000;utility.competitive.annualCapexBudgetBase=100000000;
 processBankruptcyLiquidations(S,[]);
 worldGeneratePower(S,bidder.id,dst,8);
 const budgets=new Map(),revenue=acc(utility,'cash');
 for(const x of successors)worldSupplyPublicPower(S,S.worldExpansion.publicPowerLines[x.id],utility,
    utility.plants.find(p=>p.id===dst),budgets,[]);
 const receipts=(S.worldExpansion.publicPowerSales??[]).filter(t=>successors.some(x=>x.id===t.lineId));
 if(receipts.length!==2||acc(utility,'cash')-revenue!==receipts.reduce((n,t)=>n+t.amount,0))
  throw Error('Physical public supply after sale '+JSON.stringify(receipts));
 S=parsePayload(savePayload(S));
 if(company(seller.id).plants.some(p=>p.id===src)||check(S).length||consolidate(S).errors.length)throw Error('Grid final reconciliation '+JSON.stringify([check(S),consolidate(S).errors,S.bankruptcyLiquidations.find(e=>e.firmId===seller.id),acc(utility,'cash'),utility.distress]));
 return base;
}""")
        assert result == [[True, True, True], 4, []], result
        private_lines = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',era:2020,name:'Private grid estate'}),w=s.worldExpansion,root=s.playerId;
 const create=(name,id)=>{
  const f=initFirm(s,{name,country:'JP',industry:'manufacturing',seedBase:Math.round(2000000*eraCostFactor(s.year))});
  ensureV09Firm(f,s);ensureCompetitionPolicy(f,s);
  const a=f.plants[0];a.siteId='JP-TOK';
  const b={...structuredClone(a),id,name:'受電先',lastProduced:0,componentLines:[],worldPlan:null,wirePlan:0};
  f.plants.push(b);syncPlant(f);
  f.research.tree.done=[...new Set([...f.research.tree.done,'energy-1'])];
  post(f,{cash:1000000},{capital:1000000},'検証資本','financing',s);
  const value=5000;post(f,{materials:value},{cash:value},'発電設備購入','operating',s);
  f.stock['PRD-E04']={q:1,v:value};
  return {f,a,b};
 };
 const x=create('Estate grid','P-ESTATE-PRIVATE'),y=create('Buyer grid','P-BUYER-PRIVATE');
 for(const f of s.firms)f.auto=f===y.f;
 syncWorldIdentities(s);
 for(const z of [x,y]){s.playerId=z.f.id;worldInstallGenerator(s,z.f.id,z.a.id);}
 s.playerId=x.f.id;
 post(x.f,{materials:800},{cash:800},'銅線購入','operating',s);
 x.f.stock['PRD-M06']={q:2,v:800};
 const line=worldInstallPowerLine(s,x.f.id,x.a.id,x.b.id);
 s.playerId=root;
 const month=ym(s.year,s.month);
 worldDepreciateAsset(s,line,x.f,month,'世界送電線の月次償却');
 x.f.lifecycle.phase='withdrawn';x.f.lifecycle.exited=month;phase7StopLiquidationPlants(s,x.f);
 const entry={firmId:x.f.id,startedMonth:month,lastProcessedMonth:month,disposals:0,proceedsLocal:0};
 s.bankruptcyLiquidations.push(entry);
 const cash=acc(x.f,'cash'),buyerCash=acc(y.f,'cash'),price=line.assetValue-line.accumulatedDepreciation;
 const poor=structuredClone(s),short=company(y.f.id,poor);
 post(short,{otherExpense:acc(short,'cash')-price+1},{cash:acc(short,'cash')-price+1},'資金制約','operating',poor);
 const blocked=phase7SellEstatePrivateLines(poor,company(x.f.id,poor),poor.bankruptcyLiquidations.at(-1),[],1)===0;
 const moved=phase7SellEstatePrivateLines(s,x.f,entry,[],1),r=entry.privateLineSales?.[0];
 if(!r)throw Error('Private line did not sell');
 const cashOK=acc(x.f,'cash')===cash+price&&acc(y.f,'cash')===buyerCash-price&&y.f.stock['PRD-M06'].q===2&&y.f.stock['PRD-M06'].v===price;
 const once=phase7SellEstatePrivateLines(s,x.f,entry,[],1)===0;
 worldValidatePhase2E(s);phase7ValidateEstatePrivateLines(s);
 const forged=structuredClone(s);forged.bankruptcyLiquidations.at(-1).privateLineSales[0].parts[0].quantity++;
 let rejected=false;try{phase7ValidateEstatePrivateLines(forged)}catch{rejected=true}
 s.playerId=y.f.id;const newLine=worldInstallPowerLine(s,y.f.id,y.a.id,y.b.id);s.playerId=root;
 const reused=newLine.assetValue===price&&y.f.stock['PRD-M06'].q===0;
 worldValidatePhase2E(s);
 return {blocked,moved:moved===1,cashOK,once,rejected,reused,retired:line.retiredAt===month,receipt:phase7ValidateEstatePrivateLines(s).size===2};
}""")
        assert all(private_lines.values()), private_lines
        print("PASS private grid cash dismantling, physical reuse, no duplicate, no funding and tamper")
        assert not errors, errors
        browser.close()
        print("PASS service equipment paid sale, staffing, ledger, title chain, generation and monthly close")


if __name__ == "__main__":
    main()
