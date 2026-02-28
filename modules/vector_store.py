# ==============================================
# modules/vector_store.py - Vektör Deposu (FAISS)
# ==============================================
# 🏪 VEKTÖR DEPOSU NEDİR?
#
# Analoji: Bir kütüphanedeki "akıllı katalog sistemi" gibi düşün.
#
# Normal bir veritabanı: "123 numaralı kitabı bul" → birebir eşleşme
# Vektör veritabanı: "Yapay zeka hakkında bilgi bul" → anlamsal arama
#
# FAISS (Facebook AI Similarity Search):
# Facebook'un geliştirdiği, milyarlarca vektör arasında
# milisaniyeler içinde en benzer vektörleri bulan bir kütüphane.
#
# Nasıl çalışır?
# 1. Tüm metin parçalarının vektörlerini (embedding'lerini) al
# 2. FAISS indeksine ekle (kitapları raflara yerleştir)
# 3. Yeni bir soru geldiğinde, sorunun vektörünü hesapla
# 4. FAISS'ten en yakın vektörleri bul (en alakalı kitapları bul)
# 5. Bu vektörlere karşılık gelen metin parçalarını döndür

import faiss
import numpy as np
import pickle
import os
import config


class VectorStore:
    """
    FAISS tabanlı vektör deposu.

    Analoji: Bu sınıf bir "akıllı kütüphaneci" gibi.
    Kitapları (metin parçalarını) raflara yerleştirir,
    ve sana en alakalı kitapları getirir.
    """

    def __init__(self):
        self.index = None           # FAISS indeksi (raflar)
        self.chunks = []            # Orijinal metin parçaları (kitaplar)
        self.dimension = 768        # Vektör boyutu (Gemini embedding boyutu)

    def create_index(self, embeddings: list[list[float]], chunks: list[str]):
        """
        Verilen embedding'lerden bir FAISS indeksi oluşturur.

        Analoji: Tüm kitapları raflara yerleştirmek.
        Her kitabın (metin parçasının) bir konumu (vektörü) var,
        ve bu konuma göre rafa yerleştiriliyor.

        Args:
            embeddings: Her metin parçası için vektör listesi
            chunks: Orijinal metin parçaları
        """
        # Embedding'leri numpy array'e çevir
        # Analoji: Koordinatları düzenli bir tabloya yazmak
        vectors = np.array(embeddings, dtype='float32')

        # FAISS indeksi oluştur (L2 = Euclidean distance kullanarak)
        # Analoji: Kütüphanedeki raf sistemini kurmak
        # "IndexFlatL2" en basit ama en doğru yöntem:
        # Her sorgu için TÜM vektörleri karşılaştırır
        self.index = faiss.IndexFlatL2(self.dimension)

        # Vektörleri indekse ekle
        self.index.add(vectors)

        # Orijinal metin parçalarını kaydet
        self.chunks = chunks

    def search(self, query_embedding: list[float], top_k: int = None) -> list[dict]:
        """
        Verilen sorgu vektörüne en yakın metin parçalarını bulur.

        Analoji: Kütüphaneciye "Yapay zeka nedir?" diye sormak.
        O da raflara bakıp en alakalı 5 kitabı getiriyor.

        "En yakın" = Vektör uzayında en kısa mesafe = En benzer anlam

        Args:
            query_embedding: Sorgunun vektörü
            top_k: Kaç sonuç döndürülsün (varsayılan: config'den)

        Returns:
            list[dict]: En benzer parçalar ve mesafe skorları
        """
        if self.index is None or self.index.ntotal == 0:
            return []

        if top_k is None:
            top_k = config.TOP_K_RESULTS

        # Sorgu vektörünü numpy array'e çevir
        query_vector = np.array([query_embedding], dtype='float32')

        # FAISS'ten en yakın top_k vektörü bul
        # distances: her sonucun sorguya olan mesafesi
        # indices: bulunan vektörlerin indeks numaraları
        distances, indices = self.index.search(query_vector, top_k)

        results = []
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.chunks):  # Geçerli bir indeks mi?
                results.append({
                    "content": self.chunks[idx],    # Metin parçası
                    "distance": float(dist),         # Mesafe (düşük = daha benzer)
                    "rank": i + 1                    # Sıralama
                })

        return results

    def save(self, path: str = None):
        """
        İndeksi diske kaydeder.

        Analoji: Kütüphanenin katalogunu yedeklemek.
        Bilgisayar kapansa bile, bir sonraki açılışta
        tüm kitaplar yerinde olacak.

        Args:
            path: Kayıt klasörü (varsayılan: config'den)
        """
        if path is None:
            path = config.FAISS_INDEX_PATH

        os.makedirs(path, exist_ok=True)

        # FAISS indeksini kaydet
        faiss.write_index(self.index, os.path.join(path, "index.faiss"))

        # Metin parçalarını kaydet (pickle formatında)
        with open(os.path.join(path, "chunks.pkl"), "wb") as f:
            pickle.dump(self.chunks, f)

    def load(self, path: str = None) -> bool:
        """
        Daha önce kaydedilmiş indeksi diskten yükler.

        Analoji: Daha önce oluşturulmuş katalogdan devam etmek.

        Args:
            path: Kayıt klasörü

        Returns:
            bool: Yükleme başarılı mı?
        """
        if path is None:
            path = config.FAISS_INDEX_PATH

        index_path = os.path.join(path, "index.faiss")
        chunks_path = os.path.join(path, "chunks.pkl")

        if not os.path.exists(index_path) or not os.path.exists(chunks_path):
            return False

        self.index = faiss.read_index(index_path)

        with open(chunks_path, "rb") as f:
            self.chunks = pickle.load(f)

        return True

    @property
    def total_chunks(self) -> int:
        """İndeksteki toplam parça sayısı."""
        if self.index is None:
            return 0
        return self.index.ntotal
