"""SPEC-026: distribute actual estate cash across wages, taxes, trade and credit."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        page.set_content((Path(__file__).resolve().parents[1] / "index.html").read_text())
        page.wait_for_function("STORAGE_READY")
        proof = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Creditors'}),root=company(s.playerId,s);
 const make=name=>initFirm(s,{name,country:'JP',industry:'service',seedBase:2000000});
 const a=make('A'),b=make('B'),f=make('Borrower'),month=ym(s.year,s.month);
 for(const bank of [a,b]){
  bank.plants[0].siteId=worldBankServiceProfile('JP').siteId;
  bank.plants[0].siteCountry='JP';
 }
 syncWorldIdentities(s);ensureMAState(s);ensureV09Firm(f,s);
 post(root,{cash:5000000000},{capital:5000000000},'検証資本','financing',s);
 executeMADeal(s,root.id,f.id,70,2.5);
 executeMADeal(s,root.id,b.id,70,2.5);
 const deposit=worldOpenBankDeposit(s,f.id,b.id,10000);
 const first=phase7IssueBankLoan(s,a.id,f.id,60000,12);
 const second=phase7IssueBankLoan(s,b.id,f.id,30000,24);
 post(f,{cash:10000},{debt:10000},'銀行借入','financing',s);
 const external={id:'L'+s.seq++,outstanding:10000,rate:.05,due:month+36,repayment:phase7LoanSchedule(10000,month,36)};
 f.loans.push(external);
 (s.worldExpansion.externalLoanReceipts??=[]).push({id:external.id,borrowerId:f.id,principal:10000,month,due:external.due,journal:s.seq-2,repaymentMode:'fixedPrincipal'});
 post(f,{interestExpense:1200},{interestDue:1200},'未払利息','operating',s);
 post(a,{ar:1200},{otherRevenue:1200},'貸付利息','operating',s);
 f.loans[0].interestOutstanding=f.loans[0].parentInterestRemaining=1200;
 post(f,{labor:900},{wagesDue:900},'未払給与','operating',s);
 post(f,{taxExpense:400},{taxDue:400},'未払税金','operating',s);
 f.payables.push({account:'taxDue',amount:400,due:month+2});
 post(f,{otherExpense:500},{payable:500},'未払費用','operating',s);
 f.payables.push({account:'payable',amount:500,due:month+1});
 const spent=acc(f,'cash')-43000;
 post(f,{otherExpense:spent},{cash:spent},'現金支出','operating',s);
 f.lifecycle.phase='withdrawn';f.lifecycle.exited=month;
 for(const q of s.firms)q.auto=false;
 const ca=acc(a,'cash'),cb=acc(b,'cash');
 phase7UpdateBankCreditLosses(s);
 processBankruptcyLiquidations(s,[]);
 const e=s.bankruptcyLiquidations.find(x=>x.firmId===f.id);
 S=s;
 const panel=phase7EstateCreditorPanel([e]);
 const result={
  panel:panel.includes(first.id)&&panel.includes(second.id)&&panel.includes('外部銀行')&&panel.includes('未払税金'),
  deposit:deposit.returnedAt===month&&!acc(f,'worldBankDeposits')&&!acc(b,'worldDemandDeposits')&&!acc(b,'worldBankReserve'),
  priority:e.creditorPayments.map(r=>r.account).join()==='wagesDue,taxDue,payable,interestDue,debt,debt,debt',
  balanced:acc(f,'cash')===0&&acc(f,'debt')===-50000&&acc(f,'interestDue')===0&&!f.payables.length&&e.repaidLocal===53000,
  proportions:acc(a,'cash')===ca+31200&&acc(b,'cash')===cb+15000&&external.outstanding===5000,
  paired:first.remaining===30000&&first.interestPaid===1200&&second.remaining===15000&&acc(a,'loanrec')===30000&&acc(b,'loanrec')===15000,
  allowance:first.allowance===30000&&second.allowance===15000,
 };
 const seq=s.seq;processBankruptcyLiquidations(s,[]);
 result.idempotent=seq===s.seq;
 const rejected=change=>{
  const x=structuredClone(s),entry=x.bankruptcyLiquidations.find(q=>q.firmId===f.id);
  change(entry,x);
  try{parsePayload(savePayload(x));return false}catch{return true}
 };
 const restored=parsePayload(savePayload(s));
 result.roundtrip=!check(restored).length&&!consolidate(restored).errors.length;
 result.audit=rejected(e=>e.creditorPayments.pop())&&rejected(e=>e.creditorPayments[4].creditorId=b.id)
  &&rejected(e=>e.creditorPayments[5].received++)&&rejected(e=>e.repaidLocal++)
  &&rejected(e=>{delete e.creditorPayments;delete e.priorRepaidLocal;});
 const estate=company(f.id,restored);
 restored.month++;restored.monthCommitted++;
 post(estate,{cash:50000},{otherRevenue:50000},'追加清算収入','operating',restored);
 processBankruptcyLiquidations(restored,[]);
 const closed=parsePayload(savePayload(restored));
 result.closed=!estate.loans.length&&phase7EstateDebt(restored,estate)===0&&acc(estate,'cash')===0
  &&[a,b].every(q=>!acc(company(q.id,closed),'bankLoanAllowance')&&!acc(company(q.id,closed),'loanrec'))
  &&closed.worldExpansion.bankLoans.every(r=>!r.remaining)&&!check(closed).length&&!consolidate(closed).errors.length;
 return result;
}""")
        assert all(proof.values()), proof
        print("PASS SPEC-026", proof)
        browser.close()


if __name__ == "__main__":
    main()
