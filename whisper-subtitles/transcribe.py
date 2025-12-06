import os
import re

from dotenv import load_dotenv
from openai import OpenAI

# Load API key from parent .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in .env")

client = OpenAI(api_key=api_key)


def transcribe_audio(file_path: str) -> str:
    """
    Transcribe a local audio file using Whisper and return plain text.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "rb") as audio_file:
        print(f"Transcribing: {file_path}")
        resp = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="text",  # plain text
        )
    return resp  # resp is already a string when response_format="text"

def _format_timestamp(seconds: float) -> str:
    """
    Convert seconds (float) to SRT timestamp: HH:MM:SS,mmm
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def text_to_srt(text: str, chunk_duration: float = 4.0) -> str:
    """
    Naive conversion of transcript text into SRT subtitles.
    - Splits text into sentences.
    - Assigns each sentence a fixed time window of `chunk_duration` seconds.
    """
    # Split into sentences
    sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+", text)
        if s.strip()
    ]

    srt_lines = []
    current_start = 0.0

    for i, sentence in enumerate(sentences, start=1):
        start_ts = _format_timestamp(current_start)
        end_ts = _format_timestamp(current_start + chunk_duration)
        current_start += chunk_duration

        srt_lines.append(f"{i}")
        srt_lines.append(f"{start_ts} --> {end_ts}")
        srt_lines.append(sentence)
        srt_lines.append("")  # blank line between entries

    return "\n".join(srt_lines)



if __name__ == "__main__":
    # TODO: replace this with your actual test file name
    test_file = "sample_clip.m4a"
    text = transcribe_audio(test_file)
    print("\n--- Transcript ---\n")
    print(text)
