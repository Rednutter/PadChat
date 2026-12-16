import bench as b, runpy, json
from pathlib import Path

orig = b.w.recognition_prompt
fixed = runpy.run_path("../revised/Helper/speech_vocabulary.py")["recognition_prompt"]
assert all(orig(v) == fixed(v) for v in b.profiles.values())
b.w.recognition_prompt = fixed
model = b.w.load_model()
with open("trade-retest.jsonl", "w") as out:
    for split in ["dev", "holdout", "shipping"]:
        ref = {
            (r["i"], r["condition"]): r
            for r in map(json.loads, open(split + "-base.jsonl"))
        }
        for i, cond, p, c, t, x in b.clips(split):
            if split != "shipping" and p != "Trade":
                continue
            r = ref[i, cond]
            assert r["audio"] == b.hashlib.sha256(x.tobytes()).hexdigest()
            for j in range(
                3 if i == 32 and cond == "noise" and split == "holdout" else 1
            ):
                y = b.w.transcribe(model, x, vocabulary=b.profiles[p])
                print(
                    json.dumps([split, i, cond, j, r["hyp"], y]), file=out, flush=True
                )
                assert y == r["hyp"], (split, i, cond, r["hyp"], y)
print("PASS revised PR4 prompts and paired audio")
