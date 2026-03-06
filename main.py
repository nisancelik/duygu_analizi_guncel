# -*- coding: utf-8 -*-
import sys
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

import pandas as pd #Excel gibi tablo işlemleri için

import difflib
import matplotlib.pyplot as plt # Grafik çizmek için
import re # Metin temizleme için
from collections import Counter
import numpy as np # Matematiksel işlemler için

import warnings
warnings.filterwarnings('ignore')
plt.rcParams['font.family'] = 'DejaVu Sans'

positive_keywords = [

"yükseliş", "ralli", "fırsat", "alım", "roket", "güçlü", "patlama", "uçuş", "ralli başladı", "tahtacı mal topluyor", "tırmanış", "çakıl taşı", "mükemmel", "uzun vade", 
"kırdı gidiyor", "hedef yukarı",
"güçlü bilanço bekliyorum",
"gap bıraktı yukarı",
"trend yukarı döndü",
"hacim geldi", "destekten döndü",
"alıcı baskın", "kademeler dolu", "altın haç",
"fiyatlama başlıyor", "stop patlattı yukarı",
"direnci geçti",
"boğa", "bullish", "altın haç", "golden cross", "to the moon", "pump", 
"tavan", "yeşil", "kâr", "kar zamanı", "sıçrama", "destek buldu", "direnç kırdı",
"momentum", "uçuyor", "uzun vade al tut", "al", "tut", "topluyor", "yukarı yönlü", "long", "güvenli liman","iyimser algı", "olumlu","pozitif", "artış", "ideal", "aldım", "güvenli",
"kaçırmayın", "lider", "iyileşiyor", "stabil", "lehimize", 
"perakende lideri", "patlar", "canlanıyor", "çok iyi", 
"sağlam oyuncu", "cazip", "kazandırıyor", "düşük maliyetli",
"temettü", "ihracat artıyor", "verimi", "rafineri marjları",
"potansiyel", "büyüme", "toparlanma", "yükselişte", "parlak",
"agresif alım", "değerleme düşük", "marjlar patlar", "yaz trafiği",
"güvenli", "temettü verimi", "ihracat rakamları", "potansiyeli ortada", "pozitif algı güçleniyor" "umutlu", "moral yüksek", "büyüme var", "artış var", "gelişme var", "potansiyel var", "ivme var",
"hacim var", "talep var", "ilgi var", "umut var", "şans var","kar var", "kazanç var", "gelir var", "verim var", "getiri var","momentum var", "güven var", "destek var", "alıcı var", "likidite var",
"fiyat yükseliyor", "değer yükseliyor", "talep yükseliyor", "satış yükseliyor", "kar yükseliyor", "gelir yükseliyor", "verim yükseliyor", "üretim yükseliyor", "ihracat yükseliyor", "sipariş yükseliyor", "hacim yükseliyor", "güven yükseliyor",
"hisse yükseliyor", "piyasa yükseliyor", "sektör yükseliyor", "endeks yükseliyor", "performans güçlü", "talep güçlü", "bilanço güçlü", "rakamlar güçlü",
"sonuçlar güçlü", "görünüm güçlü", "beklenti güçlü", "tahmin güçlü", "kar arttı", "gelir arttı", "satış arttı", "sipariş arttı", "talep arttı", "üretim arttı", "ihracat arttı", "verim arttı",
"beklenti iyi", "görünüm iyi", "durum iyi", "tablo iyi",
"senaryo iyi", "tahmin iyi", "haber iyi", "veri iyi",
"çok olumlu", "çok güçlü", "çok iyi", "çok yüksek", "çok başarılı",
"rekor yüksek", "tarihi yüksek", "çok yüksek", "aşırı yüksek","beklentinin üstünde", "tahminlerin üstünde", "öngörülenden iyi","iyi gidiyor", "yükseliş devam", "kazanç sürüyor", "momentum devam", "tam hedefte", "beklentilere uygun", "tahminler doğru",
"büyümeye devam", "büyümeye devam ediyor", "devam ediyor", "güven verir", "güven veriyor", "destek bulabilir", "destek buluyor",
"ivme kazanabilir", "ivme kazanıyor", "potansiyel sunuyor", "potansiyel var", "cazip kalıyor", "güçlü sipariş akışı",
"sermaye yapısıyla güvenli", "nakit makinesi", "nakit pozisyonu güçlü", "istikrarlı büyüme", "değer yaratabilir",
"karlılığını desteklemeye", "toparlanma var", "toparlanma sürecine", "reklam gelirleri toparlandı", "primer potansiyeli",
"prim potansiyeli", "iskonto fırsatı", "iskontolu", "kriz dinlemiyor", "dinlemiyor büyümeye",
]


