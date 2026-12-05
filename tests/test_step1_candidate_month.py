"""Targeted actual Chromium verification of STEP1 NPC planning and monthly accounting."""
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"), args=["--no-sandbox"])
        print("Chromium", browser.version)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        planned = page.evaluate("""() => {
          const s=newWorldGame({era:1900,country:'JP',name:'NPC実商品検証'});
          for(const f of s.firms)f.auto=false;
          const seller=initFirm(s,{name:'Independent supplier',country:'JP',industry:'manufacturing',seedBase:5000000});
          const buyer=initFirm(s,{name:'Independent tool buyer',country:'JP',industry:'manufacturing',seedBase:5000000});
          const sp=seller.plants[0],bp=buyer.plants[0];
          for(const f of [seller,buyer]){
            f.auto=true;for(const m of f.models)f.plans[m.id]=0;
            for(const id of ['materials-1','production-1'])if(!f.research.tree.done.includes(id))f.research.tree.done.push(id);
          }
          sp.siteId=bp.siteId='JP-TOK';sp.kind=bp.kind='integrated';
          syncPlant(seller);syncPlant(buyer);
          seller.staff.sales=seller.staffTarget.sales=0;
          worldPlanSave(buyer,bp,'PRD-E06',2);
          const events=[],reservations={cash:new Map(),quantity:new Map()};
          worldPlanNpcCatalog(s,events,false,reservations);
          const plan=sp.worldPlan;
          if(!sp.aiCatalogPlan||!plan||!['PRD-M03','PRD-M33'].includes(plan.productId)||plan.quantity<1)
            throw Error('No actual supplier plan: '+JSON.stringify({plan,events,cash:worldNpcSpendableCash(s,buyer)}));
          const first=JSON.stringify(plan),reserved=reservations.cash.get(buyer.id);
          worldPlanNpcCatalog(s,events,true,reservations);
          if(JSON.stringify(sp.worldPlan)!==first||reservations.cash.get(buyer.id)!==reserved)throw Error('Duplicate plan/reservation');
          const id=plan.productId,before=buyer.stock[id]?.q??0;
          produceWorldSupplemental(s,events);
          const stopped=(seller.stock[id]?.q??0)===0;
          if(!stopped)throw Error('Manufacturing without metered power must stop');
          if(!seller.research.tree.done.includes('energy-1'))seller.research.tree.done.push('energy-1');
          const buy=(key,q,value)=>{
            post(seller,{materials:value},{cash:value},'実電力試験の現物仕入','operating',s);
            const stock=seller.stock[key]??={q:0,v:0};stock.q+=q;stock.v+=value;
          };
          buy('PRD-E04',1,300);buy('PRD-R04',2,38);
          worldInstallGenerator(s,seller.id,sp.id);
          worldGeneratePower(s,seller.id,sp.id,2);
          produceWorldSupplemental(s,events);
          const supply=seller.stock[id]?.q??0;
          const buyerCash=acc(buyer,'cash'),sellerCash=acc(seller,'cash');
          worldSettleNpcCatalog(s,events);
          const received=(buyer.stock[id]?.q??0)-before;
          const clean=check(s);
          return {id,plan:plan.quantity,reserved,supply,received,stopped,powerUsed:s.worldExpansion.powerAllocations[sp.id].usedKwh,cashDebited:acc(buyer,'cash')<buyerCash,cashCredited:acc(seller,'cash')>sellerCash,errors:clean};
        }""")
        assert planned["reserved"] > 0 and planned["supply"] > 0 and planned["received"] > 0 and planned["stopped"] and planned["powerUsed"] > 0 and planned["cashDebited"] and planned["cashCredited"] and not planned["errors"], planned
        print("PASS: actual NPC planning, two-pass no duplicate reservation, physical production/receipt and cash settlement", json.dumps(planned))
        for era in (1900, 2020):
            result = page.evaluate("""async era => {
              S=newWorldGame({era,country:'JP',name:'STEP1月次回帰'});
              VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';saveAuto=async()=>true;render=()=>{};
              const month=S.monthCommitted;
              await runMonth();
              if(S.monthCommitted!==month+1)throw Error(JSON.stringify(LAST_MONTH_DIAGNOSTIC));
              const loaded=parsePayload(savePayload(S)),co=consolidate(loaded);
              return {era,month:loaded.monthCommitted,issues:check(loaded),consolidation:co.errors,cashFlow:co.cf.reconciled,restore:loaded.monthCommitted===S.monthCommitted};
            }""", era)
            assert not result["issues"] and not result["consolidation"] and result["cashFlow"] and result["restore"], result
            print("PASS: real monthly close and payload restoration", json.dumps(result))
        assert not errors, errors
        browser.close()

if __name__ == "__main__":
    main()
