# Bet 1 result (1 January 2027)

## Verdict: **No** to Bet 2 as pitched. Reshape first.

Bet 2 asks for a voice that Vietnamese listeners cannot tell from the real speaker, in one week, under 10 MB.
The slice works and training runs on the M1 Pro, but these measurements do not support that promise:

1. **Almost no slack.** Following the public recipe of the closest small model (VietTiny, built on Chotu-TTS v0.3),
   a single-voice run is about **126 hours** of the 168 in a week, before data preparation. That is one attempt,
   with no time to fix a mistake and run again.
2. **The data we have is narrow.** The VAIS-1000 copy we downloaded is 97.5 minutes and every clip is **16 kHz**.
   The models here output 22 or 24 kHz. We did not look for a higher-rate original.
3. **The size range is already taken.** VietTiny is 6.1 MB of model plus a 0.8 MB word list, has 24 voices
   (some Northern female) and synthesised 76x faster than real time here. Whether there is room to sound
   *clearly* better is unknown: **nobody has listened and judged yet.**
4. **The training pipeline is untested.** We timed steps on random data. Alignment, feature extraction and
   starting from pretrained weights were not run.

What would change the answer: a Vietnamese listener hears the [listening page](https://nomadicworks.github.io/giong/)
and says the existing small voices are clearly not good enough; we find or accept the audio bandwidth; and a
one-day trial runs the whole data pipeline and a short fine-tune.

## Training check (Apple M1 Pro, 32 GB, PyTorch 2.16)

`scripts/train_time.py`: VietTiny's own model and loss code, random weights and data, their batch sizes.

| Step | Batch | Apple GPU (median of 50) | CPU (median of 3) | GPU memory |
|---|---|---:|---:|---:|
| Predictor, 0.45 M params | 24 x 480 frames | 0.20 s | 0.37 s | 1.3 GB |
| Vocoder, 4.27 M params + 11.1 M discriminators | 16 x 72 frames | **3.76 s** | 11.6 s | 10.0 GB |

Both generator parts are about 4.7 M parameters (about 19 MB as float32; VietTiny ships int8), so they are
inside the 10 MB ceiling once quantised. The third, rhythm model (1.2 MB) was not timed.

Full-run estimate, using the step counts in their `train_styled.sh`:

- predictor 24,000 steps x 0.20 s = 1.4 h
- vocoder 120,000 steps x 3.76 s = 125 h (5.2 days, non-stop)

Fine-tuning their pretrained vocoder might need far fewer steps (30,000 would be 31 h). **That is a guess**:
we have not trained anything. One change was needed to run on the Apple GPU: the pulse generator uses
float64, so it was moved to the CPU.

## Listening page

20 sentences: 10 from VAIS-1000, 10 everyday ones with numbers, dates, times, prices and units.

| System | Model size | Speed here (x real time, CPU) | Published | Licence basis |
|---|---:|---:|---|---|
| Real recording | | | sentences 1-10 | CC BY 4.0, credited |
| Piper vais1000 | 63.2 MB + eSpeak NG | 39 | yes | voices repo MIT, data CC BY 4.0; piper-tts GPL-3.0 only run |
| Our rules + Piper model | 63.2 MB | 39 | yes | as above, no eSpeak |
| sanoTTS vi-nano | 0.21 MB + eSpeak NG | 243 | yes | weights repo GPL-3.0; see note |
| VietTiny-TTS, voice `truc_ly` | 6.13 MB + 0.82 MB word list | 76 | yes | Apache-2.0 |
| macOS Linh | in the OS | | **no** | macOS licence forbids publishing audio made with system voices |

Notes. The GPL does not claim a program's output, and we publish only audio. The sanoTTS voice card also says
to contact its authors for commercial use; this page is a non-commercial comparison. Speeds are one run of 20
short sentences after one warm-up, and include each system's own text processing. Piper vais1000 was trained
on VAIS-1000, so sentences 1-10 are probably not new to it.

## Our text-to-sounds rules

`src/giong/normalize.py` and `src/giong/g2p.py`, Northern accent, six tones, numbers and dates. 81 tests pass.

- Against eSpeak NG on the 15,784 words of the VAIS-1000 transcripts: **99.97 %** same symbols, ignoring stress
  marks and eSpeak's extra level-tone symbols. We tuned the rules against this same list, so this shows the
  output fits the borrowed model. It is not independent proof that the pronunciation is right.
- Numbers and dates are where we differ: given `1/1/2027`, `14h30` or `3,5 km` as written, eSpeak's output
  has no words for month, hour or kilometre. VietTiny has its own number handling; we did not compare it.
- The slice (text -> our rules -> Piper's ONNX model -> wav) runs: `python -m giong.speak "..." out.wav`.

## Not tested

- How anything sounds. No person has judged any clip, ours included.
- Speech-recognition or predicted-opinion scores.
- Phones, web browsers, cheap boards; memory use.
- Any training beyond timing; how long the step time holds over days of heat.
- The rules have not been reviewed by a Vietnamese phonetician. Foreign words are spelled out letter by letter.
- The slice does not send eSpeak's weak-stress and level-tone symbols, which the borrowed model saw in training.

## Cut

- No model of our own, no ONNX export, no quantisation, no size measurement of our own package.
- No blind-test page (the players are labelled).
- No timing of the aligner, the rhythm model or the end-to-end training stage.

## Downloads

All from the official Hugging Face or GitHub repositories, on 1 January 2027. No pickle checkpoint was loaded.

| What | Source @ revision | Size |
|---|---|---:|
| VAIS-1000 parquet | `doof-ferb/vais1000` @ 50e1195 | 169.1 MB |
| Piper vais1000 ONNX + config | `rhasspy/piper-voices` @ 8d2c956 | 63.2 MB |
| VietTiny int8 + rhythm ONNX, vocab, voice `truc_ly` | `anhnq1130/VietTiny-TTS` @ 3334089 | 6.1 MB |
| VietTiny source (inference and training code) | GitHub `quzanh1130/VietTiny-TTS` @ d52da44 | shallow clone |
| sanoTTS `vi-vais1000-nano` | `ampixa/sanoTTS` @ a72e8fb | 0.22 MB |
| Python packages (sanotts 0.7.1, piper-tts 1.8.0, torch 2.16.0, onnxruntime 1.32.0, and dependencies) | PyPI, wheels only | about 1 GB installed |

Third-party code was run inside a macOS sandbox with no access to personal files or credentials.
