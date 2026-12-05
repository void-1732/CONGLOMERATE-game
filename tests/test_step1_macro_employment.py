"""Scoped active corporate employment and model unemployment response."""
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
 S=newWorldGame({country:'JP',era:2020,name:'Macro employment history'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const out={},before=Object.fromEntries(Object.entries(S.world).map(([c,w])=>[c,w.unemployment])),previous=S.monthCommitted;
 await runMonth();if(S.monthCommitted!==previous+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const saved=parsePayload(savePayload(S)),frame=saved.worldExpansion.macroHistory.frames.at(-1),e=frame.employment;
 out.actualInputs=e.length===frame.rows.length&&e.every(r=>r[2]===frame.labor.find(l=>l[0]===r[0])[6]&&r[2]===saved.firms.filter(f=>f.country===r[0]&&isActiveCorporateFirm(f)).reduce((n,f)=>n+worldLaborHeadcount(f),0));
 out.prior=e.every(r=>r[0] in before?r[1]===before[r[0]]:true);
 out.recompute=e.every(r=>r[4]===Math.max(.01,Math.min(.3,r[1]-.001*r[2]/180-r[3]*.002))&&Math.abs(frame.rows.find(x=>x[0]===r[0])[5]-r[4])<.00000051);
 const active={id:'TEST',staff:{production:50,research:10,sales:20,designEngineers:5},lifecycle:{phase:'active'},reorgStatus:'operating'};
 out.inactive=worldMacroActiveHeadcount(active)===85&&worldMacroActiveHeadcount({...active,lifecycle:{phase:'withdrawn'}})===0&&worldMacroActiveHeadcount({...active,reorgStatus:'integrated'})===0;
 out.direction=worldMacroUnemploymentRate(.1,180,0)<worldMacroUnemploymentRate(.1,0,0)&&worldMacroUnemploymentRate(.1,180,-.1)>worldMacroUnemploymentRate(.1,180,.1);
 out.restored=worldValidateMacroHistory(saved)&&!check(saved).length&&!consolidate(saved).errors.length;
 out.panel=worldMacroHistoryPanel(saved,'JP').includes('稼働雇用とモデル失業率')&&worldMacroSeries(saved,'JP',1).at(-1).employment[0]==='JP';
 const reject=fn=>{try{fn();return false}catch{return true}},tamper=fn=>{const x=structuredClone(saved);fn(x.worldExpansion.macroHistory.frames.at(-1).employment);return reject(()=>worldValidateMacroHistory(x))};
 out.headcountTamper=tamper(e=>e[0][2]++);
 out.responseTamper=tamper(e=>e[0][4]+=.001);
 const old=structuredClone(saved);delete old.worldExpansion.macroHistory.frames.at(-1).employment;
 out.old=worldValidateMacroHistory(old)&&!worldMacroSeries(old,'JP',1).at(-1).employment;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro active employment",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
