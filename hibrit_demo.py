from hibrit_sistem import HibritDuyguAnalizi

print("="*60)
print("Hibrit Duuygu Analizi Sistemi")
print("="*60)
print("Türk Borsa Yorumları İçin Akıllı Analiz")
print("="*60)

print("\n Sistem Başlatılıyor..\n")
hibrit = HibritDuyguAnalizi()

print("\n" + "="*60)
print("Sistem Hazır! Yorum Yazabilirsiniz.")
print("Çıkmak için 'q' yazın")
print("="*60)

while True:
    print("\n Yorum girin:")
    yorum = input(">>> ")

    if yorum.lower() in ['q', 'quit', 'exit', 'çık']:
        print("\n Sistem Kapatılıyor...")
        break

    if not yorum.strip():
        print("Lütfen bir yorum yazın!")
        continue

    print("\n Analiz ediliyor...")
    sonuc = hibrit.analiz_et(yorum, mod = "auto")

    print("\n" + "-"*60)
    print("Sonuçlar:")
    print("-"*60)
    print(f" Sınıf: {sonuc['sinif'].upper()}")
    print(f" Yöntem: {sonuc['yontem']}")

    if 'guven' in sonuc:
        print(f" Güven: %{sonuc['guven']}")

    if 'poz_skor' in sonuc:
        print(f"Pozitif Skor: {sonuc['poz_skor']}")
        print(f" Negatif Skor: {sonuc['neg_skor']}")

    print("-"*60)

print("\n Program sonlandı.")
print("="*60)