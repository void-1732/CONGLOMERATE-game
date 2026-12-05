import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync('index.html','utf8');
const code=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
new vm.Script(code,{filename:'index.html'});
for(const id of ['world-market-catalog','world-product-catalog']){
 const start=html.indexOf('id="'+id+'">');assert.ok(start>=0);
 const data=html.slice(start+id.length+6,html.indexOf('</script>',start));
 JSON.parse(data);
}
function extract(name,next){
 const start=code.indexOf('function '+name+'('),end=code.indexOf('function '+next+'(',start+1);
 assert.ok(start>=0&&end>start);return code.slice(start,end);
}
const ctx=vm.createContext({worldNpcSpendableCash:(_s,b)=>b.cash});
vm.runInContext(extract('worldNpcFundedDemand','worldPlanNpcCatalog'),ctx);
const a={id:'A',cash:25},b={id:'B',cash:10};
assert.equal(ctx.worldNpcFundedDemand({},[{buyer:a,q:3},{buyer:a,q:4},{buyer:b,q:2}],10),3);
assert.equal(ctx.worldNpcFundedDemand({},[{buyer:a,q:4}],26),0);
assert.equal(ctx.worldNpcFundedDemand({},[],10),0);
assert.equal(ctx.worldNpcFundedDemand({},[{buyer:a,q:1},{buyer:b,q:1}],10),2);
const reservations={cash:new Map(),quantity:new Map()};
const order1={buyer:a,plant:{id:'P1'},id:'X',q:3};
const order2={buyer:a,plant:{id:'P2'},id:'Y',q:3};
assert.equal(ctx.worldNpcFundedDemand({},[order1],10,reservations,1,true),1);
assert.equal(ctx.worldNpcFundedDemand({},[order2],10,reservations),1);
assert.equal(ctx.worldNpcFundedDemand({},[order2],10,reservations,1,true),1);
assert.equal(ctx.worldNpcFundedDemand({},[order1],10,reservations),0);
assert.equal(ctx.worldNpcFundedDemand({},[order2],0,reservations),0);
const f={auto:true,player:false,id:'B',stock:{X:{q:90,worldSiteQuantities:{C:90}}},plants:[{siteId:'A',capacity:10,worldPlan:{productId:'Y',quantity:100}},{siteId:'B',capacity:10,worldPlan:{productId:'Y',quantity:100}},{siteId:'C',capacity:10}]};
Object.assign(ctx,{controller:()=>null,isActiveCorporateFirm:()=>true,activeFactories:f=>f.plants,WORLD_SUPPLEMENTAL_BY_ID:new Map([['X',{}],['Y',{inputs:[['X',1]]}]]),WORLD_PRODUCT_BY_ID:new Map([['X',{category:'consumer'}]]),worldRecipeUnlocked:()=>true,worldPhase3ConsumerProductionLimit:(_s,_f,_p,_r,q)=>q});
vm.runInContext(extract('worldNpcCatalogDemand','worldClearNpcCatalogPlans'),ctx);
const demand=ctx.worldNpcCatalogDemand({firms:[f],year:2020});
assert.equal([...demand.values()].flat().reduce((n,r)=>n+r.q,0),10);
f.plants[1].capacity=20;
assert.equal([...ctx.worldNpcCatalogDemand({firms:[f],year:2020}).values()].flat().reduce((n,r)=>n+r.q,0),30);
f.plants[1].capacity=10;
f.stock.X.q=100;assert.equal(ctx.worldNpcCatalogDemand({firms:[f],year:2020}).size,0);
console.log('PASS: full game JavaScript syntax, two JSON catalogs, funded demand, cross-pass cash reservations and shared receiving-capacity boundaries');