negative_keywords = [
"düşüş", "düzeltme", "sat", "taban", "kilitledi", "dip", "büyüme yok", "artış yok", "potansiyel yok" , "gelişme yok", "büyüme yok", "artış yok", "gelişme yok", "potansiyel yok", "ivme yok",
"hacim yok", "talep yok", "ilgi yok", "umut yok", "şans yok", "kar yok", "kazanç yok", "gelir yok", "verim yok", "getiri yok", "momentum yok", "güven yok", "destek yok", "alıcı yok", "likidite yok","sipariş yok", "talep yok", "iştah yok", "hareket yok", "yön yok","olumlu yok", "pozitif yok", "iyileşme yok", "toparlanma yok", "düzelme yok",
"fiyat düşüyor", "değer düşüyor", "talep düşüyor", "satış düşüyor","kar düşüyor", "gelir düşüyor", "verim düşüyor", "üretim düşüyor",
"ihracat düşüyor", "sipariş düşüyor", "hacim düşüyor", "güven düşüyor","hisse düşüyor", "piyasa düşüyor", "sektör düşüyor", "endeks düşüyor",
"fiyat eriyor", "değer eriyor", "kar eriyor", "marj eriyor", "problem var", "sorun var", "risk var", "tehlike var", "belirsizlik var",
"baskı var", "sıkıntı var", "zorluk var", "engel var", "kriz var","performans zayıf", "talep zayıf", "bilanço zayıf", "rakamlar zayıf", "sonuçlar zayıf", "görünüm zayıf", "beklenti zayıf", "tahmin zayıf",
"kar azaldı", "gelir azaldı", "satış azaldı", "sipariş azaldı","talep azaldı", "üretim azaldı", "ihracat azaldı", "verim azaldı","beklenti kötü", "görünüm kötü", "durum kötü", "tablo kötü",
"senaryo kötü", "tahmin kötü", "haber kötü", "veri kötü","zarar var", "kayıp var", "düşüş var", "gerileme var", "daralma var","satış baskısı", "maliyet baskısı", "faiz baskısı", "kur baskısı",
"stok baskısı", "borç baskısı", "enflasyon baskısı",
"piyasa durgun", "sektör durgun", "hisse durgun", "işlem durgun","gelecek belirsiz", "görünüm belirsiz", "durum belirsiz", "süreç belirsiz",
"çok riskli", "çok tehlikeli", "çok zayıf", "çok kötü", "çok düşük", "rekor düşük", "tarihi düşük", "çok düşük", "aşırı düşük","tam tersine", "beklentinin aksine", "tahminlerin tersine",
"kötü gidiyor", "düşüş devam", "kayıp sürüyor", "baskı devam", "risk", "kayıp", "zayıf",
"negatif", "düzeltme geliyor",
"tabana kilitledi", "satış baskısı var", "stop oldum",
"tahtacı silkeliyor",
"dirençten döndü", "hacim yok",
"ayı piyasası gibi", "zarar büyüyor", "trend bozuldu",
"mal boşaltıyorlar", "kademeler boş", "panik satışları",
"iştah yok", "ayı", "bearish", "ölüm haçı", "death cross", "çakıldı", "battı", "agresif yükseliş" , "negatif" ,"kötümser",
"kırmızı", "göçtü", "short", "açığa satış", "patladı", "eritiyor",
"yandı bitti", "kaçın", "tuzak", "trap", "dump", "uçurum", "stop loss", "stop oldum" , "destek kırdı" , "ayı piyasası başladı", "aşağı","düşer", "iniş" , "dip dibinde", "riskli", "durgun", "bitmiş" , "uzak durun", "sıkıntı", "sattım" , "çöküş", "zayıfladı", "azaldı", "düşer", "askıya alındı", "durgun", "almadım",
"zor durumda", "çökmüş", "düzelirse belki", "karşılamıyor", "eriyor",
"direnişi", "sorun", "projeler askıya alındı", "vergi yükü", 
"kontrolsüz", "yapamıyorlar", "belirsizlik", "girmem", "siparişler azaldı",
"operasyonel sorunlar", "rekabet sert", "maliyet baskısı", 
"talep düşük", "kar marjları eriyor", "fiyatlama yapamıyor",
"tüketim düşüyor", "harcamalar düşüyor", "durgun piyasa", "zarar ediyor", "büyüme yok",
"marj daralır", "marj daralabilir", "marj sıkışır", "marj kaybı", "marjları zayıflatabilir",
"baskı görebilir", "baskılanabilir", "baskı artar", "risk artar", "talep zayıflığı",
"getiri gelmezse", "bekleneni vermezse", "momentum kaybeder", "güven kaybı", "yatırımcıyı yordu",
"hikaye eksikliği", "değerleme şişmiş", "çarpan çok yüksek", "aşırı değerli", "çok pahalı",
"daralma yaşanabilir", "talep daralırsa", "talep daralırsa marj", "sert düzeltme", "sert satış", "sert geri çekilir", "dalgalanabilir",
"hassas kalmaya", "hassas kalıyor", "zorlanabilir", "zedelenir", "bozulursa", "enerji maliyetleri yükselirse", "maliyet artışı marjları",
]

