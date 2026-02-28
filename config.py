# ==============================================
# config.py - Merkezi Yapılandırma Dosyası
# ==============================================
# Analoji: Bu dosya projenin "ayarlar menüsü" gibidir.
# Tüm önemli ayarlar tek bir yerden yönetilir.
# Bir ayarı değiştirmek istediğinde 10 dosyayı değil,
# sadece bu dosyayı değiştirirsin.

import os
from dotenv import load_dotenv

# .env dosyasındaki değişkenleri sisteme yükle
# Analoji: Kasadaki anahtarı alıp cebine koymak gibi
load_dotenv()

# ===== API Ayarları =====
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Kullanılacak Gemini modelleri
GEMINI_MODEL = "gemini-2.0-flash"           # Metin üretme modeli (hızlı ve ücretsiz)
EMBEDDING_MODEL = "models/text-embedding-004"  # Metin → vektör modeli

# ===== Metin Parçalama Ayarları =====
# Analoji: Bir kitabı okurken sayfaları kaç satırlık parçalara
# böleceğini ve parçalar arasında kaç satır örtüşme olacağını belirler.
CHUNK_SIZE = 1000       # Her parçanın maksimum karakter sayısı
CHUNK_OVERLAP = 200     # Parçalar arası örtüşme (bağlamı kaybetmemek için)

# ===== FAISS Ayarları =====
FAISS_INDEX_PATH = "data/faiss_index"   # Vektör indeksinin kaydedileceği klasör

# ===== Uygulama Ayarları =====
MAX_FILE_SIZE_MB = 20   # Maksimum yüklenebilir PDF boyutu (MB)
TOP_K_RESULTS = 5       # Benzerlik aramasında döndürülecek sonuç sayısı
