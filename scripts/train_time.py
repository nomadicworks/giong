"""Time one training step of the VietTiny / Chotu v0.3 recipe on this machine.

Random weights and random data: only speed is measured, nothing is learnt.
Usage: python scripts/train_time.py mps|cpu [timed_steps]
Needs torch and a clone of VietTiny-TTS (Apache-2.0) in .cache/dl/viettiny.
"""
import json
import sys
import time
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / ".cache/dl/viettiny/src"), str(ROOT / ".cache/dl/viettiny")]
from chotu_tts.models.neural_vocoder import NeuralVocoder, build_vocoder  # noqa: E402
from chotu_tts.models.v03 import ChotuV03Predictor  # noqa: E402
from training.config import TrainConfig  # noqa: E402
from training.discriminators import (CombinedDiscriminators, disc_hinge_loss,  # noqa: E402
                                     feature_matching_loss, gen_hinge_loss)
from training.train import _loss_from_outputs, predictor_outputs  # noqa: E402
from training.train_vocoder import _mel_and_spectral_l1, _modulation_loss  # noqa: E402

DEVICE, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 50
HOP = 300  # samples per 80 Hz frame at 24 kHz

# Apple GPUs have no float64, which the pulse generator uses: run that part (no gradient) on the CPU.
_pulses = NeuralVocoder._pulses
NeuralVocoder._pulses = lambda self, f0, v: _pulses(self, f0.cpu(), v.cpu()).to(f0.device)


def batch(bsz, frames):
    phones = max(20, frames // 6)
    r = lambda *s: torch.rand(*s, device=DEVICE)
    ones = lambda *s: torch.ones(*s, device=DEVICE)
    return {
        "ids": torch.randint(1, 170, (bsz, phones), device=DEVICE), "p_mask": ones(bsz, phones),
        "durs": ones(bsz, phones) * 6, "spk": torch.zeros(bsz, dtype=torch.long, device=DEVICE),
        "p2f": torch.arange(frames, device=DEVICE).mul(phones).div(frames, rounding_mode="floor").repeat(bsz, 1),
        "pos": r(bsz, frames, 6), "f_mask": ones(bsz, frames), "mcep": r(bsz, frames, 48) - 0.5,
        "bap": r(bsz, frames, 5), "lf0": r(bsz, frames) * 0.3 + 5.2, "voi": ones(bsz, frames),
        "energy": r(bsz, frames), "wav": r(bsz, frames * HOP) * 0.2 - 0.1,
    }


def sync():
    if DEVICE == "mps":
        torch.mps.synchronize()


def measure(name, step, warmup=3):
    for _ in range(warmup):
        step()
    sync()
    times = []
    for _ in range(N):
        t = time.perf_counter()
        step()
        sync()
        times.append(time.perf_counter() - t)
    times.sort()
    out = {"name": name, "device": DEVICE, "steps": N, "median_s": round(times[N // 2], 3),
           "mean_s": round(sum(times) / N, 3), "max_s": round(times[-1], 3)}
    if DEVICE == "mps":
        out["gpu_mem_gb"] = round(torch.mps.driver_allocated_memory() / 1e9, 1)
    print(json.dumps(out), flush=True)


def count(m):
    return sum(p.numel() for p in m.parameters())


def predictor_step():
    """Stage 3 of train.py as used in train_styled.sh: batch 24, 480 frames."""
    model = ChotuV03Predictor({}).to(DEVICE).train()
    opt = torch.optim.AdamW(model.parameters(), lr=4e-4)
    b, cfg = batch(24, 480), TrainConfig(manifest=Path("-"), out_dir=Path("-"), stage=3)

    def step():
        loss, _ = _loss_from_outputs(predictor_outputs(model, b), b, cfg, mcep_std=model.mcep_std)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    measure(f"predictor batch=24 frames=480 params={count(model)}", step)


def vocoder_step():
    """train_vocoder.py with a frozen predictor: batch 16, 72 frames, 'large' discriminators."""
    voc = build_vocoder({"type": "neural"}).to(DEVICE).train()
    disc = CombinedDiscriminators.from_preset("large").to(DEVICE).train()
    og = torch.optim.AdamW(voc.parameters(), lr=4e-4, betas=(0.8, 0.99))
    od = torch.optim.AdamW(disc.parameters(), lr=2e-4, betas=(0.8, 0.99))
    b = batch(16, 72)
    latent, spk = torch.zeros(16, 72, 32, device=DEVICE), torch.zeros(16, 128, device=DEVICE)

    def step():
        fake = voc(b["lf0"], b["voi"], b["mcep"], b["bap"], latent, b["energy"], spk)
        d_loss = disc_hinge_loss(disc(b["wav"])[0], disc(fake.detach())[0])
        od.zero_grad(set_to_none=True)
        d_loss.backward()
        od.step()
        disc.requires_grad_(False)
        outs, maps = disc(fake)
        with torch.no_grad():
            real_maps = disc(b["wav"])[1]
        mel, spec = _mel_and_spectral_l1(fake, b["wav"])
        loss = (gen_hinge_loss(outs) + 2 * feature_matching_loss(maps, real_maps) + 15 * mel + spec
                + 5 * _modulation_loss(fake, b["wav"]))
        og.zero_grad(set_to_none=True)
        loss.backward()
        og.step()
        disc.requires_grad_(True)
    measure(f"vocoder batch=16 frames=72 params={count(voc)} disc={count(disc)}", step)


torch.manual_seed(0)
predictor_step()
vocoder_step()