neutral_keywords = [
"bekle", "gör", "yatay",
"kararsız", "bant",
"sakin", "izle", "takipte",
"belki", "olabilir",
"belirsiz", "muhtemelen",
"sanırım", "nötr", "biraz",
"orta", "gibi", "acaba",
"bugün bilanço açıklanacak",
"KAP bildirimi geldi",
"temettü tarihi ne zaman?",
"destek/direnç seviyelerine bakıyorum", "grafiği inceliyorum",
"endeksin yönü önemli",
"konsolide oluyor",
"izliyorum", "haber bekliyorum",
"pozisyon almadım", "bekle gör", "yan yatmış", "kararsızım", 
"analiz zor", "fena değil ama", "beklemiyorum", "şu aşamada",
"normal seyrinde", "bekleyip göreceğiz", "yavaş", "beklemedeyim",
"ne yukarı ne aşağı", "olağanüstü bir şey yok", "sıkıcı yatırım",
"dengelenmeye", "belirleyici olacak", "gibi görünüyor", "yön için",
"mevcut seviyelerde", "belirleyici olacak gibi", "bekleyip görmek",
"gorunuyor", "görünüyor", "olacak gibi", "belirleyici", "seviyelerde",
"küresel", "petrol fiyatları", "talep ve", "yön için", "izlemek",
"değerlendirmek", "net değil", "henüz", "şimdilik", "yakından",
"durum", "tablo", "görünüm", "beklenti", "izlenmeli", "takip",
"yon icin", "kuresel", "mevcut", "calisiyor", "olacak", "belirleyici olacak",
"dengeli", "paralel", "fakat", "ama sınırlı", "sınırlı", "bağlı hareket", "bağlı",
"netleşmeden", "netleşmeli", "katalizör bekleniyor", "sınırlı hareket", "hareket alanı",
"yansıtıyor", "yansıtmış", "fiyatlama yansıtıyor", "zaten yansıtıyor",
"dalgalı seyir", "dalgalı", "seyir", "sürdürebilir", "bağlı olarak", "net yön",
"net yön için", "global talep", "global", "fiyatlarına bağlı", "çelik fiyatları",
"yön için önemli", "talep önemli", "dalgali", "bagli olarak", "surdurebilir", "bagli"
]

