"""STEP 1 measurement only: pinned public source, real Chromium and IndexedDB.
No patches to production HTML; no private save data. No performance gate is approved here.
Run: python docs/release_step1_perf_probe.py <directory with main.html and candidate.html>
"""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread, Event
from time import perf_counter
import json, math, os, platform, statistics, sys
import psutil
from playwright.sync_api import sync_playwright

ROOT=Path(sys.argv[1]).resolve()
MONTHS=120
def stat(values):
    ordered=sorted(values)
    return {"n":len(values),"median_ms":round(statistics.median(ordered),2),
            "p95_ms":round(ordered[math.ceil(len(ordered)*.95)-1],2),"max_ms":round(ordered[-1],2)}
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def sample_rss(stop,measure):
    while not stop.is_set():
        try:
            procs=psutil.Process().children(recursive=True)
            size=sum(p.memory_info().rss for p in procs if any(x in p.name().lower() for x in ("chromium","chrome","headless_shell")))
            measure[0]=max(measure[0],size)
        except (psutil.Error,OSError): pass
        stop.wait(.25)
def run_case(browser,base,file,era,world):
    ctx=browser.new_context(viewport={"width":1440,"height":900})
    ctx.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
    page=ctx.new_page();page.set_default_timeout(120000);errors=[]
    page.on("pageerror",lambda error:errors.append(str(error)))
    stop=Event();rss=[0];worker=Thread(target=sample_rss,args=(stop,rss),daemon=True);worker.start()
    try:
        page.goto(base+file,wait_until="domcontentloaded")
        page.wait_for_function("STORAGE_READY")
        page.evaluate("""async ([era,world])=>{
          const c={era,country:'JP',difficulty:'normal',history:'historical',name:'STEP1 benchmark'};
          S=world?newWorldGame(c):newGame(c);VIEW_FIRM=S.playerId;VIEW_COUNTRY='JP';PAGE='dashboard';render();
          if(!await saveAuto())throw Error('initial save failed');
          if(SAVE_INDEX.backend!=='IndexedDB')throw Error('not IndexedDB');
        }""",[era,world])
        initial=page.evaluate("S.monthCommitted")
        cdp=ctx.new_cdp_session(page)
        heap=[cdp.send("Runtime.getHeapUsage")["usedSize"]]
        # Actual initial map render; timing spans render and two animation frames.
        map_times=[]
        for _ in range(5):
            map_times.append(page.evaluate("""async()=>{PAGE='dashboard';render();const t=performance.now();PAGE='worldMap';render();
              await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));return performance.now()-t}"""))
        # Use the actual month button and confirmation; preserve UI and real save I/O.
        monthly=[];save_sizes={};wall=perf_counter()
        for i in range(1,MONTHS+1):
            t=perf_counter()
            page.locator("#nextMonthBtn").click()
            page.locator('[data-action="runMonth"]').click()
            page.wait_for_function("n=>!MONTH_RUNNING&&(S.monthCommitted===n||!!LAST_MONTH_DIAGNOSTIC)",arg=initial+i)
            monthly.append((perf_counter()-t)*1000)
            state=page.evaluate("""()=>({month:S.monthCommitted,diag:LAST_MONTH_DIAGNOSTIC,backend:SAVE_INDEX.backend,auto:S.autosaveState})""")
            assert state["month"]==initial+i and not state["diag"] and state["backend"]=="IndexedDB",state
            if i%12==0:
                heap.append(cdp.send("Runtime.getHeapUsage")["usedSize"])
                ck=page.evaluate("""()=>{const c=consolidate(S);return {checks:check(S),conso:c.errors,cf:c.cf.reconciled,bytes:new Blob([savePayload(S)]).size}}""")
                assert not ck["checks"] and not ck["conso"] and ck["cf"],ck
                save_sizes[i]=ck["bytes"]
                print("PERF_PROGRESS",json.dumps({"file":file,"era":era,"world":world,"months":i,"wallSeconds":round(perf_counter()-wall,2),"saveBytes":ck["bytes"],"jsHeap":heap[-1]}),flush=True)
        wall_seconds=perf_counter()-wall
        raw_times=page.evaluate("""()=>{const encode=[],decode=[];for(let i=0;i<10;i++){let t=performance.now();const raw=savePayload(S);encode.push(performance.now()-t);
          t=performance.now();const parsed=parsePayload(raw);decode.push(performance.now()-t);if(parsed.monthCommitted!==S.monthCommitted)throw Error('restore month mismatch');}return {encode,decode}}""")
        save_times=[];reload_times=[]
        for i in range(5):
            t=perf_counter();assert page.evaluate("saveAuto()") is True
            save_times.append((perf_counter()-t)*1000)
            t=perf_counter();page.reload(wait_until="domcontentloaded")
            page.wait_for_function("n=>STORAGE_READY&&S?.monthCommitted===n",arg=initial+MONTHS)
            reload_times.append((perf_counter()-t)*1000)
            assert page.evaluate("SAVE_INDEX.backend")=="IndexedDB"
        final=page.evaluate("""()=>{const c=consolidate(S);return {month:S.monthCommitted,checks:check(S),conso:c.errors,cf:c.cf.reconciled,bytes:new Blob([savePayload(S)]).size}}""")
        assert not errors and not final["checks"] and not final["conso"] and final["cf"],(errors,final)
        return {"file":file,"era":era,"world":world,"months":MONTHS,"wallSeconds":round(wall_seconds,2),
          "month_ui":stat(monthly),"map_render":stat(map_times),"json_encode":stat(raw_times["encode"]),
          "json_decode":stat(raw_times["decode"]),"idb_save":stat(save_times),"idb_reload":stat(reload_times),
          "sampledJsHeapBytes":max(heap),"sampledChromiumRssSumBytes":rss[0],"saveBytesByMonth":save_sizes,"finalSaveBytes":final["bytes"]}
    finally:
        stop.set();worker.join();ctx.close()

def main():
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}/"
    print("ENV",json.dumps({"platform":platform.platform(),"cpu":platform.processor(),"logicalCpu":os.cpu_count(),"memoryBytes":psutil.virtual_memory().total}),flush=True)
    results=[];failures=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(args=["--no-sandbox"])
            print("CHROMIUM",browser.version,flush=True)
            for file,era,world in [("main.html",1900,False),("candidate.html",1900,False),("main.html",2020,False),("candidate.html",2020,False),("candidate.html",1900,True)]:
                try:
                    result=run_case(browser,base,file,era,world)
                    results.append(result);print("PERF_RESULT",json.dumps(result),flush=True)
                except Exception as e:
                    failure={"file":file,"era":era,"world":world,"error":str(e)};failures.append(failure);print("PERF_ERROR",json.dumps(failure),flush=True)
            browser.close()
    finally:
        server.shutdown()
        Path("performance-evidence.json").write_text(json.dumps({"results":results,"failures":failures},indent=2),encoding="utf-8")
    if failures: raise SystemExit(1)
if __name__=="__main__": main()
