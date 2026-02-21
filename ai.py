import torch

print("🔍 GPU Kontrolü Başlıyor...\n")

if torch.cuda.is_available():
    print("✅ SÜPER! GPU VAR!")
    print(f"GPU Adı: {torch.cuda.get_device_name(0)}")
    print(f"GPU Sayısı: {torch.cuda.device_count()}")
    
    gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"GPU Belleği: {gpu_memory:.2f} GB")
    
    print("\n🚀 BERTurk eğitimi için GPU kullanabilirsin!")
else:
    print("❌ GPU YOK")
    print("💡 Çözüm: Google Colab kullan (ücretsiz GPU)")