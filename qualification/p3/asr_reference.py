"""Separate offline recognizer of actual final MP4, never prompted with script."""
import hashlib,json,math,subprocess,tempfile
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
            subprocess.run(["/opt/whisper/bin/whisper-cli","-m",str(MODEL),"-f",str(wav),"-l","en","-t","2","-ng","-otxt","-of",str(prefix)],check=True,timeout=90,stdout=subprocess.DEVNULL)
            observed=prefix.with_suffix(".txt").read_text().strip()
            reports.append({"scene":i,"offset_s":offset,"audio_sha256":digest(wav),"observed":observed,**compare(expected,observed)})
            offset+=seconds
    assert digest(media)==manifest["files"]["reference.mp4"]["sha256"]
    print(json.dumps({"qualification_only":True,"media_sha256":digest(media),"manifest_sha256":digest(root/"manifest.json"),"model_sha256":SHA,"source_commit":"51c6961c7b64b406833f4b6a4a20e67142f69225","segments":reports,"release_verdict":"UNKNOWN","public_release":"NO-GO"}))
if __name__=="__main__": main()
