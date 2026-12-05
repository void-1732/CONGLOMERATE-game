"""Scoped currency group macro response and existing ledger links."""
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
 S=newWorldGame({country:'JP',era:2020,name:'Macro FX history'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const out={},previous=S.monthCommitted;await runMonth();if(S.monthCommitted!==previous+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const saved=parsePayload(savePayload(S)),frame=saved.worldExpansion.macroHistory.frames.at(-1),p=frame.fxPolicy,g=p.groups;
 const jp=g.find(r=>r[0]==='JP'),us=g.find(r=>r[0]==='US'),fr=g.find(r=>r[0]==='FR'),model=worldMacroFxModel(p);
 out.groups=p.modern===1&&g.length>1&&g.length<frame.rows.length&&jp[9]===1&&jp[7]===0;
 const source=x=>({scale:x[1],trade:x[2],capital:x[3],rate:x[4],inflation:x[5]});
 out.shock=g.every(r=>r[0]==='JP'||r[9]===null?r[7]===0:r[7]===worldMacroFxShock(source(r),source(jp)));
 out.euro=!!fr&&WORLD_EURO_MEMBERS.filter(code=>saved.world[code]).every(code=>worldMacroCurrencyRoot(model,code)==='FR'&&saved.world[code].fx===fr[9]);
 out.peg=!!us&&!!saved.world.SA&&saved.world.SA.fx===us[9]/3.75&&worldMacroCurrencyRoot(model,'SA')==='US';
 const legacy=worldMacroFxModel({modern:0,euro:1,independent:0});
 out.legacyLinks=worldMacroCurrencyRoot(legacy,'DE')==='FR'&&worldMacroCurrencyRoot(legacy,'NZ')==='UK'&&worldMacroLinkedFx(legacy,'NZ',10)===10;
 out.restored=worldValidateMacroHistory(saved)&&!check(saved).length&&!consolidate(saved).errors.length;
 out.panel=worldMacroHistoryPanel(saved,'FR').includes('通貨グループの為替反応')&&worldMacroSeries(saved,'DE',1).at(-1).fx.group[0]==='FR';
 const reject=fn=>{try{fn();return false}catch{return true}};
 const tamper=(fn)=>{const x=structuredClone(saved);fn(x.worldExpansion.macroHistory.frames.at(-1));return reject(()=>worldValidateMacroHistory(x))};
 out.groupTamper=tamper(f=>f.fxPolicy.groups.find(r=>r[0]==='US')[2]+=1000000000);
 out.shockTamper=tamper(f=>f.fxPolicy.groups.find(r=>r[0]==='US')[7]+=.001);
 out.pegTamper=tamper(f=>f.rows.find(r=>r[0]==='SA')[7]*=1.1);
 const old=structuredClone(saved);delete old.worldExpansion.macroHistory.frames.at(-1).fxPolicy;
 out.old=worldValidateMacroHistory(old)&&!worldMacroSeries(old,'DE',1).at(-1).fx;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro FX groups",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
