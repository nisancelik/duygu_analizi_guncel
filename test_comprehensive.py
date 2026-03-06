# -*- coding: utf-8 -*-
"""
Kapsamli test: Turkce, Ingilizce, teknik terimler, coklu hisse.
"""
from hibrit_sistem import HibritDuyguAnalizi
from hisse_bazli_analiz import analyze_tweet_by_ticker

# (yorum, beklenen_dil, beklenen_sinif veya dict {TICKER: sinif}, beklenen_model_notu)
TEST_CASES = [
    # Turkce tek hisse
    ("THYAO harika yukselis gosterdi!", "tr", "pozitif", "berturk"),
    ("ASELS batti, kacin!", "tr", "negatif", "berturk"),
    # Ingilizce - teknik analiz
    ("$AAPL look for breakout", "en", "pozitif", "teknik"),
    ("retest of 137-139 zone is a buy!", "en", "pozitif", "teknik"),
    # Ingilizce - normal finans
    ("Apple reported strong earnings", "en", "pozitif", "finbert"),
    # Coklu hisse - karma duygu (Ingilizce)
    ("Soros bought $MSFT +161k, sold $SNOW", "en", {"MSFT": "pozitif", "SNOW": "negatif"}, "coklu"),
    # Turkce coklu hisse
    ("$THYAO aldim, $ASELS sattim", "tr", {"THYAO": "pozitif", "ASELS": "negatif"}, "coklu"),
]


def test_hibrit():
    print("\n--- HIBRIT TEK YORUM TESTLERI ---")
    hibrit = HibritDuyguAnalizi()
    for yorum, bek_dil, bek_sinif, bek_model in TEST_CASES:
        if isinstance(bek_sinif, dict):
            continue
        r = hibrit.analiz_et(yorum, mod="auto")
        ok = r["sinif"] == bek_sinif
        print(f"  {'[OK]' if ok else '[?]'} {yorum[:50]}...")
        print(f"      Sonuc: {r['sinif']} (beklenen: {bek_sinif}) | dil={r.get('dil')} model={r.get('model')}")


def test_coklu_hisse():
    print("\n--- COKLU HISSE TESTLERI ---")
    for yorum, bek_dil, bek_sinif, _ in TEST_CASES:
        if not isinstance(bek_sinif, dict):
            continue
        results = analyze_tweet_by_ticker(yorum)
        print(f"\n  Tweet: {yorum}")
        for tik, bek in bek_sinif.items():
            r = results.get(tik, {})
            sinif = r.get("sinif", "")
            ok = sinif == bek
            print(f"    {'[OK]' if ok else '[?]'} {tik}: {sinif} (beklenen: {bek})")


def main():
    print("=" * 60)
    print("KAPSAMLI DUYGU ANALIZI TESTI")
    print("=" * 60)
    test_hibrit()
    test_coklu_hisse()
    print("\n" + "=" * 60)
    print("Test tamamlandi!")
    print("=" * 60)


if __name__ == "__main__":
    main()
