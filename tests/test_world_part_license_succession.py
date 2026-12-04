"""Real Chromium: inherit part licensee rights without rewriting the legal grant."""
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
        result=page.evaluate("""async()=>{
 S=newWorldGame({country:'JP',name:'Part license succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;VIEW_FIRM=S.playerId;
 const rootId=S.playerId,make=name=>initFirm(S,{name,country:'JP',industry:'auto',seedBase:650000,publicOwnership:true}),source=make('License source'),target=make('License successor'),f=id=>company(id,S);
 syncWorldIdentities(S);ensureMAState(S);post(f(rootId),{cash:50000000000},{capital:50000000000},'検証用資本','financing',S);
 for(const id of [source.id,target.id])executeMADeal(S,rootId,id,100,2.5);
 for(const id of [rootId,source.id,target.id]){const c=f(id);post(c,{cash:2000000000},{capital:2000000000},'検証用資本','financing',S);c.auto=false;c.delegate.mode='manual';c.rnd.budgetBase=0;for(const m of c.models)c.plans[m.id]=0;}
 const owner=f(rootId);owner.staff.designEngineers=12;owner.staffTarget.designEngineers=12;
 submitPartProject(S,owner,{family:'engine',name:'License test engine',values:{...PART_FAMILIES.engine.defaults},parent:null,output:null});
 const project=owner.partOperations.engineering.projects.at(-1);project.status='APPROVED';project.budget=project.estimate;
 const close=async()=>{const month=S.monthCommitted;await runMonth();if(S.monthCommitted!==month+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 for(let i=0;i<4&&!S.partEconomy.specs.length;i++)await close();
 const spec=S.partEconomy.specs.find(x=>x.ownerFirmId===rootId);if(!spec)throw Error('fixture: part design not completed');
 const key=partKey(spec),plant=f(source.id).plants[0].id,out={};
 const view=id=>{VIEW_FIRM=id;PAGE='product';PRODUCT_VIEW='design';render();};
 const set=(id,value)=>{const el=document.querySelector('#'+id);if(!el)throw Error('missing input '+id);el.value=String(value);if(el.value!==String(value))throw Error('invalid input '+id+' '+value);};
 const propose=(grant,to,rate=0,plantId='')=>{
  view(rootId);set('partLicenseSpec',key);set('partLicenseFirm',to);set('partLicenseGrant',grant);set('partLicensePlant',plantId);
  set('partLicenseRate',rate);set('partLicensePaymentDays',rate?30:'');set('partLicenseMonths',120);
  const n=S.partEconomy.licenses.length;partContractsAction('partLicensePropose');if(S.partEconomy.licenses.length!==n+1)throw Error('proposal failed '+grant);
  return S.partEconomy.licenses.at(-1).licenseId;
 };
 const row=id=>S.partEconomy.licenses.find(l=>l.licenseId===id);
 const design=propose('designUse',source.id,120),manufacture=propose('manufacture',source.id,0,plant),read=propose('read',source.id);
 view(source.id);partContractsAction('partLicenseApprove',design);partContractsAction('partLicenseApprove',read);
 out.before=!!matchingPartLicense(S,f(source.id),spec,'designUse')&&!!matchingPartLicense(S,f(source.id),spec,'read')&&!matchingPartLicense(S,f(target.id),spec,'designUse')&&row(manufacture).approvedAt===null;
 const original=JSON.stringify([design,manufacture,read].map(id=>phase8PartLicenseTerms(row(id))));
 const reject=fn=>{try{fn();return false}catch{return true}};
 out.selfGuard=phase8PartLicenseMoves(S,f(source.id),f(rootId))===null;
 const plan=startGroupMerger(S,rootId,source.id,target.id);
 for(let i=1;i<plan.duration;i++)await close();
 processGroupMergers(S,[]);
 const done=groupMergerPlans(S).find(x=>x.id===plan.id);if(done.status!=='completed')throw Error('merge '+done.issue);
 const a=done.succession;
 out.moves=a.partLicenseMoves.length===3&&JSON.stringify(a.partLicenseMoves)===original&&JSON.stringify([design,manufacture,read].map(id=>phase8PartLicenseTerms(row(id))))===original;
 out.history=[design,manufacture,read].every(id=>phase8PartLicenseeAt(S,row(id),a.sourceJournal)===source.id&&phase8PartLicenseeAt(S,row(id))===target.id&&row(id).licenseeFirmId===source.id);
 out.authority=!!matchingPartLicense(S,f(target.id),partRecord(S,key),'designUse')&&!matchingPartLicense(S,f(source.id),partRecord(S,key),'designUse')&&!!matchingPartLicense(S,f(target.id),partRecord(S,key),'read');
 const missing=structuredClone(S),ma=groupMergerPlans(missing).find(x=>x.id===plan.id).succession;
 ma.partLicenseMoves.pop();for(const [id,j] of [[source.id,ma.sourceJournal],[target.id,ma.targetJournal]])company(id,missing).journals.find(x=>x.id===j).mergerPartLicenses.pop();
 out.omission=reject(()=>parsePayload(savePayload(missing)));
 const changed=structuredClone(S);changed.partEconomy.licenses.find(l=>l.licenseId===design).unitRateLocal++;
 out.tamper=reject(()=>parsePayload(savePayload(changed)));
 S=parsePayload(savePayload(S));view(target.id);
 out.ui=document.querySelector('#partContracts')?.textContent.includes('License successor')===true;
 partContractsAction('partLicenseApprove',manufacture);
 out.approval=row(manufacture).approvedSequence>a.targetJournal&&!!matchingPartLicense(S,f(target.id),partRecord(S,key),'manufacture',plant)&&!matchingPartLicense(S,f(target.id),partRecord(S,key),'manufacture',f(target.id).plants[0].id);
 partContractsAction('partLicenseEnd',read);out.closed=row(read).endedSequence>row(read).approvedSequence&&!matchingPartLicense(S,f(target.id),partRecord(S,key),'read');
 await close();
 out.persist=!!matchingPartLicense(S,f(target.id),partRecord(S,key),'designUse')&&row(design).endedAt===null&&!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length&&consolidate(S).cf.reconciled;
 return out;
}""")
        assert all(v is True for v in result.values()),result
        assert not errors,errors
        print("PASS BOM licensee succession, pending approval, plant rights, tamper rejection and month close",result)
        browser.close()
if __name__=="__main__":
    main()
