# ==============================================
# app.py - Ana Streamlit Uygulaması
# ==============================================
# 🎨 Bu dosya uygulamanın "vitrini" — kullanıcının gördüğü arayüz.
# Analoji: Bir restoranın mutfağı hazır (modüller), şimdi güzel
# bir yemek salonu (arayüz) tasarlıyoruz.

import streamlit as st
import json
import time
from modules.pdf_processor import extract_text_from_pdf, clean_text, get_pdf_info
from modules.text_splitter import split_text, split_text_with_metadata
from modules.embeddings import get_embeddings_batch, get_query_embedding
from modules.vector_store import VectorStore
from modules.summarizer import summarize_notes
from modules.quiz_generator import generate_quiz, chat_with_notes
import config


# ==============================================
# 📐 Sayfa Yapılandırması
# ==============================================
st.set_page_config(
    page_title="🎓 Akıllı Ders Asistanı",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================
# 🎨 Özel CSS Stilleri
# ==============================================
st.markdown("""
<style>
    /* Ana tema renkleri */
    :root {
        --primary: #6C63FF;
        --secondary: #FF6584;
        --accent: #00D2FF;
        --dark: #1a1a2e;
        --card-bg: rgba(255, 255, 255, 0.05);
    }

    /* Genel arka plan */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }

    /* Sidebar stili */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a3e 0%, #0f0c29 100%);
        border-right: 1px solid rgba(108, 99, 255, 0.3);
    }

    /* Başlık stili */
    .main-title {
        text-align: center;
        padding: 1.5rem 0;
        background: linear-gradient(90deg, #6C63FF, #00D2FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }

    .sub-title {
        text-align: center;
        color: #a0a0c0;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }

    /* Kart stili */
    .info-card {
        background: rgba(108, 99, 255, 0.1);
        border: 1px solid rgba(108, 99, 255, 0.3);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .info-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(108, 99, 255, 0.2);
    }

    /* Metrik kartları */
    .metric-card {
        background: linear-gradient(135deg, rgba(108, 99, 255, 0.15), rgba(0, 210, 255, 0.1));
        border: 1px solid rgba(108, 99, 255, 0.2);
        border-radius: 12px;
        padding: 1.2rem;
        text-align: center;
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #6C63FF, #00D2FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .metric-label {
        color: #a0a0c0;
        font-size: 0.85rem;
        margin-top: 0.3rem;
    }

    /* Quiz stili */
    .quiz-question {
        background: rgba(108, 99, 255, 0.08);
        border-left: 4px solid #6C63FF;
        border-radius: 0 12px 12px 0;
        padding: 1.2rem;
        margin: 1rem 0;
    }

    .correct-answer {
        background: rgba(0, 210, 100, 0.15);
        border: 1px solid rgba(0, 210, 100, 0.4);
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
    }

    .wrong-answer {
        background: rgba(255, 101, 132, 0.15);
        border: 1px solid rgba(255, 101, 132, 0.4);
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
    }

    /* Buton stili */
    .stButton > button {
        background: linear-gradient(135deg, #6C63FF, #5a52e0) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(108, 99, 255, 0.3) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(108, 99, 255, 0.5) !important;
    }

    /* Dosya yükleyici */
    [data-testid="stFileUploader"] {
        border: 2px dashed rgba(108, 99, 255, 0.4);
        border-radius: 16px;
        padding: 1rem;
        background: rgba(108, 99, 255, 0.05);
    }

    /* Tab stili */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        background: rgba(108, 99, 255, 0.1);
        border-radius: 10px;
        border: 1px solid rgba(108, 99, 255, 0.2);
        color: #a0a0c0;
        padding: 0.5rem 1.5rem;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6C63FF, #5a52e0) !important;
        color: white !important;
    }

    /* Spinner/Progress */
    .stSpinner > div {
        border-color: #6C63FF !important;
    }

    /* Chat mesajları */
    [data-testid="stChatMessage"] {
        background: rgba(108, 99, 255, 0.05);
        border: 1px solid rgba(108, 99, 255, 0.15);
        border-radius: 16px;
        margin: 0.5rem 0;
    }

    /* Divider */
    hr {
        border-color: rgba(108, 99, 255, 0.2);
    }
</style>
""", unsafe_allow_html=True)


# ==============================================
# 🗄️ Session State Yönetimi
# ==============================================
# Analoji: Session state, uygulamanın "kısa süreli hafızası" gibi.
# Sayfa yenilendiğinde bile veriler korunur — tıpkı bir
# alışveriş sepeti gibi: sayfalar arası gezinirken sepetteki
# ürünler kaybolmaz.

if "pdf_processed" not in st.session_state:
    st.session_state.pdf_processed = False      # PDF işlendi mi?
    st.session_state.full_text = ""              # PDF'den çıkarılan metin
    st.session_state.chunks = []                 # Metin parçaları
    st.session_state.vector_store = None         # FAISS vektör deposu
    st.session_state.summary = ""                # Oluşturulan özet
    st.session_state.quiz_questions = []         # Quiz soruları
    st.session_state.quiz_answers = {}           # Kullanıcının cevapları
    st.session_state.quiz_submitted = False      # Quiz gönderildi mi?
    st.session_state.chat_history = []           # Sohbet geçmişi
    st.session_state.pdf_info = {}               # PDF bilgileri


# ==============================================
# 📋 Sidebar - Dosya Yükleme & Navigasyon
# ==============================================
with st.sidebar:
    st.markdown('<p class="main-title" style="font-size: 1.8rem;">🎓 Ders Asistanı</p>', unsafe_allow_html=True)
    st.markdown("---")

    # PDF Yükleme
    st.markdown("### 📄 PDF Yükle")
    uploaded_file = st.file_uploader(
        "Ders notlarını yükle",
        type=["pdf"],
        help="Maksimum 20MB boyutunda PDF dosyası yükleyebilirsin",
        label_visibility="collapsed"
    )

    if uploaded_file is not None:
        # Dosya boyutu kontrolü
        file_size_mb = uploaded_file.size / (1024 * 1024)

        if file_size_mb > config.MAX_FILE_SIZE_MB:
            st.error(f"❌ Dosya çok büyük! Max: {config.MAX_FILE_SIZE_MB}MB")
        elif not st.session_state.pdf_processed:
            if st.button("🚀 PDF'i İşle", use_container_width=True, key="process_btn"):
                with st.spinner("📖 PDF okunuyor..."):
                    # Adım 1: PDF'den metin çıkar
                    raw_text = extract_text_from_pdf(uploaded_file)
                    clean = clean_text(raw_text)
                    st.session_state.full_text = clean

                    # PDF bilgilerini kaydet
                    word_count = len(clean.split())
                    st.session_state.pdf_info = {
                        "kelime_sayisi": word_count,
                        "karakter_sayisi": len(clean),
                        "dosya_boyutu_mb": round(file_size_mb, 2)
                    }

                with st.spinner("✂️ Metin parçalanıyor..."):
                    # Adım 2: Metni parçalara böl
                    chunks = split_text(clean)
                    st.session_state.chunks = chunks

                with st.spinner("🧮 Vektörler oluşturuluyor..."):
                    # Adım 3: Embedding'leri oluştur ve FAISS'e kaydet
                    embeddings = get_embeddings_batch(chunks)

                    vector_store = VectorStore()
                    vector_store.create_index(embeddings, chunks)
                    st.session_state.vector_store = vector_store

                st.session_state.pdf_processed = True
                st.success("✅ PDF başarıyla işlendi!")
                st.rerun()

    # İşlenmiş PDF bilgileri
    if st.session_state.pdf_processed:
        st.markdown("---")
        st.markdown("### 📊 PDF Bilgileri")
        info = st.session_state.pdf_info

        st.markdown(f"""
        <div class="info-card">
            <div style="color: #6C63FF; font-weight: 600;">📝 Kelime Sayısı</div>
            <div style="font-size: 1.4rem; font-weight: 700; color: white;">{info.get('kelime_sayisi', 0):,}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="info-card">
            <div style="color: #00D2FF; font-weight: 600;">✂️ Parça Sayısı</div>
            <div style="font-size: 1.4rem; font-weight: 700; color: white;">{len(st.session_state.chunks)}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Yeni PDF yükleme butonu
        if st.button("🔄 Yeni PDF Yükle", use_container_width=True, key="reset_btn"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


# ==============================================
# 🏠 Ana Sayfa İçeriği
# ==============================================

# Başlık
st.markdown('<h1 class="main-title">🎓 Akıllı Ders Asistanı</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">PDF ders notlarını yükle, özetle ve quiz ile bilgini test et!</p>', unsafe_allow_html=True)

# PDF henüz yüklenmediyse hoşgeldin sayfası göster
if not st.session_state.pdf_processed:
    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="info-card" style="text-align: center;">
            <div style="font-size: 3rem;">📄</div>
            <h3 style="color: #6C63FF;">1. PDF Yükle</h3>
            <p style="color: #a0a0c0;">Sol taraftaki panelden ders notlarını PDF olarak yükle</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card" style="text-align: center;">
            <div style="font-size: 3rem;">🧠</div>
            <h3 style="color: #00D2FF;">2. Özetle</h3>
            <p style="color: #a0a0c0;">AI en önemli 5 noktayı çıkarıp sana özetlesin</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="info-card" style="text-align: center;">
            <div style="font-size: 3rem;">📝</div>
            <h3 style="color: #FF6584;">3. Quiz Çöz</h3>
            <p style="color: #a0a0c0;">Bilgini test etmek için özel quiz soruları çöz</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem;">
        <p style="color: #a0a0c0; font-size: 1.1rem;">
            👈 Başlamak için sol panelden bir <strong style="color: #6C63FF;">PDF dosyası</strong> yükle
        </p>
    </div>
    """, unsafe_allow_html=True)

else:
    # ==============================================
    # 📑 Sekmeler (Tabs)
    # ==============================================
    tab1, tab2, tab3 = st.tabs(["📊 Özetleme", "📝 Quiz", "💬 Sohbet"])

    # ==========================================
    # 📊 TAB 1: Özetleme
    # ==========================================
    with tab1:
        st.markdown("### 📊 Ders Notu Özeti")
        st.markdown("*En önemli 5 noktayı AI ile özetle*")

        if not st.session_state.summary:
            if st.button("🧠 Özet Oluştur", use_container_width=True, key="summarize_btn"):
                with st.spinner("🤖 AI ders notlarını analiz ediyor..."):
                    summary = summarize_notes(st.session_state.full_text)
                    st.session_state.summary = summary
                st.rerun()
        else:
            st.markdown(st.session_state.summary)

            st.markdown("---")
            if st.button("🔄 Yeniden Özetle", key="resummarize_btn"):
                st.session_state.summary = ""
                st.rerun()

    # ==========================================
    # 📝 TAB 2: Quiz
    # ==========================================
    with tab2:
        st.markdown("### 📝 Bilgi Testi")
        st.markdown("*Ders notlarına dayalı quiz soruları*")

        # Soru sayısı seçimi
        col1, col2 = st.columns([1, 3])
        with col1:
            question_count = st.selectbox(
                "Soru sayısı",
                [3, 5, 7, 10],
                index=1,
                key="q_count"
            )

        # Quiz oluştur
        if not st.session_state.quiz_questions:
            if st.button("🎯 Quiz Oluştur", use_container_width=True, key="quiz_btn"):
                with st.spinner("🤖 AI sorular hazırlıyor..."):
                    questions = generate_quiz(
                        st.session_state.full_text,
                        question_count=question_count
                    )
                    st.session_state.quiz_questions = questions
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                st.rerun()
        else:
            questions = st.session_state.quiz_questions

            if not st.session_state.quiz_submitted:
                # Soruları göster
                for i, q in enumerate(questions):
                    st.markdown(f"""
                    <div class="quiz-question">
                        <strong>Soru {i+1}:</strong> {q.get('soru', '')}
                    </div>
                    """, unsafe_allow_html=True)

                    options = q.get('secenekler', {})
                    answer = st.radio(
                        f"Cevabın (Soru {i+1}):",
                        list(options.keys()),
                        format_func=lambda x, opts=options: f"{x}) {opts.get(x, '')}",
                        key=f"q_{i}",
                        label_visibility="collapsed"
                    )
                    st.session_state.quiz_answers[i] = answer

                st.markdown("---")
                if st.button("✅ Cevapları Kontrol Et", use_container_width=True, key="submit_quiz"):
                    st.session_state.quiz_submitted = True
                    st.rerun()
            else:
                # Sonuçları göster
                correct_count = 0
                total = len(questions)

                for i, q in enumerate(questions):
                    user_answer = st.session_state.quiz_answers.get(i, "")
                    correct_answer = q.get('dogru_cevap', '')
                    is_correct = user_answer == correct_answer

                    if is_correct:
                        correct_count += 1

                    # Soru ve cevap göster
                    st.markdown(f"""
                    <div class="quiz-question">
                        <strong>Soru {i+1}:</strong> {q.get('soru', '')}
                    </div>
                    """, unsafe_allow_html=True)

                    options = q.get('secenekler', {})

                    if is_correct:
                        st.markdown(f"""
                        <div class="correct-answer">
                            ✅ Doğru! Senin cevabın: <strong>{user_answer}) {options.get(user_answer, '')}</strong>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="wrong-answer">
                            ❌ Yanlış! Senin cevabın: <strong>{user_answer}) {options.get(user_answer, '')}</strong><br>
                            ✅ Doğru cevap: <strong>{correct_answer}) {options.get(correct_answer, '')}</strong>
                        </div>
                        """, unsafe_allow_html=True)

                    # Açıklama
                    explanation = q.get('aciklama', '')
                    if explanation:
                        st.info(f"💡 **Açıklama:** {explanation}")

                    st.markdown("")

                # Skor tablosu
                score_percent = (correct_count / total * 100) if total > 0 else 0

                st.markdown("---")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{correct_count}/{total}</div>
                        <div class="metric-label">Doğru Cevap</div>
                    </div>
                    """, unsafe_allow_html=True)

                with col2:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">%{score_percent:.0f}</div>
                        <div class="metric-label">Başarı Oranı</div>
                    </div>
                    """, unsafe_allow_html=True)

                with col3:
                    if score_percent >= 80:
                        emoji, message = "🌟", "Harikasın!"
                    elif score_percent >= 60:
                        emoji, message = "👍", "İyi gidiyorsun!"
                    elif score_percent >= 40:
                        emoji, message = "📖", "Biraz daha çalış"
                    else:
                        emoji, message = "💪", "Tekrar dene!"

                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{emoji}</div>
                        <div class="metric-label">{message}</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("---")
                if st.button("🔄 Yeni Quiz Oluştur", use_container_width=True, key="new_quiz"):
                    st.session_state.quiz_questions = []
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.rerun()

    # ==========================================
    # 💬 TAB 3: Sohbet
    # ==========================================
    with tab3:
        st.markdown("### 💬 Ders Asistanıyla Sohbet")
        st.markdown("*Ders notlarınla ilgili sorular sor*")

        # Sohbet geçmişini göster
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Kullanıcı girişi
        if prompt := st.chat_input("Ders notlarınla ilgili bir soru sor..."):
            # Kullanıcı mesajını ekle
            st.session_state.chat_history.append({
                "role": "user",
                "content": prompt
            })

            with st.chat_message("user"):
                st.markdown(prompt)

            # RAG: En alakalı parçaları bul
            with st.chat_message("assistant"):
                with st.spinner("🔍 Ders notlarında aranıyor..."):
                    # Sorgunun vektörünü oluştur
                    query_emb = get_query_embedding(prompt)

                    # En benzer parçaları bul
                    results = st.session_state.vector_store.search(query_emb, top_k=3)

                    # Bulunan parçaları birleştir
                    context = "\n\n---\n\n".join([r["content"] for r in results])

                    # AI'dan cevap al
                    answer = chat_with_notes(prompt, context)

                st.markdown(answer)

                # Asistan cevabını kaydet
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

        # Sohbet geçmişini temizle
        if st.session_state.chat_history:
            if st.button("🗑️ Sohbeti Temizle", key="clear_chat"):
                st.session_state.chat_history = []
                st.rerun()
