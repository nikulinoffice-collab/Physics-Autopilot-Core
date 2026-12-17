"""Local CI recovery, not production queue fencing or authentication."""
import hashlib,json,os
from pathlib import Path
from physics_autopilot.core.contracts import decode,require
def sha(p):
    require(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=128*1024*1024,"invalid checkpoint file")
    return hashlib.sha256(p.read_bytes()).hexdigest()
def identity(root):
    return {name:sha(root/name) for name in ("reference.mp4","manifest.json")}
def commit(root,source,current,history):
    require(current.parent==root and current.name in ("seeded","repair-1","repair-2"),"invalid stage")
    state={"version":1,"source":identity(source),"stage":current.name,"media":identity(current),
           "report":sha(current/"asr-report.json"),"history":history}
    tmp=root/"checkpoint.tmp"
    with tmp.open("x") as f:
        json.dump(state,f,allow_nan=False);f.flush();os.fsync(f.fileno())
    os.replace(tmp,root/"checkpoint.json")
    fd=os.open(root,os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
    return state
def load(root,source):
    require(not (root/"checkpoint.tmp").exists(),"interrupted checkpoint; hold")
    state=decode((root/"checkpoint.json").read_bytes())
    require(set(state)=={"version","source","stage","media","report","history"} and state["version"]==1,
            "invalid checkpoint")
    require(state["source"]==identity(source),"source changed")
    history=state["history"]
    require(type(history) is list and 1<=len(history)<=3,"invalid history")
    stages=["seeded","repair-1","repair-2"]
    require(state["stage"]==stages[len(history)-1],"stage mismatch")
    # Any later partially materialized attempt is ambiguous: quarantine rather
    # than overwrite/reuse. Completed attempts are rechecked on recovery.
    for later in stages[len(history):]:
        require(not (root/later).exists() and not (root/(later+"-input")).exists(),"unfinished attempt; hold")
    current=root/state["stage"]
    require(state["media"]==identity(current) and state["report"]==sha(current/"asr-report.json"),"changed artifact")
    for i,entry in enumerate(history):
        stage=root/stages[i]
        require(entry["attempt"]==i and entry["media_sha256"]==sha(stage/"reference.mp4"),"history changed")
        require(entry["report_sha256"]==sha(stage/"asr-report.json") and entry["manifest_sha256"]==sha(stage/"manifest.json"),"history evidence changed")
    return current,history
