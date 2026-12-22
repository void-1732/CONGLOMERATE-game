"""Phase 9 structural traceability and offline 12-month replay.

This test is not the 174-item final acceptance. It verifies all IDs are
tracked, evidence paths exist and a saved world can be replayed offline.
"""
import argparse
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def audit_matrix(require_accepted=False):
    data = json.loads((ROOT / "docs/WORLD_ECONOMY_ACCEPTANCE.json").read_text(encoding="utf-8"))
    rows = data["items"]
    assert [r["id"] for r in rows] == list(range(1,175))
    counts = {}
    for row in rows:
        status = row["status"]
        assert status in {"OPEN_SCOPE","CANDIDATE_EVIDENCE","UNMAPPED","ACCEPTED"}, row
        counts[status] = counts.get(status,0) + 1
        assert len(row["evidence"]) == len(set(row["evidence"])), row
        for evidence in row["evidence"]:
            assert evidence.startswith("tests/") and (ROOT / evidence).is_file(), row
        if status == "ACCEPTED":
            assert row["evidence"] and row.get("reviewed_sha") and row.get("run_url") and row.get("review_note"), row
    print("TRACEABILITY (not acceptance)", json.dumps(counts), flush=True)
    if require_accepted:
        assert counts.get("ACCEPTED",0) == 174, counts


def test_replay():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,args=["--no-sandbox"])
        context = browser.new_context(offline=True)
        page = context.new_page()
        errors, external = [], []
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda r:external.append(r.url) if r.url.startswith(("http://","https://","ws://","wss://")) else None)
        page.set_content((ROOT / "index.html").read_text(encoding="utf-8"))
        page.wait_for_function("STORAGE_READY")
        opening = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Opening firms'}),r=parsePayload(savePayload(s));
