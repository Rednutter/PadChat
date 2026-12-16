"""Run a local, explicitly labelled corpus, keeping all audio on the machine."""

import argparse, csv, sys
from pathlib import Path

from candidate import correct
from metrics import words, distance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "manifest",
        type=Path,
        help="CSV with file,profile,reference columns. Paths relative to the CSV.",
    )
    parser.add_argument(
        "output", type=Path, help="New CSV path. Contains transcript text."
    )
    args = parser.parse_args()
    source = args.manifest.resolve()
    target = args.output.resolve()
    if target.exists():
        parser.error("Choose a fresh output filename")
    import bench as b

    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or not {"file", "profile", "reference"} <= set(rows[0]):
        parser.error("Missing data or columns")
    for row in rows:
        if row["profile"] not in b.profiles:
            parser.error("Unknown profile. Use " + ", ".join(b.profiles))
        audio = (source.parent / row["file"]).resolve()
        if (
            not audio.is_relative_to(source.parent)
            or audio.suffix.lower() != ".wav"
            or not audio.is_file()
        ):
            parser.error("Use local WAV files under the manifest directory")
    model = b.w.load_model()
    n = base = after = negative = false = 0
    with target.open("x", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "row",
                "profile",
                "reference",
                "heard",
                "candidate",
                "original_errors",
                "candidate_errors",
            ]
        )
        for i, r in enumerate(rows, 1):
            profile = r["profile"]
            x = b.w.pcm_audio.decode_audio(str(source.parent / r["file"]))
            hyp = b.w.transcribe(model, x, vocabulary=b.profiles[profile])
            change = correct(hyp, profile)
            a = words(r["reference"])
            e1 = distance(a, words(hyp))
            e2 = distance(a, words(change))
            if a:
                n += len(a)
                base += e1
                after += e2
            else:
                negative += 1
                false += bool(words(hyp))
            writer.writerow([i, profile, r["reference"], hyp, change, e1, e2])
    if n:
        print(
            f"{n} reference words. Baseline WER {base/n:.2%}. Spelling experiment WER {after/n:.2%}."
        )
    if negative:
        print("Nonempty outputs on negative controls", false, "/", negative)


if __name__ == "__main__":
    main()
