import pytest

from giong.g2p import parse, phonemize, syllables
from giong.normalize import normalize, number


@pytest.mark.parametrize("word,tone", [
    ("ma", "ngang"), ("mà", "huyen"), ("má", "sac"), ("mả", "hoi"), ("mã", "nga"), ("mạ", "nang"),
])
def test_six_tones(word, tone):
    assert parse(word).tone == tone


def test_tone_mark_position_does_not_matter():
    assert parse("hòa") == parse("hoà")
    assert parse("thủy") == parse("thuỷ")


@pytest.mark.parametrize("a,b", [
    ("da", "gia"), ("da", "ra"), ("sa", "xa"), ("cha", "tra"), ("ca", "ka"), ("ly", "li"), ("lưu", "liu"),
])
def test_northern_mergers(a, b):
    assert parse(a) == parse(b)


@pytest.mark.parametrize("word,phones", [
    ("đi", "ɗˈi"), ("ta", "t̪ˈaː"), ("tha", "tˈaː"), ("nghề", "ŋˈe2"), ("nhà", "ɲˈaː2"),
    ("khỏe", "xwˈɛ4"), ("quý", "kwˈiɜ"), ("quốc", "kˈuəɜc"), ("gì", "zˈi2"), ("giết", "zˈiɛɜt̪"),
    ("việc", "vˈiɛ6c"), ("được", "ɗˈyə6c"), ("mía", "mˈiəɜ"), ("anh", "ˈe-ɲ"), ("sách", "sˈe-ɜc"),
    ("học", "hˈɔ6k"), ("không", "xˈoŋ"), ("hai", "hˈaːj"), ("hay", "hˈaj"), ("sao", "sˈaːw"),
    ("sau", "sˈaw"), ("đấy", "ɗˈəɪɜ"), ("người", "ŋˈyə2j"), ("khuya", "xwˈiə"), ("xoong", "sˈɔŋ"),
])
def test_syllable(word, phones):
    assert parse(word).phones() == phones


@pytest.mark.parametrize("word", ["facebook", "wifi", "abc", "màt", "str"])
def test_not_vietnamese(word):
    assert parse(word) is None


def test_unknown_word_is_spelled_out():
    assert syllables("TV") == syllables("tê") + syllables("vê")


@pytest.mark.parametrize("n,words", [
    (0, "không"), (5, "năm"), (10, "mười"), (11, "mười một"), (15, "mười lăm"), (21, "hai mươi mốt"),
    (24, "hai mươi tư"), (25, "hai mươi lăm"), (100, "một trăm"), (105, "một trăm linh năm"),
    (115, "một trăm mười lăm"), (1005, "một nghìn không trăm linh năm"),
    (2027, "hai nghìn không trăm hai mươi bảy"), (25000, "hai mươi lăm nghìn"),
    (1000000, "một triệu"), (1000050, "một triệu không trăm năm mươi"),
    (2_500_000_000, "hai tỷ năm trăm triệu"),
])
def test_number(n, words):
    assert number(n) == words


@pytest.mark.parametrize("text,words", [
    ("ngày 2/9/1945", "ngày hai tháng chín năm một nghìn chín trăm bốn mươi lăm"),
    ("Hôm 30/4, trời đẹp", "hôm ba mươi tháng tư, trời đẹp"),
    ("15-4-2027", "ngày mười lăm tháng tư năm hai nghìn không trăm hai mươi bảy"),
    ("tháng 4", "tháng tư"), ("thứ 4", "thứ tư"), ("thứ 1", "thứ nhất"),
    ("lúc 14h30", "lúc mười bốn giờ ba mươi phút"), ("8:05", "tám giờ năm phút"), ("7h", "bảy giờ"),
    ("25.000đ", "hai mươi lăm nghìn đồng"), ("3,5 km", "ba phẩy năm ki lô mét"),
    ("3,05%", "ba phẩy không năm phần trăm"), ("32°C", "ba mươi hai độ xê"),
    ("5-10 phút", "năm đến mười phút"), ("1/2", "một trên hai"),
    ("0912 345", "không chín một hai ba trăm bốn mươi lăm"),
    ("5 người", "năm người"), ("TP.HCM", "thành phố hồ chí minh"),
])
def test_normalize(text, words):
    assert normalize(text) == words


def test_phonemize_sentence():
    assert phonemize("Đi 2 km.") == "ɗˈi hˈaːj kˈi lˈo mˈɛɜt̪."
