"""Phase 1 world catalog, history, offline start, and versioned save regression."""
import json
import os
import shutil
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_and_history(page):
    catalog = json.loads(page.locator("#world-market-catalog").text_content())
    assert len(catalog) == 40
    assert len({market["id"] for market in catalog}) == 40
    assert Counter(market["region"] for market in catalog) == {
        "欧州": 13, "アジア太平洋": 12, "米州": 7, "アフリカ": 5, "中東": 3
    }
    assert sorted(tuple(market["id"] for market in catalog
                        if len(market["territories"]) > 1)) == [
        "MKT-01", "MKT-05", "MKT-08", "MKT-13"
    ]
    products = json.loads(page.locator("#world-product-catalog").text_content())
    assert len(products) == len({p["id"] for p in products}) == 150
    assert Counter(p["category"] for p in products) == {
        "resource": 30, "material": 45, "equipment": 30, "consumer": 30, "service": 15
    }
    composite_territories = {
        market["id"]: {t["name"] for t in market["territories"]}
        for market in catalog if len(market["territories"]) > 1
    }
    assert composite_territories == {
        "MKT-01": {"イギリス", "アイルランド"},
        "MKT-05": {"スペイン", "ポルトガル"},
        "MKT-08": {"オランダ", "ベルギー", "ルクセンブルク"},
        "MKT-13": {"旧ユーゴスラヴィア地域", "アルバニア", "ギリシャ"},
    }
    cities = [city["id"] for market in catalog for city in market["cities"]]
    assert len(cities) == len(set(cities)) == 155
    for market in catalog:
        assert 3 <= len(market["cities"]) <= 5
        assert {city["territoryId"] for city in market["cities"]} <= {
            territory["id"] for territory in market["territories"]
        }

    result = page.evaluate("""() => {
      const trial = structuredClone(S);
      const identityBefore = JSON.stringify([
        trial.firms.map(f=>[f.id,f.owners,f.loans]),trial.worldExpansion.companies,trial.worldExpansion.facilities
      ]);
      trial.year=1905; trial.month=10; applyWorldHistory(trial);
      const closed=trial.worldExpansion.openMarkets['MKT-11']===null;
      trial.month=11; applyWorldHistory(trial); applyWorldHistory(trial);
      const opened=trial.worldExpansion.openMarkets['MKT-11']===ym(1905,11);
      trial.year=1923; trial.month=1; applyWorldHistory(trial);
      syncWorldIdentities(trial); validateWorldExpansion(trial);
      return {
        closed,opened,
        eventsComplete:trial.worldExpansion.appliedEvents.length===
          worldHistoryThrough(ym(1923,1),trial.worldExpansion.marketRegistryVersion).length
          &&new Set(trial.worldExpansion.appliedEvents.map(e=>e.id)).size===
            trial.worldExpansion.appliedEvents.length,
        oldTerritory:trial.worldExpansion.territoryJurisdictions['TER-01-01'],
        newTerritory:trial.worldExpansion.territoryJurisdictions['TER-01-02'],
        unchanged:identityBefore===JSON.stringify([
          trial.firms.map(f=>[f.id,f.owners,f.loans]),trial.worldExpansion.companies,trial.worldExpansion.facilities
        ]),
        stillForty:Object.keys(trial.worldExpansion.openMarkets).length===40
      };
    }""")
    assert result == {
        "closed": True, "opened": True, "eventsComplete": True, "oldTerritory": "JUR-UK",
        "newTerritory": "JUR-IE", "unchanged": True, "stillForty": True,
    }


