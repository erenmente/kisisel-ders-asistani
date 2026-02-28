# ==============================================
# modules/summarizer.py - Özetleme Modülü
# ==============================================
# Analoji: Bu modül bir "cheat sheet hazırlayıcısı" gibi.
# Tüm ders notlarını okuyup, sınav öncesi bilmen gereken
# en önemli 5 noktayı çıkarıyor.

import google.generativeai as genai
import config
from prompts.templates import SUMMARY_PROMPT


def summarize_notes(text: str) -> str:
    """
    Ders notlarının en önemli 5 noktasını özetler.

    Analoji: Bir arkadaşın sınava çalışamadı ve sana
    "En önemli 5 şeyi söyle" dedi. Sen de ders notlarını
    tarayıp ona kısa ve öz bilgi veriyorsun.

    Args:
        text: Ders notlarının tam metni

    Returns:
        str: Markdown formatında 5 maddelik özet
    """
    genai.configure(api_key=config.GEMINI_API_KEY)

    model = genai.GenerativeModel(config.GEMINI_MODEL)

    # Eğer metin çok uzunsa, ilk 15000 karakteri al
    # Gemini'nin context window'u geniş ama güvenli tarafta kalalım
    # Analoji: Aşçıya 50 sayfalık tarif yerine 15 sayfalık özet veriyorsun
    max_chars = 15000
    if len(text) > max_chars:
        truncated_text = text[:max_chars] + "\n\n[... metin çok uzun olduğu için kesildi ...]"
    else:
        truncated_text = text

    # Prompt şablonunu doldur
    prompt = SUMMARY_PROMPT.format(context=truncated_text)

    # Gemini'ye gönder ve cevap al
    response = model.generate_content(prompt)

    return response.text
