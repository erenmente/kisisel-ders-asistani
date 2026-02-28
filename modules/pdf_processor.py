# ==============================================
# modules/pdf_processor.py - PDF İşleme Modülü
# ==============================================
# Analoji: Bu modül bir "tercüman" gibi çalışır.
# PDF formatındaki belgeleri alır ve düz metin'e çevirir.
# Tıpkı bir tercümanın yabancı dildeki bir belgeyi
# senin anlayacağın dile çevirmesi gibi.

import pdfplumber
import io


def extract_text_from_pdf(pdf_file) -> str:
    """
    PDF dosyasından tüm metni çıkarır.

    Analoji: Bir kitabın her sayfasını teker teker açıp,
    üzerindeki yazıları not defterine yazıyorsun.

    Args:
        pdf_file: Streamlit'in file_uploader'ından gelen dosya objesi
                  veya dosya yolu (string)

    Returns:
        str: PDF'deki tüm metin, sayfa sayfa birleştirilmiş
    """
    full_text = ""

    # Eğer dosya bir string (dosya yolu) ise, direkt aç
    # Eğer Streamlit'ten gelen bir UploadedFile ise, byte olarak oku
    if isinstance(pdf_file, str):
        pdf = pdfplumber.open(pdf_file)
    else:
        # Streamlit'ten gelen dosyayı byte stream'e çevir
        # Analoji: Fiziksel bir kağıdı tarayıcıya koymak gibi
        pdf_bytes = pdf_file.read()
        pdf = pdfplumber.open(io.BytesIO(pdf_bytes))

    with pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            page_text = page.extract_text()

            if page_text:
                # Her sayfanın başına sayfa numarası ekle
                # Analoji: Notlarına "Sayfa 5:" diye başlık yazmak gibi
                # Böylece sonra hangi bilginin hangi sayfadan geldiğini bilirsin
                full_text += f"\n--- Sayfa {page_number} ---\n"
                full_text += page_text + "\n"

    return full_text.strip()


def clean_text(text: str) -> str:
    """
    Çıkarılan metni temizler.

    Analoji: Fotokopiden çıkan metni düzenlemek gibi.
    Fazla boşlukları siler, bozuk karakterleri düzeltir.

    Args:
        text: Ham metin

    Returns:
        str: Temizlenmiş metin
    """
    # Birden fazla ardışık boş satırı tek satıra indir
    # Analoji: Notlarındaki gereksiz boşlukları silmek gibi
    import re
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Satır başı/sonu boşlukları temizle
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)

    # Birden fazla ardışık boşluğu tek boşluğa indir
    text = re.sub(r' {2,}', ' ', text)

    return text.strip()


def get_pdf_info(pdf_file) -> dict:
    """
    PDF hakkında temel bilgileri döndürür.

    Args:
        pdf_file: PDF dosyası

    Returns:
        dict: Sayfa sayısı, tahmini kelime sayısı gibi bilgiler
    """
    text = extract_text_from_pdf(pdf_file)
    clean = clean_text(text)

    word_count = len(clean.split())
    char_count = len(clean)

    # Dosya boyutunu hesapla
    if hasattr(pdf_file, 'size'):
        file_size_mb = pdf_file.size / (1024 * 1024)
    else:
        file_size_mb = 0

    return {
        "kelime_sayisi": word_count,
        "karakter_sayisi": char_count,
        "dosya_boyutu_mb": round(file_size_mb, 2),
        "metin": clean
    }
