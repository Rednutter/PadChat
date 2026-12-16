"""Score saved results offline, or rerun the same annotated game clips with --run."""

import argparse, csv, json, hashlib, time, statistics
from pathlib import Path
from metrics import distance, words

ROOT = Path(__file__).resolve().parent
FIELDS = ["general", "arena", "full", "small"]
HINTS = "warrior, rogue, hunter, mage, priest, shaman, druid, pally, lock, DPS, interrupts, fear, heals, trinket"


def decode(path):
    import av
    import numpy as np

    with av.open(str(path)) as c:
        converter = av.AudioResampler(format="s16", layout="mono", rate=16000)
        frames = [
            s.to_ndarray().flatten()
            for f in c.decode(audio=0)
            for s in converter.resample(f)
        ]
    return np.concatenate(frames).astype(np.float32) / 32768.0


def clip_arrays(rows):
    """Use the same downmix as the original run. Fail on any PCM mismatch."""
    sources = {}
    for r in rows:
        i = r["source"]
        if i not in sources:
            sources[i] = decode(ROOT.parent / f"Arena{i}_512kb.mp4")
        x = sources[i][
            round(16000 * float(r["start"])) : round(16000 * float(r["end"]))
        ]
        if hashlib.sha256(x.tobytes()).hexdigest() != r["sha"]:
            raise ValueError(f"Audio changed in Arena {i} at {r['start']}")
        yield x


def timing(rows):
    import bench as b

    engines = [
        b.w.load_model(),
        b.w.WhisperModel(
            str(ROOT.parent / "small-en"),
            device="cpu",
            compute_type="int8",
            cpu_threads=4,
            local_files_only=True,
        ),
    ]
    speech = [r for r in rows if r["ref"]]
    sample = [speech[i] for i in (0, 1, 4, 6, 8, 10, 14, 16, 21)]
    results = []
    for i, (r, x) in enumerate(zip(sample, clip_arrays(sample), strict=True)):
        ms = [0, 0]
        for j in (i % 2, 1 - i % 2):
            start = time.perf_counter()
            b.w.transcribe(engines[j], x, vocabulary=b.profiles["General"])
            ms[j] = round(1000 * (time.perf_counter() - start))
        if i:
            results.append(ms)
    print(
        "Warm median ms, original and small",
        list(map(statistics.median, zip(*results))),
    )


def rerun(rows):
    import bench as b

    model = b.w.load_model()
    small = b.w.WhisperModel(
        str(ROOT.parent / "small-en"),
        device="cpu",
        compute_type="int8",
        cpu_threads=4,
        local_files_only=True,
    )

    class NoVoiceFilter:
        def transcribe(self, *args, **kw):
            kw["vad_filter"] = False
            return model.transcribe(*args, **kw)

    for r, x in zip(rows, clip_arrays(rows), strict=True):
        for key, engine in zip(
            FIELDS, [model, model, NoVoiceFilter(), small], strict=True
        ):
            hint = HINTS if key == "arena" else b.profiles["General"]
            r[key] = b.w.transcribe(engine, x, vocabulary=hint)
    with (ROOT / "arena-local.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def score(rows):
    speech = [r for r in rows if r["ref"]]
    controls = [r for r in rows if not r["ref"]]
    n = sum(len(words(r["ref"])) for r in speech)
    print(len(speech), "calls,", n, "words,", len(controls), "game-only clips")
    for key in FIELDS:
        edits = [distance(words(r["ref"]), words(r[key])) for r in speech]
        extra = sum(bool(words(r[key])) for r in controls)
        print(
            key,
            "WER %.2f%%" % (100 * sum(edits) / n),
            "exact",
            edits.count(0),
            "false speech",
            extra,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run",
        action="store_true",
        help="Re-run with previously downloaded local offline models",
    )
    parser.add_argument(
        "--verify-audio",
        action="store_true",
        help="Check input hashes without running inference",
    )
    parser.add_argument(
        "--timing",
        action="store_true",
        help="Alternate model order on eight clips after warming up both models",
    )
    args = parser.parse_args()
    with (ROOT / "arena.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    if args.verify_audio:
        print(sum(1 for x in clip_arrays(rows)), "verified clips")
    if args.timing:
        timing(rows)
    if args.run:
        rerun(rows)
    score(rows)