const macroCtx=vm.createContext({
 ym:(y,m)=>y*12+m-1,worldReferenceFx:c=>c==='JP'?1:2,
 worldFiscalTaxPaid:j=>j.text==='tax'?j.dr[0][1]:0,
 isActiveCorporateFirm:()=>false,phase8TradeByJurisdiction:()=>[],
 WORLD_ENGINE_TERRITORY:{JP:'TJP',GB:'TGB'},
 phase8PowerJournalAt:(f,id)=>f?.journals.find(j=>j.id===id),
 phase8LoanLenderAt:(_s,t)=>t.bankId,
 phase8DepositPartyAt:(_s,t)=>t.bankId,phase7DividendCashPairs:()=>[]
});
vm.runInContext(extract('worldMacroCustomsCash','worldMacroCurrencyRoot'),macroCtx);
const month=24001;
const journal=(id,when,text,dr,cr,fxAtPost)=>({id,when,text,dr,cr,fxAtPost,kind:'operating'});
const jp={id:'J',country:'JP',journals:[journal(1,month-1,'公共電力の実受電 OLD',[['cash',500]],[['serviceRevenue',500]],1),journal(2,month,'tax',[['taxDue',100]],[['cash',100]],1),journal(3,month,'公共電力の実受電 X',[['cash',20]],[['serviceRevenue',20]],1),journal(4,month,'官民事業の竣工補助金 C',[['cash',10]],[['otherRevenue',10]],1)]};
const gb={id:'G',country:'GB',journals:[journal(5,month,'loan',[['loanrec',80]],[['cash',80]],3),journal(6,month,'repay',[['cash',10]],[['loanrec',10]],4),journal(7,month,'interest',[['cash',2]],[['otherRevenue',2]],4)]};
const state={year:2000,month:2,world:{JP:{},GB:{}},firms:[jp,gb],worldExpansion:{territoryJurisdictions:{TJP:'JP',TGB:'GB'},bankLoans:[{bankId:'G',country:'GB',month,principal:80,remaining:70,allowance:5,fromJournal:5,payments:[{month,kind:'principal',amount:10,bankJournal:6},{month,kind:'interest',amount:2,bankJournal:7}]}],bankDeposits:[{bankId:'G',month:month-1,principal:30,returnedAt:null},{bankId:'G',month:month-1,principal:90,returnedAt:month}]}};
const macro=macroCtx.worldMacroInputs(state);
assert.equal(macro.JP.taxPaid,100);assert.equal(macro.JP.grant,10);assert.equal(macro.JP.publicPurchase,20);assert.equal(macro.GB.publicPurchase,0);
assert.deepEqual([macro.GB.bankIssued,macro.GB.bankPrincipalPaid,macro.GB.bankInterestPaid,macro.GB.bankOutstanding,macro.GB.bankAllowance,macro.GB.bankDeposits],[240,40,8,140,10,60]);
assert.equal(macro.GB.capital,0);assert.equal(macro.GB.trade,0);
state.worldExpansion.bankLoans[0].remaining=-1;assert.throws(()=>macroCtx.worldMacroInputs(state),/マクロ銀行実績/);
console.log('PASS: national fiscal and registered banking actuals, posting FX, closed deposit exclusion and negative value rejection');

state.worldExpansion.bankLoans[0].remaining=70;
Object.assign(macroCtx,{phase8InternationalCargoPartyAt:(_s,t,role)=>t[role],
 worldInternationalAdvanceFunded:t=>t.paid,worldInternationalReceiptLots:(_s,t)=>t.acceptances,
 worldInternationalRemainingCargo:t=>({prepaidSeller:t.remaining})});
