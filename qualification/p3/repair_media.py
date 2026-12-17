"""Fixed native qualification adapter. Reads only mounted reference, emits fresh MP4."""
import hashlib,json,math,struct,subprocess,sys
from pathlib import Path
from physics_autopilot.media.kokoro import KokoroSynthesizer
from physics_autopilot.media.reference import SEGMENTS
from physics_autopilot.core.contracts import decode
ROOT=Path("/input"); W=Path("/work"); RATE=48000
def sha(data):return hashlib.sha256(data).hexdigest()
def run(*args):
    return subprocess.run(args,check=True,timeout=120,stdout=subprocess.PIPE,stderr=sys.stderr).stdout
def stream_hash(path,kind):
    return run("ffmpeg","-v","error","-i",str(path),"-map",kind,"-c","copy","-f","hash","-hash","sha256","-").decode().strip()
def main():
    request=decode((ROOT/"request.json").read_bytes())
    assert set(request)=={"mode","ids","media_sha256"}
    mode=request["mode"]; ids=request["ids"]
    assert mode in ("inject","repair") and type(ids) is list and ids==sorted(set(ids))
    assert ids and all(type(i) is int and 0<=i<len(SEGMENTS) for i in ids)
    if mode=="inject":assert ids==[2,3]
    src=ROOT/"reference.mp4"; manifest=decode((ROOT/"manifest.json").read_bytes())
    assert src.stat().st_size<128*1024*1024
    old=sha(src.read_bytes());assert old==request["media_sha256"]==manifest["files"]["reference.mp4"]["sha256"]
    assert manifest["narration_text"]==list(SEGMENTS) and manifest["tts"]["voice"]=="am_michael"
    lengths=manifest["scene_seconds"];assert len(lengths)==6
    edges=[0]
    for i,d in enumerate(lengths):
        assert type(d) in (float,int) and math.isfinite(d) and 1<d<31
        edges.append(round(sum(lengths[:i+1])*RATE))
    raw=run("ffmpeg","-v","error","-i",str(src),"-map","0:a:0","-ac","1","-ar",str(RATE),"-f","s16le","-")
    assert len(raw)%2==0 and abs(len(raw)//2-edges[-1])<RATE//4
    # Keep total input audio length, including codec padding; no truncation
    # of non-targeted ranges. Last segment boundary may differ by AAC padding.
    assert edges[-1]<=len(raw)//2+RATE//4
    audio=bytearray(raw); engine=KokoroSynthesizer()
    rows=[]
    for i in ids:
        a,b=2*edges[i],min(len(audio),2*edges[i+1]);assert 0<=a<b<=len(audio)
        text=SEGMENTS[i]
        if mode=="inject" and i==2:text="Use five meters per second squared for gravity. Upward is positive."
        if mode=="inject" and i==3:
            pcm=b""
        else:
            wav=W/f"repair-{i}.wav";engine.synthesize(text,wav)
            pcm=run("ffmpeg","-v","error","-i",str(wav),"-ac","1","-ar",str(RATE),"-f","s16le","-")
        assert len(pcm)<=b-a,"replacement exceeds fixed scene window"
        before=bytes(audio[a:b])
        audio[a:b]=pcm+b"\0"*(b-a-len(pcm))
        rows.append({"scene":i,"old_pcm_sha256":sha(before),"new_pcm_sha256":sha(bytes(audio[a:b])),"samples":(b-a)//2})
    for i in range(len(SEGMENTS)):
        if i not in ids:
            a,b=2*edges[i],2*edges[i+1]
            assert audio[a:b]==raw[a:b]
    p=W/"replacement.pcm";p.write_bytes(audio)
    out=W/"result";out.mkdir();dst=out/"reference.mp4"
    run("ffmpeg","-v","error","-i",str(src),"-f","s16le","-ar",str(RATE),"-ac","1","-i",str(p),
        "-map","0:v:0","-map","1:a:0","-map","0:s:0","-c:v","copy","-c:s","copy","-c:a","aac","-movflags","+faststart",str(dst))
    for k in ("0:v:0","0:s:0"):assert stream_hash(src,k)==stream_hash(dst,k),"non-audio stream changed"
    run("ffmpeg","-v","error","-xerror","-i",str(dst),"-map","0:v","-map","0:a","-f","null","-")
    new=sha(dst.read_bytes());assert new!=old
    manifest["files"]["reference.mp4"]={"sha256":new,"bytes":dst.stat().st_size}
    manifest["repair"]={"mode":mode,"parent_sha256":old,"segments":rows,"video_stream_hash":stream_hash(dst,"0:v:0"),
        "subtitle_stream_hash":stream_hash(dst,"0:s:0"),"untouched_pcm_before_aac":True,"asr_qa":"NOT_RUN"}
    manifest["asr_qa"]="NOT_RUN"
    # Original TTS observations are stale once audio changes.
    manifest.pop("audio_segments",None)
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2))
if __name__=="__main__":main()
