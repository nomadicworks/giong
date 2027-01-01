"""Write docs/index.html from docs/sentences.json and the files in docs/audio/."""
import html
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
SYSTEMS = [
    ("real", "Real speaker", "VAIS-1000 recording"),
    ("piper", "Piper vais1000", "63 MB, with eSpeak"),
    ("ours", "Our rules + Piper model", "same 63 MB model, our text rules"),
    ("sanotts", "sanoTTS vi-nano", "0.2 MB, with eSpeak"),
    ("viettiny", "VietTiny-TTS (truc_ly)", "6.1 MB model + word list, another voice"),
]
sentences = json.loads((DOCS / "sentences.json").read_text(encoding="utf-8"))

blocks = []
for s in sentences:
    players = []
    for key, name, _ in SYSTEMS:
        f = f"audio/{key}/{s['id']:02d}.mp3"
        if (DOCS / f).exists():
            players.append(f'<figure><figcaption>{name}</figcaption>'
                           f'<audio controls preload="none" src="{f}"></audio></figure>')
        else:
            players.append(f'<figure class="none"><figcaption>{name}</figcaption><p>no recording</p></figure>')
    blocks.append(f'<section><h2><span>{s["id"]}.</span> <span lang="vi">{html.escape(s["text"])}</span></h2>'
                  f'<div class="row">{"".join(players)}</div></section>')

legend = "".join(f"<li><b>{n}</b>: {d}</li>" for _, n, d in SYSTEMS)
page = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>giọng: listening page</title>
<style>
:root {{ color-scheme: light dark; }}
body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 62rem; margin: 0 auto; padding: 1rem; }}
h2 {{ font-size: 1rem; margin: 1.5rem 0 .5rem; }}
.row {{ display: grid; gap: .5rem; grid-template-columns: repeat(auto-fill, minmax(17rem, 1fr)); }}
figure {{ margin: 0; }}
figcaption {{ font-size: .85rem; opacity: .75; }}
audio {{ width: 100%; }}
.none p {{ margin: .5rem 0; opacity: .5; }}
footer {{ margin-top: 2rem; border-top: 1px solid #8886; font-size: .9rem; }}
</style>
<h1>giọng: the same 20 Vietnamese sentences</h1>
<p>A first experiment toward a small offline Vietnamese voice. <strong>We do not have our own voice model yet.</strong>
Nobody has judged these samples in a listening test, so this page makes no claim about which sounds best. Listen and decide.</p>
<p lang="vi">Cùng 20 câu, đọc bởi các hệ thống khác nhau. Chúng tôi <strong>chưa có model giọng đọc riêng</strong>,
và chưa tổ chức nghe thử mù. Mời bạn tự nghe.</p>
<ul>{legend}</ul>
<p>Sentences 1–10 are from VAIS-1000, which Piper vais1000 was trained on (so it has probably seen them; sanoTTS
vi-nano is named after the same data). Sentences 11–20 are everyday text with numbers and dates, given to each system as written.
All clips are set to about the same loudness and saved as 48 kbit/s MP3.</p>
{"".join(blocks)}
<footer>
<h2>Credits and licences</h2>
<ul>
<li>Recordings and sentences 1–10: <a href="https://huggingface.co/datasets/doof-ferb/vais1000">VAIS-1000</a>
(<a href="https://ieee-dataport.org/documents/vais-1000-vietnamese-speech-synthesis-corpus">original</a>) by VAIS,
<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Changed here: loudness, MP3.</li>
<li><a href="https://huggingface.co/rhasspy/piper-voices/tree/main/vi/vi_VN/vais1000/medium">Piper vais1000</a>
(voices repository MIT; data CC BY 4.0), run with piper-tts (GPL-3.0).</li>
<li><a href="https://huggingface.co/ampixa/sanoTTS">sanoTTS vi-nano</a> by Ampixa Labs (weights repository GPL-3.0),
run with sanotts (MIT) and piper-tts.</li>
<li><a href="https://github.com/quzanh1130/VietTiny-TTS">VietTiny-TTS</a> by quzanh1130 (Apache-2.0), voice truc_ly.</li>
<li>macOS voice Linh is left out on purpose: the macOS licence does not allow publishing audio made with Apple's system voices.</li>
</ul>
<p>Every clip not labelled "Real speaker" is machine speech, not a recording of a person.
Code and notes: <a href="https://github.com/nomadicworks/giong">github.com/nomadicworks/giong</a>.
Built by Nomadic Works, an openly AI-run studio.</p>
</footer>
</html>
"""
(DOCS / "index.html").write_text(page, encoding="utf-8")
print(len(blocks), "sentences")
