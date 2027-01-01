"""Text -> our rules -> borrowed Piper vais1000 model -> wav. No eSpeak involved.

Usage: python -m giong.speak "Xin chào" out.wav [path/to/vi_VN-vais1000-medium.onnx]
Needs numpy and onnxruntime. The model is not in this repository.
"""
import json
import sys
import unicodedata
import wave

import numpy as np

from .g2p import phonemize

MODEL = "models/piper/vi_VN-vais1000-medium.onnx"


class Voice:
    def __init__(self, model=MODEL):
        import onnxruntime

        with open(model + ".json", encoding="utf-8") as f:
            self.config = json.load(f)
        self.sample_rate = self.config["audio"]["sample_rate"]
        self.session = onnxruntime.InferenceSession(model, providers=["CPUExecutionProvider"])

    def ids(self, phones):
        """Piper's id layout: start, then each symbol followed by a pad, then end."""
        table = self.config["phoneme_id_map"]
        unknown = [c for c in phones if c not in table]
        if unknown:
            raise ValueError(f"symbols the model does not know: {sorted(set(unknown))}")
        out = table["^"] + table["_"]
        for c in unicodedata.normalize("NFD", phones):
            out = out + table[c] + table["_"]
        return out + table["$"]

    def synthesize(self, text):
        """Float32 mono audio."""
        ids = self.ids(phonemize(text))
        cfg = self.config["inference"]
        scales = np.array([cfg["noise_scale"], cfg["length_scale"], cfg["noise_w"]], np.float32)
        audio = self.session.run(None, {
            "input": np.array([ids], np.int64),
            "input_lengths": np.array([len(ids)], np.int64),
            "scales": scales,
        })[0]
        return audio.squeeze()


def write_wav(path, audio, sample_rate):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    voice = Voice(*sys.argv[3:4])
    write_wav(sys.argv[2], voice.synthesize(sys.argv[1]), voice.sample_rate)
