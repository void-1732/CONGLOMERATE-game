"""SPEC-020/095: measured credit/supply stress and independent operating response."""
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
        page = browser.new_page(offline=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        result = page.evaluate("""async()=>{
 const initial=newWorldGame({country:'JP',name:'Recession'});
 const f=initial.firms.find(x=>x.country==='JP'&&!x.player&&!controller(initial,x.id)&&x.models.some(m=>m.status==='active'));
 const root=company(initial.playerId,initial),code=f.country,month=ym(initial.year,initial.month);
 f.auto=true;f.staff.production=200;f.hr.trainingBudgetBase=1000;
 root.hr.trainingBudgetBase=1000;
 const dealer=initFirm(initial,{name:'Dealer',country:code,industry:'trade',seedBase:1000000});
 dealer.auto=true;dealer.staff.sales=100;syncWorldIdentities(initial);
 const close=async cycle=>{
  S=structuredClone(initial);VIEW_FIRM=S.playerId;VIEW_COUNTRY=code;saveAuto=async()=>true;
  Object.assign(S.world[code],{cycle,rate:.04,unemployment:.03});
  const m=S.monthCommitted;await runMonth();
  if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
  const s=parsePayload(savePayload(S)),x=company(f.id,s),d=company(dealer.id,s);
  const amount=(firm,text)=>firm.journals.find(j=>j.when===month&&j.text.startsWith(text))?.amount;
  const restored=company(root.id,s),stressed=phase8CrisisFactor(s.world[code]);
  return {research:amount(x,'研究開発予算'),training:amount(x,'技能教育'),manual:amount(restored,'技能教育'),
   planned:Object.values(x.plans).reduce((a,b)=>a+b,0),staff:x.staff.production,
   trainingLimit:x.hr.trainingBudgetBase,buy:amount(d,'商品仕入'),factor:stressed,
   clean:!check(s).length&&!consolidate(s).errors.length};
 };
 const normal=await close(0),adverse=await close(-.2);
 for(const k of ['research','training','planned','buy'])if(!(normal[k]>adverse[k]&&adverse[k]>=0))
   throw Error(k+' '+JSON.stringify({normal,adverse}));
 const s=structuredClone(initial),events=[],w=s.world[code],x=company(f.id,s);
 const markets=ensureNpcV033(s).markets[code];
 Object.assign(markets.steel,{lastRequested:10,lastShipped:1});
 Object.assign(markets.rubber,{lastRequested:20,lastShipped:10});
 settleNpcMarketV033(s);worldCloseCrisisInputs(s,events);
 const supply=w.supplyStress===.7&&phase8CrisisFactor(w)<.7&&!worldIndependentEntryAllowed(s,code);
 const before=worldLaborAvailable(s,code);x.monthly.profit=-100;
 const n=worldIndependentWorkforceReview(s,x,events);
 const staff=n>0&&worldLaborAvailable(s,code)-before===n&&!worldIndependentWorkforceReview(s,x,events);
 const budget=x.competitive;budget.annualCapexBudgetBase=10000;budget.reserveBase=0;
 const reduced=!capitalBudgetAvailable(s,x,8000);
 const planned=worldIndependentRecipeTarget(x,20,s);
 const unaffected=worldRetrenchment(s,company(root.id,s))===1;
 x.auto=false;
 const manual=worldRetrenchment(s,x)===1;x.auto=true;
 for(const market of Object.values(markets))market.lastShipped=market.lastRequested;
 worldCloseCrisisInputs(s,events);
 const restored=worldIndependentEntryAllowed(s,code)&&capitalBudgetAvailable(s,x,8000)&&
   worldIndependentRecipeTarget(x,20,s)>planned&&worldRetrenchment(s,x)===1;
 const bad=structuredClone(S);bad.world[code].supplyStress=2;
 let rejected=false;try{parsePayload(savePayload(bad))}catch(e){rejected=e.message.includes('供給不足率')}
 return {supply,staff,reduced,unaffected,manual,restored,rejected,
   training:normal.staff>adverse.staff&&normal.trainingLimit===1000&&adverse.trainingLimit===1000&&normal.manual===adverse.manual&&normal.manual>0,
   audit:normal.clean&&adverse.clean,normal,adverse};
}""")
        assert all(result.values()), result
        print("PASS recession production, staff, investment, training, supply, recovery and books", result, flush=True)
        credit = page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Credit'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
 const root=company(S.playerId,S);
 post(root,{cash:5000000000},{capital:5000000000},'検証用資本','financing',S);
 const bank=initFirm(S,{name:'Bank',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(S);post(bank,{cash:1000000000},{capital:1000000000},'検証用資本','financing',S);
 executeMADeal(S,root.id,bank.id,70,2.5);
 const loan=phase7IssueBankLoan(S,bank.id,root.id,360000,12);
 S.month++;S.monthCommitted=ym(S.year,S.month)-1;syncWorldIdentities(S);
 const cash=acc(root,'cash');post(root,{otherExpense:cash},{cash},'信用収縮試験','operating',S);
 phase7UpdateBankCreditLosses(S);worldCloseCrisisInputs(S,[]);
 const copy=parsePayload(savePayload(S)),m=copy.world.JP;
 const impairment=loan.allowance===90000&&m.creditStress===.25&&phase8CrisisFactor(m)===.8375;
 const isolated=Object.values(copy.world).every(w=>w.code==='JP'||w.creditStress===0);
 const shown=worldMacroHistoryPanel(copy,'JP').includes('25.00%');
 post(root,{cash:500000000},{otherRevenue:500000000},'返済資金','operating',S);
 for(const f of S.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}
 financeMonthly(S,[]);worldCloseCrisisInputs(S,[]);
 return {impairment,isolated,shown,reversal:loan.remaining===330000&&!loan.allowance&&S.world.JP.creditStress===0,
  restored:!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length};
}""")
        assert all(credit.values()), credit
        print("PASS measured bank losses, country isolation, repayment, UI and reload", credit)
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