const counts=Object.fromEntries(Object.keys(s.world).map(c=>[c,s.firms.filter(f=>!f.player&&f.country===c).length]));
const extra=s.firms.filter(f=>f.openingCohort);
return {count:s.firms.length===58,coverage:Object.values(counts).every(n=>n>0),
  allocation:counts.CN>=2&&counts.RU>=2,paid:extra.length===28&&extra.every(f=>f.journals.some(j=>j.text==='事業設備・施設の取得'&&j.amount>0)&&f.plants.every(p=>p.capacity>0)),
  unique:new Set(s.firms.map(f=>f.id)).size===s.firms.length,
  restore:r.firms.length===s.firms.length&&!check(r).length&&!consolidate(r).errors.length};
}""")
        assert all(opening.values()), opening
        print("PASS initial world firm and facility allocation:", len(opening), flush=True)
        benchmarks = page.evaluate("""()=>{
 const inspect=era=>{
  const s=newWorldGame({country:'JP',name:'Calibration',era}),rows=s.worldExpansion.openingEconomy;
  const codes=Object.keys(s.world).sort(),base=s.firms.filter(f=>!f.openingCohort);
  const projection=worldOpeningFirmPlan({...s,firms:base});
  const actual=s.firms.slice(base.length),rank=code=>rows[code].gdp*Object.values(worldOpeningSectorWeights(s,code)).reduce((a,b)=>a+b,0);
  const counts=new Map(codes.map(c=>[c,base.filter(f=>!f.player&&f.country===c).length]));
  const allocation=projection.every(seed=>{
   const empty=codes.filter(c=>!counts.get(c)),pool=empty.length?empty:codes;
   const quotient=c=>rank(c)/(1+counts.get(c));
   const best=pool.every(c=>quotient(c)<=quotient(seed.country));
   counts.set(seed.country,counts.get(seed.country)+1);return best;
  });
  const calibrated=codes.every(c=>{
    const r=rows[c],w=s.world[c],observed=worldReferenceGdp(c,era);
    return r.year===era&&r.population===w.pop&&Math.abs(r.wageBase-w.wage*eraCostFactor(era))<1e-6&&
      (r.estimated?observed===null&&r.gdp>0:r.gdp===observed);
  });
  const paid=actual.length===(era===1900?28:43)&&actual.every((f,i)=>{
    const p=projection[i];
    return f.country===p.country&&p.industry===f.industry&&f.plants.reduce((n,x)=>n+x.capacity,0)===Math.round(45*p.size)
      &&f.journals.some(j=>j.text==='創業資本'&&j.fxAtPost===s.world[f.country].fx&&j.amount===localFromBase(p.seedBase,f.country,s))
      &&f.journals.some(j=>j.text==='事業設備・施設の取得'&&j.fxAtPost===s.world[f.country].fx&&j.amount===localFromBase(420000*p.size*eraCostFactor(era),f.country,s));
  });
  const scaled=actual.every((f,i)=>{
    const p=projection[i],factor=eraCostFactor(era);
    if(p.industry==='trade')return f.journals.some(j=>j.text==='開業時の仕入商品'&&j.amount===localFromBase(Math.max(1,Math.round(60*p.size))*900*factor,f.country,s));
    if(p.industry==='resource')return f.journals.some(j=>j.text==='採取権取得'&&j.amount===localFromBase(80000*p.size*factor,f.country,s));
    return true;
  });
  const allGoods=WORLD_PRODUCTS;
  const references=allGoods.map(x=>worldOpeningCommodityPrice(s,'JP',x.id,'JP-TOK'));
  const openingPrices=references.every((r,i)=>{
   const x=allGoods[i],recipe=WORLD_SUPPLEMENTAL_BY_ID.get(x.id),available=x.id===WIRE_RECIPE.productId?ym(era,1)>=WIRE_RECIPE.availableFrom:
    !recipe||era>=Math.max(recipe.year,TECH_BY_ID[recipe.tech].year);
   return available?Number.isSafeInteger(r?.price)&&r.price>=r.regional&&r.base>0&&r.price===r.regional+(r.transport??0):r===null;
  })&&references.length===150&&codes.every(code=>allGoods.every((x,i)=>{
    const quote=worldOpeningCommodityPrice(s,code,x.id);
    return !references[i]?era===1900&&quote===null:quote?.price>0&&quote.base===references[i].base&&
     (x.category!=='service'||x.id==='PRD-S03'||quote.transport===null);
  }));
  const catalog=worldPhase3CatalogMarket(s,WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY.JP).marketId,'JP');
  const published=catalog.length===references.length&&catalog.every((row,i)=>{
   const reference=worldOpeningCommodityPrice(s,'JP',row.productId);
   return row.productId===allGoods[i].id&&row.openingReferencePrice===(reference?.price??null)&&
    row.openingReferenceTransport===(reference?.transport??null)&&(row.category!=='service'||row.stockQty===null);
  });
  const jp=worldOpeningCommodityPrice(s,'JP','PRD-R19','JP-TOK'),uk=worldOpeningCommodityPrice(s,'UK','PRD-R19');
  const destination=worldOpeningCommodityPrice(s,'JP','PRD-R19','JP-YOK');
  const regionalPricing=jp.level!==uk.level&&jp.price>0&&uk.price>0&&(era===1900||destination.transport>0);
  const openingLogistics=era===1900?Object.keys(s.worldExpansion.domesticRoutes).length===0:
    Object.keys(s.worldExpansion.domesticRoutes).length>0&&Object.keys(s.worldExpansion.domesticWarehouses).length>0&&
    [...Object.values(s.worldExpansion.domesticRoutes),...Object.values(s.worldExpansion.domesticWarehouses)].every(a=>{
     const f=company(a.ownerCompanyId,s);
     return f.industry==='service'&&f.journals.some(j=>j.text.startsWith('創業時の物流機械仕入 ')&&j.amount>0)&&a.assetValue>0;
    });
  const before=JSON.stringify(rows);
  s.world.JP.wealth*=1.1;s.world.JP.pop*=1.01;s.world.JP.demand*=2;
  const stable=JSON.stringify(projection)===JSON.stringify(worldOpeningFirmPlan({...s,year:era+1,month:7,firms:base}));
  const closedMarkets={...s.worldExpansion,openMarkets:Object.fromEntries(Object.keys(s.worldExpansion.openMarkets).map(k=>[k,null]))};
  const historical=JSON.stringify(projection)===JSON.stringify(worldOpeningFirmPlan({...s,year:era+1,month:7,firms:base,worldExpansion:closedMarkets}));
  const r=parsePayload(savePayload(s)),unchanged=before===JSON.stringify(r.worldExpansion.openingEconomy);
  let rejected=0;
  for(const field of ['gdp','estimated','population','wageBase']){
   const bad=structuredClone(r);bad.worldExpansion.openingEconomy.JP[field]++;
   try{parsePayload(savePayload(bad))}catch(e){if(e.message.includes('初期経済'))rejected++}
  }
  delete r.worldExpansion.openingEconomy;
  const legacy=parsePayload(savePayload(r));
  return {coverage:codes.length===(era===1900?31:46)&&codes.length===Object.keys(rows).length,
    operators:codes.every(c=>s.firms.some(f=>!f.player&&f.country===c&&f.plants.some(p=>p.capacity>0&&p.openingSpecialty)))&&
      s.competition.maxFirms===s.firms.length+2,
    missing:codes.filter(c=>rows[c].estimated).join()===(era===1900?'EG,IR,LU,RU,TH,TR,VN':''),
    calibrated,allocation,paid,scaled,stable,historical,unchanged,openingPrices,published,regionalPricing,openingLogistics,
    priceStable:JSON.stringify(references)===JSON.stringify(allGoods.map(x=>worldOpeningCommodityPrice(r,'JP',x.id,'JP-TOK'))),
    specialisms:s.firms.filter(f=>!f.player).every(f=>f.plants.every(p=>!!p.openingSpecialty)),
    agriculture:s.firms.filter(f=>f.industry==='resource'&&!f.player).some(f=>worldSectorLocalMiningProducts(s,f.country).size>0&&f.plants.some(p=>/^PRD-R(19|2[0-9]|30)$/.test(p.openingSpecialty))),
    miningEquipment:Object.values(r.worldExpansion.manufacturingTools).some(t=>{
     const f=company(t.ownerCompanyId,r),site=f.plants.find(p=>p.id===t.plantId);
     return t.productId==='PRD-E11'&&f.industry==='resource'&&worldExplorationFieldsAt(site.siteId).some(key=>{
      const field=worldExplorationField(key);
      return field.productId===site.openingSpecialty&&worldExplorationFieldOpen(r,field);
     });
    }),
    machines:(era===1900?!Object.values(r.worldExpansion.manufacturingTools).some(t=>!WORLD_RESOURCE_TOOLS.has(t.productId)):
     Object.values(r.worldExpansion.manufacturingTools).some(t=>!WORLD_RESOURCE_TOOLS.has(t.productId))&&
     Object.values(r.worldExpansion.manufacturingTools).some(t=>t.productId==='PRD-E13'))&&
     Object.values(r.worldExpansion.manufacturingTools).every(t=>{
      const f=company(t.ownerCompanyId,r),site=f.plants.find(p=>p.id===t.plantId);
      const expected=f.industry==='auto'?'PRD-E07':f.industry==='resource'?worldResourceToolId(site.openingSpecialty):WORLD_SUPPLEMENTAL_BY_ID.get(site.openingSpecialty).equipment;
      return expected===t.productId&&worldRecipeUnlocked(f,WORLD_SUPPLEMENTAL_BY_ID.get(t.productId),era)&&
       f.journals.some(j=>j.text==='創業時の専用機械仕入 '+t.productId&&j.amount===t.assetValue);
     }),
    presses:r.firms.filter(f=>!f.player&&f.industry==='auto').every(f=>f.plants.every(p=>{
     const tool=worldManufacturingTool(r,f.id,p.id,'PRD-E07');
     if(era===1900)return !tool;
     if(!tool||!tool.assetValue)return false;
     const capacity=()=>factorySiteCapacityV0271(f,r).sites.find(x=>x.p.id===p.id).raw;
     const equipped=capacity();
     tool.retiredAt=ym(era,1);
     const plain=capacity();
     tool.retiredAt=null;
     return equipped>plain;
    })),
    paidRetail:r.firms.filter(f=>f.industry==='trade').every(f=>f.plants.every(p=>{
     const stock=f.stock[p.openingSpecialty];
     return stock?.q>0&&stock.v>0&&f.journals.some(j=>j.text==='創業時の店舗商品仕入 '+p.openingSpecialty&&j.amount>0);
    })),
    paidPower:era===1900?!Object.keys(r.worldExpansion.powerGenerators??{}).length:
     Object.values(r.worldExpansion.powerGenerators??{}).some(g=>{
      const f=company(g.ownerCompanyId,r),coal=f.stock[g.fuelProductId];
      return g.assetValue>0&&coal?.q>0&&f.journals.some(j=>j.text==='創業時の発電機・燃料仕入'&&j.amount===g.assetValue+coal.v);
     }),
    identicalFirms:JSON.stringify(s.firms)===JSON.stringify(r.firms),
    sites:s.firms.some(f=>f.plants.length>1)&&s.firms.every(f=>f.plants.every(p=>p.capacity>0&&findSite(p.siteId).country===f.country)
      &&f.plants.reduce((n,p)=>n+p.capacity,0)===f.plant.capacity&&company(f.id,r).plants.length===f.plants.length),
    industries:['manufacturing','service','resource','auto','trade'].every(k=>s.firms.some(f=>!f.player&&f.industry===k)),
    estateReady:Array.isArray(s.bankruptcyLiquidations)&&Array.isArray(s.bankruptcyLiquidationSales),
    boundedScale:projection.every(p=>Number.isFinite(p.size)&&p.size>=.35&&p.size<=1.25),
    rejected:rejected===4,legacy:!check(legacy).length};
 };
 return [inspect(1900),inspect(2020)];
}""")
        assert all(all(row.values()) for row in benchmarks), benchmarks
        print("PASS opening market benchmarks, allocation, paid capacity and save", benchmarks, flush=True)
        protection = page.evaluate("""()=>{
 const s=newWorldGame({country:'US',name:'Technology history'}),owner=company(s.playerId,s);
 const peer=s.firms.find(f=>f!==owner&&f.country==='US');
 const t=TECH_NODES.find(n=>n.year<=1900&&!n.prereq.length&&!owner.research.tree.done.includes(n.id));
 if(!t||!peer)throw Error('missing independent research target');
 owner.staff.research=5;owner.rnd.budgetBase=10000;
 owner.research.tree.active=[{id:t.id,progress:t.cost-.0001}];
 progressTechTree(s,owner,[]);
 const r=s.worldExpansion.techReferences.US[t.id],empty=new Map();
 const baseline={...s,year:1916,month:12},expiry={...s,year:1917,month:1};
 const held=worldTechResearchMultiplier(baseline,peer,t,empty);
 const after=worldTechResearchMultiplier(expiry,peer,t,empty);
 const unsigned={...expiry,worldExpansion:{...s.worldExpansion,techReferences:{}}};
 const reference=worldTechResearchMultiplier(unsigned,peer,t,empty);
 const issued=owner.research.completed.find(x=>x.techId===t.id);
 worldRetainResearchHistory(s,owner,0);
 const loaded=parsePayload(savePayload(s)),firm=company(owner.id,loaded);
 const tampered=structuredClone(loaded);tampered.worldExpansion.techReferences.US[t.id].expiresAt--;
 let rejected=false;try{parsePayload(savePayload(tampered))}catch{rejected=true}
 return {retained:worldResearchHistory(firm).some(x=>x.techId===t.id&&x.month===issued.month),
   dates:r.month===ym(1900,1)&&r.expiresAt===ym(1917,1)&&worldTechReferenceYears('JP',ym(1995,7))===20&&
     worldTechReferenceYears('US',ym(1995,6))===0&&worldTechReferenceYears('FR',ym(2020,1))===0,
   active:held===worldTechResearchMultiplier({...unsigned,year:1916,month:12},peer,t,empty),
   imitation:after<reference&&worldTechResearchMultiplier(expiry,owner,t,empty)===worldTechResearchMultiplier(unsigned,owner,t,empty),
   display:worldTechReferencePanel(expiry,peer,t).includes('満了'),rejected,
   catalog:TECH_NODES.length===800,clean:!check(loaded).length};
}""")
        assert all(protection.values()), protection
        print("PASS dated imitation effort, retention, save and tamper", protection, flush=True)
        diffusion = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Knowledge diffusion'}),f=company(s.playerId,s);
const n=TECH_NODES.find(x=>x.year<=1900&&!x.prereq.length);
if(!n)throw Error('Missing early technology');
const local={id:'diffusion-local',country:f.country,research:{tree:{done:[n.id]},completed:[{techId:n.id,month:ym(s.year,s.month)-12}]}};
const foreign=structuredClone(local);foreign.id='diffusion-foreign';foreign.country='US';
const empty=new Map(),base=worldTechResearchMultiplier(s,f,n,empty);
const peerState={...s,firms:[f,local]},foreignState={...s,firms:[f,foreign]};
const localRate=worldTechResearchMultiplier(peerState,f,n);
const recent=worldTechResearchMultiplier(foreignState,f,n);
foreign.research.completed[0].month-=24;
const foreignRate=worldTechResearchMultiplier(foreignState,f,n);
const older={...s,year:s.year+30},advanced={...older,world:{...s.world,JP:{...s.world.JP,industrial:2}}};
const future={...n,year:s.year+20},before=JSON.stringify(s);
const futureRate=worldTechResearchMultiplier(peerState,f,future);
const restored=parsePayload(savePayload(s));
return {local:localRate<base,foreignDelay:recent===base,foreign:foreignRate<base&&foreignRate>localRate,
  age:worldTechResearchMultiplier(older,f,n,empty)<base,
  industry:worldTechResearchMultiplier(advanced,f,n,empty)<worldTechResearchMultiplier({...older,world:{...s.world,JP:{...s.world.JP,industrial:.2}}},f,n,empty),
  future:futureRate===techPenalty(s,future),legacy:worldTechResearchMultiplier({...s,worldExpansion:null},f,n)===techPenalty(s,n),
  noUnlock:JSON.stringify(s)===before,restore:worldTechResearchMultiplier(restored,company(restored.playerId,restored),n)===worldTechResearchMultiplier(s,f,n),
  bounded:localRate>=.6};
}""")
        assert all(diffusion.values()), diffusion
        research_index = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Research aggregation'}),f=company(s.playerId,s),n=TECH_NODES.find(x=>x.year<=1900&&!x.prereq.length),month=ym(s.year,s.month);
 const local={id:'fixture-local',country:f.country,research:{tree:{done:[n.id]},completed:[{techId:n.id,month:month-12},{techId:n.id,month:month-36}]}};
 const foreign={id:'fixture-foreign',country:'US',research:{tree:{done:[n.id]},completed:[{techId:n.id,month:month-36}]}};
 const x={...s,firms:[f,local,foreign]},normalize=m=>JSON.stringify([...m].sort((a,b)=>a[0].localeCompare(b[0])));
 const reference=x.firms.map(q=>normalize(worldTechDiffusionEvidence(x,q))),before=JSON.stringify(x);
 const idx=worldBuildTechDiffusionIndex(x);
 const exact=x.firms.every((q,i)=>normalize(idx.evidence(q))===reference[i]);
 const scope=worldWithTechDiffusionIndex(x,()=>x.firms.every((q,i)=>normalize(worldTechDiffusionEvidence(x,q))===reference[i]));
 const unchanged=before===JSON.stringify(x)&&!worldTechDiffusionIndexes.has(x);
 const defensive=idx.evidence(f);defensive.clear();idx.refresh(f);
 const independentCopies=normalize(idx.evidence(f))===reference[0];
 const changed=structuredClone(local);changed.country='US';x.firms[1]=changed;idx.refresh(changed);
 const relocation=x.firms.every(q=>normalize(idx.evidence(q))===normalize(worldTechDiffusionEvidence(x,q)));
 x.firms[1]=local;idx.refresh(local);
 local.research.completed=[];idx.refresh(local);
 const evicted=idx.evidence(f).get(n.id)===.08&&normalize(idx.evidence(f))===normalize(worldTechDiffusionEvidence(x,f));
 foreign.research.completed[0].month=month-35;idx.refresh(foreign);
 const delay=!idx.evidence(f).has(n.id);
 let failed=false;try{worldWithTechDiffusionIndex(x,()=>{throw Error('fixture')})}catch{failed=!worldTechDiffusionIndexes.has(x);}
 return {exact,scope,unchanged,independentCopies,relocation,evicted,delay,failed};
}""")
        assert all(research_index.values()),research_index
        print("PASS scoped research aggregation, self exclusion, expiry and cleanup:",len(research_index),flush=True)
        print("PASS knowledge diffusion:", len(diffusion), flush=True)
        crisis = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Crisis production planning'});
const f=s.firms.find(x=>!x.player&&!controller(s,x.id)&&x.models.some(m=>m.status==='active')&&x.plant.capacity>0);
if(!f)throw Error('Missing independent producer');
f.auto=true;
const w=s.world[f.country],healthy={...w,cycle:0,rate:.02,unemployment:.03,war:false};
s.world[f.country]=healthy;planAILegacy(f,s);
const units=()=>f.models.filter(m=>m.status==='active').reduce((sum,m)=>sum+(f.plans[m.id]??0),0);
const normal=units(),budget=f.rnd.budgetBase;
s.world[f.country]={...healthy,cycle:-.2,unemployment:.2,rate:.15,war:true};planAILegacy(f,s);
const reduced=units(),reducedBudget=f.rnd.budgetBase;
s.world[f.country]=healthy;planAILegacy(f,s);
return {production:normal>0&&reduced<normal,budget:reducedBudget<budget,recovery:units()===normal&&f.rnd.budgetBase===budget};
}""")
        assert all(crisis.values()), crisis
        print("PASS crisis production and research plans:", len(crisis), flush=True)
        adaptive = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Independent AI restructuring'}),f=s.firms.find(x=>!x.player&&!controller(s,x.id)&&x.models.some(m=>m.status==='active')&&x.plant.capacity>0);
