from transcribe import transcribe_audio_verbose
r = transcribe_audio_verbose("sample_clip.m4a")
print("TYPE:", type(r))
print("TEXT (repr):", repr(getattr(r, "text", None)))
# attempt to get segments
segs = getattr(r, "segments", None)
if segs is None:
    # try model_dump (pydantic v2)
    try:
        dump = r.model_dump()
        print("model_dump keys:", list(dump.keys()))
        # show short preview of each key
        for k,v in dump.items():
            if isinstance(v, list):
                print(f"  {k}: list length {len(v)}; preview:", (v[:2] if len(v)>0 else []))
            else:
                print(f"  {k}:", repr(v)[:200])
    except Exception as e:
        print("No segments attr and model_dump failed:", e)
else:
    try:
        print("NUM SEGMENTS:", len(segs))
        for i, s in enumerate(segs[:8], start=1):
            if hasattr(s, "get"):
                print(f"SEG #{i} (dict):", s.get("start"), s.get("end"), (s.get("text") or "")[:120])
            else:
                print(f"SEG #{i} (obj):", getattr(s, "start", None), getattr(s, "end", None), (getattr(s, "text", None) or "")[:120])
    except Exception as e:
        print("Error printing segments:", e)
