from pathlib import Path
import runpy
import bench as b

prompt = runpy.run_path("../forge/Helper/speech_vocabulary.py")["recognition_prompt"]
changed = {p for p, h in b.profiles.items() if b.w.recognition_prompt(h) != prompt(h)}
print("Re-running changed profiles", changed, flush=True)
original = b.clips
b.clips = lambda split: (
    row for row in original(split.split("_")[0]) if row[2] in changed
)
b.w.recognition_prompt = prompt
for split in ("dev", "holdout"):
    b.run(split + "_pr4", "base")