if(!f)throw Error('No independent manufacturer');
const w=s.world[f.country],healthy={...w,cycle:0,unemployment:.03,rate:.02,war:false};
s.world[f.country]=healthy;f.monthly.profit=100;
const m=f.models.find(x=>x.status==='active'),original=f.goods[m.id].q;
const normal=worldIndependentOperatingFactor(s,f);
f.goods[m.id].q=f.plant.capacity*3;
const stock=worldIndependentOperatingFactor(s,f);
f.monthly.profit=-100;
const loss=worldIndependentOperatingFactor(s,f);
f.goods[m.id].q=original;
const stressed={...healthy,cycle:-.2,unemployment:.2,war:true};
s.world[f.country]=stressed;
const crisis=worldIndependentOperatingFactor(s,f),entryBlocked=!worldIndependentEntryAllowed(s,f.country);
f.auto=true;s.month=1;
f.step4OrgV1=undefined;f.factoryOps.staffAssignments={};
for(const p of f.plants){p.construction=null;p.renovation=null;p.worldPlan=null;p.wirePlan=0;p.componentLines=[];p.kind='integrated';}
f.staff.production=Math.ceil(f.plant.capacity*40/54)+20;
const events=[],count=f.staff.production,beforeCash=acc(f,'cash'),before=worldLaborAvailable(s,f.country);
const reduced=worldIndependentWorkforceReview(s,f,events);
const release=worldLaborAvailable(s,f.country)-before;
f.factoryOps.staffAssignments[f.plants[0].id]=1;
const protectedStaff=worldIndependentWorkforceReview(s,f,events)===0;
s.world[f.country]=healthy;
return {stock:stock<normal,loss:loss<stock,crisis:crisis<normal,entryBlocked,
  employment:reduced>0&&f.staff.production===count-reduced&&release===reduced,
  preserved:acc(f,'cash')===beforeCash&&protectedStaff,
  log:events.length===1&&f.competitive.history[0].kind==='workforce',
  recovery:worldIndependentEntryAllowed(s,f.country)&&worldIndependentWorkforceReview(s,f,events)===0,
  manual:worldIndependentOperatingFactor(s,company(s.playerId,s))===1};
}""")
        assert all(adaptive.values()), adaptive
        print("PASS independent adaptive production, workforce and entry:",len(adaptive),flush=True)
        learned = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Independent history learning'}),f=s.firms.find(x=>!x.player&&!controller(s,x.id)&&x.models.some(m=>m.status==='active')&&x.plant.capacity>0);
 if(!f)throw Error('No independent producer');
 f.auto=true;f.monthly.profit=100;
 const w=s.world[f.country];Object.assign(w,{cycle:0,rate:.02,unemployment:.03,war:false});
 const make=(sales,profits)=>sales.map((v,i)=>({date:'1899/'+(i+1),sales:v,profit:profits[i],cash:100,equity:100,produced:1}));
 const units=()=>f.models.filter(m=>m.status==='active').reduce((n,m)=>n+(f.plans[m.id]??0),0);
 f.history=[];planAILegacy(f,s);const baseline=units(),normal=worldIndependentOperatingFactor(s,f);
 f.history=make([100,100,100,40,40,40],[-10,-10,-10,-10,-10,-10]);
 const snapshot=JSON.stringify(f.history),decline=worldIndependentOperatingFactor(s,f);planAILegacy(f,s);const reduced=units();
 const readOnly=snapshot===JSON.stringify(f.history);
 f.history=make([40,40,40,100,100,100],[10,10,10,10,10,10]);
 const growth=worldIndependentOperatingFactor(s,f);planAILegacy(f,s);const recovered=units();
 f.history=make([1,1,1,10,10,10,10,10,10],[-10,-10,-10,10,10,10,10,10,10]);
 const forgotten=worldIndependentHistoryFactor(f)===1;
 f.history=make([10,10],[1,-1]);const cold=worldIndependentHistoryFactor(f)===1;
 const player=company(s.playerId,s),old=player.history;player.history=make([100,100,100,40,40,40],[-10,-10,-10,-10,-10,-10]);
 const manual=worldIndependentOperatingFactor(s,player)===1;player.history=old;
 return {decline:decline<normal&&reduced<=baseline,growth:growth>normal&&recovered>=baseline,forgotten,cold,readOnly,manual};
}""")
        assert all(learned.values()), learned
        print("PASS independent historical production learning:",len(learned),flush=True)
        price_learning=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Independent quarterly price learning'});
 const f=s.firms.find(q=>q.auto&&!q.player&&!controller(s,q.id)&&q.models.some(m=>m.status==='active'));
 if(!f)throw Error('No independent price fixture');
 const id=f.id,model=f.models.find(m=>m.status==='active').id,month=ym(s.year,s.month);
 const base=structuredClone(s),weak=structuredClone(s),strong=structuredClone(s),manual=structuredClone(s);
 for(const [state,sales,profit,auto] of [[base,[],10,true],[weak,[100,100,100,20,20,20],-10,true],[strong,[20,20,20,100,100,100],10,true],[manual,[100,100,100,20,20,20],-10,false]]){
  const q=company(id,state),c=ensureCompetitionPolicy(q,state);
  q.auto=auto;q.history=sales.map((n,i)=>({date:'1899/'+(i+1),sales:n,profit}));
  c.lastPriceMonth=month-3;c.lastNewModelMonth=month;
  const m=q.models.find(x=>x.id===model),cost=productCostQuote(q,m.design||DESIGN_DEFAULT,state).unitCost;
  m.priceBase=Math.min(400000,Math.max(10000,Math.ceil(cost*2)));
 }
 const price=state=>company(id,state).models.find(m=>m.id===model).priceBase;
 const before=price(manual);
 for(const state of [base,weak,strong,manual])rivalMonthlyStrategy(state,company(id,state),[]);
 const once=price(weak);rivalMonthlyStrategy(weak,company(id,weak),[]);
 return {weak:price(weak)<price(base),strong:price(strong)>price(base),manual:price(manual)===before,once:price(weak)===once};
}""")
        assert all(price_learning.values()),price_learning
        print("PASS independent quarterly realized-history price learning:",len(price_learning),flush=True)
        cost_plus_learning=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Cost plus historical learning',era:2020}),f=s.firms.find(q=>q.auto&&!q.player&&!controller(s,q.id)&&q.models.some(m=>m.status==='active')),m=f.models.find(m=>m.status==='active');
 const history=(a,b,p)=>[a,a,a,b,b,b].map((sales,i)=>({date:'2019/'+(i+1),sales,profit:p,cash:100,equity:100,produced:1}));
 const cost=productCostQuote(f,m.design||DESIGN_DEFAULT,s).unitCost,quarter=worldVehiclePriceReviewQuarter(s);
 f.history=history(100,20,-10);const old=JSON.stringify(f.history);
 const price=worldVehicleApplyCostPlus(s,f,m,cost),basis=structuredClone(m.worldPriceReviewBasis),expected=Math.floor((cost*(10000+basis.marginBps)+9999)/10000);
 const checkBasis=basis.baseMarkupBps===500&&basis.historyAdjustmentBps===-230&&basis.marginBps===270&&price===expected;
 const readonly=old===JSON.stringify(f.history)&&worldCatalogMarkupAt(f,quarter)===500;
 f.history=history(20,100,10);
 const p1=price;rivalMonthlyStrategy(s,f,[]);const same=m.priceBase===p1&&JSON.stringify(m.worldPriceReviewBasis)===JSON.stringify(basis);
 const loaded=parsePayload(savePayload(s)),lf=company(f.id,loaded),lm=lf.models.find(x=>x.id===m.id),restored=JSON.stringify(lm.worldPriceReviewBasis)===JSON.stringify(basis);
 const reject=mutate=>{const st=structuredClone(loaded),b=company(f.id,st).models.find(x=>x.id===m.id).worldPriceReviewBasis;mutate(b);try{parsePayload(savePayload(st));return false}catch(e){return e.message.includes('車種希望価格')}};
 const wrongAdjustment=reject(b=>b.historyAdjustmentBps=-251),wrongBase=reject(b=>b.baseMarkupBps++),missingField=reject(b=>delete b.baseMarkupBps),wrongPrice=reject(b=>b.price++);
 const oldSave=structuredClone(loaded),om=company(f.id,oldSave).models.find(x=>x.id===m.id),ob=om.worldPriceReviewBasis;
 delete ob.baseMarkupBps;delete ob.historyAdjustmentBps;ob.marginBps=500;ob.price=worldCatalogDesiredPrice(ob.cost,1,500);om.priceBase=ob.price;
 const backward=!!parsePayload(savePayload(oldSave));
 loaded.month=4;loaded.monthCommitted=ym(loaded.year,4)-1;applyWorldHistory(loaded);rivalMonthlyStrategy(loaded,lf,[]);
 const nb=lm.worldPriceReviewBasis,next=nb.quarter===quarter+3&&nb.historyAdjustmentBps===80&&nb.marginBps===580&&lm.priceBase===worldVehiclePriceFromMargin(nb.cost,580);
 const capped=worldVehicleEffectiveMargin(5000,100)===5000&&worldVehicleEffectiveMargin(500,-250)===250;
 return {checkBasis,readonly,same,restored,wrongAdjustment,wrongBase,missingField,wrongPrice,backward,next,capped};
}""")
        assert len(cost_plus_learning)==11 and all(cost_plus_learning.values()),cost_plus_learning
        print("PASS cost-plus adaptive markup, frozen quarter, save and validation: 11/11",flush=True)
        opening_sectors=page.evaluate("""()=>{
 const early=newWorldGame({country:'JP',name:'Opening era 1900',era:1900}),late=newWorldGame({country:'JP',name:'Opening era 2020',era:2020});
 const before=JSON.stringify(early),a=worldOpeningSectorWeights(early,'JP'),b=worldOpeningSectorWeights(late,'JP');
 const plan=worldOpeningFirmPlan({...early,firms:[]});
 return {manufacturing:b.manufacturing>a.manufacturing,trade:b.trade>a.trade,
  service:b.service>=a.service,finite:[...Object.values(a),...Object.values(b)].every(x=>Number.isFinite(x)&&x>=0),
  actual:early.firms.length===58&&late.firms.length===73,
  diversity:new Set(early.firms.filter(f=>f.openingCohort).map(f=>f.industry)).size>=2
   &&new Set(late.firms.filter(f=>f.openingCohort).map(f=>f.industry)).size>=3,
  paid:early.firms.concat(late.firms).every(f=>acc(f,'cash')>=0),
  capital:plan.every(x=>x.seedBase>0&&x.size>=.35&&x.size<=1.25&&worldOpeningSectorWeights(early,x.country)[x.industry]>0),
  readonly:JSON.stringify(early)===before};
}""")
        assert all(opening_sectors.values()),opening_sectors
        mining_era=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Dated domestic resource opportunities',era:2020}),before=JSON.stringify(s);
 const at=(year,code)=>worldSectorLocalMiningProducts({...s,year},code);
 const early=at(1900,'US'),late=at(2020,'US'),jp=at(1900,'JP'),later=at(2020,'JP');
 const closed=structuredClone(s),territory=WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY.US);
 closed.worldExpansion.openMarkets[territory.marketId]=null;
 const preExpansion={...s,year:1900,worldExpansion:null};
 return {oil:!early.has('PRD-R05')&&at(1901,'US').has('PRD-R05'),gas:!at(1917,'US').has('PRD-R06')&&at(1918,'US').has('PRD-R06'),
  lithium:!at(1952,'US').has('PRD-R14')&&at(1953,'US').has('PRD-R14'),rareEarth:!at(1964,'US').has('PRD-R15')&&at(1965,'US').has('PRD-R15'),
  japan:jp.has('PRD-R02')&&!jp.has('PRD-R17')&&later.has('PRD-R17'),country:!later.has('PRD-R15')&&late.has('PRD-R15'),
  closed:worldSectorLocalMiningProducts(closed,'US').size===0,opening:JSON.stringify([...worldSectorLocalMiningProducts(preExpansion,'US')])===JSON.stringify([...early]),
  bounded:worldSectorMiningFactor(s,'US')>worldSectorMiningFactor({...s,year:1900},'US')&&worldSectorMiningFactor(s,'US')<=1.2,
  readonly:JSON.stringify(s)===before};
}""")
        assert len(mining_era)==10 and all(mining_era.values()),mining_era
        print("PASS dated local geology and opening resource opportunity:",len(mining_era),flush=True)
        print("PASS dated opening sector composition and paid initial capacity:",len(opening_sectors),flush=True)
        sectors=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Sector entry'}),code='JP';
 s.world[code].cycle=0;s.world[code].unemployment=.03;s.world[code].rate=.02;s.world[code].war=false;
 const before=worldIndependentSectorScores(s,code),chosen=worldIndependentEntryIndustry(s,code);
 const f=initFirm(s,{name:'New competing sector',country:code,industry:chosen,seedBase:2000000});
 const after=worldIndependentSectorScores(s,code);
 const territory=WORLD_TERRITORIES.get(WORLD_ENGINE_TERRITORY[code]);
 const open=worldIndependentEntryAllowed(s,code);s.worldExpansion.openMarkets[territory.marketId]=null;
 return {finite:Object.values(before).every(Number.isFinite),choice:V09_INDUSTRIES.includes(chosen),
  supply:after[chosen]<before[chosen],other:V09_INDUSTRIES.filter(x=>x!==chosen).every(x=>after[x]===before[x]),
  opening:open&&!worldIndependentEntryAllowed(s,code)};
}""")
        assert all(sectors.values()),sectors
        domestic_sector=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Observed B2B sector activity'}),code='JP';
 const a=initFirm(s,{name:'Catalog supplier',country:code,industry:'manufacturing',seedBase:2000000});
 const b=initFirm(s,{name:'Catalog buyer',country:code,industry:'trade',seedBase:2000000});
 for(const f of [a,b]){f.plants[0].siteId='JP-TOK';syncPlant(f);}
 syncWorldIdentities(s);
 const ids=['PRD-R04','PRD-M05','PRD-C02'],sectors=['resource','manufacturing','trade'];
 for(const id of ids){post(a,{materials:20},{cash:20},'検証用市場在庫','operating',s);a.stock[id]={q:10,v:20};
  worldLocalPhysicalDelivery(s,a.id,a.plants[0].id,b.id,b.plants[0].id,id,5,3);}
 const current=worldIndependentSectorScores(s,code);
 const emptyCurrent=worldIndependentSectorScores(s,code,undefined,undefined,undefined,undefined,undefined,{rows:new Map(),key:(c,id)=>c+'|'+id});
 const priorOnly=V09_INDUSTRIES.every(k=>current[k]===emptyCurrent[k]);
 s.month=2;s.monthCommitted=ym(s.year,s.month)-1;applyWorldHistory(s);syncWorldIdentities(s);
 const end=ym(s.year,s.month)-1,actual=worldPhase3DomesticReceiptIndex(s,end,end-11),empty={rows:new Map(),key:actual.key};
 const snap=JSON.stringify(s),base=worldIndependentSectorScores(s,code,undefined,undefined,undefined,undefined,undefined,empty);
 const observed=worldIndependentSectorScores(s,code);
 const exact=ids.every(id=>actual.rows.get(actual.key(code,id))?.quantity===5);
 const specific=ids.every((id,i)=>{
  const key=actual.key(code,id),single={rows:new Map([[key,actual.rows.get(key)]]),key:actual.key};
  const score=worldIndependentSectorScores(s,code,undefined,undefined,undefined,undefined,undefined,single);
  const affected=i===2?['trade','manufacturing']:[sectors[i]];
  return affected.every(k=>score[k]>base[k])&&V09_INDUSTRIES.filter(k=>!affected.includes(k)).every(k=>score[k]===base[k]);
 });
 const response=sectors.every(k=>observed[k]>base[k])&&observed.auto===base.auto&&observed.service===base.service;
 const repeat=JSON.stringify(observed)===JSON.stringify(worldIndependentSectorScores(s,code));
 const readonly=JSON.stringify(s)===snap;
 const restored=parsePayload(savePayload(s)),restore=JSON.stringify(worldIndependentSectorScores(restored,code))===JSON.stringify(observed)&&!check(restored).length;
 return {priorOnly,exact,specific,response,repeat,readonly,restore};
}""")
        assert len(domestic_sector)==7 and all(domestic_sector.values()),domestic_sector
        print("PASS actual domestic B2B receipts influence dated sector entry: 7/7",flush=True)
        sector_feedback = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Sector income and industry feedback'}),code='JP',base=worldIndependentSectorScores(s,code);
 const income=structuredClone(s),capital=structuredClone(s),price=structuredClone(s);
 income.world.JP.wealth*=2;capital.world.JP.industrial=4;price.world.JP.consumerPriceIndex=4;
 const a=worldIndependentSectorScores(income,code),b=worldIndependentSectorScores(capital,code),c=worldIndependentSectorScores(price,code);
 return {finite:[base,a,b,c].every(q=>Object.values(q).every(Number.isFinite)),income:a.trade>base.trade&&a.service>base.service&&a.resource<base.resource,
  capital:b.manufacturing>base.manufacturing&&b.resource>base.resource,price:c.trade<base.trade&&c.auto<base.auto};
}""")
        assert all(sector_feedback.values()),sector_feedback
        print("PASS sector income, price and capital feedback:",len(sector_feedback),flush=True)
        print("PASS provisional sector entry:",len(sectors),flush=True)
        vacancies=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Entry and retained legal records'});
 const active=()=>s.firms.filter(isActiveCorporateFirm).length;
 while(active()<s.competition.maxFirms)initFirm(s,{name:'Active firm',country:'JP',seedBase:500000});
 const openCount=s.firms.length;
 s.year++;applyWorldHistory(s);syncWorldIdentities(s);
 const initial=ym(s.year,s.month);s.competition.lastEntry=initial-12;
 competitorEvolution(s,[]);
 const activeCeiling=s.firms.length===openCount;
 const retired=s.firms.find(f=>!f.player&&f.auto&&!controller(s,f.id)&&f.lifecycle?.phase==='active');
 const pay=acc(retired,'cash');post(retired,{otherExpense:pay},{cash:pay},'検証用の営業損失','operating',s);
 retired.distress.stage=3;retired.distress.months=4;
 competitorEvolution(s,[]);
 const entrant=s.firms.at(-1),archived=retired.lifecycle.phase==='withdrawn'&&s.firms.includes(retired);
 const replaced=archived&&s.firms.length===openCount+1&&active()===s.competition.maxFirms
  &&entrant.lifecycle.founded===initial&&s.competition.lastEntry===initial&&worldIndependentEntryAllowed(s,entrant.country);
 competitorEvolution(s,[]);
 const once=s.firms.length===openCount+1;
 const saved=parsePayload(savePayload(s));
 const preserved=company(retired.id,saved).lifecycle.phase==='withdrawn'&&isActiveCorporateFirm(company(entrant.id,saved))&&!check(saved).length;
 while(s.firms.length<WORLD_MAX_COMPETITION_RECORDS){
  const f=initFirm(s,{name:'Archived firm',country:'JP',seedBase:500000});
  ensureV09Firm(f,s);f.lifecycle.phase='withdrawn';f.auto=false;
 }
 entrant.lifecycle.phase='withdrawn';entrant.auto=false;s.year++;
 applyWorldHistory(s);syncWorldIdentities(s);competitorEvolution(s,[]);
 return {activeCeiling,replaced,once,preserved,recordCeiling:s.firms.length===WORLD_MAX_COMPETITION_RECORDS&&active()<s.competition.maxFirms};
}""")
        assert all(vacancies.values()),vacancies
        print("PASS annual entry fills a vacancy and preserves legal records within both ceilings:",len(vacancies),flush=True)
        sector_knowledge=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Sector acquired knowledge',era:2020}),code='JP';
 const f=s.firms.find(q=>q.country===code&&isActiveCorporateFirm(q)&&q.research?.tree);
 if(!f)throw Error('No active technology fixture');
 f.research.tree.done=[];
 const before=worldIndustryAggregate(s),score=worldIndependentSectorScores(s,code,before);
 const ids=Object.keys(TECH_BY_ID).filter(id=>TECH_BY_ID[id].year<=s.year).slice(0,20);
 f.research.tree.done=ids;
 const after=worldIndustryAggregate(s),next=worldIndependentSectorScores(s,code,after);
 const snapshot=JSON.stringify(s),members=worldIndustryAggregate(s,true);
 const reused=JSON.stringify(worldIndependentSectorScores(s,code,members))===JSON.stringify(next)&&JSON.stringify(s)===snapshot
  &&members[code].members.length===after[code].active;
 const sum=g=>g.small.knowledge+g.large.knowledge;
 return {known:ids.length>0&&sum(after[code].groups[f.industry])-sum(before[code].groups[f.industry])===ids.length,
  actual:next[f.industry]>score[f.industry],
  other:V09_INDUSTRIES.filter(k=>k!==f.industry).every(k=>next[k]===score[k]),
  supply:after[code].active===before[code].active,reused};
}""")
        assert all(sector_knowledge.values()),sector_knowledge
        print("PASS sector entry responds to actual acquired technology:",len(sector_knowledge),flush=True)
        era_weights=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Product generation demand',era:2020});
 const r=[...WORLD_SUPPLEMENTAL_BY_ID.values()].find(q=>q.year>=1950&&q.year<=2000&&WORLD_PRODUCT_BY_ID.get(q.id)?.category==='consumer');
 if(!r)throw Error('missing dated consumer recipe');
 const y=Math.max(r.year,TECH_BY_ID[r.tech]?.year??r.year);
 const snapshot=JSON.stringify(s),early=worldSectorProductEraWeight(y-1,r),start=worldSectorProductEraWeight(y,r),mature=worldSectorProductEraWeight(y+30,r);
 return {gated:early===0,development:mature>start,adoption:worldSectorProductEraWeight(y+30,r,5,10)>mature,
  separate:worldSectorProductEraWeight(y+30,null)===1,
  bounded:worldSectorProductEraWeight(y+100,r,100,1)===1.25,unchanged:JSON.stringify(s)===snapshot};
}""")
        assert all(era_weights.values()),era_weights
        print("PASS dated product demand development, technology adoption and bounded weights:",len(era_weights),flush=True)
        service_era=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Dated service entry',era:2020});
 const at=(y,m,code,id)=>worldSectorServicePathWeight({...s,year:y,month:m},code,id);
 return {rail:at(1964,9,'JP','PRD-S01')===0&&at(1964,10,'JP','PRD-S01')===1,
  eurostar:at(1994,11,'UK','PRD-S02')===0&&at(1994,12,'UK','PRD-S02')===1&&at(1994,12,'FR','PRD-S02')===1,
  medical:at(1949,12,'JP','PRD-S08')===0&&at(1950,1,'JP','PRD-S08')===1,
  telecom:at(1985,3,'JP','PRD-S10')===0&&at(1985,4,'JP','PRD-S10')===1,
  bank:at(1900,1,'JP','PRD-S05')===1&&at(1929,9,'PL','PRD-S06')===0&&at(1929,10,'PL','PRD-S06')===1,
  independent:at(2020,1,'JP','PRD-S02')===0&&at(2020,1,'US','PRD-S10')===0,
  freight:at(1900,1,'JP','PRD-S03')===1&&at(1912,1,'JP','PRD-S03')===1&&at(2020,1,'US','PRD-S03')===1,
  internationalFreight:at(1900,1,'FR','PRD-S03')===0&&at(1904,1,'FR','PRD-S03')===1&&at(1901,1,'UK','PRD-S03')===1,
  insuranceStillDomestic:at(1900,1,'US','PRD-S07')===0&&at(1900,1,'JP','PRD-S07')===0,
  storage:at(1900,1,'JP','PRD-S04')===1&&at(1912,1,'JP','PRD-S04')===1,
  storageDomestic:!worldSectorStoragePaths({...s,year:1911,month:12},'JP').domestic.includes('JP-YOKOHAMA-SHINKO')&&worldSectorStoragePaths({...s,year:1912,month:1},'JP').domestic.includes('JP-YOKOHAMA-SHINKO'),
  storageInternational:worldSectorStoragePaths({...s,year:1900,month:1},'JP').international.includes('US-JP-SEATTLE-STEAM')&&!worldSectorStoragePaths({...s,year:1941,month:8},'JP').international.includes('US-JP-SEATTLE-STEAM'),
  cargoInsurance:at(1911,12,'JP','PRD-S07')===0&&at(1912,1,'JP','PRD-S07')===1
   &&at(1949,12,'US','PRD-S07')===0&&at(1950,1,'US','PRD-S07')===1&&at(2020,1,'US','PRD-S07')===1
   &&at(2020,1,'UK','PRD-S07')===0,
  other:at(1900,1,'JP','PRD-S12')===1,
  scores:Object.values(worldIndependentSectorScores(s,'JP')).every(Number.isFinite)};
}""")
        assert all(service_era.values()),service_era
        print("PASS dated country service pathway weights and sector entry:",len(service_era),flush=True)
        representative=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Representative production plans',era:2020});
 const f=s.firms.find(q=>!q.player&&!controller(s,q.id)&&q.industry==='manufacturing'&&isActiveCorporateFirm(q)&&q.models.some(m=>m.status==='active'));
 if(!f)throw Error('missing small manufacturer');
 f.auto=true;f.plant.capacity=40;f.staff.production=10;f.staff.sales=3;f.staff.research=3;
 f.staff.engineering=0;f.engineering={};f.history=[];f.monthly.profit=0;
 for(const m of f.models)if(m.status==='active')f.goods[m.id]={q:0,v:0};
 const peer=structuredClone(f);peer.id='REPRESENTATIVE-FIXTURE';s.firms.push(peer);
 if(worldFirmSizeBucket(f)!=='small'||worldFirmSizeBucket(peer)!=='small')throw Error('fixture not small');
 const active=f.models.filter(m=>m.status==='active').length,idx=worldRepresentativeOperatingPlans(s);
 const snap=JSON.stringify(s),direct=(q,runway)=>Math.round(q.plant.capacity*(runway<1?.4:.83)*worldIndependentOperatingFactor(s,q)/Math.max(1,active));
 const one=idx.quantity(f,2,active),two=idx.quantity(peer,2,active),stats=idx.stats();
 const same=one===direct(f,2)&&two===direct(peer,2)&&stats.evaluations===1&&stats.hits===1;
 const unchanged=JSON.stringify(s)===snap;
 peer.monthly.profit=-1;
 const split=idx.quantity(peer,2,active)===direct(peer,2)&&idx.stats().evaluations===2;
 const cash=idx.quantity(peer,.5,active)===direct(peer,.5)&&idx.stats().evaluations===3;
 const player=company(s.playerId,s),fallback=idx.quantity(player,2,active)===direct(player,2)&&idx.stats().evaluations===3;
 const payroll=worldRepresentativePayroll(s),salary=1234,expected=q=>worldPayrollFromInputs(worldPayrollInputs(s,q,salary));
 const wageOne=payroll.amounts(f,salary),wageTwo=payroll.amounts(peer,salary),wageStats=payroll.stats();
 const wageExact=JSON.stringify(wageOne)===JSON.stringify(expected(f))&&JSON.stringify(wageTwo)===JSON.stringify(expected(peer))
  &&wageStats.evaluations===1&&wageStats.hits===1;
 wageOne.baseWagesProd=-1;
 const isolated=payroll.amounts(f,salary).baseWagesProd===expected(f).baseWagesProd;
 peer.staff.sales++;
 const wageSplit=JSON.stringify(payroll.amounts(peer,salary))===JSON.stringify(expected(peer))&&payroll.stats().evaluations===2;
 return {same,unchanged,split,cash,fallback,wageExact,isolated,wageSplit,legal:f.id!==peer.id&&f.goods!==peer.goods&&f.journals!==peer.journals};
}""")
        assert all(representative.values()),representative
        print("PASS exact small firm representative operating plans and legal isolation:",len(representative),flush=True)
        payroll_close=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Representative actual wage journals',era:2020});
 const a=initFirm(s,{name:'Wage A',country:'JP',industry:'service',seedBase:2000000,size:.5}),b=initFirm(s,{name:'Wage B',country:'JP',industry:'service',seedBase:2000000,size:.5});
 syncWorldIdentities(s);
 const direct=structuredClone(s),grouped=structuredClone(s),e1=[],e2=[],idx=worldRepresentativePayroll(grouped);
 worldWithTechDiffusionIndex(direct,()=>laborAndPlant(direct,e1,'service'));
 worldWithTechDiffusionIndex(grouped,()=>laborAndPlant(grouped,e2,'service',idx));
 const journals=q=>[a.id,b.id].map(id=>company(id,q).journals.filter(j=>j.when===ym(q.year,q.month)&&j.text==='月次給与・製造労務原価'));
 const one=journals(direct),two=journals(grouped);
 return {paid:one.every(v=>v.length===1),journals:JSON.stringify(one)===JSON.stringify(two),
  ledgers:[a.id,b.id].every(id=>JSON.stringify(company(id,direct).ledger)===JSON.stringify(company(id,grouped).ledger)),
  entireState:JSON.stringify(direct)===JSON.stringify(grouped),events:JSON.stringify(e1)===JSON.stringify(e2),
  reused:idx.stats().hits>0};
}""")
        assert all(payroll_close.values()),payroll_close
        print("PASS representative payroll actual monthly wage journals and entire-state equivalence:",len(payroll_close),flush=True)
        manufacturing_close=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Representative actual manufacturing close',era:2020});
 const a=initFirm(s,{name:'Factory A',country:'JP',industry:'manufacturing',seedBase:2000000,size:.5}),b=initFirm(s,{name:'Factory B',country:'JP',industry:'manufacturing',seedBase:2000000,size:.5});
 syncWorldIdentities(s);
 const direct=structuredClone(s),grouped=structuredClone(s),e1=[],e2=[],idx=worldRepresentativePayroll(grouped);
 worldWithTechDiffusionIndex(direct,()=>laborAndPlant(direct,e1,'manufacturing'));
 worldWithTechDiffusionIndex(grouped,()=>laborAndPlant(grouped,e2,'manufacturing',idx));
 const journals=(q,id)=>company(id,q).journals.filter(j=>j.when===ym(q.year,q.month)&&(j.text==='設備減価償却'||j.text.startsWith('工場維持固定費：')));
 const actual=[a.id,b.id].every(id=>{const rows=journals(direct,id);return rows.some(j=>j.text==='設備減価償却')&&rows.some(j=>j.text.startsWith('工場維持固定費：'));});
 return {actual,journals:[a.id,b.id].every(id=>JSON.stringify(journals(direct,id))===JSON.stringify(journals(grouped,id))),
  entireState:JSON.stringify(direct)===JSON.stringify(grouped),events:JSON.stringify(e1)===JSON.stringify(e2),
  fixedReuse:idx.fixedCostStats().hits>0,depreciationReuse:idx.depreciationStats().hits>0};
}""")
        assert all(manufacturing_close.values()),manufacturing_close
        print("PASS representative manufacturing monthly fixed cost and depreciation journal state equivalence:",len(manufacturing_close),flush=True)
        full_representative_close=page.evaluate("""async()=>{
 const initial=newWorldGame({country:'JP',name:'Full monthly representative equivalence',era:2020});
 const renderBefore=render,saveBefore=saveAuto,stateBefore=S,viewBefore=VIEW_FIRM;
 const op=worldRepresentativeOperatingPlans,pay=worldRepresentativePayroll;
 const run=async direct=>{
  S=structuredClone(initial);VIEW_FIRM=S.playerId;render=()=>{};saveAuto=async()=>true;
  worldRepresentativeOperatingPlans=direct?(()=>null):op;
  worldRepresentativePayroll=direct?(()=>null):pay;
  await runMonth();
  if(LAST_MONTH_DIAGNOSTIC||S.monthCommitted!==initial.monthCommitted+1)throw Error('Representative month failed: '+JSON.stringify(LAST_MONTH_DIAGNOSTIC));
  return structuredClone(S);
 };
 try{
  const direct=await run(true),grouped=await run(false);
  return {state:JSON.stringify(direct)===JSON.stringify(grouped),accounts:!check(grouped).length,
   consolidation:!consolidate(grouped).errors.length,restored:!check(parsePayload(savePayload(grouped))).length};
 }finally{worldRepresentativeOperatingPlans=op;worldRepresentativePayroll=pay;S=stateBefore;VIEW_FIRM=viewBefore;render=renderBefore;saveAuto=saveBefore;}
}""")
        assert all(full_representative_close.values()),full_representative_close
        print("PASS full real month direct versus representative entire-state equivalence:",len(full_representative_close),flush=True)
        sector_development=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Sector development flows',era:2020}),code='JP';
 const f=s.firms.find(q=>q.country===code&&isActiveCorporateFirm(q)&&q.industry==='manufacturing');
 if(!f)throw Error('missing manufacturing firm');
 post(f,{cash:1000000},{capital:1000000},'検証資本','financing',s);
 // Shared positive sales keep the bounded factor below saturation so each signal can be tested.
 post(f,{cash:10000},{sales:10000},'検証売上','operating',s);
 const baseline=structuredClone(s);
 post(f,{ppe:1000},{cash:1000},'検証設備投資','investing',s);
 post(f,{rndExpense:200},{cash:200},'検証研究費','operating',s);
 post(f,{ppe:500},{cash:500},'合併後中古工場取得：fixture','investing',s);
 const current=worldSectorDevelopmentIndex(s,code,s.firms).get(f.industry);
 const grantTrial=structuredClone(s),gf=company(f.id,grantTrial);
 post(gf,{cash:300},{otherRevenue:300},'官民事業の竣工補助金 fixture','investing',grantTrial);
 post(gf,{cash:600},{capital:600},'官民事業の竣工補助金 wrong-account-fixture','financing',grantTrial);
 s.month++;baseline.month++;grantTrial.month++;
 const groups=new Map(),snap=JSON.stringify(s),actual=worldSectorDevelopmentIndex(s,code,s.firms,groups).get(f.industry),prior=worldSectorDevelopmentIndex(baseline,code,baseline.firms).get(f.industry);
 const g=worldSectorDevelopmentIndex(grantTrial,code,grantTrial.firms).get(f.industry);
 const a=worldIndependentSectorScores(baseline,code),b=worldIndependentSectorScores(s,code),c=worldIndependentSectorScores(grantTrial,code);
 const groupExact=['investment','research','grants','sales'].every(k=>actual[k]===[...groups.values()].filter(x=>x.industry===f.industry).reduce((n,x)=>n+x[k],0));
 return {current:current.investment===0&&current.research===0,
  investment:actual.investment-prior.investment===1000,research:actual.research-prior.research===200,
  grant:g.grants-actual.grants===300,grantScore:c[f.industry]>b[f.industry],groupExact,
  score:b[f.industry]>a[f.industry],others:V09_INDUSTRIES.filter(k=>k!==f.industry).every(k=>a[k]===b[k]&&b[k]===c[k]),readOnly:snap===JSON.stringify(s)};
}""")
        assert all(sector_development.values()),sector_development
        print("PASS actual prior sector development flows, used asset exclusion and entry feedback:",len(sector_development),flush=True)
        sector_profit=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Sector profit feedback',era:2020}),code='JP';
 const f=s.firms.find(q=>q.country===code&&isActiveCorporateFirm(q));
 f.monthly.sales=100000;f.monthly.profit=-100000;
 const low=worldIndustryAggregate(s,true),a=worldIndependentSectorScores(s,code,low);
 f.monthly.profit=100000;
 const high=worldIndustryAggregate(s,true),before=JSON.stringify(s),b=worldIndependentSectorScores(s,code,high);
 const sum=g=>g.small.profit+g.large.profit;
 return {profit:sum(high[code].groups[f.industry])-sum(low[code].groups[f.industry])===200000,
  sector:b[f.industry]>a[f.industry],others:V09_INDUSTRIES.filter(k=>k!==f.industry).every(k=>b[k]===a[k]),
  readOnly:before===JSON.stringify(s)};
}""")
        assert all(sector_profit.values()),sector_profit
        print("PASS realized sector profitability feedback and size-bucket conservation:",len(sector_profit),flush=True)
        aggregate = page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'Aggregate employment'});
 const before=JSON.stringify(s),rows=worldIndustryAggregate(s);
 const exact=Object.keys(s.world).every(code=>{
  const local=s.firms.filter(f=>f.country===code&&isActiveCorporateFirm(f));
  return rows[code].active===local.length&&rows[code].employment===local.reduce((n,f)=>n+worldLaborHeadcount(f),0)
   &&V09_INDUSTRIES.every(k=>Math.abs((rows[code].sectors[k]??0)-local.filter(f=>f.industry===k).reduce((n,f)=>n+Math.max(1,(f.plant?.capacity??0)/45),0))<1e-9);
 });
 const hierarchy=Object.values(rows).every(row=>Object.values(row.groups).reduce((n,g)=>n+g.small.count+g.large.count,0)===row.active&&Object.values(row.groups).reduce((n,g)=>n+g.small.employment+g.large.employment,0)===row.employment);
 const flows=Object.keys(s.world).every(code=>rows[code].sales===s.firms.filter(f=>f.country===code).reduce((n,f)=>n+(f.monthly?.units||0),0)&&rows[code].prod===s.firms.filter(f=>f.country===code).reduce((n,f)=>n+(f._produced||0),0));
 const journalGroups=new Map(),unchanged=before===JSON.stringify(s),inputs=worldMacroInputs(s,rows,journalGroups),employment=inputs.JP.employment===rows.JP.employment&&JSON.stringify(inputs)===JSON.stringify(worldMacroInputs(s));
 const groupedFlows=journalGroups.size>0&&[...journalGroups.values()].every(g=>['small','large'].includes(g.size)&&s.world[g.country])&&Object.keys(s.world).every(code=>['sales','investment','research','tax','grant'].every(k=>inputs[code][k]===[...journalGroups.values()].filter(g=>g.country===code).reduce((n,g)=>n+g[k],0)));
 const base=structuredClone(s);worldMacroApply(base,inputs);
 const stable=structuredClone(base),loss=structuredClone(base),hire=structuredClone(base);
 const lower=structuredClone(inputs),higher=structuredClone(inputs);
 lower.JP.employment=Math.floor(inputs.JP.employment*.8);higher.JP.employment=Math.ceil(inputs.JP.employment*1.2);
 worldMacroApply(stable,inputs);worldMacroApply(loss,lower);worldMacroApply(hire,higher);
 return {groupedFlows,exact,hierarchy,flows,unchanged,employment,stable:stable.world.JP.unemployment===base.world.JP.unemployment,
  loss:loss.world.JP.unemployment>stable.world.JP.unemployment,hire:hire.world.JP.unemployment<stable.world.JP.unemployment};
}""")
        assert all(aggregate.values()),aggregate
        print("PASS aggregated sector and employment feedback:",len(aggregate),flush=True)
        ai_investment=page.evaluate("""()=>{
 const s=newWorldGame({country:'JP',name:'AI investment preflight'}),f=s.firms.find(q=>!q.player&&q.country==='JP'&&['auto','manufacturing'].includes(q.industry)&&q.plants.some(p=>!p.construction));
 for(const q of s.firms)if(q!==f)q.lifecycle.growthStreak=0;
 s.competition.lastEntry=ym(s.year,s.month);f.auto=true;f.lifecycle.growthStreak=6;f.lifecycle.investmentMonth=-100;f.monthly.profit=10000;
 ensureCompetitionPolicy(f,s);f.competitive.annualCapexBudgetBase=100000000;f.competitive.reserveBase=0;
 post(f,{cash:1000000000},{capital:1000000000},'検証資本','financing',s);
 for(const p of f.plants)p.paused=true;syncPlant(f);
 const cash=acc(f,'cash'),ppe=acc(f,'ppe'),capacity=f.plants.reduce((n,p)=>n+p.capacity,0);
 competitorEvolution(s,[]);
 const paused=acc(f,'cash')===cash&&acc(f,'ppe')===ppe&&f.plants.reduce((n,p)=>n+p.capacity,0)===capacity;
 f.plants[0].paused=false;syncPlant(f);f.auto=false;competitorEvolution(s,[]);
 const manual=acc(f,'cash')===cash&&acc(f,'ppe')===ppe;
 f.auto=true;competitorEvolution(s,[]);
 const idle=acc(f,'cash')===cash&&acc(f,'ppe')===ppe;
 const p=f.plants[0],produced=Math.ceil(p.capacity*p.condition/100*.8);
 p.lastProduced=produced;p.lastUtilization=produced/p.capacity;
 f.plans=Object.fromEntries(f.models.filter(m=>m.status==='active').map((m,i)=>[m.id,i===0?produced:0]));
 f.monthly.units=produced;
 const cost=localFromBase(Math.round(120000*eraCostFactor(s.year)),f.country,s);
 f.monthly.bookedSales=cost*4;f.monthly.cogs=cost*2;f.monthly.profit=1;
 competitorEvolution(s,[]);
 const lowReturn=acc(f,'cash')===cash&&acc(f,'ppe')===ppe;
 f.monthly.profit=cost;
 const quote=worldIndependentPlantExpansionQuote(s,f,p,cost);
 f.monthly.units=0;competitorEvolution(s,[]);
 const unsold=acc(f,'cash')===cash&&acc(f,'ppe')===ppe;
 f.monthly.units=produced;
 competitorEvolution(s,[]);
 return {paused,manual,idle,lowReturn,unsold,payback:quote?.months>0&&quote.months<=60,active:acc(f,'cash')===cash-cost&&acc(f,'ppe')===ppe+cost&&f.plants.reduce((n,p)=>n+p.capacity,0)===capacity+8};
}""")
        assert all(ai_investment.values()),ai_investment
        print("PASS AI investment preflight:",len(ai_investment),flush=True)
        macro_inputs = page.evaluate("""()=>{
const s=newWorldGame({country:'JP',name:'Macro integration'}),f=company(s.playerId,s);
const before=worldMacroInputs(s),initial=structuredClone(s),q=worldPhase3ConsumerQuote(s,'MKT-14','PRD-C01');
post(f,{rndExpense:1000},{cash:1000},'検証用研究費','operating',s);
post(f,{ppe:2000},{cash:2000},'検証用設備投資','investing',s);
post(f,{taxExpense:300},{taxDue:300},'検証用税費用','operating',s);
const inputs=worldMacroInputs(s),baseInputs=worldMacroInputs(initial);
const a=structuredClone(initial),b=structuredClone(initial);
worldMacroApply(a,baseInputs);worldMacroApply(b,inputs);
const noShock=structuredClone(initial),surplus=structuredClone(initial),deficit=structuredClone(initial),inflow=structuredClone(initial),highRate=structuredClone(initial),highInflation=structuredClone(initial);
const positive=structuredClone(baseInputs),negative=structuredClone(baseInputs),capital=structuredClone(baseInputs);
positive.US.trade+=10000000;negative.US.trade-=10000000;capital.US.capital+=10000000;
highRate.world.US.rate+=.05;highInflation.world.US.inflation+=.05;
worldMacroApply(noShock,baseInputs);worldMacroApply(surplus,positive);worldMacroApply(deficit,negative);worldMacroApply(inflow,capital);worldMacroApply(highRate,baseInputs);worldMacroApply(highInflation,baseInputs);
worldMatchLedgerCurrencyRates(b);
const c=structuredClone(initial);c.world.JP.consumerPriceIndex=2;
const expensive=worldPhase3ConsumerQuote(c,'MKT-14','PRD-C01');
const g=structuredClone(initial);g.world.JP.industrial=1.5;
const bad=structuredClone(b);bad.world.JP.consumerPriceIndex=0;
let rejected=false;try{parsePayload(savePayload(bad))}catch(e){rejected=e.message.includes('消費物価指数')}
const restored=parsePayload(savePayload(b));
const neutral=structuredClone(initial),rich=structuredClone(initial),poor=structuredClone(initial);
for(const state of [neutral,rich,poor])state.world.JP.demand=100000;
const strong=structuredClone(baseInputs),weak=structuredClone(baseInputs);
strong.JP.investment+=1e12;strong.JP.research+=1e12;
weak.JP.trade-=1e12;weak.JP.tax+=1e12;
worldMacroApply(neutral,baseInputs);worldMacroApply(rich,strong);worldMacroApply(poor,weak);
const income=rich.world.JP.wealth>neutral.world.JP.wealth&&poor.world.JP.wealth<neutral.world.JP.wealth
 &&rich.world.JP.demand>neutral.world.JP.demand&&poor.world.JP.demand<neutral.world.JP.demand;
return {income,research:inputs.JP.research-before.JP.research===1000,investment:inputs.JP.investment-before.JP.investment===2000,tax:inputs.JP.tax-before.JP.tax===300,
industry:b.world.JP.industrial>a.world.JP.industrial,priceIndex:b.world.JP.consumerPriceIndex>1,priceDemand:expensive.nationalQuantity<q.nationalQuantity&&expensive.referencePrice>q.referencePrice,
industryDemand:worldPhase3ConsumerQuote(g,'MKT-14','PRD-C01').nationalQuantity>q.nationalQuantity,surplus:surplus.world.US.fx>noShock.world.US.fx,deficit:deficit.world.US.fx<noShock.world.US.fx,capital:inflow.world.US.fx>noShock.world.US.fx,rate:highRate.world.US.fx>noShock.world.US.fx,inflation:highInflation.world.US.fx<noShock.world.US.fx,
currency:WORLD_EURO_MEMBERS.every(code=>!b.world[code]||b.world[code].fx===b.world.FR.fx)&&(!b.world.SA||b.world.SA.fx===b.world.US.fx/3.75),restore:restored.world.JP.consumerPriceIndex===b.world.JP.consumerPriceIndex&&restored.world.JP.industrial===b.world.JP.industrial,rejected,legacy:!check(initial).length};
}""")
        assert all(macro_inputs.values()), macro_inputs
        print("PASS macro flow and price response:", len(macro_inputs), flush=True)
        result = page.evaluate("""async()=>{
          S=newWorldGame({era:1900,country:'JP',difficulty:'normal',history:'historical',name:'Phase9 replay'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';
          render=()=>{};saveAuto=async()=>true;
          const initial=savePayload(S),start=S.monthCommitted;
          const capture=()=>JSON.stringify({
            month:S.monthCommitted,rng:S.rng,firms:S.firms,world:S.world,
            expansion:S.worldExpansion,consolidated:S.consoHistory,equity:S.equityLinks
          });
          async function advance(){
            for(let i=0;i<12;i++){
              const before=S.monthCommitted;
              await runMonth();
              if(S.monthCommitted!==before+1||LAST_MONTH_DIAGNOSTIC||MONTH_DIAGNOSTIC_OPEN)
                throw Error('Month failed: '+JSON.stringify(LAST_MONTH_DIAGNOSTIC));
            }
            const c=consolidate(S);
            if(check(S).length||c.errors.length||!c.cf.reconciled||c.spot.checkDifference!==0)
              throw Error('Accounting invariant failed');
            if(S.monthCommitted!==start+12)throw Error('Wrong month count');
            return capture();
          }
          const a=await advance();
          S=parsePayload(initial);
          const b=await advance();
          const saved=parsePayload(savePayload(S));
          const frames=saved.worldExpansion.macroHistory.frames;
          const series=worldMacroSeries(saved,'JP',12);
          const invalid=structuredClone(saved);invalid.worldExpansion.macroHistory.frames[0].rows[0][5]=2;
          let tamper=false;try{parsePayload(savePayload(invalid));}catch(e){tamper=e.message.includes('マクロ統計');}
          const macro=frames.length===12&&frames.every((f,i)=>f.month===start+i+1)
            &&series.length===12&&series.at(-1).month===saved.monthCommitted
            &&series.at(-1).row[4]===Math.round(saved.world.JP.inflation*1000000)/1000000;
          return {replay:a===b,clean:check(saved).length===0,macro,tamper,
            marketCount:WORLD_MARKETS.length,productCount:WORLD_PRODUCTS.length,
            distinctProducts:new Set(WORLD_PRODUCTS.map(p=>p.id)).size,
            technologyCount:TECH_NODES.length,
            months:S.monthCommitted-start};
        }""")
        assert result == {"replay":True,"clean":True,"marketCount":40,"productCount":150,
                          "distinctProducts":150,"technologyCount":800,"months":12,"macro":True,"tamper":True},result
        fault_matrix = page.evaluate("""async()=>{
          S=newWorldGame({country:'JP',name:'Month atomicity matrix'});
          VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';render=()=>{};
          const initial=S,baseline=JSON.stringify(initial),month=initial.monthCommitted;
          const stages=[
            ['CHECK_BEFORE','check'],
            ['WORLD','refreshPartContracts'],
            ['SUPPLY_RISK','advanceSupplierRisks'],
            ['FACTORY_JOBS','advanceComponentLines'],
            ['AI_PREPARE','autoOperations'],
            ['PEOPLE','processHumanResources'],
            ['WORLD_INFRA_DEPRECIATION','worldDepreciateInfrastructure'],
            ['RESOURCE_PRODUCTION','worldFulfillLocalSupplyPlans'],
            ['DOMESTIC_WORLD_DELIVERIES','worldFinishStorageServices'],
            ['BANKING_SERVICE','worldReturnClosedBankDeposits'],
            ['NPC_PRODUCTION','produceNpcV033'],
            ['PROCUREMENT','procureNetwork'],
            ['NPC_SETTLEMENT','settleNpcMarketV033'],
            ['LEGACY_RECEIPTS','deliverInterplant'],
            ['MODULE_RECEIPTS','deliverModulesV21'],
            ['BOM_RECEIPTS','acceptPartOrders'],
            ['WORLD_GRID_DISPATCH','worldDispatchGrid'],
            ['WORLD_GRID_DISPATCH','worldFinishPassengerTrips'],
            ['WORLD_GRID_DISPATCH','worldFinishIndependentMedicalServices'],
            ['BOM_PARTS','produceBomParts'],
            ['LEGACY_PARTS','produceSupportParts'],
            ['MODULE_PRODUCTION','produceModulesV21'],
            ['AUTO_LOGISTICS','autoShipModulesV21'],
            ['BOM_DISPATCH','autoDispatchBomParts'],
            ['VEHICLE_PRODUCTION','produceWorldSupplemental'],
            ['WORLD_CONSTRUCTION','worldAdvanceConstructionContracts'],
            ['DOMESTIC_WORLD_ORDERS','worldPlanDomesticPurchases'],
            ['INTERNATIONAL_PAYMENTS','worldInternationalSettleCredit'],
            ['EXPORTS','deliverExports'],
            ['WARRANTIES','processWarrantyMonth'],
            ['SALES','settleRegionalSalesAgentsV035'],
            ['PROPERTY_SERVICES','worldSettlePropertyServices'],
            ['GROUP_ADMIN','chargeGroupAdministration'],
            ['MA','processMAMonth'],
            ['EQUITY','aiCapitalIssuance'],
            ['FINANCE','settlePartClaims'],
            ['GROUP_MERGER','processGroupMergers'],
            ['AI_EVOLUTION','proposeAIComponentLines'],
            ['MARKET_STATS','worldRecordMacroHistory'],
            ['CLOSE','nextMonthDate'],
            ['CHECK_AFTER','check'],
            ['CONSOLIDATION','consolidate'],
          ];
          let saves=0;
          saveAuto=async()=>{saves++;return false};
          const failures=[];
          for(const [stage,fn] of stages){
            const operation=window[fn];
            if(typeof operation!=='function')throw Error('Missing month operation '+fn);
            let fired=false;
            window[fn]=function(...args){
              const result=operation.apply(this,args),trial=args[0];
              // A few helpers also run in other stages or in the diagnostic.
              const atCommitMonth=stage==='CHECK_AFTER'||stage==='CONSOLIDATION';
              if(!fired&&trial!==initial&&(!atCommitMonth||trial?.monthCommitted===month+1)){
                fired=true;
                throw Error('Injected month failure: '+stage);
              }
              return result;
            };
            try{await runMonth()}finally{window[fn]=operation}
            if(!fired||S!==initial||JSON.stringify(S)!==baseline||saves!==0||MONTH_RUNNING
              ||LAST_MONTH_DIAGNOSTIC?.stage!==stage||LAST_MONTH_DIAGNOSTIC.committed
              ||!LAST_MONTH_DIAGNOSTIC.message.includes('Injected month failure'))
              failures.push({stage,fired,actual:LAST_MONTH_DIAGNOSTIC?.stage,detail:LAST_MONTH_DIAGNOSTIC?.message});
          }
          await runMonth();
          const saved=parsePayload(savePayload(S));
          const storageFailure=LAST_MONTH_DIAGNOSTIC?.stage==='AUTOSAVE'&&LAST_MONTH_DIAGNOSTIC.committed
            &&saves===1&&S.monthCommitted===month+1&&saved.history.length===initial.history.length+1
            &&saved.worldExpansion.macroHistory.frames.length===1&&!check(saved).length
            &&!consolidate(saved).errors.length&&consolidate(saved).cf.reconciled;
          return {count:stages.length,failures,storageFailure};
        }""")
        assert fault_matrix == {"count": 42, "failures": [], "storageFailure": True}, fault_matrix
        print("PASS monthly rollback: 42 precommit faults and one committed month after autosave failure")
        assert not errors and not external,(errors,external)
        browser.close()
    print("PASS Phase 9 offline world replay, catalog and accounting")


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--require-accepted",action="store_true")
    args=parser.parse_args()
    audit_matrix(args.require_accepted)
    test_replay()
