"""Owner-only SSH CLI for qualification. No cloud API, no public server.
Uses local, mode-0700 state and mode-0600 attestation. OS/SSH is the auth boundary.
"""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from physics_autopilot.ops.eligibility import validate_attestation
from physics_autopilot.core.contracts import require,sha256

def run(*args):
    return subprocess.check_output(args,cwd=ROOT,text=True).strip()

def private_file(path):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        s=os.fstat(fd)
        require(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid()
                and s.st_mode&0o077==0 and 0<s.st_size<=131072,"private owner file required")
        with os.fdopen(fd,"rb",closefd=False) as f:
            return f.read(131073)
    finally:
        os.close(fd)

def save(state,data):
    fd,tmp=tempfile.mkstemp(prefix=".activation-",dir=state)
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(data,f,sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,state/"activation.json")
        directory=os.open(state,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try: os.fsync(directory)
        finally: os.close(directory)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def load(state):
    try:
        return json.loads(private_file(state/"activation.json"))
    except FileNotFoundError:
        return {"active":None,"previous":None,"paused":True}

def check_image(image):
    require(type(image) is str and re.fullmatch(r"sha256:[0-9a-f]{64}",image),
            "exact local image ID required")
    require(run("docker","image","inspect","--format","{{.Id}}",image)==image,
            "image identity mismatch")

def check_source(commit):
    require(type(commit) is str and re.fullmatch(r"[0-9a-f]{40}",commit),
            "exact source commit required")
    require(run("git","rev-parse","HEAD")==commit and
            not run("git","status","--porcelain","--untracked-files=no"),
            "source mismatch or dirty tracked files")
    subprocess.run([sys.executable,"scripts/verify_architecture.py"],cwd=ROOT,check=True)

def check_candidate(item):
    check_source(item["commit"])
    check_image(item["image"])
    # Bind local image to the build's recorded source revision.
    label=run("docker","image","inspect","--format",
              '{{index .Config.Labels "org.opencontainers.image.revision"}}',item["image"])
    require(label==item["commit"],"image/source label mismatch")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--state",required=True,type=Path)
    p=parser.add_subparsers(dest="action",required=True)
    a=p.add_parser("activate"); a.add_argument("commit"); a.add_argument("image")
    r=p.add_parser("reference"); r.add_argument("destination",type=Path)
    for n in ("status","pause","rollback"): p.add_parser(n)
    args=parser.parse_args()
    require(os.geteuid()!=0,"run as trusted non-root SSH owner, not root")
    state=args.state
    require(state.is_absolute(),"absolute state path required")
    state.mkdir(mode=0o700,parents=True,exist_ok=True)
    s=state.lstat()
    require(stat.S_ISDIR(s.st_mode) and s.st_uid==os.geteuid()
            and s.st_mode&0o077==0,"private owner state directory required")
    # Serialize owner control commands; already-started reference is not remote rollback.
    import fcntl
    lock=os.open(state/"control.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(lock,fcntl.LOCK_EX)
        current=load(state)
        if args.action=="status":
            print(json.dumps(current,indent=2)); return
        if args.action=="pause":
            current["paused"]=True; save(state,current); return
        raw=private_file(state/"free-plan.json")
        validate_attestation(json.loads(raw),int(time.time()))
        if args.action=="activate":
            item={"commit":args.commit,"image":args.image}
            check_candidate(item)
            # Activation is local selection only; no running production service.
            if current["active"]!=item:
                current["previous"]=current["active"]
            current["active"]=item
            current["paused"]=False
            save(state,current)
        elif args.action=="rollback":
            require(current["previous"] is not None,"no previous candidate")
            # Owner first checks out the prior pinned commit. Never auto-change code.
            check_candidate(current["previous"])
            current["active"],current["previous"]=current["previous"],current["active"]
            current["paused"]=True
            save(state,current)
        elif args.action=="reference":
            require(current["active"] is not None and current["paused"] is False,
                    "no active qualification candidate")
            check_candidate(current["active"])
            subprocess.run(["bash","deploy/p1/run-reference.sh",current["active"]["image"],
                            str(args.destination)],cwd=ROOT,check=True)
    finally:
        os.close(lock)

if __name__=="__main__":
    main()