state.worldExpansion.internationalShipments=[
 {seller:'G',buyer:'J',paid:false,status:'IN_TRANSIT',acceptances:[{prepaidSeller:3},{prepaidSeller:7}],sellerRate:200000},
 {seller:'G',buyer:'J',paid:true,status:'IN_TRANSIT',remaining:13,sellerRate:200000},
 {seller:'J',buyer:'G',paid:true,status:'REFUND_PENDING',remaining:11,sellerRate:100000},
 {seller:'G',buyer:'J',paid:true,status:'DELIVERED',remaining:90,sellerRate:200000},
 {seller:'J',buyer:'J',paid:true,status:'IN_TRANSIT',remaining:100,sellerRate:100000}
];
const financed=macroCtx.worldMacroInputs(state);
assert.deepEqual([financed.GB.tradeCreditAsset,financed.JP.tradeCreditLiability,financed.JP.tradeAdvanceAsset,financed.GB.tradeAdvanceLiability,financed.GB.tradeRefundAsset,financed.JP.tradeRefundLiability],[20,20,26,26,11,11]);
assert.equal(financed.GB.capital,0);assert.equal(financed.GB.trade,0);
state.worldExpansion.internationalShipments[0].paid=true;state.worldExpansion.internationalShipments[0].status='DELIVERED';
assert.equal(macroCtx.worldMacroInputs(state).GB.tradeCreditAsset,0);
console.log('PASS: mirrored trade-finance stock, partial acceptance, advances, pending refund, same-jurisdiction exclusion and no double-counted flows');

// Separate reversals and remittance principal from government cash.
gb.journals.push(journal(8,month,'国際貨物の外貨換算前払・輸入関税',[['worldSupplierAdvances',40],['worldImportDutyPrepaid',10]],[['cash',50]],3),
 journal(9,month,'国際貨物・分割検収掛代金の決済',[['worldInternationalPayable',30],['worldInternationalDutyPayable',5],['worldImportDutyPrepaid',3],['cash',2]],[['worldBankRemittance',40]],4),
 journal(10,month,'国際貨物の分割取得原価 X',[['materials',44],['cash',6]],[['worldSupplierAdvances',40],['worldImportDutyPrepaid',10]],2),
 journal(11,month,'国際未納貨物の輸入者返金・関税精算',[['worldInternationalReceivable',50],['cash',7],['otherExpense',3]],[['worldSupplierAdvances',50],['worldImportDutyPrepaid',10]],2),
 journal(12,month,'国際貨物の換算取得原価・実物検収',[['materials',55]],[['worldInternationalPayable',50],['worldInternationalDutyPayable',5]],4),
 journal(13,month,'承継',[['worldImportDutyPrepaid',500]],[['cash',500]],4));
const customs=macroCtx.worldMacroInputs(state);
assert.deepEqual([customs.GB.customsPaid,customs.GB.customsReturned],[62,26]);
assert.equal(customs.JP.customsPaid,0);assert.equal(customs.GB.trade,0);
console.log('PASS: customs cash, mixed settlement, refund, accrual and unrelated journal exclusions');

// Crisis/response equations retain existing coefficients, independently exercised.
const policyCtx=vm.createContext({clamp:(x,a,b)=>Math.max(a,Math.min(b,x))});
vm.runInContext(extract('worldMacroPolicyResponse','worldMacroApply'),policyCtx);
const neutral=policyCtx.worldMacroPolicyResponse(0,.05,.02,1,false,{historical:0,financial:0,supply:0,recession:0},0,0,0,0);
const stressed=policyCtx.worldMacroPolicyResponse(-.1,.05,.02,1,false,{historical:.1,financial:.5,supply:.5,recession:.5},0,0,0,0);
assert.ok(stressed.rate<neutral.rate&&stressed.inflation>neutral.inflation&&stressed.cycle<-.1&&stressed.growth<neutral.growth);
const expansion=policyCtx.worldMacroPolicyResponse(0,.05,.02,1,false,{historical:0,financial:0,supply:0,recession:0},.1,.1,.1,.1);
assert.ok(expansion.growth>neutral.growth);
console.log('PASS: unchanged existing crisis, interest, inflation and fiscal growth response equations');

// Wage recognition is not cash settlement or a second construction allocation.
gb.journals.push(journal(14,month,'月次給与・製造労務原価',[['wip',30],['labor',20]],[['cash',35],['wagesDue',15]],2),
 journal(15,month,'専門部品製造：X',[['materials',17]],[['materials',7],['cash',6],['wagesDue',4]],3),
 journal(16,month,'前月までの未払賃金支払',[['wagesDue',8]],[['cash',8]],4),
 journal(17,month,'建設工事の給与配賦 X',[['worldConstructionWip',50]],[['labor',50]],2),
 journal(18,month,'承継',[['wagesDue',100]],[['cash',100]],2));
