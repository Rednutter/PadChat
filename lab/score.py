"""Re-score captures without model, network, or microphone. JiWER is an optional cross-check."""

import csv, json, random, os, statistics, sys
from pathlib import Path
from metrics import words, distance
from candidate import correct

try:
    import jiwer
except ImportError:
    jiwer = None
os.chdir(Path(__file__).resolve().parent)


def get(split):
    return [
        json.loads(s)
        for s in Path(split + "-base.jsonl").read_text(encoding="utf8").splitlines()
    ]


def errors(ref, hyp):
    a, b = words(ref), words(hyp)
    e = distance(a, b)
    if jiwer and a:
        x = jiwer.process_words(" ".join(a), " ".join(b))
        assert e == x.substitutions + x.deletions + x.insertions
    return e


def summarize(name, rows):
    n = sum(r["n"] for r in rows)
    stats = [name, len(rows), n]
    for field in ["err", "newerr"]:
        err = sum(r[field] for r in rows)
        stats.extend(
            [
                err,
                round(100 * err / n, 2) if n else "-",
                sum(r[field] == 0 for r in rows),
            ]
        )
    print(*stats)
    return stats


def interval(rows):
    rng = random.Random(56)
    pairs = [
        [r for r in rows if r["i"] == i] for i in sorted(set(r["i"] for r in rows))
    ]
    diffs = []
    for _ in range(5000):
        draw = [r for pair in rng.choices(pairs, k=len(pairs)) for r in pair]
        diffs.append(
            100 * sum(r["err"] - r["newerr"] for r in draw) / sum(r["n"] for r in draw)
        )
    return [round(sorted(diffs)[i], 2) for i in (125, 4874)]


def check():
    for s in [
        "Can I get a rest?",
        "Heel.",
        "Ads.",
        "I need a break.",
        "Do not click the ads.",
        "Do not trade 50 gold.",
        "/say pull the ads",
        "|Hitem:123|hpull the ads|h",
    ]:
        for p in ["General", "Dungeon", "Quest", "Trade", "Number"]:
            assert correct(s, p) == s
    for route in ["search", "recipient", "number", "test", "command"]:
        assert correct("Pull the ads", "Dungeon", route) == "Pull the ads"
    assert correct("Pull the ads", "General") == "Pull the ads"
    assert correct("Do not pull the ads", "Dungeon") == "Do not pull the adds"
    assert words("D.P.S. 15") == words("DPS fifteen")


if __name__ == "__main__":
    check()
    print("Scoring with", "JiWER cross-check" if jiwer else "standard library")
    summary = [
        [
            "group",
            "clips",
            "words",
            "baseline_errors",
            "baseline_WER_pct",
            "baseline_exact",
            "candidate_errors",
            "candidate_WER_pct",
            "candidate_exact",
        ]
    ]
    detailed = []
    for split in sys.argv[1:] or [
        "dev",
        "holdout",
        "commands",
        "australia",
        "shipping",
    ]:
        rows = get(split)
        assert (
            len(rows)
            == dict(dev=98, holdout=98, commands=48, australia=18, shipping=5)[split]
        )
        if split == "shipping":
            assert all(r["err"] == 0 for r in rows[:4])
            assert (
                "thunder bluff" in rows[-1]["hyp"].lower()
                and len(rows[-1]["hyp"].split()) <= 18
            )
            print("Shipping sample checks passed")
            continue
        for r in rows:
            assert r["err"] == errors(r["ref"], r["hyp"])
            r["split"] = split
            r["after"] = correct(r["hyp"], r["profile"])
            r["newerr"] = errors(r["ref"], r["after"])
            detailed.append(r)
        speech = [r for r in rows if r["n"]]
        summary.append(summarize(split, speech))
        if split in ("dev", "holdout"):
            print(
                "Paired WER reduction in points, 95% bootstrap by phrase",
                interval(speech),
            )
            for key in ["condition", "category"]:
                for tag in sorted(set(r[key] for r in rows)):
                    summary.append(
                        summarize(split + "/" + tag, [r for r in rows if r[key] == tag])
                    )
            path = Path(split + "_pr4-base.jsonl")
            if path.exists():
                changes = get(split + "_pr4")
                assert len(changes) == 12
                index = {(r["i"], r["condition"]): r for r in speech}
                before = [index[r["i"], r["condition"]] for r in changes]
                assert all(a["audio"] == b["audio"] for a, b in zip(before, changes))
                print(
                    "PR4 Trade errors before/after",
                    sum(r["err"] for r in before),
                    sum(r["err"] for r in changes),
                    "transcripts changed",
                    sum(a["hyp"] != b["hyp"] for a, b in zip(before, changes)),
                )
        if split == "commands":
            for label in sorted(set(r["ref"] for r in rows)):
                summary.append(
                    summarize(
                        "commands/" + label, [r for r in rows if r["ref"] == label]
                    )
                )
        print(
            "Improved/worse",
            sum(r["newerr"] < r["err"] for r in rows),
            sum(r["newerr"] > r["err"] for r in rows),
        )
    with open("summary.csv", "w", newline="", encoding="utf8") as f:
        csv.writer(f).writerows(summary)
    with open("paired.csv", "w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(detailed[0]))
        writer.writeheader()
        writer.writerows(detailed)
