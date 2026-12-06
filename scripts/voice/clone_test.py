"""Free voice-clone test. Usage: clone_test.py REQUEST_JSON OUT_DIR
REQUEST: {"source": "voice/source/x.mp3", "text": "...", "start": optional secs, "end": optional secs,
          "exaggeration": 0.5, "cfg_weight": 0.5}
"""
import json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf

req = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
src = req["source"]; t0 = time.time()

def pcm(path, sr=16000, ss=None, to=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", path]
    cmd += (["-t", str(to)] if to is not None else []) + ["-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32)

from faster_whisper import WhisperModel
wm = WhisperModel("small", compute_type="int8")

# 1) reference: the cleanest 8-12 s stretch of continuous speech
if "start" in req:
    a, b, rtxt = req["start"], req["end"], req.get("ref_text", "")
else:
    segs = list(wm.transcribe(pcm(src), language="hi", vad_filter=True)[0])
    cands = []
    for i in range(len(segs)):
        txt, j = "", i
        while j < len(segs) and segs[j].end - segs[i].start <= 12:
            if j > i and segs[j].start - segs[j - 1].end > 0.6: break  # no long pauses inside
            txt += segs[j].text; j += 1
            dur = segs[j - 1].end - segs[i].start
            if dur >= 8:
                lp = np.mean([s.avg_logprob for s in segs[i:j]]); ns = max(s.no_speech_prob for s in segs[i:j])
                cands.append((lp - ns, segs[i].start, segs[j - 1].end, txt.strip()))
    cands.sort(reverse=True)
    print("top reference candidates:"); [print(f"  {c[0]:.2f} {c[1]:.1f}-{c[2]:.1f} {c[3]}") for c in cands[:5]]
    _, a, b, rtxt = cands[0]
ref = f"{out}/ref.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", src, "-t", str(b - a), "-ac", "1", "-ar", "24000",
                "-af", "highpass=f=70,afftdn=nf=-25,loudnorm=I=-18:TP=-2", ref], check=True)
open(f"{out}/ref.txt", "w", encoding="utf-8").write(f"{a:.1f}-{b:.1f} s of {src}\n{rtxt}\n")
print(f"reference {a:.1f}-{b:.1f}s ready ({time.time()-t0:.0f}s)")

# 2) Chatterbox Multilingual, sentence by sentence
import torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
parts = [p.strip() for p in re.split(r"(?<=[।!?.])\s+", req["text"]) if p.strip()]
gap = torch.zeros(1, int(model.sr * 0.25)); chunks = []
for p in parts:
    w = model.generate(p, language_id="hi", audio_prompt_path=ref,
                       exaggeration=req.get("exaggeration", 0.5), cfg_weight=req.get("cfg_weight", 0.5))
    chunks += [w.cpu(), gap]; print(f"  said: {p} ({time.time()-t0:.0f}s)")
wav = torch.cat(chunks, dim=1)
ta.save(f"{out}/chatterbox.wav", wav, model.sr)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/chatterbox.wav", "-af", "loudnorm=I=-16:TP=-1.5",
                "-b:a", "128k", f"{out}/chatterbox.mp3"], check=True)
os.remove(f"{out}/chatterbox.wav")

# 3) clarity check
heard = " ".join(s.text.strip() for s in wm.transcribe(pcm(f"{out}/chatterbox.mp3"), language="hi")[0])
open(f"{out}/heard.txt", "w", encoding="utf-8").write(f"script: {req['text']}\nheard:  {heard}\n")
print(f"done in {time.time()-t0:.0f}s")
