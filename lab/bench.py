"""PadChat offline paired speech benchmark. Run from the lab folder."""

from pathlib import Path
import sys, os, re, csv, time, json, hashlib

import numpy as np

here = Path(__file__).resolve().parent
os.chdir(here)
os.environ["HF_HUB_OFFLINE"] = "1"
src = Path(os.getenv("PADCHAT_ROOT", "../base")).resolve()
sys.path.insert(0, str(src / "Helper"))
import voice_worker as w

w.ROOT = Path(os.getenv("PADCHAT_MODELS", "..")).resolve()
profiles = dict(
    re.findall(
        r'const string (\w+)Terms="([^"]*)"',
        (src / "Helper/VoiceContextHints.cs").read_text(),
    )
)
profiles["Number"] = ""
cases = list(csv.DictReader(open("cases.psv"), delimiter="|"))
from metrics import words, distance


def clips(split):
    if split == "australia":
        import pyarrow.parquet as pq, soundfile as sf, io

        rows = pq.read_table("../au.parquet")
        meta = rows.select(["duration", "reader_id", "text"]).to_pylist()
        for reader in sorted(set(x["reader_id"] for x in meta)):
            selected = [
                i
                for i, c in enumerate(meta)
                if c["reader_id"] == reader
                and 2 <= c["duration"] <= 4
                and not re.search(r"\d", c["text"])
            ]
            for i in sorted(
                np.random.default_rng(17).choice(selected, 6, replace=False).tolist()
            ):
                x, hz = sf.read(
                    io.BytesIO(rows["audio"][i].as_py()["bytes"]), dtype="float32"
                )
                if x.ndim > 1:
                    x = x.mean(axis=1)
                x = np.interp(
                    np.arange(int(len(x) * 16000 / hz)) * hz / 16000,
                    np.arange(len(x)),
                    x,
                ).astype("float32")
                yield i, "machine-label", "General", "audiobook", meta[i]["text"], x
        return
    if split == "commands":
        import zipfile, io

        with zipfile.ZipFile("../commands.zip") as z:
            seen = set()
            for j, label in enumerate("yes no left right up down stop go".split()):
                files = sorted(
                    f
                    for f in z.namelist()
                    if f.startswith("mini_speech_commands/" + label + "/")
                    and f.endswith(".wav")
                )
                np.random.default_rng(340 + j).shuffle(files)
                k = 0
                for f in files:
                    speaker = Path(f).name.split("_")[0]
                    if speaker in seen:
                        continue
                    seen.add(speaker)
                    x = w.pcm_audio.decode_audio(io.BytesIO(z.read(f)))
                    yield f, "raw", "General", "commands", label, x
                    k += 1
                    if k == 6:
                        break
        return
    if split == "shipping":
        for i, hint in enumerate(
            [
                "",
                "Friendly-Realm",
                "Thunder Bluff, Wailing Caverns",
                "Friendly-Realm, Friendly Two, Friendly Three, Friendly Four",
                "Thunder Bluff, Wailing Caverns",
            ]
        ):
            profiles[str(i)] = hint
            fname = "ordinary-speech-test.wav" if i < 4 else "wow-terms-test.wav"
            x = w.pcm_audio.decode_audio(str(src / "Tests" / fname))
            yield i, "shipping", str(i), "smoke", (
                "Hello everyone can you invite me to the party I need to finish this quest"
                if i < 4
                else "Thunder Bluff"
            ), x
        return
    for condition in ["clean", "noise"]:
        for i, c in enumerate(cases):
            x = w.pcm_audio.decode_audio(str(Path("audio") / split / f"{i}.wav"))
            x = np.pad(x, (3200, 2400))
            if condition == "noise":
                noise = np.random.default_rng(100 + i).normal(size=len(x))
                x = (x + noise * np.sqrt(np.mean(x * x)) / 10 ** (12 / 20)).astype(
                    "float32"
                )
            yield i, condition, c["profile"], c["category"], c[split], x
    for i in range(6):
        x = np.random.default_rng(i).normal(size=16000 * (i + 1)).astype("float32") * (
            0 if i < 2 else 0.01
        )
        yield 100 + i, "negative", "General", "silence", "", x


def run(split, mode):
    model = w.load_model()
    print("ready", split, mode, flush=True)
    if mode != "base":
        raise ValueError("Use base for capture and score.py for paired replay")
    data = list(clips(split))
    w.transcribe(model, data[0][-1], vocabulary=profiles["General"])
    with open(f"{split}-{mode}.jsonl", "w", encoding="utf8") as out:
        for i, cond, p, cat, ref, x in data:
            start = time.perf_counter()
            hyp = w.transcribe(model, x, vocabulary=profiles[p])
            ms = round(1000 * (time.perf_counter() - start))
            a, b = words(ref), words(hyp)
            print(
                json.dumps(
                    dict(
                        i=i,
                        condition=cond,
                        profile=p,
                        category=cat,
                        ref=ref,
                        hyp=hyp,
                        n=len(a),
                        err=distance(a, b),
                        ms=ms,
                        audio=hashlib.sha256(x.tobytes()).hexdigest(),
                    )
                ),
                file=out,
                flush=True,
            )
    print("done", split, mode, flush=True)


if __name__ == "__main__":
    run(*sys.argv[1:])
