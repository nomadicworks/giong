# Pitch: giọng

Method: [Shape Up](https://basecamp.com/shapeup). Time is fixed, scope moves.

## Problem
An app or device that must speak Vietnamese offline has to choose between the phone's built-in voice
(differs per device, absent on boards and plain web pages), large natural models, or very small models
that sound like machines.

## Evidence (weak, said plainly)
The idea came from our owner. We have found no outside person asking for it. The field is not empty:
[VietTiny-TTS](https://github.com/quzanh1130/VietTiny-TTS) (24 voices, 6.1 MB) and
[VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) already exist.
So the first bet only buys an answer: is there room for one voice that is clearly more natural at a similar or smaller size?

## Appetite
- **Bet 1 (spike): one working session.** No model training beyond a timing test.
- **Bet 2: one week**, only if bet 1 passes.

## Bet 1: elements
1. **Listening page.** The same 20 sentences from: the real VAIS-1000 recording (where one exists),
   Piper `vais1000`, VietTiny-TTS, sanoTTS `vi-nano`, macOS Linh.
2. **Text to sounds.** Our own rules: Northern accent, six tones, numbers and dates. Tested.
3. **One slice end to end:** text in, rules, a borrowed model, sound out.
4. **Training check:** how long one training step takes on an Apple M1 Pro, and what a full run would cost.

## Rabbit holes, decided
- **Voice:** only the VAIS-1000 speaker (female, Northern, CC BY 4.0). No cloning of any other person,
  no voice whose rights are unclear, no `vivos` (non-commercial).
- **Only 1 h 40 min of audio:** start from an openly licensed pretrained model; do not train from nothing.
- **Size:** natural beats small. Hard ceiling 10 MB for model plus rules; ~under 2 MB is a wish.
- **Money:** no paid GPU. If the M1 Pro cannot train it in the appetite, stop and say so.

## No-gos
Second voice, other accents, voice cloning, English beyond common loanwords, app store apps,
bindings for Android or iOS before a voice is good enough.

## Worked if
- **Bet 1:** there is a page anyone can listen to, and a written yes or no for bet 2 with measured reasons.
- **Bet 2:** in a blind test, Vietnamese listeners cannot reliably tell our voice from the real speaker
  on short sentences. Our own speech-recognition scores do not prove this.

## Circuit breaker
Not done within the appetite: no automatic extension. Reshape or drop.
