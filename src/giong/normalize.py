"""Write numbers, dates, times, money and units as Northern Vietnamese words."""
import re
import unicodedata

DIGITS = "không một hai ba bốn năm sáu bảy tám chín".split()


def _tens(n, full):
    """0..99. `full` means hundreds came before, so a lone unit needs 'linh'."""
    t, u = divmod(n, 10)
    if t == 0:
        return ["linh", DIGITS[u]] if full and u else ([DIGITS[u]] if u else [])
    words = ["mười"] if t == 1 else [DIGITS[t], "mươi"]
    if u == 1 and t > 1:
        words.append("mốt")
    elif u == 4 and t > 1:
        words.append("tư")
    elif u == 5:
        words.append("lăm")
    elif u:
        words.append(DIGITS[u])
    return words


def _group(n, full):
    """0..999. `full` means a higher group came before."""
    h, rest = divmod(n, 100)
    words = [DIGITS[h], "trăm"] if h or (full and n) else []
    return words + _tens(rest, bool(words))


def _number(n, full=False):
    if n >= 10**9:
        high, low = divmod(n, 10**9)
        return _number(high, full) + ["tỷ"] + (_number(low, True) if low else [])
    words = []
    for size, name in ((10**6, "triệu"), (10**3, "nghìn"), (1, "")):
        g = n // size % 1000
        if g:
            words += _group(g, full or bool(words)) + ([name] if name else [])
    return words


def number(n):
    return " ".join(_number(n)) if n else "không"


def digits(s):
    return " ".join(DIGITS[int(c)] for c in s)


def integer(s):
    """A digit string; leading zeros (phone numbers, codes) are read one by one."""
    s = s.replace(".", "")
    if len(s) > 1 and s[0] == "0" or len(s) > 15:
        return digits(s)
    return number(int(s))


def _month(m):
    return "tư" if m == 4 else number(m)


def _date(d, m, y=None):
    words = f"{number(d)} tháng {_month(m)}"
    return words + (f" năm {number(y)}" if y else "")


_INT = r"\d{1,3}(?:\.\d{3})+(?!\d)|\d+"          # 25000 or 25.000
_NUM = rf"(?:{_INT})(?:,\d+)?"                   # comma is the decimal mark
_UNITS = {
    "km/h": "ki lô mét trên giờ", "km": "ki lô mét", "cm": "xen ti mét", "mm": "mi li mét",
    "m": "mét", "kg": "ki lô gam", "g": "gam", "ml": "mi li lít", "l": "lít",
    "%": "phần trăm", "°C": "độ xê", "đ": "đồng", "VND": "đồng", "VNĐ": "đồng", "USD": "đô la",
    "GB": "ghi ga bai", "MB": "mê ga bai",
}
_UNIT = "|".join(sorted(map(re.escape, _UNITS), key=len, reverse=True))
_ABBREV = {"TP.HCM": "thành phố Hồ Chí Minh", "TP.": "thành phố ", "UBND": "uỷ ban nhân dân"}


def _decimal(s):
    whole, _, frac = s.partition(",")
    out = integer(whole)
    if frac:
        out += " phẩy " + (digits(frac) if frac[0] == "0" or len(frac) > 2 else number(int(frac)))
    return out


def _valid(d, m):
    return 1 <= d <= 31 and 1 <= m <= 12


def normalize(text):
    t = unicodedata.normalize("NFC", text)
    for k, v in _ABBREV.items():
        t = t.replace(k, v)

    def full_date(m):
        d, mo, y = int(m[2]), int(m[3]), int(m[4])
        if not _valid(d, mo):
            return m[0]
        return (m[1] or "ngày ") + _date(d, mo, y)

    t = re.sub(r"(?i)\b((?:ngày|mùng)\s+)?(?<![\d/])(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", full_date, t)
    # d/m alone is a date only after a date word; otherwise it may be a fraction
    t = re.sub(
        r"(?i)\b((?:ngày|mùng|hôm|sáng|chiều|tối)\s+)(\d{1,2})/(\d{1,2})(?![\d/])",
        lambda m: m[1] + _date(int(m[2]), int(m[3])) if _valid(int(m[2]), int(m[3])) else m[0], t)
    t = re.sub(
        r"(?i)\b(tháng\s+)(\d{1,2})/(\d{4})\b",
        lambda m: f"{m[1]}{_month(int(m[2]))} năm {number(int(m[3]))}", t)
    t = re.sub(r"(?i)\b(tháng\s+)4\b(?![.,]\d)", r"\1tư", t)
    # times: 14h30, 14:30, 8h
    t = re.sub(
        r"\b([01]?\d|2[0-3])(?:h|:)([0-5]\d)\b",
        lambda m: f"{number(int(m[1]))} giờ" + (f" {number(int(m[2]))} phút" if int(m[2]) else ""), t)
    t = re.sub(r"\b([01]?\d|2[0-3])h\b", lambda m: f"{number(int(m[1]))} giờ", t)
    # ranges: 5-10, 5–10
    t = re.sub(r"(?<=\d)\s*[–-]\s*(?=\d)", " đến ", t)
    # ordinals
    t = re.sub(r"(?i)\b(thứ\s+)(1|4)\b(?![.,]\d)", lambda m: m[1] + ("nhất" if m[2] == "1" else "tư"), t)
    # number followed by a unit
    t = re.sub(rf"({_NUM})\s?({_UNIT})(?![^\W\d_])", lambda m: f"{_decimal(m[1])} {_UNITS[m[2]]}", t)
    t = re.sub(r"(\d+)/(\d+)", lambda m: f"{integer(m[1])} trên {integer(m[2])}", t)
    t = re.sub(_NUM, lambda m: " " + _decimal(m[0]) + " ", t)
    t = re.sub(r"\s+([.,!?;:])", r"\1", t)
    return " ".join(t.split()).lower()
