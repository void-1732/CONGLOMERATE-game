"""Check the 150-candidate catalog and pilot input/output cost conservation."""
from collections import Counter
from pathlib import Path
import os
import shutil

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        page.evaluate("""() => {
          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'試作生産試験'});
          VIEW_FIRM=S.playerId;
          const f=current();
          f.auto=false;
          f.delegate.mode='manual';
          for(const model of f.models)f.plans[model.id]=0;
          post(f,{materials:1500},{cash:1500},'試験用銅の購入','operating',S);
          f.stock.copper.q+=15;f.stock.copper.v+=1500;
          PAGE='facilityProduction';render();
        }""")
        items = page.evaluate("WORLD_PRODUCTS")
        assert len(items) == len({item["id"] for item in items}) == 150
        assert Counter(item["category"] for item in items) == {
            "resource": 30, "material": 45, "equipment": 30, "consumer": 30, "service": 15
        }
        assert {item["status"] for item in items} == {"DATA_CANDIDATE"}
        page.locator("#wire-plan-0").fill("12")
        page.get_by_role("button", name="目標を保存").first.click()
        result = page.evaluate("""async () => {
          const recipe=WIRE_RECIPE;
          const shadow=structuredClone(S), shadowFirm=company(shadow.playerId,shadow);
          shadowFirm.plants[0].paused=true;
          produceWorldWire(shadow,[]);
          const blocked=!shadowFirm.stock[recipe.productId];
          shadowFirm.plants[0].paused=false;
          const beforeCopper=shadowFirm.stock.copper.q;
          const beforeMaterials=acc(shadowFirm,'materials');
          const beforeCash=acc(shadowFirm,'cash');
          produceWorldWire(shadow,[]);
          produceWorldWire(shadow,[]);
          const shadowOutput=shadowFirm.stock[recipe.productId];
          const isolated=shadowOutput?.q===12 && shadowFirm.stock.copper.q===beforeCopper-12 &&
            acc(shadowFirm,'materials')-beforeMaterials===beforeCash-acc(shadowFirm,'cash') &&
            shadowOutput.v>=beforeCash-acc(shadowFirm,'cash') && check(shadow).length===0;
          const month=S.monthCommitted;
          await runMonth();
          const f=current();
          const output=f.stock[recipe.productId];
          return {
             blocked,isolated,advanced:S.monthCommitted===month+1,
             produced:output?.q===12,
             lowerCostMatches:f.journals.some(j=>j.text.startsWith('銅線の加工費')&&j.amount>0),
             clean:check(S).length===0&&consolidate(S).errors.length===0,
             restored:company(S.playerId,parsePayload(savePayload(S))).stock[recipe.productId]?.q===12
          };
        }""")
        assert all(result.values()), result
        chain = page.evaluate("""async()=>{
          S=newWorldGame({country:'JP',name:'Copper chain regression'});VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='reports';saveAuto=async()=>true;
          const f=current(),p=f.plants[0];p.lastProduced=0;p.componentLines=[];f.auto=false;f.delegate.mode='manual';for(const m of f.models)f.plans[m.id]=0;
          if(!f.research.tree.done.includes('materials-1'))f.research.tree.done.push('materials-1');
          const legacyBefore=JSON.stringify(f.stock.copper);
          for(const [id,q,v] of [['PRD-R02',9,900],['PRD-R04',3,150]]){post(f,{materials:v},{cash:v},'有償原料仕入','operating',S);f.stock[id]={q,v};}
          worldPlanSave(f,p,'PRD-M05',3);const start=acc(f,'cash');produceWorldSupplemental(S,[]);
          const copper=f.stock['PRD-M05'],smelted=copper?.q===3&&copper.v===1050+start-acc(f,'cash')&&f.stock['PRD-R02'].q===0&&f.stock['PRD-R04'].q===0;
          const before=JSON.stringify(S);let blocked=false;try{setWireProductionPlan(f,p,3,'PRD-R02')}catch{blocked=true};blocked=blocked&&JSON.stringify(S)===before;
          setWireProductionPlan(f,p,4,'PRD-M05');produceWorldWire(S,[]);const noDouble=!f.stock['PRD-M06'];
          worldPlanSave(f,p,'PRD-M05',0);S.month++;S.monthCommitted=ym(S.year,S.month)-1;p.lastProduced=0;
          const cash=acc(f,'cash'),cost=copper.v;produceWorldWire(S,[]);
          const output=f.stock['PRD-M06'],produced=output?.q===3&&copper.q===0&&output.v===cost+cash-acc(f,'cash')&&JSON.stringify(f.stock.copper)===legacyBefore;
          S.month++;S.monthCommitted=ym(S.year,S.month)-1;const unchanged=JSON.stringify(S);produceWorldWire(S,[]);const noFallback=JSON.stringify(S)===unchanged;
          const saved=parsePayload(savePayload(S)),loaded=company(f.id,saved),lp=loaded.plants[0];
          const restored=lp.wireInputStockKey==='PRD-M05'&&JSON.stringify(loaded.stock['PRD-M06'])===JSON.stringify(output)&&!check(saved).length&&!consolidate(saved).errors.length;
          const tampered=structuredClone(saved);company(f.id,tampered).plants[0].wireInputStockKey='PRD-R02';let rejects=false;try{parsePayload(savePayload(tampered))}catch(e){rejects=e.message.includes('原料台帳')}
          setWireProductionPlan(f,p,2,'copper');const legacy= !Object.hasOwn(p,'wireInputStockKey')&&p.wirePlan===2;
          const panel=worldProductionPanel(f,true).includes('wire-source-0')&&worldProductionPanel(f,true).includes('現物銅 PRD-M05');
          return {smelted,blocked,noDouble,produced,noFallback,restored,rejects,legacy,panel};
        }""")
        assert all(chain.values()), chain
        page.evaluate("PAGE='facilityProduction';render();")
        page.locator("#wire-source-0").select_option("PRD-M05")
        page.locator("#wire-plan-0").fill("3")
        page.get_by_role("button", name="目標を保存").first.click()
        assert page.evaluate("current().plants[0].wireInputStockKey==='PRD-M05' && current().plants[0].wirePlan===3")
        page.locator("#wire-source-0").select_option("copper")
        page.get_by_role("button", name="目標を保存").first.click()
        assert page.evaluate("!Object.hasOwn(current().plants[0],'wireInputStockKey')")
        assert not errors, errors
        browser.close()
    print("PASS: 150 provisional products, copper-wire planning, monthly material/conversion accounting, and save")


if __name__ == "__main__":
    main()