const labor=macroCtx.worldMacroInputs(state);
assert.deepEqual([labor.GB.wagesPaid,labor.GB.wagesAccrued,labor.GB.wagesCapitalized,labor.GB.wageArrearsPaid],[88,42,90,32]);
assert.equal(labor.JP.wagesPaid,0);
gb.journals.push({...journal(19,month,'倒産清算・未払賃金弁済',[['wagesDue',9]],[['cash',9]],3),kind:'financing'});
assert.equal(macroCtx.worldMacroInputs(state).GB.wageArrearsPaid,59);
console.log('PASS: compensation, capitalized wages, prior arrears, liquidation and allocation exclusion');

// SPEC-161: same existing equation and source-year semantics; no policy changes.
const demandCtx=vm.createContext({ym:(year,month)=>year*12+month-1,clamp:(x,a,b)=>Math.max(a,Math.min(b,x)),worldReferenceGdp:(code,year)=>({2018:100,2019:110,2020:80}[year]??null)});
vm.runInContext(extract('worldConsumerHistoryEvidence','worldConsumerPhoneTechnologyTrend'),demandCtx);
const ds={year:2020,month:1,config:{history:'historical'},world:{JP:{pop:100,wealth:2,unemployment:.1,cycle:.05,industrial:1.4,consumerPriceIndex:1.2,inflation:.03}}};
const recipe={cost:17},w=ds.world.JP,quantity=demandCtx.worldConsumerBaseQuantity(ds,'JP',recipe);
assert.equal(quantity,Math.round(w.pop*100*w.wealth*(1-w.unemployment)*(1+w.cycle)*Math.sqrt(12/recipe.cost)*Math.sqrt(w.industrial)/Math.sqrt(w.consumerPriceIndex)/(1+w.inflation)*1.05));
assert.equal(demandCtx.worldConsumerHistoryEvidence(ds,'JP').latestYear,2019);
ds.year=2021;assert.equal(demandCtx.worldConsumerHistoryFactor(ds,'JP'),.9);
ds.year=1900;assert.equal(demandCtx.worldConsumerHistoryEvidence(ds,'JP').status,'missing');
ds.year=2020;ds.config.history='alternate';assert.equal(demandCtx.worldConsumerHistoryFactor(ds,'JP'),1);
const m=ds.year*12+ds.month-1;
ds.worldExpansion={macroHistory:{frames:[{month:m-13,gdp:[['JP',100]]},{month:m-1,gdp:[['JP',120]]},{month:m,gdp:[['JP',1]]}]}};
assert.equal(demandCtx.worldConsumerHistoryEvidence(ds,'JP').status,'simulated');
assert.equal(demandCtx.worldConsumerHistoryFactor(ds,'JP'),1.1);
assert.equal(demandCtx.worldConsumerHistoryFactor(ds,'US'),1);
ds.worldExpansion.macroHistory.frames[0].month=m-12;
assert.equal(demandCtx.worldConsumerHistoryFactor(ds,'JP'),1);
console.log('PASS: unchanged demand equation, lagged observed/model GDP, contraction cap, market isolation, no lookahead and missing comparison');
const wf=(month,paid,arrears,cpi,pop)=>({month,rows:[['JP',null,pop]],flows:[['JP',0,0,0,0,0,0,0,cpi]],labor:[['JP',paid,999999,999999,arrears]]});
ds.worldExpansion.macroHistory.frames=[wf(m-13,1000,0,1,100),wf(m-1,1100,100,1,100),wf(m,0,0,1,100)];
const wage=demandCtx.worldConsumerWageEvidence(ds,'JP');
assert.equal(wage.latest,12);assert.equal(wage.previous,10);assert.equal(wage.factor,1.05);
assert.equal(demandCtx.worldConsumerWageEvidence(ds,'US').factor,1);
const neutralQuantity=Math.round(w.pop*100*w.wealth*(1-w.unemployment)*(1+w.cycle)*Math.sqrt(12/recipe.cost)*Math.sqrt(w.industrial)/Math.sqrt(w.consumerPriceIndex)/(1+w.inflation));
assert.equal(demandCtx.worldConsumerBaseQuantity(ds,'JP',recipe),Math.round(w.pop*100*w.wealth*(1-w.unemployment)*(1+w.cycle)*Math.sqrt(12/recipe.cost)*Math.sqrt(w.industrial)/Math.sqrt(w.consumerPriceIndex)/(1+w.inflation)*1.05));
ds.worldExpansion.macroHistory.frames[1]=wf(m-1,1200,0,1.2,100);
assert.equal(demandCtx.worldConsumerWageEvidence(ds,'JP').factor,1);
assert.equal(demandCtx.worldConsumerBaseQuantity(ds,'JP',recipe),neutralQuantity);
ds.worldExpansion.macroHistory.frames[1]=wf(m-1,0,0,1,100);
assert.equal(demandCtx.worldConsumerWageEvidence(ds,'JP').factor,.95);
ds.worldExpansion.macroHistory.frames[0].month=m-12;
assert.equal(demandCtx.worldConsumerWageEvidence(ds,'JP').factor,1);
console.log('PASS: lagged real corporate cash wage proxy, arrears cash, CPI, cap and missing comparison');

