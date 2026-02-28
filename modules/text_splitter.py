# ==============================================
# modules/text_splitter.py - Metin Parçalama Modülü
# ==============================================
# Analoji: Bir pizzayı dilimlere ayırmak gibi düşün.
# Yapay zekanın "ağzı" (context window) sınırlı — bütün pizzayı
# bir seferde yiyemez. O yüzden metni küçük, yönetilebilir
# dilimler halinde veriyoruz.
#
# Peki neden örtüşme (overlap) var?
# Çünkü bir cümle tam dilim sınırında kalırsa, anlamı kaybolur.
# Örtüşme sayesinde her dilim, bir önceki dilimin son birkaç
# satırını da içerir — böylece bağlam kopmuyor.

from langchain_text_splitters import RecursiveCharacterTextSplitter
import config


def split_text(text: str) -> list[str]:
    """
    Uzun metni küçük, örtüşen parçalara böler.

    Analoji: Bir gazete makalesini paragraf paragraf kesmek,
    ama her kesimin sonuna bir sonraki kesimin başlangıcını da eklemek.
    Böylece hiçbir bilgi "kenar"da kaybolmaz.

    Args:
        text: Parçalanacak uzun metin

    Returns:
        list[str]: Metin parçalarının listesi
    """
    # RecursiveCharacterTextSplitter "akıllı" bir bölücüdür.
    # Önce paragraf sınırlarından (\n\n) bölmeyi dener.
    # Olmazsa cümle sınırlarından (\n) dener.
    # O da olmazsa kelime sınırlarından (" ") dener.
    # En son çare: karakter karakter böler.
    #
    # Analoji: Bir odayı düzenlerken önce büyük eşyaları yerleştirirsin,
    # sonra küçük eşyaları, en son detayları. Aynı mantık.

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,       # Her parçanın max boyutu
        chunk_overlap=config.CHUNK_OVERLAP, # Parçalar arası örtüşme
        length_function=len,                # Boyutu karakter olarak ölç
        separators=[
            "\n\n",   # 1. öncelik: Paragraf sonu
            "\n",     # 2. öncelik: Satır sonu
            ". ",     # 3. öncelik: Cümle sonu
            " ",      # 4. öncelik: Kelime arası
            ""        # 5. son çare: Karakter karakter
        ]
    )

    chunks = splitter.split_text(text)

    return chunks


def split_text_with_metadata(text: str) -> list[dict]:
    """
    Metni parçalara böler ve her parçaya metadata (üst veri) ekler.

    Analoji: Her pizza dilimine bir etiket yapıştırmak gibi.
    "Bu dilim, 3. dilim ve 'Giriş' bölümünden" gibi.

    Args:
        text: Parçalanacak metin

    Returns:
        list[dict]: Her eleman {"content": "...", "metadata": {...}} formatında
    """
    chunks = split_text(text)

    chunks_with_metadata = []
    for i, chunk in enumerate(chunks):
        chunks_with_metadata.append({
            "content": chunk,
            "metadata": {
                "chunk_id": i,                  # Parça numarası
                "chunk_total": len(chunks),     # Toplam parça sayısı
                "char_count": len(chunk),       # Bu parçanın karakter sayısı
                "word_count": len(chunk.split()) # Bu parçanın kelime sayısı
            }
        })

    return chunks_with_metadata