pozitif_yorumlar = [
        # Pozitif (46 adet)
        "#ASELSAN güçlü yükseliş trendinde, hedef 100 TL!",
        "#THYAO ralli başladı, tahtacı mal topluyor 🚀",
        "Aselsan'da hacim geliyor, alım fırsatı kaçmaz",
        "THY destek buldu, yukarı momentum güçlü",
        "#ASELSAN direnç kırdı, roket gibi gider bu",
        "Thyao'da altın haç oluştu, bullish sinyal",
        "#ASELSAN patlama yapacak, alım zamanı",
        "THY'de güzel toparlanma var, yeşil günler geliyor",
        "#ASELSAN için hedef 120, uzun vade al tut",
        "Thyao çakıl taşı atmış gibi, tırmanış başladı",
        "#ASELSAN'da sıçrama geliyor, pozisyon alın",
        "THY güçlü kapandı, boğa piyasası devam",
        "#ASELSAN roket gibi uçuyor, kar zamanı",
        "Thyao'da güzel tepki var, alım fırsatı",
        "#ASELSAN trend yukarı, tavan görecek",
        "THY'de harika momentum, to the moon 🌙",
        "#ASELSAN pump geliyor, kaçırmayın",
        "Thyao güzel destek buldu, yükseliş devam",
        "#ASELSAN'da hacim patlaması, fırsat",
        "THY uzun vade için mükemmel giriş noktası",
        "ASELS 85 TL'den aldım, hedef 95. Savunma sanayi hikayeleri güçlü 🚀" "THYAO'da güzel bir fırsat var gibi. Yaz sezonu yaklaşıyor, turizm patlar bence", "EREGL dipte kalmış, çelik fiyatları yükselişte. Pozisyon aldım 💪", "SAHOL'u takipte tutun, holding indirimi kapanacak gibi duruyor", "KCHOL 100 TL altı fırsat bence, grubun potansiyeli ortada", "GARAN bankacılık hisselerinde lider, faiz politikası lehimize dönerse uçar", "BIMAS'ta birikim var, sigorta sektörü altın çağında 📈", "TUPRS rafineri marjları iyileşiyor, petrol fiyatları da stabil", "PETKM'de güzel momentum var, 6.5'ten girdim", "VESTL uzun vadeli yatırım için ideal, inşaat sektörü toparlanacak", "SISE cam ihracatı artıyor, dolar kuru da lehimize", "TAVHL'de pozisyon büyütüyorum, gıda her zaman güvenli liman", "AKBNK 40 TL'yi gördüğünde agresif alım yaparım, değerleme çok düşük", "SOKM perakende lideri, enflasyon düşerse kar marjları patlar", "TOASO gübre fiyatları artışta, tarım sezonuna girerken iyi görünüyor", "FROTO otomotiv sektörü canlanıyor, ihracat rakamları çok iyi", "TCELL telekomda sağlam oyuncu, temettü verimi de cazip", "DOHOL 25 altı fırsat, grubun büyüme potansiyeli var", "KOZAL altın fiyatları yükselişte, güvenli liman arayışı sürüyor", "PGSUS düşük maliyetli havayolu modeli kazandırıyor, yaz trafiği başlamadan girerim",
        "AKBNK'ta 65.60 TL üzerindeki kalıcılık teknik olarak düşen trendin bittiği anlamına geliyor. Temel tarafta ise bankanın karlığı, bu piyasa değerinin çok üzerinde. sektör ortasına göre iskontulu kalması yukarı yönlü potansiyeli destekliyor. Ralli başlarsa lokomotif olur", "ASELSAN tarafında son günlerde paylaşımlara baktığımda olumlu bir hava oluştuğunu görüyorum. Grafik tarafında da konuşulanlar genelde iyimser beklentiler üzerine, topluluk algısı pozitif gibi duruyor. Benim gördüğüm kadarıyla şu an moral yüksek.", "THYAO için yapılan yorumların çoğu olumlu yönde. Özellikle son paylaşımlarda yatırımcıların daha iyimser konuştuğu dikkat çekiyor. Toplulukta genel hava pozitif, yorumlarda panik yok.", "ASELSAN hakkında okuduğum yorumlarda pozitif bir beklenti hissediliyor. İnsanlar daha çok güçlü duruştan ve olumlu senaryolardan bahsediyor. Topluluk psikolojisi şu an için iyi görünüyor.", "THYAO tarafında sosyal akışa baktığımda olumlu görüşlerin ağır bastığını söyleyebilirim. Genel olarak beklentiler pozitif, yatırımcılar daha sakin ve iyimser bir dil kullanıyor.", "Son paylaşımlar ASELSAN için pozitif algının güçlendiğini düşündürüyor. Grafik, haber ve genel yorumlar bir araya gelince toplulukta umutlu bir hava olduğu hissediliyor."
]

