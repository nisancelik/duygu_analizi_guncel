import re
from main import GelistirilmisBorsaDuyguAnalizi
from multi_language_sentiment import get_multi_lang_sentiment, detect_language
from technical_keywords import get_technical_signal

# Selamlasma/rastgele - bunlar sadece bunlardan olusuyorsa belirlenemedi
_RASTGELE_KELIMELER = {
    "selam", "merhaba", "canım", "canim", "nasılsın", "nasilsin", "naber", "hey",
    "hi", "hello", "bye", "güle", "gule", "tamam", "ok", "evet", "hayır", "hayir",
    "iyi", "günler", "gunler", "akşam", "aksam", "gece", "ne", "var", "haber",
    "aslan", "kral", "reis", "dostum", "abi", "kardeş", "kardes",
}

# Borsa/finans terimi - TR + EN + TICKER DESENI ($AAPL, #BTC vb)
_BORSA_TERIMLERI = {
    "hisse", "borsa", "yatırım", "yatirim", "fiyat", "piyasa", "analiz", "alım", "alim",
    "satış", "satis", "temettü", "temettu", "portföy", "portfoy", "kar", "zarar", "marj",
    "bilanço", "bilanco", "performans", "talep", "ihracat", "üretim", "uretim",
    "değerleme", "degerleme", "ralli", "düşüş", "dusus", "yükseliş", "yukselis",
    "destek", "direnç", "direnc", "trend", "momentum", "sipariş", "siparis",
    "yükselecek", "yukselecek", "düşecek", "dusecek", "çarpan", "carpan",
    "iştirak", "istirak", "yatay", "seyir", "akışı", "akis", "hedef",
    # İngilizce finans terimleri
    "stock", "share", "shares", "price", "target", "market", "trading", "trade",
    "buy", "sell", "bullish", "bearish", "call", "put", "premium", "beta",
    "dividend", "earnings", "revenue", "profit", "crash", "rally", "pump", "dump",
    "long", "short", "invest", "investor", "portfolio", "volatility", "iv",
}
# Ekisiz de gecer (direncini, yükselişte, destekten vb)
_BORSA_ALT_IFADE = ["direnc", "destek", "hedef", "yükseliş", "yukselis", "düşüş", "dusus"]

# but/ancak/ama sonrasi daha onemli (%70) - pivot kelimeler
_ANCAK_PIVOT = [" but ", " however ", " ancak ", " ama ", " fakat ", " olsa da ", " although "]


def _split_at_ancak(yorum: str) -> tuple:
    """
    Pivot kelimesinde bol. Sonuc: (oncesi, sonrasi).
    But/ancak sonrasi %70 agirlikli - asil mesaj orada.
    """
    if not yorum or not str(yorum).strip():
        return (None, None)
    t = " " + str(yorum).lower() + " "
    pivot_idx = -1
    pivot_len = 0
    for p in _ANCAK_PIVOT:
        idx = t.rfind(p)
        if idx >= 0 and (pivot_idx < 0 or idx > pivot_idx):
            pivot_idx = idx
            pivot_len = len(p)
    if pivot_idx < 0:
        return (None, None)
    # t'de idx; orijinal yorumda idx-1 (onundeki bosluk yuzunden)
    before = yorum[:pivot_idx - 1].strip()
    after = yorum[pivot_idx - 1 + pivot_len:].strip()
    if len(after) < 5:
        return (None, None)
    return (before, after)

def _anlamli_yorum_mu(yorum):
    """URL, link veya anlamsiz girdi mi? Duygu analizi yapilamazsa False"""
    if not yorum or not str(yorum).strip():
        return False
    t = str(yorum).strip().lower()
    # Sadece URL/link
    if re.match(r'^https?://\S+$', t) or re.match(r'^www\.\S+$', t):
        return False
    if len(t.split()) <= 2 and ('http' in t or 'www.' in t or '.com' in t):
        return False
    return True

