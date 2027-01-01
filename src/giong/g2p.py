"""Vietnamese spelling to sounds, Northern (Hanoi) accent.

Each written syllable becomes (onset, glide, nucleus, coda, tone). The phone
symbols follow the ones eSpeak NG uses for its "vi" voice, so that a model
trained on eSpeak phonemes (Piper) can read our output. The rules are our own.
"""
import re
import unicodedata
from dataclasses import dataclass

from .normalize import normalize

# combining mark -> tone name
_MARKS = {"\u0300": "huyen", "\u0301": "sac", "\u0309": "hoi", "\u0303": "nga", "\u0323": "nang"}
TONE_SYMBOL = {"ngang": "", "huyen": "2", "sac": "ɜ", "hoi": "4", "nga": "5", "nang": "6"}

# Northern mergers: d, gi, r -> z; s, x -> s; tr, ch -> tʃ.
_ONSETS = {
    "ngh": "ŋ", "ng": "ŋ", "nh": "ɲ", "gh": "ɣ", "gi": "z", "kh": "x", "ph": "f",
    "th": "t", "tr": "tʃ", "ch": "tʃ", "qu": "k", "b": "b", "c": "k", "d": "z",
    "đ": "ɗ", "g": "ɣ", "h": "h", "k": "k", "l": "l", "m": "m", "n": "n",
    "p": "p", "r": "z", "s": "s", "t": "t̪", "v": "v", "x": "s",
}

# written vowel nucleus -> phone
_NUCLEI = {
    "iê": "iə", "yê": "iə", "ia": "iə", "ya": "iə", "uô": "uə", "ua": "uə",
    "ươ": "yə", "ưa": "yə",
    "a": "aː", "ă": "a", "â": "ə", "e": "ɛ", "ê": "e", "i": "i", "y": "i",
    "o": "ɔ", "oo": "ɔ", "ô": "o", "ơ": "əː", "u": "u", "ư": "y",
}
_CODAS = {"": "", "m": "m", "n": "n", "ng": "ŋ", "nh": "ɲ", "p": "p", "t": "t̪",
          "c": "k", "ch": "c", "i": "j", "y": "j", "o": "w", "u": "w"}
_VOWELS = "aăâeêioôơuưy"


@dataclass(frozen=True)
class Syllable:
    onset: str
    glide: str
    nucleus: str
    coda: str
    tone: str

    def phones(self):
        """eSpeak-style symbol string. Tone follows the vowel, before the coda."""
        return f"{self.onset}{self.glide}ˈ{self.nucleus}{TONE_SYMBOL[self.tone]}{self.coda}"


def split_tone(word):
    """'việc' -> ('viêc', 'nang')."""
    tone, out = "ngang", []
    for ch in unicodedata.normalize("NFD", word):
        if ch in _MARKS:
            tone = _MARKS[ch]
        else:
            out.append(ch)
    return unicodedata.normalize("NFC", "".join(out)), tone


def parse(word):
    """Parse one written syllable. Returns None if it is not Vietnamese spelling."""
    base, tone = split_tone(word.lower())
    onset, rime = "", base
    for o in sorted(_ONSETS, key=len, reverse=True):
        if base.startswith(o):
            onset, rime = o, base[len(o):]
            break
    glide = ""
    if onset == "gi":
        if not rime:                       # gì, gí
            rime = "i"
        elif rime[0] not in _VOWELS:       # gìn, gìm
            rime = "i" + rime
        elif rime.startswith("ê"):         # giết, giêng: the i is shared
            rime = "i" + rime
    if onset == "qu":
        glide = "w"
    elif len(rime) > 1 and (
        (rime[0] == "o" and rime[1] in "aăe") or (rime[0] == "u" and rime[1] in "yêơâ")
    ):
        glide, rime = "w", rime[1:]

    nucleus = coda = None
    for n in (rime[:2], rime[:1]):
        if n in _NUCLEI and rime[len(n):] in _CODAS:
            nucleus, coda = n, rime[len(n):]
            break
    if nucleus is None:
        return None

    n, c = _NUCLEI[nucleus], _CODAS[coda]
    if coda in ("y", "u") and nucleus == "a":      # ay, au: short a (ai, ao are long)
        n = "a"
    if coda in ("nh", "ch"):
        if nucleus == "a":                         # anh, ach
            n = "e-"
    if coda == "ng" and nucleus == "oo":           # xoong keeps a plain ɔ
        c = "ŋ"
    # eSpeak notation, so the borrowed model reads these as it was trained to
    if n == "iə" and c:                            # iê before a coda
        n = "iɛ"
    if coda == "c" and n not in ("ɔ", "o"):
        c = "c"
    if nucleus == "â" and coda == "y":
        n, c = "əɪ", ""                            # the tone follows the whole ây
    if nucleus == "ư" and coda == "u":             # Hanoi: ưu sounds like iu
        n = "i"
    if onset == "qu" and rime.startswith("ô"):     # quốc
        glide, n, c = "", "uə", "c"

    # codas that a written syllable cannot end in
    if (coda in ("i", "y") and _NUCLEI[nucleus] in ("i", "iə", "e", "ɛ")) or (
            coda == "u" and _NUCLEI[nucleus] in ("u", "uə", "o", "ɔ")):
        return None
    if tone not in ("sac", "nang") and coda in ("p", "t", "c", "ch"):
        return None                                # stop codas only take sắc or nặng
    return Syllable(_ONSETS[onset] if onset else "", glide, n, c, tone)


# Names of letters, for abbreviations and words that are not Vietnamese.
LETTERS = {
    "a": "a", "b": "bê", "c": "xê", "d": "dê", "đ": "đê", "e": "e", "f": "ép", "g": "gờ",
    "h": "hát", "i": "i", "j": "gi", "k": "ca", "l": "lờ", "m": "mờ", "n": "nờ", "o": "o",
    "p": "pê", "q": "quy", "r": "rờ", "s": "ét", "t": "tê", "u": "u", "v": "vê",
    "w": "vê kép", "x": "ích", "y": "i", "z": "dét",
}


def syllables(word):
    """One written word -> list of Syllables; unknown words are spelled out."""
    s = parse(word)
    if s:
        return [s]
    out = []
    for ch in split_tone(word.lower())[0]:
        name = LETTERS.get(ch)
        if name:
            out.extend(parse(w) for w in name.split())
    return out


def phonemize(text):
    """Text -> phone string with spaces and punctuation, after normalisation."""
    out = []
    for token in re.findall(r"[^\W\d_]+|[.,!?;:]", normalize(text)):
        if token in ".,!?;:":
            if out:
                out[-1] += token
        else:
            out.extend(s.phones() for s in syllables(token))
    return " ".join(out)
