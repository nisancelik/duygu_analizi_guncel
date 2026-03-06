# -*- coding: utf-8 -*-
"""
Teknik analiz terimlerini tanıyan kelime sözlüğü.
Finans modellerinin kaçırdığı breakout, buy, resistance break vb. terimleri yakalar.
"""
import re

# Trend - yükseliş + gelecek potansiyel
POZITIF_TEKNIK = [
    "breakout", "uptrend", "bullish", "rally", "ralli",
    "bounce", "support holding", "moon", "rocket", "pump",
    "higher high", "new high", "breakthrough", "resistance break",
    "bullish divergence", "golden cross", "accumulation",
    "strong buy", "outperform", "buy signal", "buy the dip",
    "buy!", "buy ", "long ", "accumulate", "add position",
    "enter long", "target", "positive outlook", "bullish sentiment",
    "break out", "breaking out", "look for breakout", "new breakout",
    "retest.*buy", "zone is a buy", "support.*buy",
    # Gelecek potansiyel ifadeleri
    "in waiting", "in the making", "on the rise", "up and coming",
    "set to be", "going to be", "is to be", "trillion dollar",
]

# Trend - düşüş
NEGATIF_TEKNIK = [
    "breakdown", "downtrend", "bearish", "crash", "dump",
    "resistance", "falling knife", "collapse", "death cross",
    "lower low", "new low", "support break", "bearish divergence",
    "distribution", "strong sell", "underperform", "sell signal",
    "sell!", "sell ", "short ", "exit", "avoid", "reduce",
    "negative outlook", "bearish sentiment", "break down",
    "breaking down", "sell the news",
]

# Yatay / bekle
NOTR_TEKNIK = [
    "sideways", "consolidation", "range-bound", "range bound",
    "wait and see", "neutral", "hold", "chop", "choppy",
    "consolidating", "ranging", "flat",
]


def _metin_temizle(metin: str) -> str:
    if not metin:
        return ""
    return re.sub(r"[^\w\s]", " ", str(metin).lower())


def check_technical_keywords(yorum: str) -> str | None:
    """
    Teknik analiz terimlerine göre sınıf döndür.
    Bulunamazsa None.
    """
    t = _metin_temizle(yorum)
    if not t or len(t) < 3:
        return None

    pos_count = 0
    neg_count = 0
    notr_count = 0

    for p in POZITIF_TEKNIK:
        if re.search(p.replace(" ", r"\s+"), t):
            pos_count += 1
    for n in NEGATIF_TEKNIK:
        if re.search(n.replace(" ", r"\s+"), t):
            neg_count += 1
    for no in NOTR_TEKNIK:
        if re.search(no.replace(" ", r"\s+"), t):
            notr_count += 1

    if pos_count > neg_count and pos_count > notr_count:
        return "pozitif"
    if neg_count > pos_count and neg_count > notr_count:
        return "negatif"
    if notr_count > pos_count and notr_count > neg_count:
        return "nötr"
    if pos_count > 0 and neg_count == 0:
        return "pozitif"
    if neg_count > 0 and pos_count == 0:
        return "negatif"
    return None


def calculate_keyword_confidence(yorum: str) -> float:
    """
    Teknik terim bulunduysa 0-100 güven skoru.
    Ne kadar çok/net terim varsa o kadar yüksek.
    """
    t = _metin_temizle(yorum)
    if not t:
        return 0.0

    found = []
    for p in POZITIF_TEKNIK + NEGATIF_TEKNIK + NOTR_TEKNIK:
        if re.search(p.replace(" ", r"\s+"), t):
            found.append(p)

    if not found:
        return 0.0
    # 1 terim: 60, 2: 75, 3+: 85-95
    n = len(found)
    if n >= 3:
        return 90.0
    if n == 2:
        return 78.0
    return 65.0


def get_technical_signal(yorum: str) -> dict:
    """
    Detaylı teknik analiz sonucu.
    """
    sinif = check_technical_keywords(yorum)
    guven = calculate_keyword_confidence(yorum)
    t = _metin_temizle(yorum)
    bulunan = []
    for p in POZITIF_TEKNIK + NEGATIF_TEKNIK + NOTR_TEKNIK:
        if re.search(p.replace(" ", r"\s+"), t):
            bulunan.append(p)
    return {
        "sinif": sinif,
        "guven": guven,
        "bulunan_kelimeler": bulunan,
    }