def _rastgele_soz_mu(yorum):
    """Sadece selamlasma/rastgele soz mu? Oyleyse True -> belirlenemedi."""
    if not yorum or not str(yorum).strip():
        return True
    t = str(yorum).strip().lower()
    t = re.sub(r'[^\w\s]', ' ', t)
    kelimeler = [w for w in t.split() if len(w) > 1]
    if len(kelimeler) <= 3 and all(w in _RASTGELE_KELIMELER for w in kelimeler):
        return True
    if len(kelimeler) == 1 and kelimeler[0] in _RASTGELE_KELIMELER:
        return True
    return False

def _borsa_terimi_var_mi(yorum):
    """Borsa/finans terimi VEYA hisse/kripto kodu (3-7 buyuk harf) var mi?"""
    if not yorum or not str(yorum).strip():
        return False
    t = str(yorum).strip().lower()
    t_clean = re.sub(r'[^\w\s]', ' ', t)
    kelimeler = set(t_clean.split())
    # 1. Finans terimi (liste)
    for b in _BORSA_TERIMLERI:
        if b in kelimeler:
            return True
    if "yapı" in kelimeler and "kredi" in kelimeler:
        return True
    # 2. Alt ifade (direncini, destekten, hedef 48k)
    for alt in _BORSA_ALT_IFADE:
        if alt in t:
            return True
    # 3. Hisse/kripto kodu: $AAPL, #BTC, veya bosluktan sonra AAPL
    for m in re.finditer(r'\$([A-Za-z]{2,7})\b', yorum):
        if m.group(1).lower() not in _RASTGELE_KELIMELER:
            return True
    for m in re.finditer(r'(?:#|^|\s)([A-Z]{3,7})\b', yorum):
        kod = m.group(1).lower()
        if kod not in _RASTGELE_KELIMELER:
            return True
    return False

