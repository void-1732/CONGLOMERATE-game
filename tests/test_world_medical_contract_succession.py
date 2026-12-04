"""Real Chromium: medical contract succession for both parties, cancellation and settlement."""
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
        for medical_cancel in (False, True):
            medical_succession=page.evaluate("""async(cancel)=>{S=newWorldGame({country:'JP',name:'Medical client succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Patient firm'),target=add('Successor'),provider=add('Clinic');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [source,target,provider])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,target,provider]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;f.staff.sales=5;f.staffTarget.sales=5;}
 for(const tech of ['production-1','energy-1'])if(!provider.research.tree.done.includes(tech))provider.research.tree.done.push(tech);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(provider,'PRD-E27',1,1500);put(provider,'PRD-E04',1,300);put(provider,'PRD-R04',10,900);
 worldInstallGenerator(S,provider.id,provider.plants[0].id);
 const clinic=worldInstallMedicalClinic(S,provider.id,provider.plants[0].id,2);
 worldGeneratePower(S,provider.id,clinic.plantId,1);
 const request=worldRequestMedicalService(S,source.id,clinic.id,source.plants[0].id,3);
 const first=worldPerformMedicalService(S,provider.id,request.id,1),snapshot=JSON.stringify(request);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8MedicalClientMoves(S,source,target)?.some(m=>m.id===request.id&&m.remaining===2);
 const self=reject(()=>startGroupMerger(S,root.id,source.id,provider.id));
 const guard=reject(()=>startGroupMerger(S,root.id,provider.id,source.id));
 const plan=startGroupMerger(S,root.id,source.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.medicalRequests.find(r=>r.id===request.id),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&done.succession.medicalClientMoves[0].remaining===2&&b.plants.some(p=>p.id===row.plantId);
 const chain=phase8MedicalClientAt(S,row,first.journal)===source.id&&phase8MedicalClientAt(S,row)===target.id;
 const a=done.succession,terms=phase8MedicalTerms(row);
 const evidence=JSON.stringify(a.medicalClientMoves[0].terms)===JSON.stringify(terms)&&[source.id,target.id].every((id,i)=>JSON.stringify(company(id,S).journals.find(j=>j.id===[a.sourceJournal,a.targetJournal][i]).mergerMedicalRequests)===JSON.stringify(a.medicalClientMoves));
 const forged=structuredClone(S);forged.worldExpansion.medicalRequests.find(r=>r.id===request.id).successionVersion=undefined;
 const downgrade=reject(()=>parsePayload(savePayload(forged)));
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.medicalClientMoves[0].remaining++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);delete groupMergerPlans(missing).find(p=>p.id===plan.id).succession.medicalClientMoves;
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const client=company(target.id,S),pre=acc(client,'cash'),p=company(provider.id,S);
 const oldDenied=reject(()=>worldCancelMedicalRequest(S,source.id,request.id));
 if(cancel)worldCancelMedicalRequest(S,target.id,request.id);
 else {put(p,'PRD-R04',1,90);worldGeneratePower(S,p.id,clinic.plantId,1);worldPerformMedicalService(S,p.id,request.id,2);}
 const final=S.worldExpansion.medicalRequests.find(r=>r.id===request.id);
 const activity=worldServiceActivity(S,'PRD-S08'),old=activity.find(t=>t.ref===first.id);
 const settled=cancel?final.status==='CANCELLED'&&final.cancelledBy===target.id&&acc(client,'cash')===pre&&activity.length===1:final.status==='COMPLETE'&&final.performedQuantity===3&&acc(client,'cash')===pre-2*final.unitFee&&activity.some(t=>t.customerId===target.id&&t.quantity===2);
 const history=final.clientId===source.id&&old?.customerId===source.id&&old.quantity===1;
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 return {candidate,self,guard,inherited,chain,evidence,downgrade,bad,rejectMissing,saved,oldDenied,settled,history,clean};
}""", medical_cancel)
            assert len(medical_succession)==14 and all(medical_succession.values()),medical_succession
        print("PASS Phase 8 partial medical request client succession: 28/28")
        for medical_provider_cancel in (False, True):
            medical_provider_succession=page.evaluate("""async(cancel)=>{S=newWorldGame({country:'JP',name:'Medical provider succession'});saveAuto=async()=>true;const root=company(S.playerId,S);VIEW_FIRM=root.id;
 const add=name=>initFirm(S,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 const source=add('Patient firm'),target=add('Successor'),provider=add('Clinic');
 syncWorldIdentities(S);ensureMAState(S);post(root,{cash:50000000000},{capital:50000000000},'試験用資本','financing',S);
 for(const f of [source,target,provider])executeMADeal(S,root.id,f.id,100,2.5);
 S.year=2001;S.month=1;S.monthCommitted=ym(S.year,S.month)-1;applyWorldHistory(S);syncWorldIdentities(S);
 for(const f of [root,source,target,provider]){post(f,{cash:1000000000},{capital:1000000000},'試験用資本','financing',S);f.auto=false;f.delegate.mode='manual';f.rnd.budgetBase=0;f.staff.sales=5;f.staffTarget.sales=5;}
 for(const tech of ['production-1','energy-1'])if(!provider.research.tree.done.includes(tech))provider.research.tree.done.push(tech);
 const put=(f,id,q,v)=>{post(f,{materials:v},{cash:v},'試験用仕入','operating',S);f.stock[id]??={q:0,v:0};f.stock[id].q+=q;f.stock[id].v+=v};
 put(provider,'PRD-E27',1,1500);put(provider,'PRD-E04',1,300);put(provider,'PRD-R04',10,900);
 worldInstallGenerator(S,provider.id,provider.plants[0].id);
 const clinic=worldInstallMedicalClinic(S,provider.id,provider.plants[0].id,2);
 worldGeneratePower(S,provider.id,clinic.plantId,1);
 const request=worldRequestMedicalService(S,source.id,clinic.id,source.plants[0].id,3);
 const first=worldPerformMedicalService(S,provider.id,request.id,1),snapshot=JSON.stringify(request);
 const reject=fn=>{try{fn();return false}catch{return true}};
 const candidate=phase8InfrastructureMoves(S,provider).some(m=>m.id===clinic.id&&m.directMedical===true);
 const self=reject(()=>startGroupMerger(S,root.id,provider.id,source.id));
 const plan=startGroupMerger(S,root.id,provider.id,target.id);
 const close=async()=>{const m=S.monthCommitted;await runMonth();if(S.monthCommitted!==m+1||LAST_MONTH_DIAGNOSTIC)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC))};
 for(let n=0;n<plan.duration;n++)await close();
 const done=groupMergerPlans(S).find(p=>p.id===plan.id);if(done.status!=='completed')throw Error(done.issue);
 const row=S.worldExpansion.medicalRequests.find(r=>r.id===request.id),b=company(target.id,S);
 const inherited=JSON.stringify(row)===snapshot&&done.succession.infrastructureMoves.some(m=>m.id===clinic.id&&m.directMedical===true)&&b.plants.some(p=>p.id===clinic.plantId)&&S.worldExpansion.medicalClinics[clinic.id].ownerCompanyId===target.id;
 const chain=phase8MedicalProviderAt(S,row,first.journal)===provider.id&&phase8MedicalProviderAt(S,row)===target.id;
 const a=done.succession,terms=phase8MedicalTerms(row);
 const evidence=a.medicalProviderMoves.length===1&&a.medicalProviderMoves[0].remaining===2&&JSON.stringify(a.medicalProviderMoves[0].terms)===JSON.stringify(terms)&&[provider.id,target.id].every((id,i)=>JSON.stringify(company(id,S).journals.find(j=>j.id===[a.sourceJournal,a.targetJournal][i]).mergerMedicalProviderRequests)===JSON.stringify(a.medicalProviderMoves));
 const omitted=structuredClone(S),oa=groupMergerPlans(omitted).find(p=>p.id===plan.id).succession;
 delete oa.medicalProviderMoves;for(const [id,j] of [[provider.id,oa.sourceJournal],[target.id,oa.targetJournal]])delete company(id,omitted).journals.find(x=>x.id===j).mergerMedicalProviderRequests;
 const omission=reject(()=>parsePayload(savePayload(omitted)));
 const changed=structuredClone(S);groupMergerPlans(changed).find(p=>p.id===plan.id).succession.medicalProviderMoves[0].terms.quantity++;
 const termsDenied=reject(()=>parsePayload(savePayload(changed)));
 const tamper=structuredClone(S);groupMergerPlans(tamper).find(p=>p.id===plan.id).succession.infrastructureMoves.find(m=>m.id===clinic.id).gross++;
 const bad=reject(()=>parsePayload(savePayload(tamper)));
 const missing=structuredClone(S);const plan2=groupMergerPlans(missing).find(p=>p.id===plan.id);plan2.succession.infrastructureMoves=plan2.succession.infrastructureMoves.filter(m=>m.id!==clinic.id);
 const rejectMissing=reject(()=>parsePayload(savePayload(missing)));
 S=parsePayload(savePayload(S));const saved=!check(S).length&&!consolidate(S).errors.length;
 const client=company(source.id,S),pre=acc(client,'cash'),p=company(target.id,S);
 const oldDenied=reject(()=>worldPerformMedicalService(S,provider.id,request.id,1));
 if(cancel)worldCancelMedicalRequest(S,source.id,request.id);
 else {put(p,'PRD-R04',1,90);worldGeneratePower(S,p.id,clinic.plantId,1);worldPerformMedicalService(S,p.id,request.id,2);}
 const final=S.worldExpansion.medicalRequests.find(r=>r.id===request.id);
 const activity=worldServiceActivity(S,'PRD-S08'),old=activity.find(t=>t.ref===first.id);
 const settled=cancel?final.status==='CANCELLED'&&final.cancelledBy===source.id&&acc(client,'cash')===pre&&activity.length===1:final.status==='COMPLETE'&&final.performedQuantity===3&&acc(client,'cash')===pre-2*final.unitFee&&activity.some(t=>t.providerId===target.id&&t.quantity===2);
 const history=final.providerId===provider.id&&old?.providerId===provider.id&&old.quantity===1;
 const clean=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const next=add('Second successor');syncWorldIdentities(S);executeMADeal(S,root.id,next.id,100,2.5);next.auto=false;next.delegate.mode='manual';next.rnd.budgetBase=0;
 if(cancel)worldRetireDomesticAsset(S,target.id,'medical',clinic.id);
 const candidate2=phase8InfrastructureMoves(S,company(target.id,S)).find(m=>m.id===clinic.id);
 const plan2nd=startGroupMerger(S,root.id,target.id,next.id);
 for(let n=0;n<plan2nd.duration;n++)await close();
 const done2=groupMergerPlans(S).find(p=>p.id===plan2nd.id);if(done2.status!=='completed')throw Error(done2.issue);
 const latest=S.worldExpansion.medicalClinics[clinic.id],move=done2.succession.infrastructureMoves.find(m=>m.id===clinic.id);
 const second=latest.ownerCompanyId===next.id&&phase8MedicalProviderAt(S,final,first.journal)===provider.id&&phase8MedicalProviderAt(S,final)===next.id;
 const basis=cancel?candidate2.gross===0&&candidate2.dep===0&&move.gross===0&&move.dep===0&&Number.isSafeInteger(move.retirementJournal):move.gross===latest.assetValue;
 const restored=!!parsePayload(savePayload(S))&&!check(S).length&&!consolidate(S).errors.length;
 return {candidate,self,inherited,chain,evidence,omission,termsDenied,bad,rejectMissing,saved,oldDenied,settled,history,clean,second,basis,restored};
}""", medical_provider_cancel)
            assert len(medical_provider_succession)==17 and all(medical_provider_succession.values()),medical_provider_succession
        print("PASS Phase 8 medical provider succession: 34/34")
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
