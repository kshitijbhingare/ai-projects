import os
import textwrap
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from transcribe import transcribe_audio_verbose, whisper_segments_to_srt, merge_small_segments

# -------------------------
# Config / OpenAI client
# -------------------------
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))
api_key = os.getenv("OPENAI_API_KEY")

st.set_page_config(page_title="Whisper Subtitle Generator", page_icon="🎧")
st.title("🎧 Whisper Subtitle Generator")
st.write("Upload a short audio file and click *Transcribe* to produce transcript + real SRT subtitles.")

if not api_key:
    st.error("OPENAI_API_KEY not found in .env — please add it to the parent .env and restart.")
    st.stop()

client = OpenAI(api_key=api_key)  # kept for potential future use in-app

# -------------------------
# UI: upload
# -------------------------
uploaded_file = st.file_uploader(
    "Upload audio (MP3, WAV, M4A)", 
    type=["mp3", "wav", "m4a"]
)

if uploaded_file is None:
    st.info("Choose an audio file to enable transcription.")
else:
    # show small audio preview widget so user can confirm file
    st.audio(uploaded_file)

# -------------------------
# small helper: wrap long subtitle lines
# -------------------------
def wrap_text_for_srt(text: str, max_chars: int = 42) -> str:
    if not text:
        return ""
    # Use textwrap to produce multi-line subtitle entries that fit players
    return "\n".join(textwrap.wrap(text, max_chars))

# -------------------------
# Run transcription when user clicks button
# -------------------------
if st.button("Transcribe"):
    if uploaded_file is None:
        st.error("Please upload an audio file before clicking Transcribe.")
    else:
        with st.spinner("Transcribing audio (this may take a few seconds)..."):
            # Save temp file with correct extension
            _, ext = os.path.splitext(uploaded_file.name or "uploaded")
            if not ext:
                ext = ".mp3"
            temp_path = f"temp_audio_input{ext}"
            try:
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.read())
            except Exception as e:
                st.error(f"Failed to save uploaded file: {e}")
                st.stop()

            # Call transcription (SDK may return object or dict)
            try:
                resp = transcribe_audio_verbose(temp_path)
            except Exception as e:
                st.error(f"Transcription failed: {e}")
                st.stop()

            # -------------------------
            # SAFE extraction of transcript_text and raw segments
            # -------------------------
            transcript_text = ""
            raw_segments = []

            # Prefer attribute access (Pydantic / SDK objects)
            transcript_text = getattr(resp, "text", None)
            if transcript_text is None:
                # fallback to dict-like .get
                if hasattr(resp, "get"):
                    transcript_text = resp.get("text", "") or ""
                # try model_dump (pydantic v2)
                elif hasattr(resp, "model_dump"):
                    try:
                        dd = resp.model_dump()
                        transcript_text = dd.get("text", "") or ""
                        raw_segments = dd.get("segments", []) or []
                    except Exception:
                        transcript_text = ""
                # try dict()
                elif hasattr(resp, "dict"):
                    try:
                        dd = resp.dict()
                        transcript_text = dd.get("text", "") or ""
                        raw_segments = dd.get("segments", []) or []
                    except Exception:
                        transcript_text = ""
                else:
                    transcript_text = ""

            # If we didn't populate raw_segments from dumps above, try usual accessors
            if not raw_segments:
                if hasattr(resp, "segments"):
                    raw_segments = getattr(resp, "segments", []) or []
                elif hasattr(resp, "get"):
                    raw_segments = resp.get("segments", []) or []
                elif hasattr(resp, "model_dump"):
                    try:
                        raw_segments = resp.model_dump().get("segments", []) or []
                    except Exception:
                        raw_segments = []
                else:
                    raw_segments = []

            transcript_text = (transcript_text or "").strip()

            # -------------------------
            # Normalize segments into plain dicts: {"start", "end", "text"}
            # -------------------------
            normalized_segments = []
            for s in raw_segments:
                if hasattr(s, "get"):
                    start = s.get("start", 0.0)
                    end = s.get("end", 0.0)
                    text = s.get("text") or s.get("words") or ""
                else:
                    start = getattr(s, "start", 0.0)
                    end = getattr(s, "end", 0.0)
                    text = getattr(s, "text", None) or getattr(s, "words", "") or ""

                try:
                    start = float(start)
                except Exception:
                    start = 0.0
                try:
                    end = float(end)
                except Exception:
                    end = start + 4.0

                normalized_segments.append({"start": start, "end": end, "text": (text or "").strip()})

            # -------------------------
            # Merge tiny segments (improves readability)
            # -------------------------
            merged_segments = merge_small_segments(normalized_segments, min_duration=0.5) if normalized_segments else []

            # -------------------------
            # Create SRT using normalized + merged segments and wrap the text
            # -------------------------
            # We will produce a new list where text is wrapped to avoid very long lines
            wrapped_segments = []
            for seg in (merged_segments if merged_segments else normalized_segments):
                wrapped_segments.append({
                    "start": seg["start"],
                    "end": seg["end"],
                    "text": wrap_text_for_srt(seg.get("text", ""), max_chars=42)
                })

            srt_output = whisper_segments_to_srt(wrapped_segments) if wrapped_segments else ""

            # -------------------------
            # Show outputs and downloads
            # -------------------------
            st.subheader("Transcript")
            if transcript_text:
                st.write(transcript_text)
            else:
                st.write("_(no transcript returned)_")

            if srt_output:
                st.download_button(
                    "💾 Download Subtitles (SRT)",
                    data=srt_output,
                    file_name="subtitles.srt",
                    mime="text/plain",
                )
            else:
                st.info("No subtitle segments available to download.")

            # transcript download
            st.download_button(
                "💾 Download Transcript (TXT)",
                data=transcript_text or "",
                file_name="transcript.txt",
                mime="text/plain",
            )