def test_market_opening(page):
    result = page.evaluate("""async () => {
      const original=S,persist=saveAuto,view=VIEW_FIRM,country=VIEW_COUNTRY,oldPage=PAGE;
      try {
        S=structuredClone(original);
        S.year=1905; S.month=10; S.monthCommitted=ym(1905,10)-1;
        saveAuto=async()=>true;
        await runMonth();
        if(S.month!==11||!S.world.NO)return {failure:LAST_MONTH_DIAGNOSTIC};
        const seller=company(S.playerId,S);
        const contract=exportChannel(seller,'NO',S);
        PAGE='worldMap';render();
        const hasLink=!!document.querySelector('[data-market-id="MKT-11"] [data-mk-region="NO"]');
        PAGE='corporateSubsidiaries';render();
        document.querySelector('#subName').value='ノルウェー試験子会社';
        document.querySelector('#subCountry').value='NO';
        document.querySelector('#subIndustry').value='manufacturing';
        document.querySelector('#subCapital').value='750000';
        createSub();
        const child=S.firms.find(f=>f.name==='ノルウェー試験子会社');
        await runMonth();
        const replay=parsePayload(savePayload(S));
        const registration=replay.worldExpansion.companies[child?.id];
        return {
           opened:S.month===12 && S.worldExpansion.openMarkets['MKT-11']===ym(1905,11),
           historyCatchup:replay.worldExpansion.macroHistory.frames.find(f=>f.month===ym(1905,10))?.rows.some(r=>r[0]==='AU')===true&&replay.worldExpansion.macroHistory.frames.find(f=>f.month===ym(1905,10))?.rows.some(r=>r[0]==='PH')===true&&replay.worldExpansion.macroHistory.frames.find(f=>f.month===ym(1905,10))?.rows.some(r=>r[0]==='NO')===false,
           market:S.world.NO.demand>0,
           resourcePool:npcMarketV033(S,'NO','steel').producedTotal>0,
           subsidiary:child?.country==='NO'&&registration?.jurisdictionId==='JUR-NO'&&
             registration?.currencyId==='CUR-NOK',
           contract:contract.capacity>0,
           events:S.worldExpansion.appliedEvents.filter(e=>e.id==='HIST-NO-1905').length===1,
           restored:replay.world.NO.demand===S.world.NO.demand,
           hasLink, clean:check(S).length===0 && consolidate(S).errors.length===0
        };
      } finally {
        S=original;saveAuto=persist;VIEW_FIRM=view;VIEW_COUNTRY=country;PAGE=oldPage;
        LAST_MONTH_DIAGNOSTIC=null;MONTH_DIAGNOSTIC_OPEN=false;render();
      }
    }""")
    assert all(value is True for value in result.values()), result


def test_saves(page):
    result = page.evaluate("""async () => {
      const state = savePayload(S);
      const payload = JSON.parse(state);
      const restored = parsePayload(state);
      payload.version=1;
      let rejectsOld=false, rejectsBad=false;
      try {parsePayload(JSON.stringify(payload))}catch {rejectsOld=true}
      const inner=JSON.parse(payload.payload);
      const first=Object.values(inner.worldExpansion.facilities)[0];
      first.ownerCompanyId='unknown';
      payload.payload=JSON.stringify(inner);payload.checksum=hash(payload.payload);payload.version=SAVE_FORMAT_VERSION;
      try {parsePayload(JSON.stringify(payload))}catch {rejectsBad=true}
      const persist=saveAuto; saveAuto=async()=>true;
      try {
        await runMonth();
        const firstResult={month:S.monthCommitted,rng:S.rng,firms:S.firms,ledger:S.consoHistory};
        S=parsePayload(state);
        await runMonth();
        const secondResult={month:S.monthCommitted,rng:S.rng,firms:S.firms,ledger:S.consoHistory};
        const difference=(a,b,path)=>{
          if(typeof a!==typeof b||a===null||b===null||typeof a!=='object')
            return Object.is(a,b)?null:{path,a,b};
          if(Array.isArray(a)!==Array.isArray(b))return {path,a,b};
          for(const key of new Set([...Object.keys(a),...Object.keys(b)])){
            const result=difference(a[key],b[key],path+'.'+key);
            if(result)return result;
          }
          return null;
        };
        const detail=difference(firstResult,secondResult,'result');
        const finite=firstResult.firms.every(f=>f.step4OrgV1.scaleHistory
          .every(snapshot=>Number.isFinite(snapshot.complexityPoints)));
        const replay=!detail;
        return {rejectsOld,rejectsBad,replay,detail,finite,advanced:S.month===2,roundTrip:restored.worldExpansion.catalogVersion===1};
      } finally {saveAuto=persist}
    }""")
    assert result["detail"] is None, result
    result.pop("detail")
    assert all(result.values()), result

    assert page.evaluate("""async () => {
      const before=S, advance=applyWorldHistory;
      applyWorldHistory=trial=>{
        trial.worldExpansion.openMarkets['MKT-01']=null;
        throw Error('検証用の月次障害');
      };
      try {
        await runMonth();
        return S===before && S.worldExpansion.openMarkets['MKT-01']!==null &&
          LAST_MONTH_DIAGNOSTIC?.message.includes('月次障害');
      } finally {applyWorldHistory=advance}
    }""")

    assert page.evaluate("saveAuto()") is True
    page.evaluate("runMonth()")
    assert page.evaluate("S.month") == 3
    page.evaluate("""async () => {
      const active = await idbRead('meta','active');
      const row = await idbRead('snapshots','auto:'+active.slot);
      await idbWrite('snapshots',{...row,serialized:'broken'});
      writeSafetySnapshotV037=()=>false;
      localStorage.removeItem(EMERGENCY_KEY);
    }""")
    page.reload(wait_until="domcontentloaded")
    page.wait_for_function("STORAGE_READY && S !== null")
    assert page.evaluate("S.month") == 2
    assert page.evaluate("check(S)") == []


