#!/usr/bin/env python3
"""STEP1 operational guard; requires authenticated Git CLI for shared lock."""
import argparse, hashlib, json, os, pathlib, platform, subprocess, sys, uuid
from datetime import datetime, timezone
ROOT=pathlib.Path(__file__).resolve().parents[1]
LEDGER=ROOT/'docs/STEP1_MASTER.json'
LOCK='refs/heads/codex/step1-work-lock'
BRANCH='codex/step1-customs-number-batch'
TOKEN=ROOT/'.git/step1-lock-token'
def git(*args, **kw):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True,**kw).strip()
def run(*args):
    subprocess.run(args,cwd=ROOT,check=True)
def fail(s): raise SystemExit(s)
def now(): return datetime.now(timezone.utc).isoformat()
def load():
    d=json.loads(LEDGER.read_text())
    if sorted(x['id'] for x in d['items'])!=list(range(1,175)): fail('174 requirement IDs must be unique and complete')
    return d
def save(d):
    tmp=LEDGER.with_suffix('.tmp')
    tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    tmp.replace(LEDGER)
def remote_lock():
    s=git('ls-remote','origin',LOCK)
    return s.split()[0] if s else None
def owned():
    if not TOKEN.exists(): fail('Acquire shared lock first')
    t=json.loads(TOKEN.read_text())
    if remote_lock()!=t['lock']: fail('Remote lock ownership lost')
    return t
def claim(wid):
    if TOKEN.exists() or remote_lock(): fail('Existing lock; do not repeat or override active work')
    d=load()
    if any(x['id']==wid and x['status']=='DONE' for x in d['work_records']): fail('Work ID already completed')
    if git('branch','--show-current')!=BRANCH: fail('Wrong candidate branch')
    if git('status','--porcelain'): fail('Start from clean checkout')
    base=git('rev-parse','HEAD')
    if git('ls-remote','origin','refs/heads/'+BRANCH).split()[0]!=base: fail('Pull latest candidate first')
    lock=git('-c','user.name=STEP1 lock','-c','user.email=step1-lock@invalid','commit-tree',git('rev-parse','HEAD^{tree}'),'-p',base,'-m',wid+' '+str(uuid.uuid4()))
    run('git','push','origin',lock+':'+LOCK)
    if remote_lock()!=lock: fail('Lock not acquired')
    TOKEN.write_text(json.dumps({'id':wid,'base':base,'lock':lock}))
def release():
    owned()
    run('git','push','origin','--delete',LOCK.removeprefix('refs/heads/'))
    TOKEN.unlink()
def finish():
    t=owned(); d=load(); head=git('rev-parse','HEAD')
    if any(x['id']==t['id'] and x['status']=='DONE' for x in d['work_records']): fail('Duplicate completion')
    run('git','merge-base','--is-ancestor',t['base'],head)
    paths=git('diff','--name-only',t['base'],head).splitlines()
    if 'index.html' not in paths: fail('No committed game change: not implementation progress')
    if git('status','--porcelain'): fail('Commit code first; clean tree required')
    d['work_records'].append({'id':t['id'],'status':'DONE','base':t['base'],'implementation_sha':head,'paths':paths,'time':now()})
    d['game_candidate']=head
    save(d);run('git','add',str(LEDGER));run('git','commit','-m','STEP1 work record '+t['id'],'--',str(LEDGER))
    run('git','push','origin','HEAD:refs/heads/'+BRANCH)
    release()
def fingerprint(test_id,command):
    # Exact tracked game/test inputs, not documentation or ledger edits.
    tree=git('ls-tree','-r','HEAD','index.html','tests','.github/workflows','scripts')
    environment={'platform':platform.platform(),'python':sys.version,'dependencies':subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True),'seed':os.environ.get('STEP1_SEED','script-default'),'workflow':os.environ.get('GITHUB_WORKFLOW','local')}
    return hashlib.sha256(json.dumps([test_id,command,tree,environment],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def test(test_id,command):
    owned();d=load()
    if git('status','--porcelain'): fail('Test requires clean committed inputs')
    if not command: fail('Explicit test command required')
    if test_id.startswith(('endurance','integrated','independent','save-final')): fail('Final gates use fixed-candidate manual CI, not local repeat runner')
    key=fingerprint(test_id,command)
    prior=[x for x in d['test_records'] if x.get('fingerprint')==key]
    if any(x['status']=='PASS' for x in prior): fail('Identical successful test already recorded')
    if any(x['status']=='RUNNING' for x in prior): fail('Identical test is running')
    if sum(x['status']=='FAIL' for x in prior)>=2: fail('Repeated identical failure: investigate root cause before retry')
    result=subprocess.run(command,cwd=ROOT)
    d['test_records'].append({'id':test_id,'fingerprint':key,'target_sha':git('rev-parse','HEAD'),'command':command,'status':'PASS' if result.returncode==0 else 'FAIL','exit_code':result.returncode,'time':now()})
    save(d);run('git','add',str(LEDGER));run('git','commit','-m','STEP1 test record '+test_id,'--',str(LEDGER));run('git','push','origin','HEAD:refs/heads/'+BRANCH)
    return result.returncode
def status():
    d=load(); counts={}
    for x in d['items']: counts[x['formal_status']]=counts.get(x['formal_status'],0)+1
    print(json.dumps({'candidate':d['game_candidate'],'formal':counts,'completed_game_work':len(d['work_records']),'review_queue':d['review_queue'],'work_groups':d['work_groups'],'historical_endurance_months':sum(x['months'] for x in d['historical_test_results'] if x['status']=='PASS')},ensure_ascii=False,indent=2))
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='action',required=True)
    s.add_parser('status');c=s.add_parser('claim');c.add_argument('id')
    s.add_parser('finish');s.add_parser('release')
    t=s.add_parser('test');t.add_argument('id');t.add_argument('command',nargs=argparse.REMAINDER)
    a=p.parse_args()
    if a.action=='status':status()
    elif a.action=='claim':claim(a.id)
    elif a.action=='finish':finish()
    elif a.action=='release':release()
    else:sys.exit(test(a.id,a.command))
if __name__=='__main__': main()
