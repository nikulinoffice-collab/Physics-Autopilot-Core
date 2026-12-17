"""Separate offline recognizer of actual final MP4, never prompted with script."""
import hashlib,json,math,subprocess,tempfile,wave,struct
from pathlib import Path
from physics_autopilot.media.asr import compare
MODEL=Path("/opt/whisper/ggml-tiny.en.bin")
SHA="921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f"
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    root=Path("/input")
    media=root/"reference.mp4"
    manifest=json.loads((root/"manifest.json").read_text())
    assert digest(MODEL)==SHA
    assert digest(media)==manifest["files"]["reference.mp4"]["sha256"]
    assert manifest["tts"]["voice"]=="am_michael"
    texts=manifest["narration_text"]; lengths=manifest["scene_seconds"]
    assert len(texts)==len(lengths)==6
    offset=0.; reports=[]
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        for i,(expected,seconds) in enumerate(zip(texts,lengths)):
            assert type(seconds) in (float,int) and math.isfinite(seconds) and 1<seconds<31
            wav=Path(tmp)/f"{i}.wav"; prefix=Path(tmp)/f"asr{i}"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(offset),"-i",str(media),"-t",str(seconds),"-map","0:a:0","-vn","-ac","1","-ar","16000","-c:a","pcm_s16le",str(wav)],check=True,timeout=30)
            subprocess.run(["/opt/whisper/bin/whisper-cli","-m",str(MODEL),"-f",str(wav),"-l","en","-t","2","-ng","-oj","-of",str(prefix)],check=True,timeout=90,stdout=subprocess.DEVNULL)
            decoded=json.loads(prefix.with_suffix(".json").read_text())
            segments=decoded["transcription"]
            observed=" ".join(x["text"].strip() for x in segments).strip()
            stamps=[x["offsets"] for x in segments]
            assert all(type(x["from"]) is int and type(x["to"]) is int and 0<=x["from"]<=x["to"]<=round(seconds*1000)+250 for x in stamps)
            with wave.open(str(wav),"rb") as f:
                assert f.getframerate()==16000 and f.getsampwidth()==2 and f.getnchannels()==1
                raw=f.readframes(f.getnframes())
            # Independent activity observation in 20 ms RMS blocks; not
            # calibrated word alignment or evidence of visual synchronization.
            active=[]
            for pos in range(0,len(raw),640):
                block=raw[pos:pos+640]
                vals=struct.unpack("<"+"h"*(len(block)//2),block)
                if vals and sum(v*v for v in vals)/len(vals)>100**2:active.append(pos//2/16000)
            a=offset+active[0] if active else None
            b=offset+min(seconds,active[-1]+.02) if active else None
            reports.append({"scene":i,"offset_s":offset,"audio_sha256":digest(wav),
                "observed":observed,"asr_offsets_ms":stamps,"activity":"ACTIVE" if active else "SILENT",
                "speech_start_s":a,"speech_end_s":b,**compare(expected,observed)})
            offset+=seconds
    assert digest(media)==manifest["files"]["reference.mp4"]["sha256"]
    print(json.dumps({"qualification_only":True,"media_sha256":digest(media),"manifest_sha256":digest(root/"manifest.json"),"model_sha256":SHA,"source_commit":"51c6961c7b64b406833f4b6a4a20e67142f69225","segments":reports,"release_verdict":"UNKNOWN","public_release":"NO-GO"}))
if __name__=="__main__": main()