class HibritDuyguAnalizi:
    def __init__(self):
        print("Hibrit sistem başlatılıyor...")
        
        self.kelime_model = GelistirilmisBorsaDuyguAnalizi()
        print("Kelime bazlı model hazır")

        self.berturk_model = get_multi_lang_sentiment()  # BERTurk + FinBERT (dil tespiti)
        print("Hibrit sistem hazır")

    def analiz_et (self, yorum, mod="auto"):
        # URL, link veya anlamsiz girdi -> belirlenemedi
        if not _anlamli_yorum_mu(yorum):
            return {"sinif": "belirlenemedi", "yontem": "girdi gecersiz (URL/link veya anlamsiz)", "guven": 0}
        # Selamlasma/rastgele VEYA borsa terimi yok -> belirlenemedi
        if _rastgele_soz_mu(yorum):
            return {"sinif": "belirlenemedi", "yontem": "selamlasma veya rastgele metin", "guven": 0}
        if not _borsa_terimi_var_mi(yorum):
            return {"sinif": "belirlenemedi", "yontem": "borsa/finans terimi yok", "guven": 0}

        if mod == "kelime":
           return {
               "sinif": self.kelime_model.siniflandir(yorum),
               "yontem": "kelime_bazli",
               "dil": detect_language(yorum),
               "model": "kelime",
           }
        
        elif mod == "berturk":
            sonuc = self.berturk_model.tahmin_yap(yorum)  # multi-lang: BERTurk veya FinBERT
            return {
                "sinif": sonuc["sinif"],
                "guven": sonuc["guven"],
                "yontem": "berturk",
                "dil": sonuc.get("dil", "tr"),
                "model": sonuc.get("model", "berturk"),
            }
       
        elif mod == "auto":
           dil = detect_language(yorum)
           before_ancak, after_ancak = _split_at_ancak(yorum)
           ancak_var = before_ancak is not None and after_ancak is not None

           # ancak/but varsa 70/30 - sonrasi agir basar, teknik atla
           if ancak_var:
               sonra = self.berturk_model.tahmin_yap(after_ancak)
               once = self.berturk_model.tahmin_yap(before_ancak)
               ol = sonra["olasiliklar"]
               ol2 = once["olasiliklar"]
               birlestir = {
                   "pozitif": 0.7 * ol.get("pozitif", 0) + 0.3 * ol2.get("pozitif", 0),
                   "negatif": 0.7 * ol.get("negatif", 0) + 0.3 * ol2.get("negatif", 0),
                   "nötr": 0.7 * ol.get("nötr", 0) + 0.3 * ol2.get("nötr", 0),
               }
               pred = max(birlestir, key=birlestir.get)
               # Sonra kisminda guclu sinyal varsa ona guven
               af = after_ancak.lower()
               poz_boost = ["opposite", "greatest", "buy", "bullish", "aliyorum", "aldım", "aldim", "topluyor",
                            "in waiting", "in the making", "on the rise", "trillion dollar", "up and coming"]
               if any(k in af for k in poz_boost):
                   if any(k in af for k in ["sell", "bearish", "sattım", "sattim", "dump"]):
                       pass
                   else:
                       pred = "pozitif"
                       birlestir["pozitif"] = max(birlestir.get("pozitif", 0), 75)
               if any(k in af for k in ["worst", "crash", "dump", "sattım", "sattim", "kacin"]):
                   if not any(k in af for k in ["opposite", "greatest", "buy", "aliyorum"]):
                       pred = "negatif"
                       birlestir["negatif"] = max(birlestir.get("negatif", 0), 75)

               model_sonuc = {
                   "sinif": pred,
                   "guven": round(birlestir[pred], 2),
                   "olasiliklar": {k: round(v, 2) for k, v in birlestir.items()},
                   "model": sonra.get("model", "berturk"),
                   "dil": sonra.get("dil", "tr"),
               }
               return {"sinif": model_sonuc["sinif"], "guven": model_sonuc["guven"], "yontem": f"hibrit (ancak-{model_sonuc.get('model','berturk')} 70/30)", "dil": model_sonuc.get("dil", "tr"), "model": model_sonuc.get("model", "berturk"), "detay": model_sonuc["olasiliklar"]}

           # Ingilizce + teknik terim netse (breakout, buy, retest...) teknik sonucu kullan
           if dil == "en":
               teknik = get_technical_signal(yorum)
               if teknik["sinif"] and teknik["guven"] >= 70:
                   return {
                       "sinif": teknik["sinif"],
                       "guven": teknik["guven"],
                       "yontem": "hibrit (teknik_kelime)",
                       "dil": "en",
                       "model": "teknik",
                       "detay": {"bulunan_kelimeler": teknik.get("bulunan_kelimeler", [])},
                   }
               if teknik["sinif"] and teknik["guven"] >= 40:
                   model_sonuc = self.berturk_model.tahmin_yap(yorum)
                   w_teknik, w_model = 0.6, 0.4
                   if teknik["sinif"] == model_sonuc["sinif"]:
                       guven = max(teknik["guven"], model_sonuc["guven"]) + 5
                   else:
                       guven = teknik["guven"] * w_teknik + model_sonuc["guven"] * w_model
                   return {
                       "sinif": teknik["sinif"] if teknik["guven"] > model_sonuc["guven"] else model_sonuc["sinif"],
                       "guven": round(guven, 2),
                       "yontem": "hibrit (teknik+model)",
                       "dil": "en",
                       "model": "teknik" if teknik["guven"] > model_sonuc["guven"] else model_sonuc.get("model", "finbert"),
                       "detay": {"teknik_skor": teknik["guven"], "model_skor": model_sonuc["guven"]},
                   }

           # Her iki modeli de degerlendir - uyum ve celiski mantigi
           kelime_detay = self.kelime_model.siniflandir(yorum, detayli=True)
           model_sonuc = self.berturk_model.tahmin_yap(yorum)

           kelime_sinif = kelime_detay["sinif"]
           model_sinif = model_sonuc["sinif"]
           model_guven = model_sonuc["guven"]
           notr_olasilik = model_sonuc["olasiliklar"].get("nötr", 0)
           model_adi = model_sonuc.get("model", "berturk")
           dil = model_sonuc.get("dil", "tr")

           # FinBERT (Ingilizce) icin esnek kurallar - kelime modeli TR odakli
           is_finbert = (model_adi == "finbert" or dil == "en")
           guven_min = 50 if is_finbert else 55
           guven_belirsiz = 70 if is_finbert else 82
           notr_esik = 45 if is_finbert else 20   # FinBERT cogunlukla net poz/neg verir

           # 0. Guven cok dusukse -> notr
           max_olasilik = max(model_sonuc["olasiliklar"].values())
           if model_guven < guven_min or max_olasilik < 55:
               return {"sinif": "nötr", "guven": model_guven, "yontem": "hibrit (guven dusuk -> notr)", "dil": dil, "model": model_adi, "detay": model_sonuc["olasiliklar"]}

           # 1. Model belirsizse veya notr olasiligi yuksek -> notr
           if model_guven < guven_belirsiz or notr_olasilik > notr_esik:
               return {"sinif": "nötr", "guven": model_guven, "yontem": f"hibrit ({model_adi} belirsiz)", "dil": dil, "model": model_adi, "detay": model_sonuc["olasiliklar"]}

           # 2. Iki model ayni diyorsa -> yuksek guven
           if kelime_sinif == model_sinif:
               return {"sinif": model_sinif, "guven": model_guven, "yontem": "hibrit (uyumlu)", "dil": dil, "model": model_adi, "detay": model_sonuc["olasiliklar"]}

           # 3. FinBERT Ingilizceyse kelime modeli catismasina gore fazla notr verme - model'e guven
           if is_finbert and model_guven >= 70:
               return {"sinif": model_sinif, "guven": model_guven, "yontem": f"hibrit ({model_adi})", "dil": dil, "model": model_adi, "detay": model_sonuc["olasiliklar"]}

           # 4. Kelime notr, model net diyorsa -> model (guven yuksekse)
           if kelime_sinif == "nötr" and model_guven >= (80 if is_finbert else 88):
               return {"sinif": model_sinif, "guven": model_guven, "yontem": f"hibrit ({model_adi})", "dil": dil, "model": model_adi, "detay": model_sonuc["olasiliklar"]}

           # 5. Celiski -> model guven yuksekse model, degilse notr
           if model_guven >= (80 if is_finbert else 90):
               return {"sinif": model_sinif, "guven": model_guven, "yontem": f"hibrit ({model_adi})", "dil": dil, "model": model_adi, "detay": model_sonuc["olasiliklar"]}
           return {"sinif": "nötr", "guven": model_guven, "yontem": "hibrit (celiski-notr)", "dil": dil, "model": model_adi, "detay": model_sonuc["olasiliklar"]}
           
if __name__ == "__main__":
    print("="*60)
    print("hibrit sistem test")
    print("=*60")

    hibrit = HibritDuyguAnalizi()

    test_yorumlar = [
        "ASELSAN roket gibi uçuyor! 🚀🚀",
        "THYAO battı, kaçın!",
        "selam canım",
        "https://github.com/nisancelik/duygu_analizi",
        "EREGL biraz yukarı biraz aşağı gidiyor",
        "merhaba nasılsın",
    ]

    print("\n" + "="*60)
    print("TEST SONUÇLARI")
    print("="*60)

    for yorum in test_yorumlar:
        print(f"\n Yorum: {yorum}")

        sonuc = hibrit.analiz_et(yorum, mod = "auto")

        print(f"Sinif: {sonuc['sinif'].upper()}")
        print(f"Yontem: {sonuc['yontem']}")

        if 'guven' in sonuc:
            print(f" Güven: %{sonuc['guven']}")

        if 'poz_skor' in sonuc:
            print(f" Pozitif: {sonuc['poz_skor']} , Negatif: {sonuc['neg_skor']}")

    print("\n" + "="*60)
    print("Hibrit sistem çalışıyor")
    print("="*60)