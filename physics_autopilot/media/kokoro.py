"""CPU-only Kokoro candidate, R36/IM-12. Trusted isolated worker only.
Model and voice are pinned before loading. No provider, network fallback,
voice cloning or production authorization. Predicted tokens are not ASR.
"""
from pathlib import Path
import math
import wave
from physics_autopilot.core.contracts import require,sha256,number,text
from .reuse import check_wav_duration

MODEL_REVISION="ed43a87ac78103dc9af46d33fc9f4414951c9493"
MODEL_SHA="496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4"
VOICE_SHA="9a443b79a4b22489a5b0ab7c651a0bcd1a30bef675c28333f06971abbd47bd37"
VOICE="am_michael"
VOICE_REVISION="cddbcb284a842f5679b33f174250190463775a22"
RATE=24000

def verify_assets(root):
    require(isinstance(root,Path) and root.is_absolute(),"absolute trusted model root required")
    result={}
    for name,expected,limit in (("kokoro-v1_0.pth",MODEL_SHA,400_000_000),
            ("am_michael.pt",VOICE_SHA,2_000_000),("config.json",None,100_000)):
        p=root/name
        require(not p.is_symlink() and p.is_file() and 0<p.stat().st_size<=limit,
                "missing or invalid model asset")
        actual=sha256(p.read_bytes())
        if expected is not None:
            require(actual==expected,"model/voice hash mismatch")
        else:
            # Config fetched from the pinned revision at image build time.
            # Digest is verified against the read-only build inventory, not
            # an independently published upstream hash.
            require(actual==(root/"config.sha256").read_text().strip(),
                    "config hash mismatch")
        result[name]=actual
    return result

def validate_narration(value):
    text(400)(value)
    require(value.isascii() and all(32<=ord(c)<=126 for c in value)
            and any(c.isalpha() for c in value),"bounded English narration required")
    # Reject markup, raw equations and cue syntax; no silent normalization
    # or unreviewed rewriting of quantities, signs and units.
    require(not any(c in value for c in "<>[]{}\\=^"),"unsupported narration syntax")
    return value

def wav_observation(path):
    require(isinstance(path,Path) and path.is_file() and not path.is_symlink()
            and 44<path.stat().st_size<=1_500_000,"invalid WAV artifact")
    with wave.open(str(path),"rb") as w:
        require(w.getframerate()==RATE and w.getnchannels()==1 and w.getsampwidth()==2
                and w.getcomptype()=="NONE","expected mono 24 kHz PCM16")
        frames=w.getnframes()
        require(RATE//4<=frames<=RATE*30,"unexpected speech duration")
        data=w.readframes(frames)
        require(len(data)==frames*2,"truncated PCM")
    samples=[int.from_bytes(data[i:i+2],"little",signed=True) for i in range(0,len(data),2)]
    peak=max(abs(x) for x in samples)
    rms=math.sqrt(sum(x*x for x in samples)/frames)
    require(peak<32767 and rms>=30,"clipped or silent waveform")
    seconds=frames/RATE
    require(check_wav_duration(path,seconds)["duration_match"],"duration mismatch")
    return {"sha256":sha256(path.read_bytes()),"frames":frames,"duration_s":seconds,
            "sample_rate":RATE,"peak_pcm":peak,"rms_pcm":round(rms,3)}

class KokoroSynthesizer:
    def __init__(self,assets=Path("/opt/kokoro-assets")):
        self.hashes=verify_assets(assets)
        import torch
        import numpy as np
        import kokoro
        torch.set_num_threads(2)
        torch.set_num_interop_threads(1)
        self._torch=torch
        self._np=np
        model=kokoro.KModel(repo_id="hexgrad/Kokoro-82M",config=str(assets/"config.json"),
                            model=str(assets/"kokoro-v1_0.pth")).to("cpu").train(False)
        self._pipeline=kokoro.KPipeline(lang_code="a",repo_id="hexgrad/Kokoro-82M",
                                        model=model,device="cpu")
        self._voice=torch.load(str(assets/"am_michael.pt"),map_location="cpu",weights_only=True)
        require(isinstance(self._voice,torch.Tensor) and self._voice.device.type=="cpu"
                and bool(torch.isfinite(self._voice).all()),"invalid voice tensor")
        self.metadata={"engine":"kokoro","package":"0.9.4","model":"Kokoro-82M-v1.0",
            "model_revision":MODEL_REVISION,"assets_sha256":self.hashes,"voice":VOICE,"voice_revision":VOICE_REVISION,
            "language":"en-US","device":"cpu","speed":1.0,"model_card_license":"Apache-2.0",
            "production_rights":"HOLD","independent_asr":"NOT_RUN"}

    def synthesize(self,value,path):
        validate_narration(value)
        require(isinstance(path,Path) and not path.exists() and not path.is_symlink(),
                "new isolated WAV destination required")
        np=self._np
        chunks=[];frames=0
        with self._torch.inference_mode():
            for result in self._pipeline(value,voice=self._voice,speed=1.0,split_pattern=None):
                gs,ps,audio=result
                require(bool(gs) and bool(ps) and audio is not None,"missing synthesis chunk")
                require(0<len(ps)<=510,"phoneme bounds")
                chunk=audio.detach().cpu().numpy()
                require(chunk.ndim==1 and chunk.size>0 and bool(np.isfinite(chunk).all()),
                        "invalid model audio")
                frames+=len(chunk)
                require(frames<=RATE*30 and len(chunks)<16,"speech budget exceeded")
                chunks.append(chunk)
        require(bool(chunks),"empty synthesis")
        signal=np.concatenate(chunks)
        require(float(np.max(np.abs(signal)))<1.0,"native waveform clips")
        pcm=np.rint(signal*32766).astype("<i2").tobytes()
        with path.open("xb") as f:
            with wave.open(f,"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(pcm)
        return {**wav_observation(path),"text_sha256":sha256(value.encode("ascii")),
                "chunks":len(chunks),"pronunciation_verdict":"UNKNOWN"}
