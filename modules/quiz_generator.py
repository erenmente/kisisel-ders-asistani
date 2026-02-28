# ==============================================
# modules/quiz_generator.py - Quiz Oluşturma Modülü
# ==============================================
# Analoji: Bu modül bir "öğretmen" gibi çalışır.
# Ders notlarını okuyup, öğrenciye özel sorular hazırlar.
# Sonra öğrencinin cevaplarını değerlendirip puan verir.

import google.generativeai as genai
import json
import re
import config
from prompts.templates import QUIZ_PROMPT, CHAT_PROMPT


def generate_quiz(text: str, question_count: int = 5) -> list[dict]:
    """
    Ders notlarından çoktan seçmeli quiz soruları oluşturur.

    Analoji: Bir öğretmenin sınav kağıdı hazırlaması gibi.
    Ders notlarını okuyup, öğrencinin bilgisini test edecek
    anlamlı sorular çıkarıyor.

    Args:
        text: Ders notları metni
        question_count: Kaç soru oluşturulacak (varsayılan: 5)

    Returns:
        list[dict]: Soru listesi, her eleman:
            {
                "soru": "...",
                "secenekler": {"A": "...", "B": "...", "C": "...", "D": "..."},
                "dogru_cevap": "A",
                "aciklama": "..."
            }
    """
    genai.configure(api_key=config.GEMINI_API_KEY)

    model = genai.GenerativeModel(config.GEMINI_MODEL)

    # Metni kısalt (gerekirse)
    max_chars = 12000
    if len(text) > max_chars:
        truncated_text = text[:max_chars] + "\n\n[... metin kesildi ...]"
    else:
        truncated_text = text

    # Prompt şablonunu doldur
    prompt = QUIZ_PROMPT.format(
        context=truncated_text,
        question_count=question_count
    )

    # Gemini'ye gönder
    response = model.generate_content(prompt)
    response_text = response.text

    # JSON'u parse et
    # Analoji: Aşçının yazdığı tarifi okuyup, malzemeleri ayırmak gibi.
    # Gemini bazen JSON'un etrafına ```json ... ``` ekler, temizlememiz lazım
    questions = _parse_quiz_response(response_text)

    return questions


def _parse_quiz_response(response_text: str) -> list[dict]:
    """
    Gemini'nin cevabından JSON quiz verilerini çıkarır.

    Yapay zeka bazen ekstra metin ekler, bu fonksiyon
    sadece JSON kısmını bulup parse eder.

    Args:
        response_text: Gemini'nin ham cevabı

    Returns:
        list[dict]: Parse edilmiş soru listesi
    """
    # ```json ... ``` bloğunu bul
    json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)

    if json_match:
        json_str = json_match.group(1)
    else:
        # Belki direkt JSON döndürmüştür
        # [ ile başlayan ve ] ile biten kısmı bul
        json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
        else:
            return []

    try:
        questions = json.loads(json_str)
        return questions
    except json.JSONDecodeError:
        return []


def chat_with_notes(question: str, context: str) -> str:
    """
    Ders notlarına dayalı sohbet — öğrenci soruyor, asistan cevaplıyor.

    Analoji: Bir ders asistanının ofis saatinde öğrencinin
    sorularını cevaplaması gibi. Ama asistan sadece ders notlarındaki
    bilgileri kullanıyor — uydurmuyor.

    Args:
        question: Öğrencinin sorusu
        context: İlgili ders notu parçaları (RAG ile bulunan)

    Returns:
        str: Asistanın cevabı
    """
    genai.configure(api_key=config.GEMINI_API_KEY)

    model = genai.GenerativeModel(config.GEMINI_MODEL)

    prompt = CHAT_PROMPT.format(
        context=context,
        question=question
    )

    response = model.generate_content(prompt)

    return response.text
