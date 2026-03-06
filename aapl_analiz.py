# -*- coding: utf-8 -*-
import pandas as pd
from hibrit_sistem import HibritDuyguAnalizi

# Ham veri: AAPL_raw.csv1.csv veya AAPL_raw.csv
CSV_PATH = "AAPL_raw.csv1.csv"
OUT_DIR = "analizler"
OUT_FILE = "AAPL_analiz_sonuc.csv"


def _tahmin_kolonunu_bul(df):
    adaylar = ["yorum", "text", "tweet", "content", "body", "comment", "review"]
    kolonlar_kucuk = {str(c).lower(): c for c in df.columns}
    for a in adaylar:
        if a in kolonlar_kucuk:
            return kolonlar_kucuk[a]
    raise ValueError(
        f"Metin kolonu bulunamadı. Adaylar: {adaylar}\nKolonlar: {list(df.columns)}"
    )


def main():
    print("=" * 60)
    print("AAPL YORUMLARI - HİBRİT DUYGU ANALİZİ")
    print("=" * 60)

    try:
        df = pd.read_csv(CSV_PATH)
    except FileNotFoundError:
        print(f"Hata: '{CSV_PATH}' bulunamadı. CSV_PATH'i güncelle veya dosyayı koy.")
        return

    if df.empty:
        print("Uyarı: CSV boş.")
        return

    metin_kolonu = _tahmin_kolonunu_bul(df)
    print(f"Metin kolonu: '{metin_kolonu}'")

    df[metin_kolonu] = df[metin_kolonu].astype(str)
    print("Hibrit model yükleniyor...")
    hibrit = HibritDuyguAnalizi()

    def analiz_fonk(metin):
        sonuc = hibrit.analiz_et(metin, mod="auto")
        return pd.Series({
            "sinif": sonuc.get("sinif", ""),
            "yontem": sonuc.get("yontem", ""),
            "guven": sonuc.get("guven", 0),
        })

    print("Yorumlar analiz ediliyor...")
    tahminler = df[metin_kolonu].apply(analiz_fonk)
    df_son = pd.concat([df, tahminler], axis=1)

    import os
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, OUT_FILE)
    df_son.to_csv(out_path, index=False, encoding="utf-8-sig")

    print("=" * 60)
    print(f"Tamamlandı: {out_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