negatif_yorumlar = [ 
        # Negatif (46 adet)
        "#ASELSAN düzeltme geliyor, dikkatli olun",
        "#THYAO sat sinyali verdi, zarar durdur şart",
        "Aselsan destek kırdı, daha da düşer",
        "THY'de satış baskısı var, tehlikeli",
        "#ASELSAN tabana kilitledi, dip görebilir",
        "Thyao battı, elden çıkarın hemen",
        "#ASELSAN için ayı piyasası başladı",
        "THY çakıldı, zarar büyümeden sat",
        "#ASELSAN düştü düşecek, short fırsatı",
        "Thyao zayıf seyir, riskli durma",
        "#ASELSAN yandı bitti, çıkış yapın",
        "THY'de ölüm haçı oluştu, bearish",
        "#ASELSAN eritiyor parayı, kaç",
        "Thyao düşüş trendi güçlü, uzak dur",
        "#ASELSAN trap oldu, batırdı herkesi",
        "THY kırmızıda, kayıp büyüyor",
        "#ASELSAN stop yedi, aşağı gider",
        "Thyao dump geliyor, pozisyon kapat",
        "#ASELSAN uçurumda",
        "THY negatif ayrışma, sat geç kalma", "SASA zor durumda, kimya sektörü bitmiş resmen. Uzak durun", "KOZAA'dan çıktım, altın fiyatları düzelirse belki bakarım ama şimdi değil","ARCLK beyaz eşyada talep çökmüş tüketici harcamaları düşüyor sürekli","VAKBN bankacılık hisseleri şimdilik riskli, belirsizlik çok fazla", "BMSCH süt fiyatları maliyetleri karşılamıyor, kar marjları eriyor", "CCOLA fiyatlamalarda sıkıntı var, tüketici direnişi başladı", "LOGO yazılım sektörü durgun, yeni projeler gelmiyor", "MAVI perakende çöküş döneminde, insanlar kıyafete para harcamıyor", "GWIND enerji fiyatları düşük, üretim maliyetleri yüksek. Zarar ediyor", "KONTR inşaat sektörü durgun, projeleri askıya alındı", "AEFES alkol tüketimi düşüyor, vergi yükü de ayrı sorun", "BRISA lastik talebinde düşüş var, otomotiv sektörü zayıf", "GUBRF gıda maliyetleri kontrolsüz, fiyatlama yapamıyorlar", "MGROS perakendede rekabet çok sert, kar marjları eriyor", "HALKB kamu bankalarında belirsizlik var, şimdi girmem", "ULKER gıdada maliyet baskısı devam ediyor, satışlar düşük", "OTKAR otobüs siparişleri azaldı, ihracat da zayıf", "TTKOM telekomda rekabetle marjlar daraldı, büyüme yok", "AKSEN yenilenebilir enerji teşvikleri belirsiz, riskli", "ANACM altın madenciliğinde operasyonel sorunlar var", "mevzuat faizlerdeki agresif yükseliş Akbnk'ın net faiz marjını (NIM) baskılamaya devam ediyor. Fonlama maliyetlerinin artması ve kredi büyümesinin zorunlu yavaşlama, önümüzdeki çeyrekte karlığı törpüleyebilir. kısa vadede kar realizasyonu bekliyorum.","ASELSAN ile ilgili son yorumları okuyunca temkinli bir hava olduğunu fark ediyorum. Paylaşımlarda daha çok risklerden ve olası baskılardan bahsediliyor. Topluluk psikolojisi şu an çok da rahat görünmüyor.", "THYAO tarafında son zamanlarda yapılan yorumlar olumsuz bir algıya işaret ediyor gibi. İnsanlar daha çok belirsizliklerden ve zayıf görünümden söz ediyor. Genel hava biraz karamsar.", "ASELSAN hakkında yazılanlara baktığımda kötümser beklentilerin arttığını görüyorum. Toplulukta panik olmasa da temkinli ve negatif bir yaklaşım hakim.", "THYAO için paylaşılan yorumlar son günlerde pek iç açıcı değil. Algı tarafında negatif bir baskı hissediliyor, yatırımcılar daha çok riskleri konuşuyor.", "Sosyal medyada #ASELSAN ile ilgili paylaşımlar olumsuz duyarlılığın arttığını düşündürüyor. Genel hava kararsız ama negatif tarafa daha yakın."
]

