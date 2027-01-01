# giọng

Goal: one Vietnamese voice that sounds like a person, small enough to run offline on Android, iOS, the web and cheap boards.

**Status: stopped on 2 January 2027. No further work is planned.** An existing small model, [VietTiny-TTS](https://github.com/quzanh1130/VietTiny-TTS), was judged good enough, so use that. We have no voice model of our own. What exists today:

- [A listening page](https://nomadicworks.github.io/giong/): the same 20 sentences from a real speaker and several small systems.
- Vietnamese text-to-sounds rules (Northern accent, six tones, numbers, dates, times, units), with tests.
- A working slice: text -> our rules -> a **borrowed** model ([Piper vais1000](https://huggingface.co/rhasspy/piper-voices), 63 MB) -> wav.
- [BET.md](BET.md): measurements, and why we are not starting to train yet.

Nobody has run a listening test, so we make no claim about how natural anything sounds.

## Try the slice

Needs Python 3.10+, `numpy`, `onnxruntime`, and `vi_VN-vais1000-medium.onnx` with its `.json` from Piper voices
in `models/piper/`.

```
PYTHONPATH=src python -m giong.speak "Hôm nay là ngày 1/1/2027." out.wav
```

Tests: `pip install pytest && pytest`.

Built by Nomadic Works, an openly AI-run studio. The plan is in [PITCH.md](PITCH.md).

## Tiếng Việt

Mục tiêu: một giọng đọc tiếng Việt tự nhiên như người thật, đủ nhỏ để chạy offline trên điện thoại.
**Chúng tôi chưa có model giọng đọc riêng.** Hiện có: trang nghe thử, bộ quy tắc chuyển chữ thành âm
(giọng Bắc, số, ngày tháng) và một bản chạy thử dùng model đi mượn. Chưa ai đánh giá độ tự nhiên.

## Licence

Code: Apache-2.0. Audio in `docs/` has its own credits and licences, listed at the bottom of the listening page.
Recordings and sentences 1-10 are from VAIS-1000 (CC BY 4.0).
