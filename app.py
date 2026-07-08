import streamlit as st
from google import genai
from dotenv import load_dotenv
import os

from utils import read_pdf
from utils import read_docx
from utils import read_pptx

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY tidak ditemukan.")
    st.stop()

client = genai.Client(api_key=api_key)

st.set_page_config(
    page_title="AI Flashcard Generator",
    page_icon="📚"
)

st.title("📚 AI Flashcard Generator")

uploaded_file = st.file_uploader(
    "Upload Materi",
    type=["pdf", "docx", "pptx"]
)

total = st.slider(
    "Jumlah Flashcard",
    5,
    20,
    10
)

if st.button("Generate Flashcard"):

    if uploaded_file is None:

        st.warning("Upload file terlebih dahulu.")

    else:

        extension = uploaded_file.name.split(".")[-1]

        if extension == "pdf":
            text = read_pdf(uploaded_file)

        elif extension == "docx":
            text = read_docx(uploaded_file)

        elif extension == "pptx":
            text = read_pptx(uploaded_file)

        else:
            text = ""

        prompt = f"""
Berikut adalah materi belajar.

{text}

Buatkan {total} flashcard.

Format:

Flashcard 1

Pertanyaan:
...

Jawaban:
...
"""

        with st.spinner("Membuat Flashcard..."):

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            st.success("Flashcard berhasil dibuat!")

            st.write(response.text)