"""CI-only host harness. Fixed container commands, immutable attempt directories."""
import hashlib,json,subprocess,tarfile,sys
from pathlib import Path
from physics_autopilot.media.audio_qa import assess
from physics_autopilot.media.reference import SEGMENTS
from qualification.p3.audio_checkpoint import commit,load
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):p.write_text(json.dumps(obj,indent=2));p.chmod(0o644)
def docker(image,root,command):
    return subprocess.run(["docker","run","--rm","--network","none","--read-only","--user","10001:10001",
        "--cap-drop","ALL","--security-opt","no-new-privileges:true","--cpus","2","--memory","3g","--pids-limit","128",
        "--tmpfs","/tmp:rw,nosuid,nodev,noexec,size=128m","--tmpfs","/work:rw,nosuid,nodev,noexec,size=256m,uid=10001,gid=10001,mode=0700",
        "--mount",f"type=bind,source={root},target=/input,readonly",image,command],
        check=True,timeout=600,stdout=subprocess.PIPE).stdout
def main():
    source=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();checkpoint_only=len(sys.argv)==4 and sys.argv[3]=="--checkpoint-only"
    assert len(sys.argv)==3 or checkpoint_only
    existing=out.exists()
    if not existing:out.mkdir(mode=0o755)
    current=source
    def transform(root,mode,ids,dest):
        # Request is separate from previous immutable evidence; stage exact copies.
        inp=out/(dest.name+"-input");inp.mkdir(mode=0o755)
        for name in ("reference.mp4","manifest.json"):
            (inp/name).write_bytes((root/name).read_bytes());(inp/name).chmod(0o644)
        write(inp/"request.json",{"mode":mode,"ids":ids,"media_sha256":sha(inp/"reference.mp4")})
        data=docker("pa-kokoro:probe",inp,"python /app/qualification/p3/repair_media.py && tar -C /work/result -cf - reference.mp4 manifest.json")
        dest.mkdir(mode=0o755)
        archive=dest/"result.tar";archive.write_bytes(data)
        with tarfile.open(archive) as t:
            members=t.getmembers()
            assert len(members)==2 and {m.name for m in members}=={"reference.mp4","manifest.json"}
            for m in members:
                assert m.isfile() and 0<m.size<128*1024*1024
                (dest/m.name).write_bytes(t.extractfile(m).read());(dest/m.name).chmod(0o644)
        archive.unlink()
        manifest=json.loads((dest/"manifest.json").read_text())
        assert sha(dest/"reference.mp4")==manifest["files"]["reference.mp4"]["sha256"]
        assert manifest["repair"]["parent_sha256"]==sha(root/"reference.mp4")
        return dest
    if existing:
        current,history=load(out,source)
        last=history[-1]
        previous=json.loads((current/"asr-report.json").read_text())
        lengths=json.loads((current/"manifest.json").read_text())["scene_seconds"]
        windows=[(sum(lengths[:i]),sum(lengths[:i+1])) for i in range(len(lengths))]
        defects=assess(SEGMENTS,previous,sha(current/"reference.mp4"),windows)
        assert list(defects)==last["defects"]
        if defects and len(history)<3:
            current=transform(current,"repair",list(defects),out/f"repair-{len(history)}")
            start=len(history)
        else:start=3
    else:
        current=transform(source,"inject",[2,3],out/"seeded")
        history=[];start=0
    for attempt in range(start,3):
        data=docker("pa-whisper:probe",current,"python /app/qualification/p3/asr_reference.py")
        report=json.loads(data);write(current/"asr-report.json",report)
        manifest=json.loads((current/"manifest.json").read_text())
        assert report["manifest_sha256"]==sha(current/"manifest.json")
        lengths=manifest["scene_seconds"];windows=[(sum(lengths[:i]),sum(lengths[:i+1])) for i in range(len(lengths))]
        defects=assess(SEGMENTS,report,sha(current/"reference.mp4"),windows)
        history.append({"attempt":attempt,"media_sha256":sha(current/"reference.mp4"),"defects":list(defects),
            "report_sha256":sha(current/"asr-report.json"),"manifest_sha256":sha(current/"manifest.json")})
        if attempt==0:assert {2,3}<=set(defects),"seeded defect escaped"
        commit(out,source,current,history)
        if checkpoint_only:
            print("NATIVE_AUDIO_CHECKPOINT",history[-1]);return
        if not defects or attempt==2:break
        current=transform(current,"repair",list(defects),out/f"repair-{attempt+1}")
    status="CANDIDATE_MATCH" if not defects else "QUARANTINED"
    write(out/"cycle-report.json",{"status":status,"history":history,"release":"NO-GO","seeded":[2,3],
        "scope":"single fixed reference, no production recovery"})
    print("NATIVE_AUDIO_CYCLE",status,history)
if __name__=="__main__":main()
