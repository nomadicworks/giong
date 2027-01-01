"""Render the listening-page sentences with every system. Run from anywhere.

Usage: python scripts/synth.py OUT_DIR real|piper|ours|sanotts|viettiny
One system per process: Piper and sanoTTS each load their own eSpeak and crash together.
Expects models/ and data/vais1000/train.parquet as listed in BET.md, and a clone
of VietTiny-TTS in .cache/dl/viettiny.
"""
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from giong.speak import Voice  # noqa: E402

OUT, SYSTEM = Path(sys.argv[1]).resolve(), sys.argv[2]
sentences = json.loads((ROOT / "docs/sentences.json").read_text(encoding="utf-8"))


def render(name, rate, fn):
    (OUT / name).mkdir(parents=True, exist_ok=True)
    fn("Xin chào.")  # warm-up, not timed
    spent = length = 0
    for s in sentences:
        t = time.perf_counter()
        a = fn(s["text"])
        spent += time.perf_counter() - t
        length += len(a) / rate
        sf.write(OUT / name / f"{s['id']:02d}.wav", a, rate)
    stats = {"audio_s": round(length, 1), "synth_s": round(spent, 2), "x_realtime": round(length / spent, 1)}
    (OUT / f"{name}.json").write_text(json.dumps(stats))
    print(name, stats)


piper_model = str(ROOT / "models/piper/vi_VN-vais1000-medium.onnx")

if SYSTEM == "real":
    import pyarrow.parquet as pq

    audio = pq.read_table(ROOT / "data/vais1000/train.parquet")["audio"]
    (OUT / "real").mkdir(parents=True, exist_ok=True)
    for s in sentences:
        if s["vais_row"] is not None:
            a, rate = sf.read(io.BytesIO(audio[s["vais_row"]].as_py()["bytes"]))
            sf.write(OUT / "real" / f"{s['id']:02d}.wav", a, rate)
elif SYSTEM == "piper":
    from piper import PiperVoice

    piper = PiperVoice.load(piper_model)
    render("piper", piper.config.sample_rate,
           lambda t: np.concatenate([c.audio_float_array for c in piper.synthesize(t)]))
elif SYSTEM == "ours":
    ours = Voice(piper_model)
    render("ours", ours.sample_rate, ours.synthesize)
elif SYSTEM == "sanotts":
    import sanotts

    nano = sanotts.Synthesizer("vi-nano", voice_dir=ROOT / "models/sanotts/vi-vais1000-nano")
    render("sanotts", 24000, lambda t: nano.synthesize(t).audio)
elif SYSTEM == "viettiny":
    sys.path.insert(0, str(ROOT / ".cache/dl/viettiny/data/vi"))
    from say import VietTiny

    tiny = VietTiny(root=ROOT / "models/viettiny")
    render("viettiny", 24000, lambda t: tiny.synthesize(t, "truc_ly"))
else:
    sys.exit(f"unknown system {SYSTEM}")
