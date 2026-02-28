# ==============================================
# modules/embeddings.py - Embedding (Vektör) Modülü
# ==============================================
# 🧠 EMBEDDING NEDİR?
#
# Analoji: Bir kelimenin veya cümlenin "GPS koordinatları" gibi düşün.
#
# Gerçek dünyada "İstanbul" şehrinin koordinatları (41.0, 28.9)'dur.
# "Ankara" ise (39.9, 32.8)'dir. İki şehir birbirine yakınsa,
# koordinatları da yakındır.
#
# Embedding de aynı mantıkla çalışır:
# - "kedi" kelimesi → [0.2, 0.8, 0.1, ...] (768 boyutlu bir vektör)
# - "köpek" kelimesi → [0.3, 0.7, 0.15, ...] (yakın koordinatlar!)
# - "araba" kelimesi → [0.9, 0.1, 0.85, ...] (uzak koordinatlar)
#
# Böylece "anlamca yakın" olan kelimeler, vektör uzayında da
# birbirine yakın olur. Bu sayede "benzer metinleri bul"
# işlemini matematiksel olarak yapabiliriz.

import google.generativeai as genai
import numpy as np
import config


def initialize_gemini():
    """
    Gemini API'yi yapılandırır.

    Analoji: Kütüphaneye girmeden önce üyelik kartını göstermek gibi.
    API key = üyelik kartın.
    """
    genai.configure(api_key=config.GEMINI_API_KEY)


def get_embedding(text: str) -> list[float]:
    """
    Bir metin parçasını vektöre (embedding'e) çevirir.

    Analoji: Bir cümlenin "anlamsal parmak izini" çıkarmak gibi.
    Her cümlenin benzersiz bir sayısal temsili olur.

    Args:
        text: Vektöre çevrilecek metin

    Returns:
        list[float]: 768 boyutlu bir sayı listesi (vektör)
    """
    initialize_gemini()

    result = genai.embed_content(
        model=config.EMBEDDING_MODEL,
        content=text,
        task_type="retrieval_document"  # "Bu bir doküman" diyoruz
    )

    return result['embedding']


def get_query_embedding(query: str) -> list[float]:
    """
    Bir arama sorgusunu vektöre çevirir.

    Not: Doküman ve sorgu için farklı task_type kullanıyoruz.
    Analoji: Doküman → kitabı raflara koymak (retrieval_document)
             Sorgu → kitap aramak (retrieval_query)
    İkisi farklı "niyetlerle" yapıldığı için farklı işlenir.

    Args:
        query: Arama sorgusu

    Returns:
        list[float]: 768 boyutlu vektör
    """
    initialize_gemini()

    result = genai.embed_content(
        model=config.EMBEDDING_MODEL,
        content=query,
        task_type="retrieval_query"  # "Bu bir arama sorgusu" diyoruz
    )

    return result['embedding']


def get_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """
    Birden fazla metni toplu olarak vektöre çevirir.

    Analoji: Tek tek fotokopi çekmek yerine, tüm sayfaları
    bir seferde tarayıcıya koymak — çok daha hızlı!

    Args:
        texts: Vektöre çevrilecek metin listesi

    Returns:
        list[list[float]]: Her metin için bir vektör
    """
    initialize_gemini()

    embeddings = []

    # Gemini API'nin rate limit'i var, bu yüzden küçük gruplar halinde gönderiyoruz
    # Analoji: Bir kargo şirketi bir seferde en fazla 100 paket taşıyabilir
    batch_size = 100

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]

        for text in batch:
            result = genai.embed_content(
                model=config.EMBEDDING_MODEL,
                content=text,
                task_type="retrieval_document"
            )
            embeddings.append(result['embedding'])

    return embeddings
