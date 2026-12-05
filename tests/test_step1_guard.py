"""Exercise the real guard against two independent clones and an isolated bare remote."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BRANCH="codex/step1-customs-number-batch"

def cmd(args, cwd, expected=0, message=None):
    p=subprocess.run(args,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    assert (p.returncode==0)==(expected==0),p.stdout
    if message: assert message in p.stdout,p.stdout
    return p.stdout

def git(cwd,*args): return cmd(["git",*args],cwd)
def guard(cwd,*args,expected=0,message=None):
    return cmd([sys.executable,"scripts/step1_guard.py",*args],cwd,expected,message)

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp); remote=root/"remote.git"; a=root/"a"; b=root/"b"
    git(root,"init","--bare",str(remote))
    git(root,"clone",str(remote),str(a))
    git(a,"config","user.name","STEP1 test")
    git(a,"config","user.email","step1@test.invalid")
    git(a,"checkout","-b",BRANCH)
    (a/"scripts").mkdir();(a/"docs").mkdir()
    shutil.copyfile(ROOT/"scripts/step1_guard.py",a/"scripts/step1_guard.py")
    ledger=a/"docs/STEP1_MASTER.json"
    ledger.write_text(json.dumps({"items":[{"id":i,"formal_status":"OPEN_SCOPE"} for i in range(1,175)],"work_records":[],"test_records":[{"id":"old","status":"PASS"}],"game_candidate":"seed","review_queue":[],"work_groups":[],"historical_test_results":[]}))
    (a/"index.html").write_text("original")
    git(a,"add",".");git(a,"commit","-m","seed");git(a,"push","-u","origin",BRANCH)
    git(root,"clone","-b",BRANCH,str(remote),str(b))
    git(b,"config","user.name","STEP1 test");git(b,"config","user.email","step1@test.invalid")
    guard(a,"claim","WORK-001")
    guard(b,"claim","WORK-002",expected=1,message="Existing lock")
    marker=root/"calls"
    command=[sys.executable,"-c",f"from pathlib import Path; p=Path({str(marker)!r});p.write_text(p.read_text()+'x' if p.exists() else 'x')"]
    guard(a,"test","test-good",*command)
    guard(a,"test","test-good",*command,expected=1,message="Identical successful")
    assert marker.read_text()=="x"
    failure=[sys.executable,"-c","raise SystemExit(7)"]
    guard(a,"test","test-bad",*failure,expected=1)
    guard(a,"test","test-bad",*failure,expected=1)
    guard(a,"test","test-bad",*failure,expected=1,message="Repeated identical failure")
    guard(a,"finish",expected=1,message="No committed game change")
    (a/"index.html").write_text("actual change")
    git(a,"add","index.html");git(a,"commit","-m","implementation")
    guard(a,"finish")
    git(b,"pull","--ff-only")
    guard(b,"claim","WORK-001",expected=1,message="Work ID already completed")
    d=json.loads((b/"docs/STEP1_MASTER.json").read_text())
    assert len(d["work_records"])==1 and len(d["test_records"])==4
    assert not git(a,"ls-remote","origin","refs/heads/codex/step1-work-lock").strip()
    print("PASS: cross-clone lock, duplicate success suppression, repeated failure guard, no record-only progress, duplicate work rejection")
