from transcribe import transcribe_audio_verbose
r = transcribe_audio_verbose("sample_clip.m4a")
print("TYPE:", type(r))
print("TEXT (repr):", repr(getattr(r, "text", None)))
segs = getattr(r, "segments", None)
print("SEGMENTS exist?", bool(segs))
if segs:
    for s in segs[:8]:
        if hasattr(s, "get"):
            print("SEG:", s.get("start"), s.get("end"), (s.get("text") or "")[:120])
        else:
            print("SEG:", getattr(s, "start", None), getattr(s, "end", None), (getattr(s, "text", None) or "")[:120])
