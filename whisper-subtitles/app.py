import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from transcribe import transcribe_audio, text_to_srt


# Load the API key from parent folder .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    st.error("OPENAI_API_KEY not found in .env")
else:
    client = OpenAI(api_key=api_key)

st.set_page_config(page_title="Whisper Subtitle Generator", page_icon="🎧")

st.title("🎧 Whisper Subtitle Generator")
st.write("Upload a short audio file to generate a transcript (v0.1).")

uploaded_file = st.file_uploader(
    "Upload audio (MP3, WAV, M4A)", 
    type=["mp3", "wav", "m4a"]
)

if uploaded_file is not None:
    st.audio(uploaded_file)

    

    if st.button("Transcribe"):
     with st.spinner("Transcribing..."):
        # Preserve file extension so Whisper can detect format
        _, ext = os.path.splitext(uploaded_file.name)
        if not ext:
            ext = ".mp3"  # fallback, but usually we have one

        temp_path = f"temp_audio_input{ext}"

        # Save uploaded file temporarily
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.read())

        transcript = transcribe_audio(temp_path)

        st.subheader("Transcript")
        st.write(transcript)

        st.download_button(
            "💾 Download Transcript (TXT)",
            data=transcript,
            file_name="transcript.txt",
            mime="text/plain",
        )
        
                # Generate naive SRT subtitles from transcript
        srt_text = text_to_srt(transcript)

        st.download_button(
            "🎬 Download Subtitles (SRT - naive)",
            data=srt_text,
            file_name="subtitles.srt",
            mime="text/plain",
        )