def test_explicit_legacy_import(browser, origin):
    """Read a real old-version synthetic JSON via the file picker, never auto-upgrade old storage."""
    fixture = ROOT / "tests/fixtures/step1_legacy_v1_main_61ac0f6.json"
    original = fixture.read_bytes()
    envelope = json.loads(original)
    before = json.loads(envelope["payload"])
    assert envelope["version"] == 1 and "worldExpansion" not in before
    expected_id = next(f for f in before["firms"] if f["id"] == before["playerId"])["distribution"]["salesCorporations"]["US"]
    with browser.new_context() as context:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("dialog", lambda dialog: dialog.accept())
        page.goto(origin + "/index.html")
        page.wait_for_function("STORAGE_READY && IDB && S === null")
        # Generic parsing remains strict: v1 world and auto-recovery cannot silently migrate.
        checks = page.evaluate("""raw => {
          let strict=false, checksum=false, world=false;
          try{parsePayload(raw)}catch(e){strict=true}
          const corrupt=JSON.parse(raw);corrupt.checksum='invalid';
          try{normalizeExplicitImport(JSON.stringify(corrupt))}catch(e){checksum=e.message.includes('チェックサム')}
          const forged=JSON.parse(savePayload(newWorldGame({country:'JP',name:'world v1 rejection'})));
          forged.version=1;
          try{normalizeExplicitImport(JSON.stringify(forged))}catch(e){world=e.message.includes('移行対象外')}
          const normalized=JSON.parse(normalizeExplicitImport(raw)),old=JSON.parse(raw);
          return {strict,checksum,world,unchanged:normalized.payload===old.payload&&normalized.checksum===old.checksum};
        }""", original.decode("utf-8"))
        assert all(checks.values()), checks
        page.locator("#importFile").set_input_files(str(fixture))
        page.wait_for_function("S !== null && !SAVE_BUSY && OPERATION_SAVE_TIMER_V037 === null")
        actual = page.evaluate("""async () => {
          const p=company(S.playerId,S),meta=await idbRead('meta','active');
          const rec=meta&&await idbRead('snapshots','auto:'+meta.slot);
          return {id:p.distribution.contracts.US.dealerId,year:S.year,month:S.month,
            firms:S.firms.map(f=>({id:f.id,ledger:f.ledger,journals:f.journals,stock:f.stock,owners:f.owners})),
            clean:!check(S).length&&!consolidate(S).errors.length,legacy:!S.worldExpansion,
            version:rec&&JSON.parse(rec.serialized).version};
        }""")
        assert actual["clean"] and actual["legacy"] and actual["version"] == 2, actual
        assert actual["id"] == expected_id and (actual["year"], actual["month"]) == (before["year"], before["month"])
        assert actual["firms"] == [{k:f[k] for k in ("id","ledger","journals","stock","owners")} for f in before["firms"]]
        # Force recovery from the new committed IndexedDB generation, not localStorage.
        page.evaluate("() => {S=null;localStorage.clear()}")
        page.reload()
        page.wait_for_function("STORAGE_READY && IDB && S !== null")
        assert page.evaluate("""id => company(S.playerId,S).distribution.contracts.US.dealerId===id
            && !check(S).length&&!consolidate(S).errors.length""", expected_id)
        page.evaluate("runMonth()")
        assert page.evaluate("""m => S.monthCommitted===m && !LAST_MONTH_DIAGNOSTIC
            && !check(S).length&&!consolidate(S).errors.length""", before["year"]*12+before["month"]-1)
        assert not errors, errors
    assert fixture.read_bytes() == original
    print("PASS explicit legacy v1 JSON import, unchanged books and original file, v2 IndexedDB cold reload and real monthly close")


