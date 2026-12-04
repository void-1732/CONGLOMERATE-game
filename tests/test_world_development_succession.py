"""Real Chromium: joint development contributor succession and historical payment allocation."""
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
        for pending in (True,False):
            result=page.evaluate("""async(pending)=>{
 S=newWorldGame({country:'JP',name:'Development succession'});saveAuto=async()=>true;requestOperationSaveV037=()=>true;VIEW_FIRM=S.playerId;
 const rootId=S.playerId,make=name=>initFirm(S,{name,country:'JP',industry:'auto',seedBase:650000,publicOwnership:true}),source=make('Contributor source'),target=make('Contributor successor'),f=id=>company(id,S);
 syncWorldIdentities(S);ensureMAState(S);post(f(rootId),{cash:50000000000},{capital:50000000000},'検証用資本','financing',S);
 for(const id of [source.id,target.id])executeMADeal(S,rootId,id,100,2.5);
 for(const id of [rootId,source.id,target.id]){const c=f(id);post(c,{cash:2000000000},{capital:2000000000},'検証用資本','financing',S);c.auto=false;c.delegate.mode='manual';c.rnd.budgetBase=0;for(const m of c.models)c.plans[m.id]=0;}
 const owner=f(rootId);owner.staff.designEngineers=1;owner.staffTarget.designEngineers=1;
 submitPartProject(S,owner,{family:'engine',name:'Joint development',values:{...PART_FAMILIES.engine.defaults},parent:null,output:null});
 const project=owner.partOperations.engineering.projects.at(-1);
 const view=id=>{VIEW_FIRM=id;PAGE='product';PRODUCT_VIEW='design';render();};
 const set=(id,value)=>{const el=document.querySelector('#'+id);if(!el)throw Error('missing '+id);el.value=String(value);};
 view(rootId);set('partDevelopmentProject',project.id);set('partDevelopmentMonths',120);set('partDevelopmentShare_'+source.id,3000);
 partContractsAction('partDevelopmentPropose');
 const id=S.partEconomy.developmentAgreements.at(-1)?.agreementId;if(!id)throw Error('propose failed');
 const row=()=>S.partEconomy.developmentAgreements.find(a=>a.agreementId===id),out={};
 const currentProject=()=>f(rootId).partOperations.engineering.projects.find(p=>p.id===project.id);
 const close=async()=>{const month=S.monthCommitted;await runMonth();if(S.monthCommitted!==month+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));};
 if(!pending){view(source.id);partContractsAction('partDevelopmentApprove',id);currentProject().status='APPROVED';currentProject().budget=currentProject().estimate;await close();}
 out.before=pending?row().approvedAt===null:row().approvedAt!==null&&row().settlements.length===1&&row().settlements[0].payments[0].firmId===source.id;
 if(!pending)currentProject().status='ON_HOLD';
 const reject=fn=>{try{fn();return false}catch{return true}};
 const original=JSON.stringify(phase8DevelopmentTerms(row())),spent=row().settlements.reduce((n,x)=>n+x.cost,0);
 out.selfGuard=phase8DevelopmentMoves(S,f(source.id),f(rootId))===null;
 const plan=startGroupMerger(S,rootId,source.id,target.id);
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const a=done.succession;
 out.moves=a.developmentMoves.length===1&&a.developmentMoves[0].slot===source.id&&a.developmentMoves[0].spent===spent&&JSON.stringify(a.developmentMoves[0].terms)===original;
 out.history=phase8DevelopmentParticipantAt(S,row(),source.id,a.sourceJournal)===source.id&&phase8DevelopmentParticipantAt(S,row(),source.id)===target.id&&row().shares[1].firmId===source.id;
 const missing=structuredClone(S),ma=groupMergerPlans(missing).find(x=>x.id===plan.id).succession;
 delete ma.developmentMoves;for(const [fid,j] of [[source.id,ma.sourceJournal],[target.id,ma.targetJournal]])delete company(fid,missing).journals.find(x=>x.id===j).mergerDevelopmentContracts;
 out.omission=reject(()=>parsePayload(savePayload(missing)));
 const changed=structuredClone(S);groupMergerPlans(changed).find(x=>x.id===plan.id).succession.developmentMoves[0].terms.maxCommittedLocal++;
 out.tamper=reject(()=>parsePayload(savePayload(changed)));
 S=parsePayload(savePayload(S));view(target.id);
 out.ui=document.querySelector('#partContracts')?.textContent.includes('Contributor successor')===true;
 if(pending)partContractsAction('partDevelopmentApprove',id);
 out.approved=row().approvedAt!==null&&row().approvalReceipts.at(-1).actor===(pending?target.id:source.id);
 currentProject().status='APPROVED';currentProject().budget=currentProject().estimate;
 await close();
 out.payment=row().settlements.at(-1)?.payments[0]?.firmId===target.id&&row().settlements.at(-1).payments[0].amount===Math.floor(row().settlements.at(-1).cost*3000/10000);
 out.persist=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length&&consolidate(S).cf.reconciled;
 return out;
}""", pending)
            assert all(v is True for v in result.values()),(pending,result)
            print("PASS joint development contributor succession",pending,result)
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
