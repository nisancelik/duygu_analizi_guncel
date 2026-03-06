# -*- coding: utf-8 -*-
"""
Hisse bazlı duygu analizi: Her tweet'teki her hisse için ayrı satır + sinif.
Girdi/çıktı: analizler/ klasöründe.
"""
import os
import re
import pandas as pd
from hibrit_sistem import HibritDuyguAnalizi

# analizler klasöründeki dosyalar
GIRDI_DOSYA = os.path.join("analizler", "AAPL_analiz_sonuc.csv")
CIKTI_DOSYA = os.path.join("analizler", "AAPL_hisse_bazli_analiz.csv")


def analyze_tweet_by_ticker(tweet_text: str, hibrit=None):
    """
    Bir tweet'teki her $TICKER için ayri duygu analizi.
    MSFT pozitif, SNOW negatif gibi coklu hisse farkli duygu destegi.
    """
    if hibrit is None:
        hibrit = HibritDuyguAnalizi()
    tickers = list({m.group(1).upper() for m in re.finditer(r"\$([A-Za-z]{1,7})\b", tweet_text)})
    if not tickers:
        return {}
    results = {}
    for tik in sorted(tickers):
        cumle = _ticker_cumlesi(tweet_text, tik)
        sonuc = hibrit.analiz_et(cumle, mod="auto")
        sinif = sonuc.get("sinif", "")
        duzelt = _kural_ile_duygu_duzelt(cumle, sinif, tweet_text)
        results[tik] = {
            "cumle": cumle,
            "sinif": duzelt,
            "guven": sonuc.get("guven", 0),
            "yontem": sonuc.get("yontem", ""),
            "dil": sonuc.get("dil", ""),
            "model": sonuc.get("model", ""),
        }
    return results

_SINIF_GORSEL = {
    "pozitif": "POZITIF",
    "negatif": "NEGATIF",
    "nötr": "NOTR",
    "notr": "NOTR",
    "belirlenemedi": "BELIRSIZ",
}


def _tickerleri_bul(metin: str) -> list:
    if not isinstance(metin, str):
        return []
    semboller = {m.group(1).upper() for m in re.finditer(r"\$([A-Za-z]{1,7})\b", metin)}
    return sorted(semboller)


def _ticker_cumlesi(metin: str, ticker: str) -> str:
    """
    Ticker'a ozel baglam cikar. Coklu hisse varsa (MSFT aldı, SNOW sattı)
    her ticker icin ilgili cumle/klauz ayri analiz edilir.
    """
    if not isinstance(metin, str) or not metin.strip():
        return metin or ""
    t_upper = ticker.upper()
    ticker_ref = rf"\${re.escape(t_upper)}\b|\b{re.escape(t_upper)}\b"

    # 1. Virgul/noktalı virgul ile bol - her klauz ayri duygu tasiyabilir
    klauzlar = re.split(r"[,;]", metin)
    for k in klauzlar:
        k = k.strip()
        if not k:
            continue
        if re.search(ticker_ref, k):
            # Ticker bu klauzda, onu dondur
            return k.strip()

    # 2. Virgul yoksa cumlelere bol (nokta, soru, unlem)
    parcalar = re.split(r"(?<=[\.\?\!\n])\s+", metin)
    hedefler = []
    for p in parcalar:
        if not p.strip():
            continue
        if re.search(ticker_ref, p):
            hedefler.append(p.strip())
    if hedefler:
        return " ".join(hedefler)
    return metin.strip()


def _kural_ile_duygu_duzelt(cumle: str, sinif: str, tam_metin: str = "") -> str:
    """Cumle (ticker baglami) veya tam metinde guclu sinyal varsa duzelt. Coklu hisse icin cumle oncelikli."""
    c = (cumle or "").lower()
    t_fallback = ((tam_metin or "")[:500]).lower()
    pozitif_kelimeler = [
        "aldı", "aldi", "aldım", "aldim", "alındı", "bought", "added", "ekledi",
        "artırdı", "arttı", "yükseldi", "topluyor", "never bet against", "bet against",
        "bullish", "strong buy", "buy signal", "to the moon", "greatest", "outperform",
        "breakout", "break out", "uptrend", "rally", "bounce", "accumulate",
        "in waiting", "in the making", "on the rise", "up and coming",
        "set to be", "going to be", "trillion dollar",
    ]
    negatif_kelimeler = [
        "sattı", "satti", "sattım", "sattim", "satıldı", "sold", "reduced",
        "azalttı", "çıkıldı", "dump", "bearish", "crashing", "crash", "sell the news",
        "underperform", "breakdown", "break down", "downtrend",
    ]
    # Once cumle (ticker baglami) - coklu hisse icin dogru sonuc
    pos_c = any(k in c for k in pozitif_kelimeler)
    neg_c = any(k in c for k in negatif_kelimeler)
    if pos_c and not neg_c:
        return "pozitif"
    if neg_c and not pos_c:
        return "negatif"
    # Cumle belirsizse tam metni kontrol et
    t = c + " " + t_fallback
    pos = any(k in t for k in pozitif_kelimeler)
    neg = any(k in t for k in negatif_kelimeler)
    if pos and not neg:
        return "pozitif"
    if neg and not pos:
        return "negatif"
    return sinif


def main():
    print("=" * 60)
    print("HİSSE BAZLI DUYGU ANALİZİ")
    print("=" * 60)

    if not os.path.isfile(GIRDI_DOSYA):
        print(f"Hata: '{GIRDI_DOSYA}' bulunamadı. Önce: python aapl_analiz.py")
        return

    df = pd.read_csv(GIRDI_DOSYA)
    if df.empty:
        print("Uyarı: Girdi boş.")
        return
    if "content" not in df.columns:
        print("Hata: 'content' kolonu yok.")
        return

    print("Hibrit model yükleniyor...")
    hibrit = HibritDuyguAnalizi()
    satirlar = []

    for _, row in df.iterrows():
        metin = row["content"]
        ana_id = row.get("id")
        tickers = _tickerleri_bul(metin)
        if not tickers and isinstance(row.get("symbol"), str) and row["symbol"].strip():
            tickers = [row["symbol"].strip().upper()]
        if not tickers:
            continue

        for tik in tickers:
            cumle = _ticker_cumlesi(metin, tik)
            sonuc = hibrit.analiz_et(cumle, mod="auto")
            sinif = sonuc.get("sinif", "")
            yontem = sonuc.get("yontem", "")
            guven = sonuc.get("guven", 0)
            dil = sonuc.get("dil", "")
            model = sonuc.get("model", "")
            duzeltilmis_sinif = _kural_ile_duygu_duzelt(cumle, sinif, metin)
            sinif_gorsel = _SINIF_GORSEL.get(duzeltilmis_sinif, duzeltilmis_sinif)
            satirlar.append({
                "id": ana_id,
                "ticker": tik,
                "yorum": metin,
                "cumle": cumle,
                "sinif": duzeltilmis_sinif,
                "sinif_gorsel": sinif_gorsel,
                "yontem": yontem,
                "guven": guven,
                "dil": dil,
                "model": model,
            })

    if not satirlar:
        print("Uyarı: Hiç hisse bulunamadı.")
        return

    os.makedirs(os.path.dirname(CIKTI_DOSYA), exist_ok=True)
    pd.DataFrame(satirlar).to_csv(CIKTI_DOSYA, index=False, encoding="utf-8-sig")
    print(f"Tamamlandı: {CIKTI_DOSYA} ({len(satirlar)} satır)")


if __name__ == "__main__":
    main()
