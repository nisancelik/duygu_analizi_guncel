from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

class BERTurkDuyguAnalizi:
    def __init__(self, model_path="./berturk_final_model"):
        print(f"BERTurk modeli yükleniyor: {model_path}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        
        self.device = torch.device("cpu")
        self.model.to(self.device)
        self.model.eval()
        
        # DOĞRU ETİKET HARİTASI
        self.label_map = {0: "pozitif", 1: "negatif", 2: "nötr"}
        
        print("✅ BERTurk modeli hazır!")
    
    def tahmin_yap(self, yorum):
        inputs = self.tokenizer(
            yorum,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=128
        ).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        probs = torch.softmax(outputs.logits, dim=1)
        pred_class = torch.argmax(probs, dim=1).item()
        confidence = probs[0][pred_class].item()
        
        return {
            "sinif": self.label_map[pred_class],
            "guven": round(confidence * 100, 2),
            "olasiliklar": {
                "pozitif": round(probs[0][0].item() * 100, 2),
                "negatif": round(probs[0][1].item() * 100, 2),
                "nötr": round(probs[0][2].item() * 100, 2)
            }
        }

# TEST
if __name__ == "__main__":
    print("="*60)
    print("BERTURK TEST")
    print("="*60)
    
    berturk = BERTurkDuyguAnalizi()
    
    test_yorumlar = [
        "ASELSAN roket gibi uçuyor! 🚀",
        "THYAO battı, kaçın!",
        "EREGL yatay seyrediyor"
    ]
    
    for yorum in test_yorumlar:
        sonuc = berturk.tahmin_yap(yorum)
        print(f"\n📝 Yorum: {yorum}")
        print(f"✅ Sınıf: {sonuc['sinif'].upper()}")
        print(f"📊 Güven: %{sonuc['guven']}")
    
    print("\n" + "="*60)