def test_world_manual_restart(browser, origin):
    """Use the actual plan, market, IDB and close controls after a production stop."""
    with browser.new_context() as context:
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(origin + "/index.html")
        page.wait_for_function("STORAGE_READY")
        page.evaluate("""() => {
          S=newWorldGame({era:1900,country:'UK',name:'Manual production restart'});
          VIEW_FIRM=S.playerId;PAGE='product';PRODUCT_VIEW='production';render();
        }""")
        plan = page.locator('[id^="plan_"]').first
        apply = page.locator('[data-action="setPlan"]')
        plan.fill("0")
        apply.click()
        assert page.evaluate("Object.values(current().plans).every(q=>q===0)")
        # Hold a real operation save at its first IndexedDB write. Starting a
        # close twice must publish the newer generation exactly once.
        overlapping = page.evaluate("""async()=>{
          const write=idbWrite,month=S.monthCommitted;
          let release,started;
          const gate=new Promise(resolve=>{release=resolve}),begin=new Promise(resolve=>{started=resolve});
          try{
            idbWrite=async(...args)=>{started();await gate;return write(...args)};
            if(pendingSnapshotWrite)await pendingSnapshotWrite;
            const prior=saveAuto();await begin;
            const closing=runMonth(),duplicate=runMonth();
            const queued=MONTH_RUNNING&&SAVE_BUSY&&S.monthCommitted===month;
            release();
            await Promise.all([prior,closing,duplicate]);
            const meta=await idbRead('meta','active');
            const latest=parsePayload((await idbRead('snapshots','auto:'+meta.slot)).serialized);
            return [queued,!LAST_MONTH_DIAGNOSTIC,!SAVE_BUSY&&!MONTH_RUNNING,
                    S.monthCommitted===month+1,latest.monthCommitted===S.monthCommitted];
          }finally{release();idbWrite=write}
        }""")
        assert overlapping == [True] * 5, overlapping
        reminder=page.locator("[data-production-reminder]")
        assert "0台" in reminder.inner_text()
        reminder.get_by_role("button",name="生産計画を確認").click()
        plan.fill("12")
        apply.click()
        page.get_by_role("button", name="反映済み計画の資材を発注").click()
        form=page.locator("form[data-manual-supply]")
        submit=form.locator('[type="submit"]')
        # The finite market is sold out after the opening close. An active
        # plan must not grant stock or order anything while supply recovers.
        assert submit.is_disabled()
        for _ in range(3):
            page.evaluate("runMonth()")
            assert page.evaluate("""()=>!LAST_MONTH_DIAGNOSTIC&&current()._produced===0&&
               SUPPLY_TYPES.every(t=>current().supply.lastAttempt[t].ordered===0)""")
        page.locator('[data-production-reminder] [data-page="supply"]').click()
        assert submit.is_enabled(), (form.inner_text(),page.evaluate("current().plans"), errors)
        checks=page.evaluate("""()=>{
          const f=current(),q=worldManualSupplyQuote(S,f),quantities=worldSupplyQuantities(document.querySelector('[data-manual-supply]'));
          const {lines,total}=worldManualSupplyTotal(S,f,q,quantities),first=lines[0].type,last=lines.at(-1).type;
          const before=JSON.stringify(S),month=q.month;
          const refused=(s,quote,amounts)=>{
            const snapshot=JSON.stringify(s);
            try{worldSubmitManualSupply(s,quote,amounts);return false;}catch{return snapshot===JSON.stringify(s);}
          };
          const pending=structuredClone(S),buyer=company(f.id,pending);
          buyer.supply.inbound.push({type:first,qty:1,due:month},{type:first,qty:3,due:month+5});
          const eta=worldManualSupplyQuote(pending,buyer).rows.find(r=>r.type===first);
          const reserved=structuredClone(S);reserved.worldExpansion.maReservations=[{buyerId:f.id,amountLocal:q.cash-total+1}];
          const stale=structuredClone(S);stale.npcSupplyV033.markets[f.country][last].stock--;
          const broken=structuredClone(S);company(f.id,broken).stock[last].v=Number.MAX_SAFE_INTEGER;
          const delayed=structuredClone(S);delayed.supplyRisk.active[npcIdV033(f.country,first)]={delay:1};
          // SPEC-096: the production forecast is a suggestion, not an order cap.
          // Reuse real available market stock; do not create any stock or cash.
          const prebuy=structuredClone(S),prep=company(f.id,prebuy);
          for(const key of Object.keys(prep.plans))prep.plans[key]=0;
          const prequote=worldManualSupplyQuote(prebuy,prep);
          const row=prequote.rows.find(r=>r.available>=1&&r.short===0&&r.target===0&&
            localFromBase(r.price,prep.country,prebuy)<=prequote.cash);
          if(!row)throw Error('No real stock available for advance manual procurement fixture');
          const zero=Object.fromEntries(SUPPLY_TYPES.map(t=>[t,0]));
          const advance={...zero,[row.type]:1},priorPrep=JSON.stringify(prebuy);
          const bought=worldSubmitManualSupply(prebuy,prequote,advance),afterPrep=company(prep.id,bought);
          const cost=localFromBase(row.price,prep.country,prebuy);
          const advancePurchase=priorPrep===JSON.stringify(prebuy)&&afterPrep.stock[row.type].q===prep.stock[row.type].q+1&&
            afterPrep.stock[row.type].v===prep.stock[row.type].v+cost&&acc(prep,'cash')-acc(afterPrep,'cash')===cost&&
            bought.npcSupplyV033.markets[prep.country][row.type].stock===row.available-1&&!check(bought).length;
          const marketCap=refused(prebuy,prequote,{...zero,[row.type]:Math.floor(row.available)+1});
          const formLimits=q.rows.every(r=>Number(document.querySelector('[data-manual-supply]').elements.namedItem(r.type).max)===Math.floor(r.available));
          const oldForm=worldSubmitManualSupply(S,q,quantities);
          window.expected={lines,total,cash:acc(f,'cash'),stock:structuredClone(f.stock),market:structuredClone(S.npcSupplyV033.markets[f.country])};
          window.original=before;
          return {advancePurchase,marketCap,formLimits,multiple:lines.length>=2,readOnly:before===JSON.stringify(S),eta:eta.arriving===1&&eta.short===quantities[first]-1,
            invalid:refused(S,q,{...quantities,[last]:-1})&&refused(S,q,{...quantities,[last]:1.5}),
            cash:refused(reserved,worldManualSupplyQuote(reserved,company(f.id,reserved)),quantities),
            stale:refused(stale,q,quantities),atomic:refused(broken,q,quantities),duplicate:refused(oldForm,q,quantities),
            delay:worldManualSupplyQuote(delayed,company(f.id,delayed)).rows.find(r=>r.type===first).available===0};
        }""")
        assert all(checks.values()),checks
        page.once("dialog", lambda dialog: dialog.dismiss())
        submit.click()
        assert page.evaluate("JSON.stringify(S)===window.original")
        page.once("dialog", lambda dialog: dialog.accept())
        submit.click()
        snapshot=page.evaluate("""()=>{
          const f=current(),v=window.expected;
          if(!v.lines.every(x=>f.stock[x.type].q===v.stock[x.type].q+x.qty&&f.stock[x.type].v===v.stock[x.type].v+x.amount
           &&S.npcSupplyV033.markets[f.country][x.type].stock===v.market[x.type].stock-x.qty)
           ||v.cash-acc(f,'cash')!==v.total||check(S).length)throw Error('Purchase settlement');
          return [acc(f,'cash'),f.supply.history.length,S.monthCommitted];
        }""")
        assert submit.is_disabled()
        page.wait_for_function("OPERATION_SAVE_TIMER_V037===null&&!SAVE_BUSY")
        page.add_init_script("localStorage.removeItem('conglomerate.emergency.latest')")
        page.reload()
        page.wait_for_function("STORAGE_READY")
        assert page.evaluate("[acc(current(),'cash'),current().supply.history.length,S.monthCommitted]")==snapshot
        page.evaluate("runMonth()")
        result=page.evaluate("""()=>{
          const f=current(),r=S.lastReport,c=consolidate(S);
          const ledger=f.journals.filter(j=>j.when===S.monthCommitted&&j.kind==='operating');
          const sum=(side,key)=>ledger.flatMap(j=>j[side]).reduce((v,[a,n])=>v+(a===key?n:0),0);
          const actual=sum('dr','cogs')-sum('cr','cogs');
          return {produced:r.produced,units:r.units,cogs:r.cogs,actual,spent:r.spent===sum('cr','cash'),
            booked:r.bookedSales===sum('cr','sales')&&r.bookedSales>0,
            manual:SUPPLY_TYPES.every(t=>f.supply.lastAttempt[t].ordered===0),
            clean:!LAST_MONTH_DIAGNOSTIC&&!check(S).length&&!c.errors.length&&c.cf.reconciled};
        }""")
        assert result['produced']==12 and result['units']>0 and result['cogs']==result['actual']>0,result
        assert all(result.values()) and not errors,(result,errors)
        assert "売上原価" in page.locator("#content").inner_text()
        print("PASS SPEC-096 UI stop, resume, advance procurement, market cap, ETA, atomic manual orders, cash, IDB, COGS and sales",result,flush=True)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=ROOT))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=os.getenv("CHROMIUM_EXECUTABLE") or shutil.which("chromium") or None,
                args=["--no-sandbox"]
            )
            test_world_manual_restart(browser, f"http://127.0.0.1:{server.server_port}")
            test_explicit_legacy_import(browser, f"http://127.0.0.1:{server.server_port}")
            with browser.new_context() as context:
                page = context.new_page()
                errors, external = [], []
                page.on("pageerror", lambda error: errors.append(str(error)))
                origin = f"http://127.0.0.1:{server.server_port}"
                def route_request(route):
                    if not route.request.url.startswith(origin + "/"):
                        external.append(route.request.url)
                        route.abort()
                    else:
                        route.continue_()
                context.route("**/*", route_request)
                page.goto(origin + "/index.html")
                page.wait_for_function("STORAGE_READY")
                assert page.locator('input[name="era"]').evaluate_all("inputs=>inputs.map(input=>input.value)") == ["1900", "2020"]
                assert page.locator('input[name="era"][value="1900"]').is_checked()
                for _ in range(4):
                    assert page.locator('[name="difficulty"]').count() == 0
                    page.get_by_role("button", name="次へ").or_(
                        page.get_by_role("button", name="この条件で創業する")
                    ).click()
                page.wait_for_function("!SAVE_BUSY && S !== null")
                assert page.evaluate("""() => S.startYear===1900 && S.month===1 &&
                    S.config.difficulty==='normal' && check(S).length===0 && TECH_NODES.length===800""")
                difficulty = page.evaluate("""() => {
                  const capital = state => acc(company(state.playerId,state),'capital');
                  const unchanged = ['easy','hard'].every(difficulty => {
                    const game = newWorldGame({...S.config,difficulty});
                    return game.config.difficulty==='normal' && capital(game)===capital(S);
                  });
                  const forged=structuredClone(S);
                  forged.config.difficulty='easy';
                  let rejected=false;
                  try {parsePayload(savePayload(forged));}
                  catch (error) {rejected=error.message.includes('難易度設定');}
                  const legacy=newGame({era:1900,country:'JP',difficulty:'easy',history:'historical',name:'Legacy'});
                  return {unchanged,rejected,legacy:parsePayload(savePayload(legacy)).config.difficulty==='easy'};
                }""")
                assert all(difficulty.values()), difficulty
                gdp = page.evaluate("""() => {
                  const rows=Object.values(WORLD_REFERENCE_GDP);
                  return {countries:rows.length,initial:rows.filter(row=>row[0]!==null).length,
                    observations:rows.reduce((n,row)=>n+row.filter(value=>value!==null).length,0),
                    japan:worldReferenceGdp('JP',1900),usModern:worldReferenceGdp('US',2020),
                    missing:worldReferenceGdp('IE',1900),after:worldReferenceGdp('JP',2023)};
                }""")
                assert gdp == {"countries":46,"initial":31,"observations":4880,"japan":93642,
                               "usModern":18027360,"missing":None,"after":None}, gdp
                page.evaluate("()=>{PAGE='worldPolicy';render()}")
                page.locator("summary").filter(has_text="従来の世界マクロ分析を開く").click()
                assert page.locator('[data-gdp-country="JP"]').inner_text() == "93,642"
                assert page.get_by_role("link", name="Maddison Project Database 2023（CC BY 4.0）").is_visible()
                test_catalog_and_history(page)
                test_market_opening(page)
                page.evaluate("() => { PAGE='worldMap'; render(); }")
                assert page.locator("[data-market-id]").count() == 40
                market = page.locator('details[data-market-id="MKT-01"]')
                heading = market.locator(":scope > summary")
                assert market.count() == heading.count() == 1
                assert page.locator("[data-market-preview]").count() == 40
                assert page.locator("[data-market-preview] [data-catalog-product]").count() == 0
                original_viewport = page.viewport_size
                page.set_viewport_size({"width":390,"height":844})
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                for selector in ("[data-world-map-city-select]", "[data-world-map-site-select]"):
                    assert page.locator(selector).evaluate("e=>e.getBoundingClientRect().right<=innerWidth")
                page.set_viewport_size(original_viewport)
                heading.click()
                assert market.get_by_text("ダブリン", exact=True).is_visible()
                # Nested catalog expansion must not compete with the market heading.
                catalog = market.locator("details").filter(has=page.locator("[data-full-catalog-market]"))
                assert catalog.count() == 1
                catalog.locator(":scope > summary").click()
                rows = catalog.locator("[data-catalog-product]")
                ids = rows.evaluate_all("rows=>rows.map(row=>row.dataset.catalogProduct)")
                assert len(ids) == len(set(ids)) == 150
                assert rows.first.is_visible() and rows.last.is_visible()
                assert market.evaluate("(element)=>element.open")
                heading.click()
                page.wait_for_function("!document.querySelector('[data-market-preview] [data-catalog-product]')")
                heading.click()
                market.locator("[data-catalog-product]").first.wait_for(state="attached")
                assert market.locator("[data-catalog-product]").evaluate_all("rs=>rs.map(r=>r.dataset.catalogProduct)") == ids
                print("PASS 390px map, 40 deferred markets, 150 product IDs on open and reopen",flush=True)
                test_saves(page)
                context.set_offline(True)
                page.evaluate("runMonth()")
                assert page.evaluate("S.month") == 3
                coverage = page.evaluate("""async () => {
                  S=newWorldGame({country:'JP',era:2020,name:'Offline market coverage'});
                  VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='worldMap';render();
                  const before=JSON.stringify(S),seen=new Set(),marketIds=new Set();
                  const toggle=(element,open)=>new Promise(resolve=>{
                    element.addEventListener('toggle',resolve,{once:true});element.open=open;
                  });
                  const expected=WORLD_PRODUCTS.map(p=>p.id).sort().join('|');
                  for(const market of document.querySelectorAll('details[data-market-id]')){
                    await toggle(market,true);
                    const reports=market.querySelectorAll('[data-phase3-country]');
                    if(!reports.length)throw Error('Missing market '+market.dataset.marketId);
                    marketIds.add(market.dataset.marketId);
                    for(const report of reports){
                      const ids=[...report.querySelectorAll('[data-catalog-product]')].map(e=>e.dataset.catalogProduct);
                      if(ids.sort().join('|')!==expected)throw Error('Incomplete product list '+report.dataset.phase3Country);
                      seen.add(report.dataset.phase3Country);
                    }
                    await toggle(market,false);
                    if(market.querySelector('[data-catalog-product]'))throw Error('Retained closed rows');
                  }
                  return [marketIds.size,seen.size,JSON.stringify(S)===before];
                }""")
                assert coverage == [40,46,True], coverage
                print("PASS offline expansion of 40 markets, 46 jurisdictions x 150 products, state unchanged",flush=True)
                assert not errors and not external, (errors, external)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    print("PASS world foundation: 40 markets, 155 cities, 1900, 800 technologies, events, v2 replay and recovery, offline")


if __name__ == "__main__":
    main()
