from main import GelistirilmisBorsaDuyguAnalizi
from berturk_analiz import BERTurkDuyguAnalizi

class HibritDuyguAnalizi:
    def __init__(self):
        print("Hibrit sistem başlatılıyor...")
        
        self.kelime_model = GelistirilmisBorsaDuyguAnalizi()
        print("Kelime bazlı model hazır")

        self.berturk_model = BERTurkDuyguAnalizi()
        print ("Hibrit sistem hazır")

    def analiz_et (self, yorum, mod="auto"):

        if mod == "kelime":
           return {
               "sinif": self.kelime_model.siniflandir(yorum),
               "yontem": "kelime_bazli"
           }
        
        elif mod == "berturk":
            sonuc = self.berturk_model.tahmin_yap(yorum)
            return {
                "sinif": sonuc["sinif"],
                "guven": sonuc ["guven"],
                "yontem" : "berturk"

           }
       
        elif mod == "auto":
           kelime_detay = self.kelime_model.siniflandir(yorum, detayli = True)

           poz_skor = kelime_detay['pozitif_skor']
           neg_skor = kelime_detay['negatif_skor']

           if abs (poz_skor - neg_skor) <=2:
               print(f" Belirsiz yorum, BERTurk devreye giriyor...")
               sonuc =self.berturk_model.tahmin_yap(yorum)
               return {
                   "sinif": sonuc["sinif"],
                   "guven": sonuc ["guven"],
                   "yontem": "berturk (belirsiz)",
                   "detay": sonuc["olasiliklar"]
             
               }
            
           else:
               return{
                   "sinif": kelime_detay['sinif'],
                   "poz_skor": poz_skor,
                   "neg_skor": neg_skor,
                   "yontem": "kelime_bazli (net)"
               }
           
if __name__ == "__main__":
    print("="*60)
    print("hibrit sistem test")
    print("=*60")

    hibrit = HibritDuyguAnalizi()

    test_yorumlar = [
        "ASELSAN roket gibi uçuyor! 🚀🚀",
        "THYAO battı, kaçın!",
        "EREGL biraz yukarı biraz aşağı gidiyor",
        "GARAN bankacılık liderinde pozisyon aldım",
        "SASA zor durumda, uzak durun"
    ]

    print("\n" + "="*60)
    print("TEST SONUÇLARI")
    print("="*60)

    for yorum in test_yorumlar:
        print(f"\n Yorum: {yorum}")

        sonuc = hibrit.analiz_et(yorum, mod = "auto")

        print(f"✅ Sınıf: {sonuc['sinif'].upper()}")
        print(f"🔧 Yöntem: {sonuc['yontem']}")

        if 'guven' in sonuc:
            print(f" Güven: %{sonuc['guven']}")

        if 'poz_skor' in sonuc:
            print(f" Pozitif: {sonuc['poz_skor']} , Negatif: {sonuc['neg_skor']}")

    print("\n" + "="*60)
    print("Hibrit sistem çalışıyor")
    print("="*60)