notr_yorumlar = [

        # Nötr (25 adet)
        "#ASELSAN yatay seyrediyor, bekle gör",
        "#THYAO kararsız, konsolidasyon devam",
        "Aselsan bantta, yön bekleniyor",
        "THY için biraz daha izlemek lazım",
        "#ASELSAN nötr, takipte kalın",
        "Thyao orta seviyede, net bir şey yok",
        "#ASELSAN için acaba ne olacak",
        "THY durgun, muhtemelen yatay gider",
        "#ASELSAN sanırım beklemeli, belki yukarı belki aşağı",
        "Thyao sakin, şimdilik gözlem yapmalı",
        "ISCTR'yi izliyorum ama henüz bir pozisyon almadım, bekle gör modundayım","EKGYO'da ne yukarı ne aşağı, GYO'lar şimdilik yan yatmış durumda", "AGHOL için kararsızım, holding yapısı karmaşık, analiz zor", "ENJSA enerji sektöründe fena değil ama olağanüstü bir şey de yok", "ALARK sigortacılıkta stabil ama büyük sürpriz beklemiyorum", "OYAKC çimento durgun, ne alırım ne satarım şu aşamada", "ODAS elektrik dağıtımında düzenli ama sıkıcı bir yatırım", "GENIL sigorta normal seyrinde, bekleyip göreceğiz", "KLMSN klimada mevsimsellik var, yaz gelince bakarız", "CEMTS çimento sektörü yavaş, şimdilik beklemedeyim",
        "ASELSAN ile ilgili yorumları okuyorum ama şu an için net bir yön göremiyorum. Hem olumlu hem olumsuz görüşler var, topluluk biraz bekle-gör modunda.", "THYAO hakkında paylaşımlar oldukça karışık. Bazıları olumlu konuşurken bazıları temkinli, genel olarak dengeli bir hava var.", "ASELSAN tarafında sosyal akışta belirgin bir duygu baskın değil. Yorumlar daha çok izleme ve değerlendirme üzerine." , "THYAO için yapılan paylaşımlar şu an nötr bir görünüm sergiliyor. Topluluk net bir beklenti ortaya koymuş gibi durmuyor.", "Genel olarak #ASELSAN yorumlarına baktığımda kararsız bir tablo görüyorum. İnsanlar aceleci davranmıyor, daha çok süreci takip ediyor."
    ] 

data = {
    'yorum': pozitif_yorumlar +negatif_yorumlar + notr_yorumlar,
    'etiket': (['pozitif'] * len(pozitif_yorumlar)) + (['negatif']  * len(negatif_yorumlar)) + (['nötr'] * len(notr_yorumlar))

}

df = pd.DataFrame(data)

