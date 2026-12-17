"""Import verified qualification output into immutable job artifacts and PostgreSQL."""
import json
import os
from pathlib import Path
import sys
import psycopg
from physics_autopilot.core.postgres import PostgresQueue
from physics_autopilot.core.artifacts import JobArtifacts
from physics_autopilot.core.contracts import sha256
from physics_autopilot.media.reference import SCENE

def main():
    source,root=map(Path,sys.argv[1:])
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    job=SCENE.payload["job_id"]; rev=SCENE.payload["revision"]
    store=JobArtifacts(root.resolve(),job,rev)
    manifest_bytes=(source/"manifest.json").read_bytes()
    manifest=json.loads(manifest_bytes)
    assert manifest["qualification_only"] is True and manifest["public_release"]=="NO-GO"
    for name in ("reference.mp4","reference.srt"):
        b=(source/name).read_bytes()
        assert manifest["files"][name]=={"sha256":sha256(b),"bytes":len(b)}
        assert store.get(store.put(b))==b
    d=store.put(manifest_bytes)
    assert store.get(d)==manifest_bytes
    q=PostgresQueue(lambda:psycopg.connect(os.environ["PA_TEST_DSN"],connect_timeout=5))
    q.initialize()
    q.enqueue(job,rev,SCENE.digest)
    lease=q.claim(job,rev,"qualification",60)
    if lease is None:
        row=q.snapshot(job,rev)
        assert row[0]=="COMPLETED" and row[5]==d
    else:
        assert q.complete(lease,d)=="COMPLETED"
    assert len(q.events(job,rev))==1
    print("REFERENCE_STORE_PASS",d)

if __name__=="__main__":
    main()
