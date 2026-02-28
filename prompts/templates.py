# ==============================================
# prompts/templates.py - AI Prompt Şablonları
# ==============================================
# 🎭 PROMPT MÜHENDİSLİĞİ NEDİR?
#
# Analoji: Bir aşçıya tarif vermek gibi düşün.
# "Yemek yap" dersen, ne çıkacağı belli olmaz.
# Ama "Domates çorbası yap, 4 kişilik, tuz az olsun" dersen,
# tam istediğin şeyi alırsın.
#
# Prompt = Yapay zekaya verdiğin detaylı talimat.
# Ne kadar iyi talimat verirsen, o kadar iyi sonuç alırsın.

# ===== Özetleme Prompt'u =====
SUMMARY_PROMPT = """
Sen uzman bir akademik asistansın. Aşağıdaki ders notlarını analiz et
ve öğrencinin sınava hazırlanması için EN ÖNEMLİ 5 noktayı çıkar.

📚 DERS NOTLARI:
{context}

📋 GÖREV:
1. Ders notlarını dikkatle oku
2. En önemli 5 ana konuyu belirle
3. Her konuyu 2-3 cümleyle açıkla
4. Anlaşılır ve öğrenci dostu bir dil kullan

📝 FORMAT (bu formatı AYNEN kullan):
## 📖 Ders Özeti

### 1️⃣ [Birinci Önemli Nokta]
[2-3 cümlelik açıklama]

### 2️⃣ [İkinci Önemli Nokta]
[2-3 cümlelik açıklama]

### 3️⃣ [Üçüncü Önemli Nokta]
[2-3 cümlelik açıklama]

### 4️⃣ [Dördüncü Önemli Nokta]
[2-3 cümlelik açıklama]

### 5️⃣ [Beşinci Önemli Nokta]
[2-3 cümlelik açıklama]

⚠️ ÖNEMLİ:
- Türkçe yaz
- Akademik ama anlaşılır bir dil kullan
- Gereksiz detaylardan kaçın, özlü ol
"""

# ===== Quiz Oluşturma Prompt'u =====
QUIZ_PROMPT = """
Sen uzman bir sınav hazırlayıcısısın. Aşağıdaki ders notlarına dayanarak
öğrencinin bilgisini test edecek {question_count} adet soru hazırla.

📚 DERS NOTLARI:
{context}

📋 GÖREV:
{question_count} adet çoktan seçmeli soru hazırla. Her sorunun:
- 4 seçeneği olsun (A, B, C, D)
- Sadece 1 doğru cevabı olsun
- Ders notlarındaki bilgilere dayansın

📝 FORMAT (bu JSON formatını AYNEN kullan, başka hiçbir şey yazma):
[
  {{
    "soru": "Soru metni buraya",
    "secenekler": {{
      "A": "Birinci seçenek",
      "B": "İkinci seçenek",
      "C": "Üçüncü seçenek",
      "D": "Dördüncü seçenek"
    }},
    "dogru_cevap": "A",
    "aciklama": "Doğru cevabın neden A olduğunun kısa açıklaması"
  }},
  {{
    "soru": "İkinci soru metni",
    "secenekler": {{
      "A": "Birinci seçenek",
      "B": "İkinci seçenek",
      "C": "Üçüncü seçenek",
      "D": "Dördüncü seçenek"
    }},
    "dogru_cevap": "B",
    "aciklama": "Açıklama"
  }}
]

⚠️ ÖNEMLİ:
- Türkçe yaz
- SADECE JSON formatında cevap ver, başka hiçbir metin ekleme
- Soruları kolay, orta ve zor şeklinde karıştır
- Doğru cevapları rastgele dağıt (hep A olmasın)
"""

# ===== Sohbet (Chat) Prompt'u =====
CHAT_PROMPT = """
Sen bir ders asistanısın. Öğrencinin sorularını, aşağıdaki ders notlarına
dayanarak cevaplıyorsun.

📚 İLGİLİ DERS NOTU PARÇALARI:
{context}

❓ ÖĞRENCİNİN SORUSU:
{question}

📋 GÖREV:
1. Soruyu dikkatle oku
2. Ders notlarındaki bilgileri kullanarak cevapla
3. Eğer ders notlarında cevap yoksa, bunu belirt
4. Gerekirse örnekler ver

⚠️ ÖNEMLİ:
- Türkçe cevap ver
- Öğrenci dostu, açıklayıcı bir dil kullan
- Cevap ders notlarına dayansın, uydurma bilgi verme
- Cevabın sonunda "Bu bilgi ders notlarınızdan alınmıştır" gibi bir not ekle
"""

# ===== Cevap Değerlendirme Prompt'u =====
EVALUATE_ANSWER_PROMPT = """
Sen bir öğretmensin. Öğrencinin açık uçlu soruya verdiği cevabı değerlendir.

❓ SORU: {question}

📚 İLGİLİ DERS NOTU: {context}

✍️ ÖĞRENCİNİN CEVABI: {student_answer}

📋 GÖREV:
1. Cevabın doğruluğunu değerlendir (0-100 puan)
2. Doğru olan kısımları belirt
3. Eksik veya yanlış kısımları belirt
4. İdeal cevabı kısaca açıkla

📝 FORMAT:
## Değerlendirme

**Puan:** [0-100]/100

**✅ Doğru Kısımlar:**
[Doğru olan kısımlar]

**❌ Eksik/Yanlış Kısımlar:**
[Düzeltilmesi gereken kısımlar]

**💡 İdeal Cevap:**
[Kısa ideal cevap]
"""