// Existing grouped FX response: direction, cap and base numeraire inputs.
const group={scale:100,trade:0,capital:0,rate:5,inflation:2},baseFx={...group};
assert.equal(policyCtx.worldMacroFxShock(group,baseFx),0);
for(const key of ['trade','capital','rate'])assert.ok(policyCtx.worldMacroFxShock({...group,[key]:group[key]+10},baseFx)>0);
assert.ok(policyCtx.worldMacroFxShock({...group,inflation:12},baseFx)<0);
assert.equal(policyCtx.worldMacroFxShock({...group,trade:1000,capital:1000,rate:1000},baseFx),.008);
assert.equal(policyCtx.worldMacroFxShock({...group,trade:-1000,capital:-1000,inflation:1000},baseFx),-.008);
console.log('PASS: unchanged grouped exchange-rate response and bounds');

// Actual audited accruals are distinct from other tax expense and cash settlement.
gb.journals.push({...journal(20,month,'当月法人税見込計上',[['taxExpense',25]],[['taxDue',25]],2),amount:25,taxAssessment:{country:'GB',taxableProfit:100}},journal(21,month,'税費用その他',[['taxExpense',7]],[['taxDue',7]],3));
const taxActual=macroCtx.worldMacroInputs(state);
assert.deepEqual([taxActual.GB.taxAudited,taxActual.GB.taxableProfit,taxActual.GB.taxAssessmentCount,taxActual.GB.tax-taxActual.GB.taxAudited],[50,200,1,21]);
console.log('PASS: audited corporate tax accrual, posting FX and unaudited expense separation');

// Active labor response retains the existing formula and boundaries.
const employmentCtx=vm.createContext({clamp:(x,a,b)=>Math.max(a,Math.min(b,x)),isActiveCorporateFirm:f=>f.active,worldLaborHeadcount:f=>f.n});
vm.runInContext(extract('worldMacroActiveHeadcount','updateWorld'),employmentCtx);
assert.equal(employmentCtx.worldMacroActiveHeadcount({active:false,n:500}),0);
assert.equal(employmentCtx.worldMacroActiveHeadcount({active:true,n:180}),180);
assert.equal(employmentCtx.worldMacroUnemploymentRate(.1,180,-.05),Math.max(.01,Math.min(.3,.1-.001*180/180+.05*.002)));
assert.ok(employmentCtx.worldMacroUnemploymentRate(.1,180,0)<employmentCtx.worldMacroUnemploymentRate(.1,0,0));
assert.equal(employmentCtx.worldMacroUnemploymentRate(.02,100000,0),.01);
console.log('PASS: active corporate employment, unchanged unemployment response and floor');
