"""Scoped corporate tax profile and actual monthly accrual evidence."""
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
 S=newWorldGame({country:'JP',era:2020,name:'Macro tax history'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;
 const out={},previous=S.monthCommitted;await runMonth();if(S.monthCommitted!==previous+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
 const saved=parsePayload(savePayload(S)),frame=saved.worldExpansion.macroHistory.frames.at(-1),p=frame.taxPolicy;
 out.countryProfiles=p.rows.length===frame.rows.length&&p.rows.every(r=>{const q=phase7TaxProfileForState(saved,r[0],frame.month);return r[1]===q.bps&&r[2]===q.dataYear&&r[3]===q.status&&r[4]===(q.sourceId??null)});
 const totals=new Map(p.rows.map(r=>[r[0],[0,0,0,0]]));
 for(const firm of saved.firms)for(const j of firm.journals)if(j.when===frame.month&&totals.has(firm.country)){
  const t=totals.get(firm.country),fx=j.fxAtPost??worldReferenceFx(firm.country,saved),tax=Math.round(j.dr.reduce((n,[a,v])=>n+(a==='taxExpense'?v:0),0)*fx);
  if(j.taxAssessment){t[0]+=tax;t[1]+=Math.round(j.taxAssessment.taxableProfit*fx);t[2]++;}else t[3]+=tax;
 }
 out.journalReconcile=p.rows.every(r=>JSON.stringify(r.slice(5))===JSON.stringify(totals.get(r[0])));
 // A real initial month can have zero profitable firms. Exercise positive
 // taxable profit separately through the same production financeMonthly path.
 const fixture=structuredClone(saved),payer=fixture.firms.find(f=>f.id===fixture.playerId);
 for(const firm of fixture.firms)firm._profitStart=financials(firm).profit;
 post(payer,{cash:100000000},{otherRevenue:100000000},'TEST FIXTURE: taxable operating revenue','operating',fixture);
 financeMonthly(fixture,[]);
 const assessment=payer.journals.findLast(j=>j.when===ym(fixture.year,fixture.month)&&j.taxAssessment),profile=phase7TaxProfileForState(fixture,payer.country);
 const inputs=worldMacroInputs(fixture);
 out.positiveAssessment=!!assessment&&assessment.taxAssessment.bps===profile.bps&&assessment.amount===Math.round(assessment.taxAssessment.taxableProfit*profile.bps/10000)&&inputs[payer.country].taxAudited>=Math.round(assessment.amount*assessment.fxAtPost)&&inputs[payer.country].taxAssessmentCount>0;
 out.positiveAssessmentValidation=(()=>{try{phase7ValidateTaxAssessments(fixture);return true}catch{return false}})();
 out.cashSeparate=p.rows.every(r=>r[5]+r[8]===frame.flows.find(f=>f[0]===r[0])[4]);
 out.ukBoundary=phase7CorporateTaxProfile('UK',2023,3).bps===1900&&phase7CorporateTaxProfile('UK',2023,4).bps===2500;
 out.usBoundary=phase7CorporateTaxProfile('US',1908,12).bps===0&&phase7CorporateTaxProfile('US',1909,1).bps>0;
 const legacy=structuredClone(saved);delete legacy.worldExpansion.corporateTaxUSPre1909FromSeq;
 out.legacyConfig=phase7TaxProfileForState(legacy,'US',ym(1908,12)).bps===1500&&phase7TaxProfileForState(saved,'US',ym(1908,12)).bps===0;
 out.restored=worldValidateMacroHistory(saved)&&!check(saved).length&&!consolidate(saved).errors.length;
 out.panel=worldMacroHistoryPanel(saved,'JP').includes('国別法人税制度・計上実績')&&worldMacroSeries(saved,'JP',1).at(-1).taxPolicy[0]==='JP';
 const reject=fn=>{try{fn();return false}catch{return true}},tamper=fn=>{const x=structuredClone(saved);fn(x.worldExpansion.macroHistory.frames.at(-1).taxPolicy);return reject(()=>worldValidateMacroHistory(x))};
 out.profileTamper=tamper(p=>p.rows[0][1]++);
 out.accrualTamper=tamper(p=>p.rows[0][5]++);
 const old=structuredClone(saved);delete old.worldExpansion.macroHistory.frames.at(-1).taxPolicy;
 out.old=worldValidateMacroHistory(old)&&!worldMacroSeries(old,'JP',1).at(-1).taxPolicy;
 return out;
}""")
        assert all(result.values()),result
        print("PASS macro corporate tax",result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
