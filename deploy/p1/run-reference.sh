#!/usr/bin/env bash
set -euo pipefail
umask 077
test "$#" -eq 2 || test "$#" -eq 3
IMAGE="$1"
DEST="$2"
MODE="${3:-espeak}"
case "$MODE" in
  espeak) SCRIPT=/app/qualification/p1/render_reference.py ;;
  kokoro) SCRIPT=/app/qualification/p3/kokoro_reference.py ;;
  *) exit 2 ;;
esac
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
    "$IMAGE" "python /app/qualification/p1/isolation.py && /usr/bin/time -v python $SCRIPT && tar -C /work/result -cf - reference.mp4 reference.srt manifest.json" \
    > "$DEST/result.tar"
)
python3 - "$DEST" "$MODE" <<'PY'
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
if sys.argv[2]=="kokoro":
    assert manifest["tts"]["engine"]=="kokoro"
    assert manifest["tts"]["device"]=="cpu"
    assert manifest["tts"]["voice"]=="am_michael"
    assert manifest["tts"]["assets_sha256"]["am_michael.pt"]=="9a443b79a4b22489a5b0ab7c651a0bcd1a30bef675c28333f06971abbd47bd37"
    assert len(manifest["audio_segments"])==6
    assert all(x["pronunciation_verdict"]=="UNKNOWN" for x in manifest["audio_segments"])
(p/"result.tar").unlink()
print("REFERENCE_ARTIFACT_VERIFIED",manifest["duration_s"],manifest["files"])
PY
