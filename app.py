import os

import streamlit as st
from dotenv import load_dotenv
from google import genai


MODEL_NAME = "gemini-2.5-flash"


def load_api_key() -> str | None:
    """Membaca API key Gemini dari file .env atau environment variable."""
    load_dotenv()
    return os.getenv("GEMINI_API_KEY")


def build_prompt(topic: str, level: str, total_cards: int, focus: str) -> str:
    """Menyusun prompt agar Gemini membuat flashcard yang konsisten."""
    return f"""
Anda adalah mentor belajar yang membuat flashcard untuk pemula hingga intermediate.

Buat {total_cards} flashcard berdasarkan detail berikut:
- Topik: {topic}
- Level pembelajar: {level}
- Fokus belajar: {focus}

Aturan output:
- Gunakan bahasa Indonesia.
- Format setiap kartu: Pertanyaan, Jawaban, dan Contoh singkat.
- Jawaban harus ringkas, jelas, dan mudah dipahami.
- Jangan membuat pertanyaan yang jawabannya terlalu ambigu.
- Gunakan penomoran 1 sampai {total_cards}.
"""


def generate_flashcards(api_key: str, prompt: str) -> str:
    """Mengirim prompt ke Gemini dan mengembalikan flashcard."""
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )
    return response.text or ""


def main() -> None:
    st.set_page_config(
        page_title="AI Flashcard Generator",
        page_icon="AI",
        layout="centered",
    )

    st.title("AI Flashcard Generator")
    st.caption("Buat flashcard belajar yang ringkas dan mudah diulang.")

    api_key = load_api_key()
    if not api_key:
        st.error("GEMINI_API_KEY belum ditemukan. Buat file .env dari .env.example.")
        st.stop()

    with st.sidebar:
        st.header("Pengaturan")
        level = st.selectbox("Level", ["Pemula", "Intermediate", "Review cepat"])
        total_cards = st.slider("Jumlah flashcard", min_value=3, max_value=15, value=8)
        focus = st.selectbox("Fokus", ["Konsep dasar", "Istilah penting", "Praktik coding", "Persiapan ujian"])
        st.info("Model: gemini-2.5-flash")

    with st.form("flashcard_form"):
        topic = st.text_input(
            "Topik flashcard",
            placeholder="Contoh: Python list, OOP, Streamlit, REST API",
        )
        submitted = st.form_submit_button("Buat Flashcard")

    if submitted:
        clean_topic = topic.strip()

        if not clean_topic:
            st.warning("Masukkan topik terlebih dahulu.")
            st.stop()

        if len(clean_topic) < 3:
            st.warning("Topik terlalu pendek. Gunakan minimal 3 karakter.")
            st.stop()

        prompt = build_prompt(clean_topic, level, total_cards, focus)

        with st.spinner("Gemini sedang membuat flashcard..."):
            try:
                result = generate_flashcards(api_key, prompt)
            except Exception as error:
                st.error(f"Terjadi error saat menghubungi Gemini: {error}")
                st.stop()

        if not result.strip():
            st.warning("Gemini tidak mengembalikan flashcard. Coba lagi.")
            st.stop()

        st.subheader("Flashcard")
        st.markdown(result)


if __name__ == "__main__":
    main()