class GelistirilmisBorsaDuyguAnalizi:

    def __init__(self):
        self.positive_keywords = positive_keywords 
        self.negative_keywords = negative_keywords
        self.neutral_keywords = neutral_keywords

    def temizle_metin(self,metin):

        tr_map = str.maketrans("Iİ", "ıi")
        metin = metin.translate(tr_map). lower()
        metin = re.sub(r'[#@]', '',metin)
        metin = re.sub(r'[^\w\s]', ' ',metin)
        return metin

    def kelime_ifade_say(self, metin, kelime_listesi):
        metin_orijinal = self.temizle_metin(metin)
        toplam_skor = 0
        bulunan_ifadeler= []
        gecici_metin = metin_orijinal
        kelime_listesi_sirali = sorted(kelime_listesi,
          key = lambda x: len(x.split()), reverse = True)
    
       
        for ifade in kelime_listesi_sirali:
            kelime_sayisi = len(ifade.split())
            if kelime_sayisi > 1:
                if ifade in gecici_metin:
                    skor = kelime_sayisi * 2
                    toplam_skor += skor
                    bulunan_ifadeler.append((ifade, skor))
                    gecici_metin = gecici_metin.replace(ifade, "", 1)

        kisa_kelimeler= ["sat", "al", "at", "ak", "bit", "düş"] 
        metindeki_kelimeler = gecici_metin.split()

        for ifade in kelime_listesi:
            if len(ifade.split()) == 1:
                match = False
                skor = 0
                
                if ifade in kisa_kelimeler:
                    if re.search (r'\b' + ifade + r'\b', gecici_metin):
                        match = True
                else:
                    if ifade in gecici_metin:
                        match = True
                
                if match:
                    skor= 1
                    toplam_skor += skor
                    bulunan_ifadeler.append((ifade, skor))
                    continue

           
                benzerler = difflib.get_close_matches(ifade,metindeki_kelimeler, n=1, cutoff= 0.85)

                if benzerler:
                    hatali_kelime = benzerler [0]

                    if hatali_kelime not in [x[0] for x in bulunan_ifadeler]:
                        skor = 1
                        toplam_skor += skor
                        bulunan_ifadeler.append((f"{ifade} (fuzzy: {hatali_kelime})", skor))

        return toplam_skor, bulunan_ifadeler
    
    def _ancak_bol(self, metin):
        """ancak, fakat, ama ile bol - ikinci parca genelde ana mesaji tasir"""
        import re
        metin_lower = metin.lower()
        for ayirici in [" ancak ", " fakat ", " ama ", " olsa da ", " olmasına rağmen "]:
            if ayirici in metin_lower:
                parcalar = re.split(ayirici, metin_lower, maxsplit=1)
                if len(parcalar) == 2:
                    return parcalar[0].strip(), parcalar[1].strip()
        return None, None

    def siniflandir(self, yorum, detayli=False):
        oncesi, sonrasi = self._ancak_bol(yorum)

        if oncesi and sonrasi:
            # ancak/fakat/ama var: sonrasi (ana mesaj) 2x agirlikli
            p1, pf1 = self.kelime_ifade_say(oncesi, self.positive_keywords)
            n1, nf1 = self.kelime_ifade_say(oncesi, self.negative_keywords)
            p2, pf2 = self.kelime_ifade_say(sonrasi, self.positive_keywords)
            n2, nf2 = self.kelime_ifade_say(sonrasi, self.negative_keywords)
            poz_skor = p1 + 2 * p2
            neg_skor = n1 + 2 * n2
            notr_skor, notr_ifadeler = self.kelime_ifade_say(yorum, self.neutral_keywords)
            poz_ifadeler = pf1 + pf2
            neg_ifadeler = nf1 + nf2
        else:
            poz_skor, poz_ifadeler = self.kelime_ifade_say(yorum, self.positive_keywords)
            neg_skor, neg_ifadeler = self.kelime_ifade_say(yorum, self.negative_keywords)
            notr_skor, notr_ifadeler = self.kelime_ifade_say(yorum, self.neutral_keywords)

        # Baskin sinyal kazansin: poz/neg netse onu ver, nötr baskinsa nötr
        fark = abs(poz_skor - neg_skor)
        if poz_skor == 0 and neg_skor == 0:
            sinif = "nötr"
        elif poz_skor > neg_skor and poz_skor >= notr_skor:
            sinif = "pozitif"
        elif neg_skor > poz_skor and neg_skor >= notr_skor:
            sinif = "negatif"
        elif notr_skor >= poz_skor and notr_skor >= neg_skor and notr_skor > 0:
            sinif = "nötr"   # Nötr baskın (analitik cümle)
        elif fark <= 2:
            sinif = "nötr"   # Berabere
        else:
            sinif = "nötr"
            
        if detayli: 
            return {
                "sinif" : sinif,
                "pozitif_skor": poz_skor,
                "negatif_skor" :neg_skor,
                "notr_skor" : notr_skor,
                "pozitif_ifadeler" : poz_ifadeler,
                "negatif_ifadeler" : neg_ifadeler,
                "notr_ifadeler" : notr_ifadeler,
            }
        
        return sinif

    def veri_seti_analiz(self, dataframe):
        dataframe["tahmin"] = dataframe["yorum"].apply(lambda x: self.siniflandir(x))
        return dataframe
    

