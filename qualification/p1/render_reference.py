"""Native isolated qualification fixture; all commands and content are trusted."""
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import wave
import shutil
from physics_autopilot.media.reference import SEGMENTS,SCENE
from physics_autopilot.media.compiler import OfflineFixtureRenderer
from physics_autopilot.media.reuse import check_wav_duration,frame_plan
from physics_autopilot.core.contracts import sha256

W=Path("/work")
OUT=W/"result"
def run(*args, capture=False, timeout=180):
    return subprocess.run(args,cwd=W,check=True,timeout=timeout,
        stdout=subprocess.PIPE if capture else sys.stderr,stderr=sys.stderr).stdout

def probe(path):
    return json.loads(run("ffprobe","-v","error","-show_streams","-show_format",
                         "-of","json",str(path),capture=True))

def duration(path):
    return float(probe(path)["format"]["duration"])

def srt_stamp(ms):
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main(synthesizer=None,tts_info=None):
    start=time.monotonic()
    OUT.mkdir()
    truth=OfflineFixtureRenderer().render(SCENE).record.payload["truth_samples"]
    assert [s["values"][0]["value"] for s in truth]==[20,15,0]
    assert [s["values"][1]["value"] for s in truth]==[0,-10,-20]
    assert math.sqrt(2*20/10)==2 and 10*2==20
    clips=[]; subtitles=[]; elapsed_ms=0; lengths=[]; speech=[]; audio_reports=[]
    for i,text in enumerate(SEGMENTS):
        wav=W/f"speech{i}.wav"
        if synthesizer is None:
            run("espeak-ng","-v","en-us","-s","145","-w",str(wav),text)
        else:
            audio_reports.append(synthesizer(text,wav))
        with wave.open(str(wav),"rb") as f:
            seconds=f.getnframes()/f.getframerate()
            assert f.getsampwidth()==2
            data=f.readframes(f.getnframes())
            assert any(data) and 1<seconds<30
        assert check_wav_duration(wav,seconds)["duration_match"]
        requested=max(3.0,math.ceil((seconds+0.6)*30)/30)
        (W/"current.json").write_text(json.dumps({"index":i,"duration":requested}))
        media=W/f"media{i}"
        run(sys.executable,"-m","manim","-r","1920,1080","--fps","30",
            "--disable_caching","--media_dir",str(media),
            "/app/qualification/p1/reference_scene.py","ReferenceScene",timeout=180)
        paths=[p for p in media.rglob("ReferenceScene.mp4") if p.is_file()]
        assert len(paths)==1,paths
        clip=paths[0]; seconds_video=duration(clip)
        assert seconds_video>=seconds and abs(seconds_video-requested)<0.15
        dst=W/f"clip{i}.mp4"
        run("ffmpeg","-v","error","-y","-i",str(clip),"-i",str(wav),
            "-af","apad","-c:v","copy","-c:a","aac","-ar","48000","-ac","1",
            "-t",f"{seconds_video:.6f}",str(dst))
        actual=duration(dst)
        lengths.append(actual); speech.append(round(seconds,3))
        clips.append(dst.name)
        end=elapsed_ms+round(seconds*1000)
        subtitles.append(f"{i+1}\n{srt_stamp(elapsed_ms)} --> {srt_stamp(end)}\n{text}\n")
        elapsed_ms+=round(actual*1000)
        shutil.rmtree(media)
    srt=OUT/"reference.srt"
    srt.write_text("\n".join(subtitles),encoding="utf-8")
    (W/"concat.txt").write_text("".join(f"file '{x}'\n" for x in clips))
    mp4=OUT/"reference.mp4"
    run("ffmpeg","-v","error","-y","-f","concat","-safe","1","-i",str(W/"concat.txt"),
        "-i",str(srt),"-map","0:v:0","-map","0:a:0","-map","1:0",
        "-c:v","copy","-c:a","copy","-c:s","mov_text","-movflags","+faststart",str(mp4))
    run("ffmpeg","-v","error","-xerror","-i",str(mp4),"-map","0:v","-map","0:a","-f","null","-")
    p=probe(mp4); streams={s["codec_type"]:s for s in p["streams"]}
    assert set(streams)=={"video","audio","subtitle"}
    v,a=streams["video"],streams["audio"]
    assert (v["width"],v["height"],v["codec_name"],a["codec_name"])==(1920,1080,"h264","aac")
    assert v["r_frame_rate"]=="30/1"
    total=float(p["format"]["duration"])
    assert abs(total-sum(lengths))<0.25
    assert 15<total<180
    manifest={"qualification_only":True,"public_release":"NO-GO",
        "independent_science_qa":"NOT_RUN","asr_qa":"NOT_RUN",
        "tts":"eSpeak NG deterministic reference, not production voice",
        "scene_spec_sha256":SCENE.digest,"narration_text":list(SEGMENTS),
        "scene_seconds":lengths,"speech_seconds":speech,
        "duration_s":total,"width":1920,"height":1080,"fps":30,
        "sample_plan":frame_plan(lengths),"wall_seconds":round(time.monotonic()-start,3),
        "files":{f.name:{"sha256":sha256(f.read_bytes()),"bytes":f.stat().st_size} for f in (mp4,srt)}}
    if synthesizer is not None:
        assert tts_info is not None and len(audio_reports)==len(SEGMENTS)
        manifest["tts"]=tts_info
        manifest["audio_segments"]=audio_reports
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("REFERENCE_MEDIA_PASS",json.dumps(manifest),file=sys.stderr)

if __name__=="__main__":
    main()
