import os
import re
from dotenv import load_dotenv
from openai import OpenAI

# -------------------------
# Config / client setup
# -------------------------
# Load API key from parent .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in .env")

client = OpenAI(api_key=api_key)


# -------------------------
# Transcription function
# -------------------------
def transcribe_audio_verbose(file_path: str):
    """
    Transcribe a local audio file using Whisper and return the verbose_json response.
    This function returns whatever the SDK returns (often a Pydantic model object).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "rb") as audio_file:
        print(f"Transcribing (verbose_json): {file_path}")
        resp = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="verbose_json",
        )

    return resp


# -------------------------
# Helper: timestamp formatting
# -------------------------
def _format_timestamp(seconds: float) -> str:
    """
    Convert seconds (float) to SRT timestamp: HH:MM:SS,mmm
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


# -------------------------
# Helper: convert segments -> SRT
# -------------------------
def whisper_segments_to_srt(segments: list) -> str:
    """
    Convert Whisper segments (list of dicts or objects) to an SRT string.
    Each segment is expected to have 'start', 'end', and 'text' (or 'words').
    """
    srt_lines = []
    for i, seg in enumerate(segments, start=1):
        # Safely extract start, end, text for both dict-like and object-like segments
        if hasattr(seg, "get"):
            start = seg.get("start", 0.0)
            end = seg.get("end", 0.0)
            text = seg.get("text") or seg.get("words") or ""
        else:
            start = getattr(seg, "start", 0.0)
            end = getattr(seg, "end", 0.0)
            text = getattr(seg, "text", None) or getattr(seg, "words", "") or ""

        # Defensive casts
        try:
            start_f = float(start)
        except Exception:
            start_f = 0.0
        try:
            end_f = float(end)
        except Exception:
            end_f = start_f + 4.0

        text = (text or "").strip()

        start_ts = _format_timestamp(start_f)
        end_ts = _format_timestamp(end_f)

        srt_lines.append(f"{i}")
        srt_lines.append(f"{start_ts} --> {end_ts}")
        srt_lines.append(text)
        srt_lines.append("")

    return "\n".join(srt_lines)


# -------------------------
# Helper: merge tiny segments
# -------------------------
def merge_small_segments(segments: list, min_duration: float = 0.3) -> list:
    """
    Merge consecutive segments shorter than min_duration into the next segment.
    Returns a new list of merged segments (as plain dicts with start/end/text).
    """
    if not segments:
        return []

    # Normalizer for each incoming segment -> dict with keys start,end,text
    def normalize(seg):
        if hasattr(seg, "get"):
            return {
                "start": float(seg.get("start", 0.0)),
                "end": float(seg.get("end", 0.0)),
                "text": (seg.get("text") or seg.get("words") or "").strip(),
            }
        else:
            return {
                "start": float(getattr(seg, "start", 0.0)),
                "end": float(getattr(seg, "end", 0.0)),
                "text": (getattr(seg, "text", None) or getattr(seg, "words", "") or "").strip(),
            }

    normalized = [normalize(s) for s in segments]
    merged = []
    buffer = normalized[0].copy()

    for seg in normalized[1:]:
        duration = buffer["end"] - buffer["start"]
        if duration < min_duration:
            # merge with current buffer
            buffer["end"] = seg["end"]
            buffer["text"] = (buffer.get("text", "") + " " + seg.get("text", "")).strip()
        else:
            merged.append(buffer)
            buffer = seg.copy()

    merged.append(buffer)
    return merged


# -------------------------
# Safe normalizer: extract string transcript and list of segments from SDK response
# -------------------------
def normalize_transcription_response(resp):
    """
    Accepts the raw SDK response (dict-like or object) and returns:
      (transcript_text: str, segments: list)
    segments will be a list of segment dicts: {"start":..., "end":..., "text": "..."}
    """
    transcript_text = ""
    segments = []

    # Case 1: plain dict-like
    if hasattr(resp, "get"):
        transcript_text = (resp.get("text") or "").strip()
        raw_segments = resp.get("segments") or []
    # Case 2: Pydantic / SDK object with attributes
    elif hasattr(resp, "text") or hasattr(resp, "segments"):
        transcript_text = (getattr(resp, "text", "") or "").strip()
        raw_segments = getattr(resp, "segments", []) or []
    # Case 3: SDK wraps result under .data
    elif hasattr(resp, "data") and isinstance(resp.data, dict):
        transcript_text = (resp.data.get("text") or "").strip()
        raw_segments = resp.data.get("segments") or []
    # Case 4: pydantic v2 .model_dump()
    elif hasattr(resp, "model_dump"):
        try:
            resp_dict = resp.model_dump()
            transcript_text = (resp_dict.get("text") or "").strip()
            raw_segments = resp_dict.get("segments") or []
        except Exception:
            raw_segments = []
    # Case 5: older pydantic .dict()
    elif hasattr(resp, "dict"):
        try:
            resp_dict = resp.dict()
            transcript_text = (resp_dict.get("text") or "").strip()
            raw_segments = resp_dict.get("segments") or []
        except Exception:
            raw_segments = []
    else:
        raw_segments = []

    # Normalize each raw segment into a plain dict
    norm_segments = []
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

        norm_segments.append({"start": start, "end": end, "text": (text or "").strip()})

    return transcript_text, norm_segments


# -------------------------
# Do not run anything on import — only run when executed directly
# -------------------------
if __name__ == "__main__":
    # Example test runner when you run `python transcribe.py`
    # It will transcribe sample_clip.m4a in the same folder and write sample_output.srt
    test_file = "sample_clip.m4a"
    resp = transcribe_audio_verbose(test_file)

    print("DEBUG: resp type ->", type(resp))

    # Normalize to plain data structures
    transcript_text, segments = normalize_transcription_response(resp)

    print("\n--- Transcript text (short preview) ---\n")
    print((transcript_text or "")[:1000])

    print(f"\n--- {len(segments)} segments found ---\n")
    for i, s in enumerate(segments[:8], start=1):
        print(f"{i}: start={s['start']}, end={s['end']}, text_preview={(s['text'] or '')[:120]}")

    if segments:
        # Optionally merge very small segments
        merged = merge_small_segments(segments, min_duration=0.3)
        srt_text = whisper_segments_to_srt(merged)
        out_path = "sample_output.srt"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(srt_text)
        print(f"\nWrote {out_path}")
    else:
        print("\nNo segments available to write SRT.")