class FineriaSkoru:
    def __init__(self,yorumlar):
        self.yorumlar = yorumlar
        self.model = GelistirilmisBorsaDuyguAnalizi()
    
    def hesapla_skor(self):

        siniflar = [
            self.model.siniflandir(yorum)
            for yorum in self.yorumlar

        ]

        pozitif_sayisi = siniflar.count("pozitif")
        negatif_sayisi =siniflar.count ("negatif")
        notr_sayisi = siniflar.count ("nötr")
        toplam = len (siniflar)

        if toplam == 0:
            return 50
        
        skor = ((pozitif_sayisi - negatif_sayisi)/ toplam * 50 ) + 50
        skor = max(0, min (100,skor))

        return {
            "fineria_skoru": round(skor, 2),
            "pozitif_sayisi": pozitif_sayisi,
            "negatif_sayisi": negatif_sayisi,
            "notr_sayisi": notr_sayisi,
            "toplam_yorum": toplam,
            "sinyal": self.sinyal_ver(skor),
            "guc": self.guc_hesapla(skor)

        }
    
    def sinyal_ver(self,skor):
        if skor >= 65:
            return "Çok olumlu duyarlılık"
        elif skor >= 55:
            return "Olumlu duyarlılık"
        elif skor>= 45:
            return "Nötr / Dengeli görünüm"
        elif skor >35: 
            return "Olumsuz duyarlılık"
        else: 
            return "Çok olumsuz duyarlılık"
    
    def guc_hesapla(self , skor):
        uzaklık = abs(skor-50)
        if uzaklık >=30:
            return "Çok güçlü"
        elif uzaklık >=20:
            return "Güçlü"
        elif uzaklık >=10:
            return "Orta"
        else: 
            return "Zayif"
        
if __name__ == "__main__":
    print("Fineria Analizi")

    model = GelistirilmisBorsaDuyguAnalizi()
    df_sonuc = model.veri_seti_analiz(df)

    dogruluk = (df_sonuc["etiket"] == df_sonuc["tahmin"]).sum() / len(df_sonuc) * 100

    fineria = FineriaSkoru(df["yorum"].tolist())
    sonuc = fineria.hesapla_skor()

    print("="*60)
    print("FİNERİA SKOR ANALİZİ")
    print("="*60)
    print(f"Fineria Skoru: {sonuc['fineria_skoru']}/100")
    print(f"Pozitif Yorumlar: {sonuc['pozitif_sayisi']}")
    print(f"Negatif Yorumlar: {sonuc['negatif_sayisi']}")
    print(f"Nötr Yorumlar: {sonuc['notr_sayisi']}")
    print(f"Toplam Yorum: {sonuc['toplam_yorum']}")
    print(f"Sinyal: {sonuc['sinyal']}")
    print(f"Sinyal Gücü: {sonuc['guc']}")
    print(f"Model Dogrulugu: {dogruluk:.1f}%")
    print("="*60)

    print("\n --- Hatalı tahminler (varsa) --")
    hatalar = df_sonuc[df_sonuc["etiket"] != df_sonuc["tahmin"]]

    if not hatalar.empty:
        for i, row in hatalar.iterrows():
            print(f"Yorum: {row['yorum'][:50]}... | Gerçek: {row['etiket']} | tahmin: {row['tahmin']}")
    else:
        print("Hata yok")
    print("\n DETAYLI ANALİZ ÖRNEĞİ:\n")

    ornek_yorum = "#ASELSAN ralli başladı, roket gibi uçuyor! Tavan görecek"
    print(f"Yorum: {ornek_yorum}\n")

    detay = model.siniflandir(ornek_yorum, detayli=True)

    print(f"Sınıf: {detay['sinif'].upper()}")
    print(f"Pozitif Skor: {detay['pozitif_skor']}")
    print(f"Negatif Skor: {detay['negatif_skor']}")
    print(f"Nötr Skor: {detay['notr_skor']}")
    print(f"\nBulunan Pozitif İfadeler:")
    for ifade, puan in detay['pozitif_ifadeler']:
        print(f"'{ifade}' -> {puan} puan")

    print("\nProgram başarıyla tamamlandı!")
