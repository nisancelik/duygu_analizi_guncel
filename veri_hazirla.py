import pandas as pd

pozitif_yorumlar = [
    # Temel pozitif yorumlar (20 adet)
    "ASELSAN roket gibi uçuyor! 🚀",
    "THYAO ralli başladı, tahtacı mal topluyor",
    "EREGL dipte kalmış, fırsat bu fırsat",
    "GARAN bankacılık liderinde pozisyon aldım",
    "KCHOL 100 TL altı fırsat, al tut",
    "BIMAS sigorta sektöründe büyüme var",
    "TUPRS rafineri marjları iyileşiyor",
    "SAHOL holding indirimi kapanacak",
    "PETKM momentum güçlü, girdim",
    "VESTL inşaat sektörü toparlanacak",
    "SISE cam ihracatı artıyor",
    "FROTO otomotiv canlanıyor",
    "AKBNK değerleme düşük, fırsat",
    "TCELL telekomda sağlam oyuncu",
    "SOKM perakende liderinde potansiyel var",
    "TAVHL gıda her zaman güvenli",
    "DOHOL grubun büyüme potansiyeli var",
    "KOZAL altın fiyatları yükselişte",
    "PGSUS düşük maliyetli havayolu kazandırıyor",
    "TOASO gübre fiyatları artışta",
]

# Şablon kullanarak hızlıca çoğalt (180 adet daha)
sablonlar_pozitif = [
    "{HISSE} yükseliş başladı!",
    "{HISSE} güçlü momentum var 💪",
    "{HISSE} hedef yukarı, al",
    "{HISSE} ralli başladı 🚀",
    "{HISSE} patlama yapacak",
    "{HISSE} roket gibi gidiyor",
    "{HISSE} fırsat kaçmaz",
    "{HISSE} tırmanış devam ediyor",
    "{HISSE} aldım, bekledim, kazandım",
    "{HISSE} uzun vade için mükemmel",
]

hisseler = [
    "ASELSAN", "THYAO", "EREGL", "GARAN", "KCHOL", "BIMAS", 
    "TUPRS", "SAHOL", "PETKM", "VESTL", "SISE", "FROTO",
    "AKBNK", "TCELL", "SOKM", "TAVHL", "DOHOL", "KOZAL"
]

for sablon in sablonlar_pozitif:
    for hisse in hisseler:
        yorum = sablon.replace("{HISSE}", hisse)
        pozitif_yorumlar.append(yorum)

# İlk 200 tanesi al
pozitif_yorumlar = pozitif_yorumlar[:200]

print(f"✅ Pozitif yorumlar: {len(pozitif_yorumlar)}")

# ========== NEGATİF YORUMLAR (200 ADET) ==========
negatif_yorumlar = [
    # Temel negatif yorumlar (20 adet)
    "ASELSAN düzeltme geliyor, dikkatli",
    "THYAO satış baskısı var, tehlikeli",
    "EREGL destek kırdı, daha düşer",
    "GARAN belirsizlik var, girmem",
    "KCHOL zayıf seyir, stop oldum",
    "BIMAS trend bozuldu, risk artıyor",
    "TUPRS maliyetler yüksek, kar marjları eriyor",
    "SAHOL satış baskısı altında",
    "PETKM hacim yok, zarar büyüyor",
    "VESTL inşaat durgun, yavaşladı",
    "SISE kimya sektörü zor durumda",
    "FROTO tüketici harcamaları düşüyor",
    "AKBNK maliyet baskısı var",
    "TCELL yazılım durgun",
    "SOKM perakendede talep düşük",
    "TAVHL maliyetleri kontrol edemiyorlar",
    "DOHOL bankacılık riskli",
    "KOZAL altından çıktım",
    "PGSUS perakende çöküş döneminde",
    "TOASO enerji fiyatları düşük",
]

# Şablon kullanarak çoğalt
sablonlar_negatif = [
    "{HISSE} battı, kaçın!",
    "{HISSE} düşüş başladı ⚠️",
    "{HISSE} sat, zarar büyümeden",
    "{HISSE} çakıldı, tehlikeli",
    "{HISSE} ayı piyasası başladı",
    "{HISSE} tabana kilitledi",
    "{HISSE} riskli, uzak dur",
    "{HISSE} zarar ediyor",
    "{HISSE} sattım, rahatladım",
    "{HISSE} düşüş trendi güçlü",
]
for sablon in sablonlar_negatif:
    for hisse in hisseler:
        yorum = sablon.replace("{HISSE}", hisse)
        negatif_yorumlar.append(yorum)
negatif_yorumlar = negatif_yorumlar[:200]

print(f"✅ Negatif yorumlar: {len(negatif_yorumlar)}")

# ========== NÖTR YORUMLAR (100 ADET) ==========
notr_yorumlar = [
    # Temel nötr yorumlar (10 adet)
    "ASELSAN yatay seyrediyor, bekle gör",
    "THYAO kararsız, konsolidasyon devam",
    "EREGL için biraz daha izlemek lazım",
    "GARAN nötr, grafiği inceliyorum",
    "KCHOL orta seviyede, net bir şey yok",
    "BIMAS için acaba ne olacak",
    "TUPRS muhtemelen yatay gider",
    "SAHOL sanırım beklemeli",
    "PETKM bantta, yön bekleniyor",
    "VESTL pozisyon almadım, izliyorum",
]

# Şablon kullanarak çoğalt
sablonlar_notr = [
    "{HISSE} yatay, bekleyeceğim",
    "{HISSE} kararsızım, bakalım 🤔",
    "{HISSE} için izle bekle",
    "{HISSE} belirsiz, sanırım beklemeli",
    "{HISSE} nötr, takipte",
]

for sablon in sablonlar_notr:
    for hisse in hisseler:
        yorum = sablon.replace("{HISSE}", hisse)
        notr_yorumlar.append(yorum)

notr_yorumlar = notr_yorumlar[:100]

print(f"✅ Nötr yorumlar: {len(notr_yorumlar)}")

# ========== CSV OLUŞTUR ==========
data = {
    'text': pozitif_yorumlar + negatif_yorumlar + notr_yorumlar,
    'label': (['pozitif'] * 200) + (['negatif'] * 200) + (['nötr'] * 100)
}

df = pd.DataFrame(data)

# Karıştır (shuffle)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Kaydet
df.to_csv('borsa_yorumlari.csv', index=False, encoding='utf-8')

print("="*60)
print("VERİ SETİ HAZIR!")
print("="*60)
print(f"Toplam: {len(df)} yorum")
print(f"Pozitif: {(df['label']=='pozitif').sum()}")
print(f"Negatif: {(df['label']=='negatif').sum()}")
print(f"Nötr: {(df['label']=='nötr').sum()}")
print(f"\n✅ Dosya kaydedildi: borsa_yorumlari.csv")
print("="*60)

# İlk 5 örnek göster
print("\nÖRNEK YORUMLAR:")
print(df.head(10))