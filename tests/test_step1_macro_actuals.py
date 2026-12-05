"""Scoped browser verification of realized national fiscal and bank macro inputs."""
from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None, args=["--no-sandbox"])
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content((ROOT/"index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        fiscal = page.evaluate("""async()=>{ S=newWorldGame({country:'JP',name:'Buyer'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
const bid=S.playerId;PAGE='corporateSubsidiaries';render();
document.getElementById('subName').value='Generator';document.getElementById('subCountry').value='JP';document.getElementById('subIndustry').value='service';document.getElementById('subCapital').value='650000';
createSub();syncWorldIdentities(S);const seller=S.firms.find(x=>x.name==='Generator');const sid=seller.id;
VIEW_FIRM=bid;PAGE='facilityExpansion';render();document.getElementById('factoryScale').value='small';document.getElementById('factoryKind').value='integrated';document.getElementById('factoryName').value='Buyer factory';document.getElementById('factorySite').value='JP-NGO';factoryBuild();let b=company(bid,S),p=b.plants.find(x=>x.name==='Buyer factory');const pid=p.id;
const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};await close();await close();
S.year=1950;S.month=4;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
b=company(bid,S);const a=company(sid,S);p=b.plants.find(x=>x.id===pid);const g=a.plants[0];for(const f of [a,b]){f.auto=false;f.delegate.mode='manual';f.staff.production=160;f.staffTarget.production=160;for(const key of ['energy-1','materials-1','production-1'])if(!f.research.tree.done.includes(key))f.research.tree.done.push(key);for(const m of f.models)f.plans[m.id]=0}
b.factoryOps.staffAssignments[pid]=20;
const add=(f,key,q,price,state=S)=>{const amount=q*price;post(f,{materials:amount},{cash:amount},'試験用実物購入','operating',state);const st=f.stock[key]??={q:0,v:0};st.q+=q;st.v+=amount};
add(a,'PRD-E04',1,300);add(a,'PRD-R04',5,19);add(b,'PRD-M06',6,20);add(b,'PRD-E29',1,150);add(b,'PRD-R30',4,5);
worldInstallGenerator(S,sid,g.id);worldSetGridPlan(S,sid,g.id,'fuel',5);worldPlanSave(b,p,'PRD-M43',2);
const reject=fn=>{try{fn();return false}catch{return true}},panel=worldPowerContractPanel(b,true);
const c=worldOfferPowerSupply(S,bid,{sellerId:sid,sourcePlantId:g.id,targetPlantId:pid,requestKwh:40,unitPriceBase:3});
const pending=c.status==='OFFERED'&&!S.worldExpansion.powerLines?.[pid]&&worldPowerContractPanel(a,true).includes('data-world-power-accept');
const unauthorized=reject(()=>worldAcceptPowerSupply(S,bid,c.id));
const ppe=acc(b,'ppe'),cash=acc(b,'cash');const l=worldAcceptPowerSupply(S,sid,c.id);
const installed=c.status==='ACTIVE'&&l.assetValue===270&&acc(b,'ppe')===ppe+270&&acc(b,'cash')===cash&&b.stock['PRD-M06'].q===0&&b.stock['PRD-E29'].q===0;
const limits=reject(()=>worldSetGridPlan(S,bid,pid,'request',41));
await close();const t=S.worldExpansion.powerTransfers.at(-1),budget=S.worldExpansion.powerAllocations[pid],out=company(bid,S).stock['PRD-M43'];const sav=parsePayload(savePayload(S));const co=consolidate(sav);
const metered=t.contractId===c.id&&t.sellerId===sid&&t.buyerId===bid&&t.sentKwh===40&&t.lossKwh===4&&t.deliveredKwh===36&&t.amount===10800&&company(sid,S).stock['PRD-R04'].q===0;
const product=out.q===2&&budget.capitalizedFuelCost===3000&&budget.usedKwh===10;
const journal=!!worldPowerCashPairs(sav).find(x=>x.seller===sid&&x.buyer===bid&&x.fromJournal===t.costReceipt.sellerJournal);
const tampered=structuredClone(sav);tampered.worldExpansion.powerTransfers.at(-1).amount++;
const tamper=reject(()=>parsePayload(savePayload(tampered)));
const validCostTrace=budget.costMeter.opening.domesticCostLayers[t.id]===t.amount-t.fuelBookCost
 &&budget.costMeter.draws.some(draw=>draw.costField==='capitalizedFuelCost'&&draw.domesticCostLayers?.[t.id]>0)
 &&out.domesticCostLayers?.[t.id]>0;
const wrongCostTrace=structuredClone(sav);wrongCostTrace.worldExpansion.powerAllocations[pid].costMeter.draws[0].cost++;
const costTraceTamper=reject(()=>parsePayload(savePayload(wrongCostTrace)));
const clean=!check(sav).length&&!co.errors.length;
const n=S.worldExpansion.powerTransfers.length;await close();const shortage=S.worldExpansion.powerTransfers.length===n&&S.lastReport.events.some(x=>x.includes('停電'));
const supplier=company(sid,S),taxpayer=company(bid,S),tax=120000;
add(supplier,'PRD-M06',2,20);
const publicPanel=worldPublicPowerPanel(supplier,true).includes(g.id+'|JP-TOK');
const foreign=reject(()=>worldInstallPublicPowerLine(S,sid,g.id,'US-CHI'));
const publicLine=worldInstallPublicPowerLine(S,sid,g.id,'JP-TOK');
const publicAsset=publicLine.assetValue===40&&supplier.stock['PRD-M06'].q===0
 &&reject(()=>worldInstallPublicPowerLine(S,sid,g.id,'JP-TOK'));
post(taxpayer,{taxExpense:tax},{taxDue:tax},'試験用法人税債務','operating',S);
taxpayer.payables.push({amount:tax,due:ym(S.year,S.month),account:'taxDue',note:'法人税'});
await close();
const publicOutage=!S.worldExpansion.publicPowerSales?.length&&S.lastReport.events.some(x=>x.includes('公共電力不足'));
const publicBudget=worldFiscalTaxWindow(S,'JP',S.monthCommitted)>=tax;
add(company(sid,S),'PRD-R04',5,19);
await close();
const pub=S.worldExpansion.publicPowerSales.at(-1),privateReceipt=S.worldExpansion.powerTransfers.at(-1);
const powerBalanced=pub.sentKwh===18&&pub.deliveredKwh===17&&pub.lossKwh===1&&pub.amount===5100
 &&privateReceipt.sentKwh===27&&privateReceipt.month===pub.month&&S.worldExpansion.powerAllocations[g.id].usedKwh===45;

const saved=parsePayload(savePayload(S)),frame=saved.worldExpansion.macroHistory.frames.at(-1);
const row=frame.fiscal.find(r=>r[0]==='JP'),prior=saved.worldExpansion.macroHistory.frames.at(-2).fiscal.find(r=>r[0]==='JP');
const bad=structuredClone(saved);bad.worldExpansion.macroHistory.frames.at(-1).fiscal.find(r=>r[0]==='JP')[4]++;
const legacy=structuredClone(saved);for(const f of legacy.worldExpansion.macroHistory.frames){delete f.fiscal;delete f.finance;}
const fiscalHistoryPanel=worldMacroHistoryPanel(saved,'JP');
return {actualPurchase:row[3]===pub.amount,zeroBefore:prior[3]===0,actualTax:prior[1]>=tax,
balance:row[4]===row[1]-row[2]-row[3],privateExcluded:row[3]!==pub.amount+privateReceipt.amount,
tamper:reject(()=>parsePayload(savePayload(bad))),legacy:!reject(()=>parsePayload(savePayload(legacy))),
panel:fiscalHistoryPanel.includes('国別財政実績')&&fiscalHistoryPanel.includes('公共電力購入'),clean:!check(saved).length};
}""")
        assert all(fiscal.values()), fiscal
        print("PASS fiscal receipt, tax, partial balance, legacy, tamper and display:", fiscal)
        banking = page.evaluate("""async()=>{
          S=newWorldGame({country:'JP',name:'Demand deposits'});
          VIEW_FIRM=S.playerId;PAGE='financeFunding';VIEW_COUNTRY='JP';
          requestOperationSaveV037=()=>true;render=()=>{};
          saveAuto=async()=>true;
          const parent=company(S.playerId),capital=60000000,payer=S.seq;
          post(parent,{investment:capital},{cash:capital},'検証用の設立','investing',S);
          const bank=initFirm(S,{name:'預金受入テスト法人',country:'JP',industry:'service',seedBase:600000,publicOwnership:false});
          bank.owners=[{id:parent.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:parent.id,childId:bank.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:payer,childJournal:bank.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(bank,'cash'),'JP')});
          syncWorldIdentities(S);
          
          for(const f of S.firms)f.auto=false;
          const deposit=worldOpenBankDeposit(S,parent.id,bank.id,10000);
          const loan=phase7IssueBankLoan(S,bank.id,parent.id,12000,12);
          const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
          const id=bank.id,client=parent.id;
          await close();
          const first=worldMacroSeries(S,'JP',1)[0].finance;
          worldWithdrawBankDeposit(S,client,deposit.id);
          await close();
          const saved=parsePayload(savePayload(S)),second=worldMacroSeries(saved,'JP',1)[0].finance;
          const bad=structuredClone(saved);bad.worldExpansion.macroHistory.frames.at(-1).finance.find(r=>r[0]==='JP')[5]=second[4]+1;
          const reject=fn=>{try{fn();return false}catch{return true}};
          const row=saved.worldExpansion.bankLoans.find(r=>r.id===loan.id);
          const panel=worldMacroHistoryPanel(saved,'JP');
          return {issued:first[1]===12000,initialDeposit:first[6]===10000,initialPrincipal:first[4]===12000,
           principal:second[2]>0&&second[4]===row.remaining,interest:second[3]>0,withdrawal:second[6]===0,notReissued:second[1]===0,
           tamper:reject(()=>parsePayload(savePayload(bad))),panel:panel.includes('国別銀行実績')&&panel.includes('預金残高'),clean:!check(saved).length};
        }""")
        assert all(banking.values()), banking
        print("PASS bank actual disbursement, repayment, interest, deposit, history, tamper and display:", banking)
        assert not errors, errors
        browser.close()

if __name__ == "__main__":
    main()
