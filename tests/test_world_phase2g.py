"""Two sourced domestic corridors, receiving buffers and historical equipment title."""

import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium"),
            args=["--no-sandbox"],
        )
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        reserved_transport=page.evaluate("""() => {const results=[];for(const kind of ['asset','dispatch'])for(const boundary of [-1,0,1,2]){
          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'Phase 2-G'});
          const seller=company(S.playerId),origin=seller.plants.find(p=>p.kind==='integrated');
          const capital=60000000;
          post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
          const parentJournal=seller.journals.at(-1).id;
          const buyer=initFirm(S,{name:'Phase 2-G buyer',country:'JP',industry:'manufacturing',
            seedBase:capital*COUNTRIES.JP.fx/100,size:.7,strategy:'balanced',publicOwnership:false});
          buyer.owners=[{id:seller.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:seller.id,childId:buyer.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:buyer.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(buyer,'cash'),'JP')});
          const buyerOrigin=buyer.plants[0];
          const place=(firm,site,id)=>{
            const p={...structuredClone(firm.plants[0]),id,siteId:site,siteCountry:'JP',
              name:id,construction:null,paused:false,renovation:null};
            firm.plants.push(p);
            syncPlant(firm);
            return p;
          };
          origin.siteId=buyerOrigin.siteId='JP-TOK';
          const railReceiver=place(buyer,'JP-YOK','P-G-RAIL');
          const roadReceiver=place(buyer,'JP-NGO','P-G-ROAD');
          const warehouseBuyer=place(seller,'JP-YOK','P-G-XFER');
          for(const firm of [seller,buyer]){
            firm.auto=false;
            firm.delegate.mode='manual';
            for(const model of firm.models)firm.plans[model.id]=0;
            for(const tech of ['production-1','materials-6','energy-1']){
              if(!firm.research.tree.done.includes(tech))firm.research.tree.done.push(tech);
            }
          }
          const date=(year,month)=>{
            S.year=year; S.month=month;
            S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);
            syncWorldIdentities(S);
          };
          const buy=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
            const stock=f.stock[id]??={q:0,v:0};
            stock.q+=q; stock.v+=v;
          };
          const refuses=(action,expected)=>{
            try{action();return false}
            catch(error){return error.message.includes(expected)}
          };
          const railId='JP-SHIMBASHI-YOKOHAMA',roadId='JP-TOMEI-TOKYO-KOMAKI';
          const railWarehouseId='JP-YOKOHAMA-SHINKO',roadWarehouseId='JP-NAGOYA-SILO';
          const register=(id,from='JP-TOK',to='JP-NGO',km=347)=>
            worldRegisterDomesticRoute(S,seller.id,from,to,km,'VERIFIED',id);
          date(1969,5);
          const opens=refuses(()=>register(roadId),'開通月');
          date(1970,1);
          origin.componentLines=[];origin.wirePlan=0;
          const rejectsFiction=refuses(()=>register('made-up-source'),'史料')
            &&refuses(()=>register(roadId,'JP-TOK','JP-OSA',347),'端点');
          buy(seller,'PRD-E16',1,1200);
          const needsWagon=refuses(()=>register(railId,'JP-TOK','JP-YOK',29),'現物設備')
            &&seller.stock['PRD-E16'].q===1;
          buy(seller,'PRD-E17',1,360);
          buy(seller,'PRD-E15',1,720);
          buy(seller,'PRD-R19',16,160);
          buy(seller,'PRD-R04',6,30);
          buy(seller,'PRD-R22',8,64);
          buy(seller,'PRD-R05',9,90);
          buy(seller,'PRD-M16',8,48);
          const recipeIds=['PRD-M15','PRD-M16','PRD-M17'];
          const refineries=recipeIds.every(id=>{
            const r=WORLD_SUPPLEMENTAL_BY_ID.get(id);
            return r.unit==='L'&&r.inputs[0][0]==='PRD-R05'&&r.powerKwh>0
              &&worldRecipeUnlocked(seller,r,1970)&&!worldRecipeUnlocked(seller,r,1900);
          });
          seller.staff.production=500;
          origin.lastProduced=0;
          worldPlanSave(seller,origin,'PRD-M15',1);
          produceWorldSupplemental(S,[]);
          const noFreeFuel=!seller.stock['PRD-M15']&&seller.stock['PRD-R05'].q===9;
          buy(seller,'PRD-E04',1,500);
          buy(seller,'PRD-R04',1,5);
          worldInstallGenerator(S,seller.id,origin.id);
          worldGeneratePower(S,seller.id,origin.id,1);
          const beforeProcessing=acc(seller,'cash');
          produceWorldSupplemental(S,[]);
          const refining=noFreeFuel&&seller.stock['PRD-M15']?.q===1
            &&seller.stock['PRD-R05'].q===6&&seller.stock['PRD-R04'].q===6
            &&seller.stock['PRD-M15'].v>30+beforeProcessing-acc(seller,'cash');
          buy(buyer,'PRD-E20',2,240);
          const rail=register(railId,'JP-TOK','JP-YOK',29);
          const road=register(roadId);
          const railDepot=worldInstallDomesticWarehouse(S,buyer.id,railReceiver.id,railWarehouseId);
          const roadDepot=worldInstallDomesticWarehouse(S,buyer.id,roadReceiver.id,roadWarehouseId);
          const transfer=(kind,assetId,fromCompanyId,toCompanyId,toPlantId)=>
            worldTransferDomesticAsset(S,{kind,assetId,fromCompanyId,toCompanyId,toPlantId});
          const dispatch=(route,p,product,quantity)=>worldDispatchDomesticShipment(
            S,route.id,seller.id,origin.id,buyer.id,p.id,product,quantity,16);

 if(kind==='asset'&&boundary===-1){
  for(const [qty,value,take] of [[3,4503599627370493,3],[5,4503599627370494,5],[3,4503599627370494,2],[5,4503599627370496,2],[3,100,1]]){
   const trial=structuredClone(S),f=company(seller.id,trial),product='PRD-R19';
   const old=consume(f,product,f.stock[product].q);
   post(f,{cogs:old},{materials:old},'検証用の在庫払出','operating',trial);
   post(f,{cash:value},{capital:value},'検証用の境界資本','financing',trial);
   post(f,{materials:value},{cash:value},'検証用の境界貨物','operating',trial);
   f.stock[product]={q:qty,v:value};
   const shipmentCargo=worldDomesticCargo(trial,rail.id,f.id,origin.id,buyer.id,railReceiver.id,product);
   if(shipmentCargo.problem)throw Error(shipmentCargo.problem);
   const quote=worldDomesticQuote(shipmentCargo,take,16,trial);
   const expected=Number((2n*BigInt(value)*BigInt(take)+BigInt(qty))/(2n*BigInt(qty))),materials=acc(f,'materials');
   if(quote.problem||quote.bookCost!==expected)throw Error('国内貨物見積簿価 '+JSON.stringify(quote));
   const receipt=worldPostDomesticShipment(trial,shipmentCargo,quote);
   if(receipt.bookCost!==expected||f.stock[product].q!==qty-take||f.stock[product].v!==value-expected
     ||acc(f,'worldShipmentStock')!==expected||acc(f,'materials')!==materials-expected-quote.fuelBookCost)
     throw Error('国内貨物払出と仕訳の不一致');
  }
 }
 const net=rail.assetValue-(rail.accumulatedDepreciation??0),cargo=worldDomesticCargo(S,rail.id,seller.id,origin.id,buyer.id,railReceiver.id,'PRD-R19'),quote=worldDomesticQuote(cargo,3,16,S),fee=kind==='asset'?net:quote.prepay;
 const target=S.firms.find(f=>f.id!==buyer.id&&f.id!==seller.id&&f.country===buyer.country),q=maQuote(S,buyer,target,1,1),reserved=localFromBase(q.total,buyer.country,S),available=boundary===-1?0:boundary===0?fee-1:fee*boundary;
 const spend=acc(buyer,'cash')-reserved-available;if(spend<0)throw Error('fixture cash');post(buyer,{otherExpense:spend},{cash:spend},'検証用資金制限','operating',S);phase7ProposeMA(S,buyer.id,target.id,1,1);
 const before=JSON.stringify(S),cash=acc(buyer,'cash'),sCash=acc(seller,'cash'),qty=seller.stock['PRD-R19'].q,fuel=seller.stock['PRD-R04'].q,ppe=acc(seller,'ppe'),bPpe=acc(buyer,'ppe'),reserve=JSON.stringify(S.worldExpansion.maReservations);
 let error=null,receipt;try{receipt=kind==='asset'?transfer('route',rail.id,seller.id,buyer.id,buyerOrigin.id):dispatch(rail,railReceiver,'PRD-R19',3)}catch(e){error=e.message}
 const expected=available>=fee;
 const checks={refusal:expected?!error:!!error,unchanged:expected||before===JSON.stringify(S),cash:cash-acc(buyer,'cash')===(expected?fee:0)&&acc(seller,'cash')-sCash===(expected?fee:0),owner:rail.ownerCompanyId===(kind==='asset'&&expected?buyer.id:seller.id),stock:seller.stock['PRD-R19'].q===qty-(kind==='dispatch'&&expected?3:0)&&seller.stock['PRD-R04'].q===fuel-(kind==='dispatch'&&expected?quote.fuelRequired:0),ppe:acc(seller,'ppe')===ppe-(kind==='asset'&&expected?rail.assetValue:0)&&acc(buyer,'ppe')===bPpe+(kind==='asset'&&expected?fee:0),receipt:!!receipt===expected,reserve:reserve===JSON.stringify(S.worldExpansion.maReservations),accounting:!check(S).length&&!consolidate(S).errors.length};
 try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length&&JSON.stringify(saved.worldExpansion.maReservations)===reserve}catch{checks.restored=false}
 results.push({kind,boundary,fee,error,checks});
 }return results;}""")
        assert len(reserved_transport)==8 and all(all(row["checks"].values()) for row in reserved_transport), reserved_transport
        print("PASS domestic full/partial-lot exact quote: 5 actual cargo dispatch and ledger boundaries")
        print("PASS domestic asset/dispatch: 8 reserved cash boundaries, atomic refusal, ownership, inventory and JSON restore")
        inactive_install = page.evaluate("""()=>{const results=[];for(const kind of ['route','warehouse'])for(const status of ['active','withdrawn','integrated']){          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'Phase 2-G'});
          const seller=company(S.playerId),origin=seller.plants.find(p=>p.kind==='integrated');
          const capital=60000000;
          post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
          const parentJournal=seller.journals.at(-1).id;
          const buyer=initFirm(S,{name:'Phase 2-G buyer',country:'JP',industry:'manufacturing',
            seedBase:capital*COUNTRIES.JP.fx/100,size:.7,strategy:'balanced',publicOwnership:false});
          buyer.owners=[{id:seller.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:seller.id,childId:buyer.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:buyer.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(buyer,'cash'),'JP')});
          const buyerOrigin=buyer.plants[0];
          const place=(firm,site,id)=>{
            const p={...structuredClone(firm.plants[0]),id,siteId:site,siteCountry:'JP',
              name:id,construction:null,paused:false,renovation:null};
            firm.plants.push(p);
            syncPlant(firm);
            return p;
          };
          origin.siteId=buyerOrigin.siteId='JP-TOK';
          const railReceiver=place(buyer,'JP-YOK','P-G-RAIL');
          const roadReceiver=place(buyer,'JP-NGO','P-G-ROAD');
          const warehouseBuyer=place(seller,'JP-YOK','P-G-XFER');
          for(const firm of [seller,buyer]){
            firm.auto=false;
            firm.delegate.mode='manual';
            for(const model of firm.models)firm.plans[model.id]=0;
            for(const tech of ['production-1','materials-6','energy-1']){
              if(!firm.research.tree.done.includes(tech))firm.research.tree.done.push(tech);
            }
          }
          const date=(year,month)=>{
            S.year=year; S.month=month;
            S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);
            syncWorldIdentities(S);
          };
          const buy=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
            const stock=f.stock[id]??={q:0,v:0};
            stock.q+=q; stock.v+=v;
          };
          const refuses=(action,expected)=>{
            try{action();return false}
            catch(error){return error.message.includes(expected)}
          };
          const railId='JP-SHIMBASHI-YOKOHAMA',roadId='JP-TOMEI-TOKYO-KOMAKI';
          const railWarehouseId='JP-YOKOHAMA-SHINKO',roadWarehouseId='JP-NAGOYA-SILO';
          const register=(id,from='JP-TOK',to='JP-NGO',km=347)=>
            worldRegisterDomesticRoute(S,seller.id,from,to,km,'VERIFIED',id);
          date(1969,5);
          const opens=refuses(()=>register(roadId),'開通月');
          date(1970,1);
          origin.componentLines=[];origin.wirePlan=0;
          const rejectsFiction=refuses(()=>register('made-up-source'),'史料')
            &&refuses(()=>register(roadId,'JP-TOK','JP-OSA',347),'端点');
          buy(seller,'PRD-E16',1,1200);
          const needsWagon=refuses(()=>register(railId,'JP-TOK','JP-YOK',29),'現物設備')
            &&seller.stock['PRD-E16'].q===1;
          buy(seller,'PRD-E17',1,360);
          buy(seller,'PRD-E15',1,720);
          buy(seller,'PRD-R19',16,160);
          buy(seller,'PRD-R04',6,30);
          buy(seller,'PRD-R22',8,64);
          buy(seller,'PRD-R05',9,90);
          buy(seller,'PRD-M16',8,48);
          const recipeIds=['PRD-M15','PRD-M16','PRD-M17'];
          const refineries=recipeIds.every(id=>{
            const r=WORLD_SUPPLEMENTAL_BY_ID.get(id);
            return r.unit==='L'&&r.inputs[0][0]==='PRD-R05'&&r.powerKwh>0
              &&worldRecipeUnlocked(seller,r,1970)&&!worldRecipeUnlocked(seller,r,1900);
          });
          seller.staff.production=500;
          origin.lastProduced=0;
          worldPlanSave(seller,origin,'PRD-M15',1);
          produceWorldSupplemental(S,[]);
          const noFreeFuel=!seller.stock['PRD-M15']&&seller.stock['PRD-R05'].q===9;
          buy(seller,'PRD-E04',1,500);
          buy(seller,'PRD-R04',1,5);
          worldInstallGenerator(S,seller.id,origin.id);
          worldGeneratePower(S,seller.id,origin.id,1);
          const beforeProcessing=acc(seller,'cash');
          produceWorldSupplemental(S,[]);
          const refining=noFreeFuel&&seller.stock['PRD-M15']?.q===1
            &&seller.stock['PRD-R05'].q===6&&seller.stock['PRD-R04'].q===6
            &&seller.stock['PRD-M15'].v>30+beforeProcessing-acc(seller,'cash');
          buy(buyer,'PRD-E20',2,240);

const firm=kind==='route'?seller:buyer,plant=kind==='route'?origin:railReceiver;const oldLifecycle=firm.lifecycle,oldReorg=firm.reorgStatus;
if(status==='withdrawn')firm.lifecycle={...oldLifecycle,phase:'withdrawn'};if(status==='integrated')firm.reorgStatus='integrated';
const before=JSON.stringify(S),oldPpe=acc(firm,'ppe'),oldMaterials=acc(firm,'materials'),cash=acc(firm,'cash');
const keys=kind==='route'?['PRD-E16','PRD-E17']:['PRD-E20'];const stocks=keys.map(id=>({...firm.stock[id]}));const cost=stocks.reduce((n,t)=>n+Math.round(t.v/t.q),0);let receipt,error=null;
try{receipt=kind==='route'?register(railId,'JP-TOK','JP-YOK',29):worldInstallDomesticWarehouse(S,firm.id,plant.id,railWarehouseId)}catch(e){error=e.message}
const expected=status==='active',checks={result:expected?!error&&!!receipt:!!error&&!receipt,unchanged:expected||before===JSON.stringify(S),ppe:acc(firm,'ppe')===oldPpe+(expected?cost:0),materials:acc(firm,'materials')===oldMaterials-(expected?cost:0),cash:acc(firm,'cash')===cash,stock:keys.every((id,i)=>firm.stock[id].q===stocks[i].q-(expected?1:0)),owner:!expected||receipt?.ownerCompanyId===firm.id};
if(oldLifecycle===undefined)delete firm.lifecycle;else firm.lifecycle=oldLifecycle;if(oldReorg===undefined)delete firm.reorgStatus;else firm.reorgStatus=oldReorg;
try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length}catch(e){checks.restored=false}
results.push({kind,status,error,checks});}return results;}""")
        assert len(inactive_install)==6 and all(all(row["checks"].values()) for row in inactive_install),inactive_install
        print("PASS: six active/inactive logistics installation cases with atomic refusal and accounting restore")
        inactive_asset_buyer = page.evaluate("""()=>{const results=[];for(const kind of ['route','warehouse'])for(const status of ['active','withdrawn','integrated']){          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'Phase 2-G'});
          const seller=company(S.playerId),origin=seller.plants.find(p=>p.kind==='integrated');
          const capital=60000000;
          post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
          const parentJournal=seller.journals.at(-1).id;
          const buyer=initFirm(S,{name:'Phase 2-G buyer',country:'JP',industry:'manufacturing',
            seedBase:capital*COUNTRIES.JP.fx/100,size:.7,strategy:'balanced',publicOwnership:false});
          buyer.owners=[{id:seller.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:seller.id,childId:buyer.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:buyer.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(buyer,'cash'),'JP')});
          const buyerOrigin=buyer.plants[0];
          const place=(firm,site,id)=>{
            const p={...structuredClone(firm.plants[0]),id,siteId:site,siteCountry:'JP',
              name:id,construction:null,paused:false,renovation:null};
            firm.plants.push(p);
            syncPlant(firm);
            return p;
          };
          origin.siteId=buyerOrigin.siteId='JP-TOK';
          const railReceiver=place(buyer,'JP-YOK','P-G-RAIL');
          const roadReceiver=place(buyer,'JP-NGO','P-G-ROAD');
          const warehouseBuyer=place(seller,'JP-YOK','P-G-XFER');
          for(const firm of [seller,buyer]){
            firm.auto=false;
            firm.delegate.mode='manual';
            for(const model of firm.models)firm.plans[model.id]=0;
            for(const tech of ['production-1','materials-6','energy-1']){
              if(!firm.research.tree.done.includes(tech))firm.research.tree.done.push(tech);
            }
          }
          const date=(year,month)=>{
            S.year=year; S.month=month;
            S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);
            syncWorldIdentities(S);
          };
          const buy=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
            const stock=f.stock[id]??={q:0,v:0};
            stock.q+=q; stock.v+=v;
          };
          const refuses=(action,expected)=>{
            try{action();return false}
            catch(error){return error.message.includes(expected)}
          };
          const railId='JP-SHIMBASHI-YOKOHAMA',roadId='JP-TOMEI-TOKYO-KOMAKI';
          const railWarehouseId='JP-YOKOHAMA-SHINKO',roadWarehouseId='JP-NAGOYA-SILO';
          const register=(id,from='JP-TOK',to='JP-NGO',km=347)=>
            worldRegisterDomesticRoute(S,seller.id,from,to,km,'VERIFIED',id);
          date(1969,5);
          const opens=refuses(()=>register(roadId),'開通月');
          date(1970,1);
          origin.componentLines=[];origin.wirePlan=0;
          const rejectsFiction=refuses(()=>register('made-up-source'),'史料')
            &&refuses(()=>register(roadId,'JP-TOK','JP-OSA',347),'端点');
          buy(seller,'PRD-E16',1,1200);
          const needsWagon=refuses(()=>register(railId,'JP-TOK','JP-YOK',29),'現物設備')
            &&seller.stock['PRD-E16'].q===1;
          buy(seller,'PRD-E17',1,360);
          buy(seller,'PRD-E15',1,720);
          buy(seller,'PRD-R19',16,160);
          buy(seller,'PRD-R04',6,30);
          buy(seller,'PRD-R22',8,64);
          buy(seller,'PRD-R05',9,90);
          buy(seller,'PRD-M16',8,48);
          const recipeIds=['PRD-M15','PRD-M16','PRD-M17'];
          const refineries=recipeIds.every(id=>{
            const r=WORLD_SUPPLEMENTAL_BY_ID.get(id);
            return r.unit==='L'&&r.inputs[0][0]==='PRD-R05'&&r.powerKwh>0
              &&worldRecipeUnlocked(seller,r,1970)&&!worldRecipeUnlocked(seller,r,1900);
          });
          seller.staff.production=500;
          origin.lastProduced=0;
          worldPlanSave(seller,origin,'PRD-M15',1);
          produceWorldSupplemental(S,[]);
          const noFreeFuel=!seller.stock['PRD-M15']&&seller.stock['PRD-R05'].q===9;
          buy(seller,'PRD-E04',1,500);
          buy(seller,'PRD-R04',1,5);
          worldInstallGenerator(S,seller.id,origin.id);
          worldGeneratePower(S,seller.id,origin.id,1);
          const beforeProcessing=acc(seller,'cash');
          produceWorldSupplemental(S,[]);
          const refining=noFreeFuel&&seller.stock['PRD-M15']?.q===1
            &&seller.stock['PRD-R05'].q===6&&seller.stock['PRD-R04'].q===6
            &&seller.stock['PRD-M15'].v>30+beforeProcessing-acc(seller,'cash');
          buy(buyer,'PRD-E20',2,240);
          const rail=register(railId,'JP-TOK','JP-YOK',29);
          const road=register(roadId);
          const railDepot=worldInstallDomesticWarehouse(S,buyer.id,railReceiver.id,railWarehouseId);
          const roadDepot=worldInstallDomesticWarehouse(S,buyer.id,roadReceiver.id,roadWarehouseId);
          const transfer=(kind,assetId,fromCompanyId,toCompanyId,toPlantId)=>
            worldTransferDomesticAsset(S,{kind,assetId,fromCompanyId,toCompanyId,toPlantId});
          const dispatch=(route,p,product,quantity)=>worldDispatchDomesticShipment(
            S,route.id,seller.id,origin.id,buyer.id,p.id,product,quantity,16);

const from=kind==='route'?seller:buyer,to=kind==='route'?buyer:seller,asset=kind==='route'?rail:railDepot,plant=kind==='route'?buyerOrigin:warehouseBuyer;
const oldLifecycle=to.lifecycle,oldReorg=to.reorgStatus;if(status==='withdrawn')to.lifecycle={...oldLifecycle,phase:'withdrawn'};if(status==='integrated')to.reorgStatus='integrated';
const before=JSON.stringify(S),fCash=acc(from,'cash'),tCash=acc(to,'cash'),fPpe=acc(from,'ppe'),tPpe=acc(to,'ppe'),gross=asset.assetValue,net=gross-(asset.accumulatedDepreciation??0);
let error=null,receipt;try{receipt=transfer(kind,asset.id,from.id,to.id,plant.id)}catch(e){error=e.message}
const expected=status==='active',checks={result:expected?!error&&!!receipt:!!error&&!receipt,unchanged:expected||JSON.stringify(S)===before,owner:asset.ownerCompanyId===(expected?to.id:from.id),cash:acc(from,'cash')===fCash+(expected?net:0)&&acc(to,'cash')===tCash-(expected?net:0),ppe:acc(from,'ppe')===fPpe-(expected?gross:0)&&acc(to,'ppe')===tPpe+(expected?net:0)};
if(oldLifecycle===undefined)delete to.lifecycle;else to.lifecycle=oldLifecycle;if(oldReorg===undefined)delete to.reorgStatus;else to.reorgStatus=oldReorg;
try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length}catch(e){checks.restored=false}
results.push({kind,status,error,checks});}return results;}""")
        assert len(inactive_asset_buyer)==6 and all(all(row["checks"].values()) for row in inactive_asset_buyer),inactive_asset_buyer
        print("PASS: six logistics asset buyer status cases, atomic rejection and ownership/accounting restore")
        reserved_cases = page.evaluate("""() => {const results=[];for(const boundary of [-1,0,1,2]){
          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'Phase 2-G'});
          const seller=company(S.playerId),origin=seller.plants.find(p=>p.kind==='integrated');
          const capital=60000000;
          post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
          const parentJournal=seller.journals.at(-1).id;
          const buyer=initFirm(S,{name:'Phase 2-G buyer',country:'JP',industry:'manufacturing',
            seedBase:capital*COUNTRIES.JP.fx/100,size:.7,strategy:'balanced',publicOwnership:false});
          buyer.owners=[{id:seller.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:seller.id,childId:buyer.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:buyer.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(buyer,'cash'),'JP')});
          const buyerOrigin=buyer.plants[0];
          const place=(firm,site,id)=>{
            const p={...structuredClone(firm.plants[0]),id,siteId:site,siteCountry:'JP',
              name:id,construction:null,paused:false,renovation:null};
            firm.plants.push(p);
            syncPlant(firm);
            return p;
          };
          origin.siteId=buyerOrigin.siteId='JP-TOK';
          const railReceiver=place(buyer,'JP-YOK','P-G-RAIL');
          const roadReceiver=place(buyer,'JP-NGO','P-G-ROAD');
          const warehouseBuyer=place(seller,'JP-YOK','P-G-XFER');
          for(const firm of [seller,buyer]){
            firm.auto=false;
            firm.delegate.mode='manual';
            for(const model of firm.models)firm.plans[model.id]=0;
            for(const tech of ['production-1','materials-6','energy-1']){
              if(!firm.research.tree.done.includes(tech))firm.research.tree.done.push(tech);
            }
          }
          const date=(year,month)=>{
            S.year=year; S.month=month;
            S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);
            syncWorldIdentities(S);
          };
          const buy=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
            const stock=f.stock[id]??={q:0,v:0};
            stock.q+=q; stock.v+=v;
          };
          const refuses=(action,expected)=>{
            try{action();return false}
            catch(error){return error.message.includes(expected)}
          };
          const railId='JP-SHIMBASHI-YOKOHAMA',roadId='JP-TOMEI-TOKYO-KOMAKI';
          const railWarehouseId='JP-YOKOHAMA-SHINKO',roadWarehouseId='JP-NAGOYA-SILO';
          const register=(id,from='JP-TOK',to='JP-NGO',km=347)=>
            worldRegisterDomesticRoute(S,seller.id,from,to,km,'VERIFIED',id);
          date(1969,5);
          const opens=refuses(()=>register(roadId),'開通月');
          date(1970,1);
          origin.componentLines=[];origin.wirePlan=0;
          const rejectsFiction=refuses(()=>register('made-up-source'),'史料')
            &&refuses(()=>register(roadId,'JP-TOK','JP-OSA',347),'端点');
          buy(seller,'PRD-E16',1,1200);
          const needsWagon=refuses(()=>register(railId,'JP-TOK','JP-YOK',29),'現物設備')
            &&seller.stock['PRD-E16'].q===1;
          buy(seller,'PRD-E17',1,360);
          buy(seller,'PRD-E15',1,720);
          buy(seller,'PRD-R19',16,160);
          buy(seller,'PRD-R04',6,30);
          buy(seller,'PRD-R22',8,64);
          buy(seller,'PRD-R05',9,90);
          buy(seller,'PRD-M16',8,48);
          const recipeIds=['PRD-M15','PRD-M16','PRD-M17'];
          const refineries=recipeIds.every(id=>{
            const r=WORLD_SUPPLEMENTAL_BY_ID.get(id);
            return r.unit==='L'&&r.inputs[0][0]==='PRD-R05'&&r.powerKwh>0
              &&worldRecipeUnlocked(seller,r,1970)&&!worldRecipeUnlocked(seller,r,1900);
          });
          seller.staff.production=500;
          origin.lastProduced=0;
          worldPlanSave(seller,origin,'PRD-M15',1);
          produceWorldSupplemental(S,[]);
          const noFreeFuel=!seller.stock['PRD-M15']&&seller.stock['PRD-R05'].q===9;
          buy(seller,'PRD-E04',1,500);
          buy(seller,'PRD-R04',1,5);
          worldInstallGenerator(S,seller.id,origin.id);
          worldGeneratePower(S,seller.id,origin.id,1);
          const beforeProcessing=acc(seller,'cash');
          produceWorldSupplemental(S,[]);
          const refining=noFreeFuel&&seller.stock['PRD-M15']?.q===1
            &&seller.stock['PRD-R05'].q===6&&seller.stock['PRD-R04'].q===6
            &&seller.stock['PRD-M15'].v>30+beforeProcessing-acc(seller,'cash');
          buy(buyer,'PRD-E20',2,240);
          const rail=register(railId,'JP-TOK','JP-YOK',29);
          const road=register(roadId);
          const railDepot=worldInstallDomesticWarehouse(S,buyer.id,railReceiver.id,railWarehouseId);
          const roadDepot=worldInstallDomesticWarehouse(S,buyer.id,roadReceiver.id,roadWarehouseId);
          const transfer=(kind,assetId,fromCompanyId,toCompanyId,toPlantId)=>
            worldTransferDomesticAsset(S,{kind,assetId,fromCompanyId,toCompanyId,toPlantId});
          const dispatch=(route,p,product,quantity)=>worldDispatchDomesticShipment(
            S,route.id,seller.id,origin.id,buyer.id,p.id,product,quantity,16);

 const order=worldPlaceDomesticOrder(S,buyer.id,{routeId:rail.id,warehouseId:railDepot.id,productId:'PRD-R19',quantity:3,unitPrice:16,maxFreight:100000});
 worldActOnDomesticOrder(S,seller.id,order.id,'approve');date(1970,2);worldResolveDomesticOrders(S);
 const cargo=S.worldExpansion.domesticShipments[0];if(!cargo?.accounting)throw Error('fixture no order dispatch');
 date(1970,4);
 const fee=cargo.prepaid,target=S.firms.find(f=>f.id!==seller.id&&f.id!==buyer.id&&f.country===seller.country),q=maQuote(S,seller,target,1,1),reserved=localFromBase(q.total,seller.country,S),available=boundary===-1?0:boundary===0?fee-1:fee*boundary;
 const spend=acc(seller,'cash')-reserved-available;if(spend<0)throw Error('fixture cash');post(seller,{otherExpense:spend},{cash:spend},'検証用資金制限','operating',S);phase7ProposeMA(S,seller.id,target.id,1,1);
 const before=JSON.stringify(S),bCash=acc(buyer,'cash'),sCash=acc(seller,'cash'),reserve=JSON.stringify(S.worldExpansion.maReservations),expected=available>=fee;
 let error=null;try{worldRefundDomesticShipment(S,cargo.id)}catch(e){error=e.message}
 const checks={refusal:expected?!error:!!error,unchanged:expected||before===JSON.stringify(S),cash:sCash-acc(seller,'cash')===(expected?fee:0)&&acc(buyer,'cash')-bCash===(expected?fee:0),status:cargo.status===(expected?'REFUNDED':'IN_TRANSIT'),terminal:expected?Number.isSafeInteger(cargo.accounting.terminal):cargo.accounting.terminal===null,stock:acc(seller,'worldShipmentStock')===(expected?0:cargo.bookCost),reserve:reserve===JSON.stringify(S.worldExpansion.maReservations),ledger:!check(S).length&&!consolidate(S).errors.length};
 try{const saved=parsePayload(savePayload(S));checks.restored=!check(saved).length&&!consolidate(saved).errors.length&&JSON.stringify(saved.worldExpansion.maReservations)===reserve}catch{checks.restored=false}
 results.push({boundary,error,checks});}return results;}""")
        assert len(reserved_cases) == 4, reserved_cases
        for case in reserved_cases:
            assert all(case["checks"].values()), case
        print("PASS domestic refund reserved cash boundary: 4/4")
        result = page.evaluate("""async () => {
          saveAuto=async()=>true;
          S=newWorldGame({country:'JP',name:'Phase 2-G'});
          const seller=company(S.playerId),origin=seller.plants.find(p=>p.kind==='integrated');
          const capital=60000000;
          post(seller,{investment:capital},{cash:capital},'検証用子会社の設立','investing',S);
          const parentJournal=seller.journals.at(-1).id;
          const buyer=initFirm(S,{name:'Phase 2-G buyer',country:'JP',industry:'manufacturing',
            seedBase:capital*COUNTRIES.JP.fx/100,size:.7,strategy:'balanced',publicOwnership:false});
          buyer.owners=[{id:seller.id,econ:1,vote:1}];
          registerEquityLink(S,{parentId:seller.id,childId:buyer.id,ratio:1,kind:'foundation',
            considerationLocal:capital,buyerJournal:parentJournal,
            childJournal:buyer.journals.find(j=>j.text==='創業資本').id,
            bookEquityBase:baseFromLocal(capital,'JP'),cashAcquiredBase:baseFromLocal(acc(buyer,'cash'),'JP')});
          const buyerOrigin=buyer.plants[0];
          const place=(firm,site,id)=>{
            const p={...structuredClone(firm.plants[0]),id,siteId:site,siteCountry:'JP',
              name:id,construction:null,paused:false,renovation:null};
            firm.plants.push(p);
            syncPlant(firm);
            return p;
          };
          origin.siteId=buyerOrigin.siteId='JP-TOK';
          const railReceiver=place(buyer,'JP-YOK','P-G-RAIL');
          const roadReceiver=place(buyer,'JP-NGO','P-G-ROAD');
          const warehouseBuyer=place(seller,'JP-YOK','P-G-XFER');
          for(const firm of [seller,buyer]){
            firm.auto=false;
            firm.delegate.mode='manual';
            for(const model of firm.models)firm.plans[model.id]=0;
            for(const tech of ['production-1','materials-6','energy-1']){
              if(!firm.research.tree.done.includes(tech))firm.research.tree.done.push(tech);
            }
          }
          const date=(year,month)=>{
            S.year=year; S.month=month;
            S.monthCommitted=ym(year,month)-1;
            applyWorldHistory(S);
            syncWorldIdentities(S);
          };
          const buy=(f,id,q,v)=>{
            post(f,{materials:v},{cash:v},'検証用現物購入','operating',S);
            const stock=f.stock[id]??={q:0,v:0};
            stock.q+=q; stock.v+=v;
          };
          const refuses=(action,expected)=>{
            try{action();return false}
            catch(error){return error.message.includes(expected)}
          };
          const railId='JP-SHIMBASHI-YOKOHAMA',roadId='JP-TOMEI-TOKYO-KOMAKI';
          const railWarehouseId='JP-YOKOHAMA-SHINKO',roadWarehouseId='JP-NAGOYA-SILO';
          const register=(id,from='JP-TOK',to='JP-NGO',km=347)=>
            worldRegisterDomesticRoute(S,seller.id,from,to,km,'VERIFIED',id);
          date(1969,5);
          const opens=refuses(()=>register(roadId),'開通月');
          date(1970,1);
          origin.componentLines=[];origin.wirePlan=0;
          const rejectsFiction=refuses(()=>register('made-up-source'),'史料')
            &&refuses(()=>register(roadId,'JP-TOK','JP-OSA',347),'端点');
          buy(seller,'PRD-E16',1,1200);
          const needsWagon=refuses(()=>register(railId,'JP-TOK','JP-YOK',29),'現物設備')
            &&seller.stock['PRD-E16'].q===1;
          buy(seller,'PRD-E17',1,360);
          buy(seller,'PRD-E15',1,720);
          buy(seller,'PRD-R19',16,160);
          buy(seller,'PRD-R04',6,30);
          buy(seller,'PRD-R22',8,64);
          buy(seller,'PRD-R05',9,90);
          buy(seller,'PRD-M16',8,48);
          const recipeIds=['PRD-M15','PRD-M16','PRD-M17'];
          const refineries=recipeIds.every(id=>{
            const r=WORLD_SUPPLEMENTAL_BY_ID.get(id);
            return r.unit==='L'&&r.inputs[0][0]==='PRD-R05'&&r.powerKwh>0
              &&worldRecipeUnlocked(seller,r,1970)&&!worldRecipeUnlocked(seller,r,1900);
          });
          seller.staff.production=500;
          origin.lastProduced=0;
          worldPlanSave(seller,origin,'PRD-M15',1);
          produceWorldSupplemental(S,[]);
          const noFreeFuel=!seller.stock['PRD-M15']&&seller.stock['PRD-R05'].q===9;
          buy(seller,'PRD-E04',1,500);
          buy(seller,'PRD-R04',1,5);
          worldInstallGenerator(S,seller.id,origin.id);
          worldGeneratePower(S,seller.id,origin.id,1);
          const beforeProcessing=acc(seller,'cash');
          produceWorldSupplemental(S,[]);
          const refining=noFreeFuel&&seller.stock['PRD-M15']?.q===1
            &&seller.stock['PRD-R05'].q===6&&seller.stock['PRD-R04'].q===6
            &&seller.stock['PRD-M15'].v>30+beforeProcessing-acc(seller,'cash');
          buy(buyer,'PRD-E20',2,240);
          const rail=register(railId,'JP-TOK','JP-YOK',29);
          const road=register(roadId);
          const railDepot=worldInstallDomesticWarehouse(S,buyer.id,railReceiver.id,railWarehouseId);
          const roadDepot=worldInstallDomesticWarehouse(S,buyer.id,roadReceiver.id,roadWarehouseId);
          const transfer=(kind,assetId,fromCompanyId,toCompanyId,toPlantId)=>
            worldTransferDomesticAsset(S,{kind,assetId,fromCompanyId,toCompanyId,toPlantId});
          const dispatch=(route,p,product,quantity)=>worldDispatchDomesticShipment(
            S,route.id,seller.id,origin.id,buyer.id,p.id,product,quantity,16);
          const refusesCargo=refuses(()=>dispatch(road,roadReceiver,'PRD-R19',1),'荷種')
            &&refuses(()=>dispatch(road,roadReceiver,'PRD-S01',1),'現物重量品');
          railDepot.condition=50;
          const damagedCapacity=refuses(()=>dispatch(rail,railReceiver,'PRD-R19',5),'引当済み容量');
          railDepot.condition=100;
          const railLoad=dispatch(rail,railReceiver,'PRD-R19',7);
          // Existing reservations survive later deterioration and a save/load.
          railDepot.condition=50;
          const roadLoad=dispatch(road,roadReceiver,'PRD-R22',5);
          const cityDispatchAtOpen=worldCityEconomicActivity(S,'CITY-14-01');
          const capacity=refuses(()=>dispatch(rail,railReceiver,'PRD-R19',2),'引当済み容量')
            &&refuses(()=>dispatch(road,roadReceiver,'PRD-R22',2),'引当済み容量');
          const freight=railLoad.fuelId==='PRD-R04'&&railLoad.fuelQuantity===1&&railLoad.fuelBookCost===5&&railLoad.freightCost===worldFreightCharge(WORLD_DOMESTIC_CORRIDORS[railId],7,'JP')
            &&roadLoad.fuelId==='PRD-M16'&&roadLoad.fuelQuantity===3&&roadLoad.fuelBookCost===18&&roadLoad.freightCost===worldFreightCharge(WORLD_DOMESTIC_CORRIDORS[roadId],5,'JP')
            &&seller.stock['PRD-R19'].q===9&&seller.stock['PRD-M16'].q===5;
          const pay=railLoad.prepaid+roadLoad.prepaid;
          const escrow=acc(seller,'sales')===0&&-acc(seller,'worldCustomerAdvances')===pay
            &&acc(buyer,'worldSupplierAdvances')===pay
            &&acc(seller,'worldShipmentStock')===railLoad.bookCost+roadLoad.bookCost;
          const stays=refuses(()=>transfer('route',rail.id,seller.id,buyer.id,buyerOrigin.id),'未検収')
            &&refuses(()=>transfer('warehouse',railDepot.id,buyer.id,seller.id,warehouseBuyer.id),'未検収')
            &&refuses(()=>worldRetireDomesticAsset(S,buyer.id,'warehouse',railDepot.id),'未検収')
            &&worldDomesticBlocksReorganization(S,seller.id,origin);
          const saved=parsePayload(savePayload(S));
          const savedTransit=saved.worldExpansion.domesticShipments.every(t=>t.status==='IN_TRANSIT')
            &&worldDomesticWarehouseReservations(saved.worldExpansion,railDepot.id)===7;
          roadReceiver.paused=true;
          syncPlant(buyer);
          date(1970,2);
          worldDepreciateInfrastructure(S);
          worldReceiveDomesticShipments(S);
          const cityDispatchAtClose=worldCityEconomicActivity(S,'CITY-14-01');
          const receipt=railLoad.status==='DELIVERED'&&roadLoad.status==='IN_TRANSIT'
            &&-acc(seller,'sales')===worldDomesticSale(railLoad)&&buyer.stock['PRD-R19'].v===railLoad.prepaid
            &&worldDomesticWarehouseReservations(S.worldExpansion,railDepot.id)===0;
          const routeGross=rail.assetValue,routeDep=rail.accumulatedDepreciation;
          const buyerPpe=acc(buyer,'ppe'),sellerPpe=acc(seller,'ppe'),sellerAccDep=acc(seller,'accdep');
          const sellerCash=acc(seller,'cash'),buyerCash=acc(buyer,'cash');
          const groupBefore=consolidate(S);
          const routeSale=transfer('route',rail.id,seller.id,buyer.id,buyerOrigin.id);
          const title=routeDep>0&&routeSale.net===routeGross-routeDep
            &&rail.ownerCompanyId===buyer.id&&rail.accumulatedDepreciation===0
            &&acc(seller,'ppe')===sellerPpe-routeGross&&acc(seller,'accdep')===sellerAccDep+routeDep
            &&acc(buyer,'ppe')===buyerPpe+routeSale.net&&acc(buyer,'cash')===buyerCash-routeSale.net
            &&acc(seller,'cash')===sellerCash+routeSale.net&&rail.monthlyDepreciation===routeDep;
          const warehouseSale=transfer('warehouse',railDepot.id,buyer.id,seller.id,warehouseBuyer.id);
          const groupAfter=consolidate(S);
          const groupTitle=groupAfter.errors.length===0&&groupBefore.bs.assets===groupAfter.bs.assets
            &&groupBefore.bs.liab===groupAfter.bs.liab&&groupBefore.bs.cash===groupAfter.bs.cash
            &&groupBefore.pl.profit===groupAfter.pl.profit;
          worldDepreciateInfrastructure(S);
          const once=rail.accumulatedDepreciation===0&&railDepot.accumulatedDepreciation===0
            &&railDepot.plantId===warehouseBuyer.id&&warehouseSale.net>0;
          date(1970,3);
          worldDepreciateInfrastructure(S);
          worldReceiveDomesticShipments(S);
          const resumed=structuredClone(S),resumedBuyer=company(buyer.id,resumed);
          resumedBuyer.plants.find(p=>p.id===roadReceiver.id).paused=false;syncPlant(resumedBuyer);
          worldReceiveDomesticShipments(resumed);
          const received=worldCityEconomicActivity(resumed,'CITY-14-03');
          const cityMappedDelivery=resumed.worldExpansion.domesticShipments.find(t=>t.id===roadLoad.id).status==='DELIVERED'
            &&received.domesticReceipts===1&&worldCityEconomicActivity(resumed,'CITY-14-01').domesticReceipts===0
            &&JSON.stringify(worldCityEconomicActivity(parsePayload(savePayload(resumed)),'CITY-14-03'))===JSON.stringify(received);
          const beforeRefund=acc(buyer,'cash');
          worldRefundDomesticShipment(S,roadLoad.id);
          const refund=roadLoad.status==='REFUNDED'&&acc(buyer,'cash')===beforeRefund+roadLoad.prepaid
            &&acc(buyer,'worldSupplierAdvances')===0&&acc(seller,'worldCustomerAdvances')===0
            &&acc(seller,'worldShipmentStock')===0&&rail.accumulatedDepreciation===routeDep
            &&!buyer.stock['PRD-R22']&&worldDomesticWarehouseReservations(S.worldExpansion,roadDepot.id)===0;
          const restored=parsePayload(savePayload(S));
          const cityRead=JSON.stringify(S),ngo=worldCityEconomicActivity(S,'CITY-14-03');
          // Yokohama is a registered route endpoint but not an independently
          // mapped catalog city. Do not attribute the delivered rail freight
          // to Tokyo or another city. Refunded road freight is not a receipt.
          const cityReceipts=ngo.domesticReceipts===0
            &&[...WORLD_CITIES.keys()].every(id=>worldCityEconomicActivity(S,id).domesticReceipts===0)
            &&JSON.stringify(worldCityEconomicActivity(restored,'CITY-14-03'))===JSON.stringify(ngo)
            &&JSON.stringify(S)===cityRead&&cityMappedDelivery;
          const cityDispatchFinal=worldCityEconomicActivity(S,'CITY-14-01');
          const cityDispatch=cityDispatchAtOpen.domesticDispatches===2&&cityDispatchAtOpen.lastClosedMonthDispatches===0
            &&cityDispatchAtClose.domesticDispatches===2&&cityDispatchAtClose.lastClosedMonthDispatches===2
            &&cityDispatchFinal.domesticDispatches===2&&cityDispatchFinal.lastClosedMonthDispatches===0
            &&ngo.domesticDispatches===0&&JSON.stringify(worldCityEconomicActivity(restored,'CITY-14-01'))===JSON.stringify(cityDispatchFinal);
          const closure=check(S).length===0&&check(restored).length===0
            &&restored.worldExpansion.domesticAssetTransfers.length===2
            &&restored.worldExpansion.domesticShipments.map(t=>t.status).join()==='DELIVERED,REFUNDED'
            &&worldValidateDomesticLogistics(restored);
          const altered=structuredClone(restored);
          altered.worldExpansion.domesticAssetTransfers[0].net+=1;
          const tamper=refuses(()=>worldValidateDomesticLogistics(altered),'履歴');
          VIEW_FIRM=seller.id;
          requestOperationSaveV037=()=>true;
          render();
          document.getElementById('content').innerHTML=worldDomesticLogisticsPanel(seller,true);
          const element=document.querySelector('#world-domestic');
          element.open=true;
          const showPanel=element.textContent.includes('国内B2B物流')
            &&element.textContent.includes('東名高速道路')
            &&element.textContent.includes('REFUNDED')
            &&element.querySelector('form[data-world-domestic="retire"]')!==null;
          return {opens,rejectsFiction,needsWagon,refineries,refining,refusesCargo,damagedCapacity,capacity,freight,escrow,
            stays,savedTransit,receipt,title,groupTitle,once,refund,closure,tamper,showPanel,cityReceipts,cityDispatch};
        }""")
        assert result and all(result.values()), result
        panel = page.locator("#world-domestic")
        warehouse_id = page.evaluate(
            "() => Object.values(S.worldExpansion.domesticWarehouses).find(h => h.ownerCompanyId === S.playerId).id"
        )
        panel.locator('form[data-world-domestic="retire"] select').select_option(label=warehouse_id)
        panel.get_by_role("button", name="設備を廃止").click()
        assert page.evaluate("""() => {
          const h=Object.values(S.worldExpansion.domesticWarehouses).find(x=>x.ownerCompanyId===S.playerId);
          return h.retiredAt===ym(S.year,S.month) && !check(S).length
            && worldValidateDomesticLogistics(parsePayload(savePayload(S)));
        }""")
        assert not errors, errors
        browser.close()
    print("PASS Phase 2-G: evidenced rail/road, refinery goods, warehouse reservation, receipt/refund, asset title and save")


if __name__ == "__main__":
    main()
