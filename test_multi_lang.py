# -*- coding: utf-8 -*-
"""
Çoklu dil duygu analizi testi: Türkçe + İngilizce yorumlar
"""
from multi_language_sentiment import get_multi_lang_sentiment

# (yorum, beklenen_dil, beklenen_sinif)
TEST_YORUMLAR = [
    ("THYAO harika yükseliş gösterdi!", "tr", "pozitif"),
    ("ASELS battı, kaçın!", "tr", "negatif"),
    ("Soros bought $MSFT +161k shares", "en", "pozitif"),
    ("Apple stock is crashing", "en", "negatif"),
    ("Market is sideways", "en", "nötr"),
    ("$AAPL strong buy signal", "en", "pozitif"),
    ("EREGL biraz yatay gidiyor", "tr", "nötr"),
]


def main():
    print("=" * 60)
    print("ÇOKLU DİL DUYGU ANALİZİ TESTİ")
    print("=" * 60)

    ml = get_multi_lang_sentiment()

    print("\n" + "-" * 60)
    print("TEST SONUÇLARI")
    print("-" * 60)

    for yorum, beklenen_dil, beklenen_sinif in TEST_YORUMLAR:
        r = ml.analyze(yorum)
        durum = "[OK]" if r["sinif"] == beklenen_sinif else "[?]"
        print(f"\n{durum} Yorum: {yorum[:60]}...")
        print(f"   Dil: {r['dil']} (beklenen: {beklenen_dil})")
        print(f"   Sınıf: {r['sinif'].upper()} (beklenen: {beklenen_sinif})")
        print(f"   Model: {r['model']} | Güven: %{r['guven']}")

    print("\n" + "=" * 60)
    print("Test tamamlandı!")
    print("=" * 60)


if __name__ == "__main__":
    main()
