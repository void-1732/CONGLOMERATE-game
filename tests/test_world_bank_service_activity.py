"""Real Chromium: bank service lifecycle cash evidence and historical parties."""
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
        bank_succession=page.evaluate("""async()=>{const s=newWorldGame({country:'JP',name:'Bank loan succession'}),root=company(s.playerId,s);
 const buyer=initFirm(s,{name:'Parent',country:'JP',industry:'service',seedBase:2000000,publicOwnership:true});
 const target=initFirm(s,{name:'Minority debtor',country:'JP',industry:'service',seedBase:450000,publicOwnership:true});
 const bank=initFirm(s,{name:'Independent creditor',country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
 syncWorldIdentities(s);ensureMAState(s);
 post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
 executeMADeal(s,root.id,buyer.id,100,2.5);
 for(const f of [buyer,bank])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
 executeMADeal(s,buyer.id,target.id,70,2.5);
 const loan=phase7IssueBankLoan(s,bank.id,target.id,360000,12),id=loan.id;
 const restricted=phase7RestrictedCash(s,target),buyerRestricted=phase7RestrictedCash(s,buyer),safe=phase8MergerSettlementSafe(s,buyer,target);
 const plan=startGroupMerger(s,buyer.id,target.id,buyer.id);
 const advance=st=>{const m=ym(st.year,st.month)+1;st.year=Math.floor(m/12);st.month=m%12+1;st.monthCommitted=m-1;applyWorldHistory(st);syncWorldIdentities(st);};
 const finance=st=>{for(const f of st.firms){f._profitStart=financials(f).profit;f._salesNow=0;f._unitsNow=0;}financeMonthly(st,[])};
 advance(s);finance(s);const oldPay=loan.payments.length,remaining=loan.remaining,terms=JSON.stringify(target.loans[0].repayment);
 const pre=phase7RestrictedCash(s,target),preBuyer=phase7RestrictedCash(s,buyer);
 for(let n=0;n<plan.duration;n++){advance(s);processGroupMergers(s,[]);}
 const done=groupMergerPlans(s).find(p=>p.id===plan.id),b=company(buyer.id,s),t=company(target.id,s),r=s.worldExpansion.bankLoans.find(x=>x.id===id);
 if(done.status!=='completed')throw Error(done.issue);
 const inherited=b.loans.find(x=>x.id===id),original=r.borrowerId===t.id&&r.payments.length===oldPay;
 const debt=acc(b,'debt')===-remaining&&!acc(t,'debt')&&!t.loans.length&&inherited.outstanding===remaining&&JSON.stringify(inherited.repayment)===terms;
 const funding=phase7RestrictedCash(s,b)===preBuyer+pre&&phase7RestrictedCash(s,t)===0;
 const restored=parsePayload(savePayload(s));advance(restored);finance(restored);
 const rr=restored.worldExpansion.bankLoans.find(x=>x.id===id),rb=company(b.id,restored),credit=company(bank.id,restored);
 const payment=rr.remaining<remaining&&rr.payments.length>oldPay&&rr.payments.slice(oldPay).every(p=>rb.journals.some(j=>j.id===p.borrowerJournal))&&acc(credit,'loanrec')===rr.remaining;
 const activity=worldServiceActivity(restored,'PRD-S06').filter(t=>t.contractId===id),issue=activity.find(t=>t.action==='DISBURSEMENT'),payments=activity.filter(t=>t.action!=='DISBURSEMENT');
 const exactActivity=issue?.customerId===t.id&&issue.amount===0&&issue.principal===loan.principal&&payments.length===rr.payments.length&&payments.reduce((n,t)=>n+t.amount,0)===rr.interestPaid&&payments.reduce((n,t)=>n+(t.principal??0),0)===rr.principal-rr.remaining
  &&payments.every((x,i)=>x.customerId===(i<oldPay?t.id:rb.id)&&x.providerId===bank.id&&x.month===rr.payments[i].month)&&new Set(activity.map(t=>t.ref)).size===activity.length;
 const saved=!check(restored).length&&!check(parsePayload(savePayload(restored))).length;
 S=structuredClone(restored);advance(S);VIEW_FIRM=S.playerId;saveAuto=async()=>true;
 const prev=S.monthCommitted;await runMonth();
 const monthly=S.monthCommitted===prev+1&&!LAST_MONTH_DIAGNOSTIC;
 const monthlyRecord=S.worldExpansion.bankLoans.find(x=>x.id===id),monthlyBalance=monthlyRecord.remaining<rr.remaining&&acc(company(bank.id,S),'loanrec')===monthlyRecord.remaining&&!check(S).length;
 const monthlySave=!check(parsePayload(savePayload(S))).length&&!consolidate(S).errors.length;
 const rejects=mut=>{const x=structuredClone(restored);mut(x,groupMergerPlans(x).find(p=>p.id===plan.id));try{parsePayload(savePayload(x));return false}catch(e){return true}};
 return {exactActivity,monthly,monthlyBalance,monthlySave,safe,restricted:restricted===360000&&buyerRestricted===0,original,debt,funding,payment,saved,duplicate:rejects((x,p)=>p.succession.loanMoves.push({...p.succession.loanMoves[0]})),wrongPrincipal:rejects((x,p)=>p.succession.loanMoves[0].principal++),missing:rejects((x,p)=>delete p.succession),wrongFunding:rejects((x,p)=>p.succession.restricted++),wrongJournal:rejects((x,p)=>company(p.toId,x).journals.find(j=>j.id===p.succession.targetJournal).mergerRestrictedCash++)};
}""")
        assert len(bank_succession)==16 and all(bank_succession.values()),bank_succession
        print("PASS Phase 8 ordinary bank borrower and servicing activity: 16/16")

        deposit_succession=page.evaluate("""()=>{const result={};
 for(const role of ['client','bank']){
  const s=newWorldGame({country:'JP',name:'Deposit '+role+' succession'}),root=company(s.playerId,s);
  const add=name=>initFirm(s,{name,country:'JP',industry:'service',seedBase:650000,publicOwnership:true});
  const buyer=add('Survivor'),target=add('Source'),other=add('Counterparty');
  syncWorldIdentities(s);ensureMAState(s);post(root,{cash:50000000000},{capital:50000000000},'検証用資本','financing',s);
  for(const f of [buyer,other])executeMADeal(s,root.id,f.id,100,2.5);
  post(buyer,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
  executeMADeal(s,buyer.id,target.id,100,2.5);
  for(const f of [target,other])post(f,{cash:1000000000},{capital:1000000000},'検証用資本','financing',s);
  const deny=fn=>{try{fn();return false}catch{return true}};
  const self=worldOpenBankDeposit(s,target.id,buyer.id,1000);
  result[role+'SelfBlocked']=deny(()=>startGroupMerger(s,buyer.id,target.id,buyer.id));
  worldWithdrawBankDeposit(s,target.id,self.id);
  const principal=80000,restricted=50000;
  if(role==='client')phase7IssueBankLoan(s,other.id,target.id,restricted,12);
  const receipt=role==='client'?worldOpenBankDeposit(s,target.id,other.id,principal):worldOpenBankDeposit(s,other.id,target.id,principal);
  const plan=startGroupMerger(s,buyer.id,target.id,buyer.id);
  for(let n=0;n<plan.duration;n++){const m=ym(s.year,s.month)+1;s.year=Math.floor(m/12);s.month=m%12+1;s.monthCommitted=m-1;applyWorldHistory(s);syncWorldIdentities(s);processGroupMergers(s,[]);}
  const done=groupMergerPlans(s).find(p=>p.id===plan.id),b=company(buyer.id,s),t=company(target.id,s),r=s.worldExpansion.bankDeposits.find(r=>r.id===receipt.id);
  if(done.status!=='completed')throw Error(done.issue);
  result[role+'Original']=phase8DepositPartyAt(s,r,role,r.journal)===t.id&&phase8DepositPartyAt(s,r,role)===b.id;
  result[role+'Balances']=role==='client'?acc(b,'worldBankDeposits')===principal&&!acc(t,'worldBankDeposits'):acc(b,'worldBankReserve')===principal&&acc(b,'worldDemandDeposits')===-principal&&!acc(t,'worldBankReserve')&&!acc(t,'worldDemandDeposits');
  result[role+'Consolidated']=!consolidate(s).errors.length&&consolidate(s).adjustments.bankDepositsEliminated===principal;
  const restored=parsePayload(savePayload(s)),p=groupMergerPlans(restored).find(p=>p.id===plan.id),holder=company(role==='client'?buyer.id:other.id,restored),bank=company(role==='client'?other.id:buyer.id,restored),before=phase7RestrictedCash(restored,holder);
  result[role+'Saved']=!check(restored).length;
  if(role==='client')result.clientRestricted=p.succession.depositMoves[0].restricted===restricted&&deny(()=>worldWithdrawBankDeposit(restored,target.id,receipt.id));
  worldReturnClosedBankDeposits(restored,[]);
  result[role+'NotAutoReturned']=restored.worldExpansion.bankDeposits.find(r=>r.id===receipt.id).returnedAt===null;
  worldWithdrawBankDeposit(restored,holder.id,receipt.id);
  result[role+'Refund']=!acc(holder,'worldBankDeposits')&&!acc(bank,'worldBankReserve')&&!acc(bank,'worldDemandDeposits')&&(role!=='client'||phase7RestrictedCash(restored,holder)===before+restricted);
  const activity=worldServiceActivity(restored,'PRD-S05').filter(t=>t.contractId===receipt.id);
  result[role+'Activity']=activity.length===2&&activity[0].action==='DEPOSIT'&&activity[1].action==='WITHDRAWAL'&&activity.every(t=>t.amount===0&&t.principal===principal)&&activity[0][role==='client'?'customerId':'providerId']===target.id&&activity[1][role==='client'?'customerId':'providerId']===buyer.id&&activity[1].month===ym(restored.year,restored.month);
  result[role+'RefundSaved']=!check(parsePayload(savePayload(restored))).length&&!consolidate(restored).errors.length;
  const rejects=mut=>{const x=structuredClone(restored);mut(x,groupMergerPlans(x).find(p=>p.id===plan.id));return deny(()=>parsePayload(savePayload(x)));};
  result[role+'Missing']=rejects((x,p)=>delete p.succession.depositMoves);
  result[role+'Principal']=rejects((x,p)=>p.succession.depositMoves[0].principal++);
  if(role==='client')result.clientForgery=rejects((x,p)=>p.succession.depositMoves[0].restricted++);
 }
 return result;}""")
        assert len(deposit_succession)==24 and all(deposit_succession.values()),deposit_succession
        print("PASS Phase 8 segregated bank deposit and withdrawal activity: 24/24")
        assert not errors,errors
        browser.close()
if __name__=="__main__":
    main()
