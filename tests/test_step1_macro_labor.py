"""Scoped macro employee compensation and headcount history."""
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
 S=newWorldGame({country:'JP',name:'Macro labor history'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const out={},month=ym(S.year,S.month),previous=S.monthCommitted;
 await runMonth();if(S.monthCommitted!==previous+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const saved=parsePayload(savePayload(S)),sample=worldMacroSeries(saved,'JP',1).at(-1),r=sample.labor;
 let cash=0,unpaid=0,capitalized=0,arrears=0;
 for(const f of saved.firms.filter(f=>f.country==='JP'))for(const j of f.journals.filter(j=>j.when===month)){
  const d=k=>j.dr.filter(x=>x[0]===k).reduce((n,x)=>n+x[1],0),c=k=>j.cr.filter(x=>x[0]===k).reduce((n,x)=>n+x[1],0);
  const fx=j.fxAtPost??worldReferenceFx(f.country,saved);
  if(j.text==='月次給与・製造労務原価'||j.text==='部品工場の材料加工・製造人件費'||j.text.startsWith('専門部品製造：')){
   const paid=Math.round(c('cash')*fx);cash+=paid;unpaid+=Math.round((c('cash')+c('wagesDue'))*fx)-paid;
   capitalized+=Math.round((d('wip')+d('materials')-c('materials'))*fx);
  }
  if(j.text==='前月までの未払賃金支払'||j.text==='倒産清算・未払賃金弁済')arrears+=Math.round(c('cash')*fx);
 }
 out.journals=cash>0&&JSON.stringify(r.slice(1,5))===JSON.stringify([cash,unpaid,capitalized,arrears]);
 out.employment=r[5]===worldLaborCapacity(saved,'JP')&&r[6]===saved.firms.filter(f=>f.country==='JP'&&isActiveCorporateFirm(f)).reduce((n,f)=>n+worldLaborHeadcount(f),0)&&sample.flow[9]>=r[6]&&sample.flow[9]<=r[5];
 out.restored=worldValidateMacroHistory(saved)&&!check(saved).length&&!consolidate(saved).errors.length;
 out.panel=worldMacroHistoryPanel(saved,'JP').includes('企業労務・雇用実績');
 const reject=fn=>{try{fn();return false}catch{return true}};
 const bad=structuredClone(saved);bad.worldExpansion.macroHistory.frames.at(-1).labor.find(x=>x[0]==='JP')[3]=r[1]+r[2]+1;
 out.capitalizationTamper=reject(()=>worldValidateMacroHistory(bad));
 const bad2=structuredClone(saved);bad2.worldExpansion.macroHistory.frames.at(-1).labor.find(x=>x[0]==='JP')[6]=r[5]+1;
 out.employmentTamper=reject(()=>worldValidateMacroHistory(bad2));
 const old=structuredClone(saved);delete old.worldExpansion.macroHistory.frames.at(-1).labor;
 out.legacy=worldValidateMacroHistory(old)&&!worldMacroSeries(old,'JP',1).at(-1).labor;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro labor history",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
