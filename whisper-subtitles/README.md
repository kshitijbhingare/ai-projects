# Whisper Subtitle Generator (v0.2)

A simple Whisper-based subtitle helper:

- Upload an audio file (MP3, WAV, M4A).
- Get a transcript via `whisper-1`.
- Download:
  - Raw transcript (`.txt`)
  - Naive SRT subtitles (`.srt` – sentence-based, fixed timing)

## How it works

- `transcribe.py`
  - `transcribe_audio()` calls OpenAI Whisper with `response_format="text"`.
  - `text_to_srt()` splits the transcript into sentences and assigns fixed 4-second windows per subtitle.
- `app.py`
  - Streamlit UI for upload + playback.
  - Calls `transcribe_audio()` and `text_to_srt()`.
  - Renders transcript and exposes download buttons.

## Running the app

From the `ai-learning` root:

```bash
source venv/bin/activate

cd whisper-subtitles
streamlit run app.py
