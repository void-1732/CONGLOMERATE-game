"""Actual monthly macro policy history with fixed-input response checks."""
from pathlib import Path
import os, shutil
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
        result=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Macro policy history'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const out={},close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 await close();await close();
 const saved=parsePayload(savePayload(S)),series=worldMacroSeries(saved,'JP',2),p=series.at(-1).policy,w=saved.world.JP;
 out.actual=series.length===2&&series.every(x=>x.policy?.length===13)&&p[11]===w.cycle&&p[8]===w.economicStress.financial&&p[9]===w.economicStress.supply;
 out.restored=worldValidateMacroHistory(saved)&&!check(saved).length&&!consolidate(saved).errors.length;
 out.panel=worldMacroHistoryPanel(saved,'JP').includes('景気・危機・政策反応');
 const reject=fn=>{try{fn();return false}catch{return true}};
 const bad=structuredClone(saved);bad.worldExpansion.macroHistory.frames.at(-1).policy.find(r=>r[0]==='JP')[12]+=.001;
 out.tamper=reject(()=>worldValidateMacroHistory(bad));
 const old=structuredClone(saved);for(const frame of old.worldExpansion.macroHistory.frames)delete frame.policy;
 out.legacy=worldValidateMacroHistory(old)&&worldMacroSeries(old,'JP',2).every(x=>!x.policy);
 const base=structuredClone(saved),a=worldMacroInputs(base),b=structuredClone(a);
 const x=structuredClone(base),y=structuredClone(base);
 a.JP.arrears=0;a.JP.powerDemand=100;a.JP.powerShortage=0;b.JP.arrears=100000000000;b.JP.powerDemand=100;b.JP.powerShortage=80;
 worldMacroApply(x,a);worldMacroApply(y,b);
 out.crisis=y.world.JP.cycle<x.world.JP.cycle&&y.world.JP.inflation>x.world.JP.inflation&&y.world.JP.rate<x.world.JP.rate&&b.JP.policyEvidence[7]>0;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro policy history",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
