#!/usr/bin/env bash
set -euo pipefail
umask 077
test "$#" -eq 2
IMAGE="$1"
DEST="$2"
[[ "$IMAGE" =~ ^sha256:[0-9a-f]{64}$ ]]
docker image inspect "$IMAGE" >/dev/null
test ! -e "$DEST"
mkdir -m 700 -- "$DEST"
NAME="pa-reference-$(cat /proc/sys/kernel/random/uuid)"
cleanup(){ docker rm -f "$NAME" >/dev/null 2>&1 || true; }
trap cleanup EXIT
(
  ulimit -f 131072
  timeout --kill-after=10s 600s docker run --rm --name "$NAME" --pull never \
    --network none --read-only --user 10001:10001 --cap-drop ALL \
    --security-opt no-new-privileges:true --cpus 2 --memory 3g --pids-limit 128 \
    --tmpfs /work:rw,nosuid,nodev,noexec,size=1024m,uid=10001,gid=10001,mode=0700 \
    --tmpfs /tmp:rw,nosuid,nodev,noexec,size=128m,mode=1777 \
    "$IMAGE" 'python /app/qualification/p1/isolation.py && /usr/bin/time -v python /app/qualification/p1/render_reference.py && tar -C /work/result -cf - reference.mp4 reference.srt manifest.json' \
    > "$DEST/result.tar"
)
python3 - "$DEST" <<'PY'
import hashlib,json,sys,tarfile
from pathlib import Path
p=Path(sys.argv[1])
expected={"reference.mp4","reference.srt","manifest.json"}
with tarfile.open(p/"result.tar","r:") as t:
    members=t.getmembers()
    if len(members)!=3 or {m.name for m in members}!=expected:
        raise SystemExit("unexpected output paths")
    for m in members:
        if not m.isfile() or not 0<m.size<=128*1024*1024:
            raise SystemExit("unexpected output type or size")
        with (p/m.name).open("xb") as f:
            f.write(t.extractfile(m).read())
manifest=json.loads((p/"manifest.json").read_text())
for name in ("reference.mp4","reference.srt"):
    b=(p/name).read_bytes()
    assert manifest["files"][name]=={"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)}
assert manifest["public_release"]=="NO-GO"
(p/"result.tar").unlink()
print("REFERENCE_ARTIFACT_VERIFIED",manifest["duration_s"],manifest["files"])
PY
