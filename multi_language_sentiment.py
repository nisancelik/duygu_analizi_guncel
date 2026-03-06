# -*- coding: utf-8 -*-
"""
Çoklu dil duygu analizi: BERTurk (Türkçe) + FinBERT (İngilizce)
Dil tespiti ile otomatik model seçimi. CPU kullanır.
"""
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

# Singleton
_instance = None


def detect_language(metin: str) -> str:
    """Dil tespiti: tr veya en. Tespit edilemezse en varsay."""
    if not metin or not str(metin).strip():
        return "en"
    metin = str(metin).strip()
    if len(metin) < 10:
        return "en"
    try:
        from langdetect import detect
        from langdetect import LangDetectException
        kod = detect(metin)
        if kod == "tr":
            return "tr"
        return "en"
    except (LangDetectException, Exception):
        return "en"


class MultiLanguageSentiment:
    """BERTurk (TR) + FinBERT (EN) ile çoklu dil duygu analizi. CPU kullanır."""

    def __init__(self, berturk_path="./berturk_final_model"):
        self.device = torch.device("cpu")
        self._berturk = None
        self._finbert = None
        self._berturk_path = berturk_path
        self._load_models()

    def _load_models(self):
        # BERTurk
        try:
            print("BERTurk modeli yükleniyor...")
            self._berturk_tokenizer = AutoTokenizer.from_pretrained(self._berturk_path)
            self._berturk_model = AutoModelForSequenceClassification.from_pretrained(self._berturk_path)
            self._berturk_model.to(self.device)
            self._berturk_model.eval()
            self._berturk_label_map = {0: "pozitif", 1: "negatif", 2: "nötr"}
            self._berturk = True
            print("BERTurk hazır!")
        except Exception as e:
            print(f"Uyarı: BERTurk yüklenemedi: {e}")
            self._berturk = False

        # FinBERT
        try:
            print("FinBERT modeli yükleniyor (ProsusAI/finbert)...")
            self._finbert_tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
            self._finbert_model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")
            self._finbert_model.to(self.device)
            self._finbert_model.eval()
            self._finbert_label_map = {"positive": "pozitif", "negative": "negatif", "neutral": "nötr"}
            self._finbert = True
            print("FinBERT hazır!")
        except Exception as e:
            print(f"Uyarı: FinBERT yüklenemedi: {e}")
            self._finbert = False

    def _berturk_tahmin(self, yorum: str) -> dict:
        if not self._berturk:
            return {"sinif": "nötr", "guven": 33, "olasiliklar": {"pozitif": 33, "negatif": 33, "nötr": 34}}
        inputs = self._berturk_tokenizer(
            yorum,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=128
        ).to(self.device)
        with torch.no_grad():
            outputs = self._berturk_model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)[0]
        pred = torch.argmax(probs).item()
        return {
            "sinif": self._berturk_label_map[pred],
            "guven": round(probs[pred].item() * 100, 2),
            "olasiliklar": {
                "pozitif": round(probs[0].item() * 100, 2),
                "negatif": round(probs[1].item() * 100, 2),
                "nötr": round(probs[2].item() * 100, 2)
            }
        }

    def _finbert_tahmin(self, yorum: str) -> dict:
        if not self._finbert:
            return {"sinif": "nötr", "guven": 33, "olasiliklar": {"pozitif": 33, "negatif": 33, "nötr": 34}}
        inputs = self._finbert_tokenizer(
            yorum,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=128
        ).to(self.device)
        with torch.no_grad():
            outputs = self._finbert_model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)[0]
        pred = torch.argmax(probs).item()
        labels = ["positive", "negative", "neutral"]
        pred_label = labels[pred]
        return {
            "sinif": self._finbert_label_map[pred_label],
            "guven": round(probs[pred].item() * 100, 2),
            "olasiliklar": {
                "pozitif": round(probs[0].item() * 100, 2),
                "negatif": round(probs[1].item() * 100, 2),
                "nötr": round(probs[2].item() * 100, 2)
            }
        }

    def analyze(self, yorum: str) -> dict:
        """
        Yorumu analiz et. Dil tespitine göre BERTurk veya FinBERT kullanır.
        Çıktı: {sinif, guven, model, dil, olasiliklar}
        """
        dil = detect_language(yorum)

        if dil == "tr" and self._berturk:
            r = self._berturk_tahmin(yorum)
            r["model"] = "berturk"
            r["dil"] = "tr"
            return r

        if dil == "en" and self._finbert:
            r = self._finbert_tahmin(yorum)
            r["model"] = "finbert"
            r["dil"] = "en"
            return r

        # Fallback: hangisi yüklüyse onu kullan, yoksa nötr
        if self._berturk:
            r = self._berturk_tahmin(yorum)
            r["model"] = "berturk"
            r["dil"] = dil
            return r
        if self._finbert:
            r = self._finbert_tahmin(yorum)
            r["model"] = "finbert"
            r["dil"] = dil
            return r

        return {
            "sinif": "nötr",
            "guven": 33,
            "model": "fallback",
            "dil": dil,
            "olasiliklar": {"pozitif": 33, "negatif": 33, "nötr": 34}
        }

    def tahmin_yap(self, yorum: str) -> dict:
        """Hibrit sistem uyumluluğu. model/dil ekstra - FinBERT için kurallar gevşetilsin."""
        r = self.analyze(yorum)
        return {
            "sinif": r["sinif"],
            "guven": r["guven"],
            "olasiliklar": r["olasiliklar"],
            "model": r.get("model", "berturk"),
            "dil": r.get("dil", "tr"),
        }


def get_multi_lang_sentiment():
    """Singleton: aynı instance'ı döndür."""
    global _instance
    if _instance is None:
        _instance = MultiLanguageSentiment()
    return _instance
