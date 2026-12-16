"""Compare short prompt runs with the exact same PCM inputs."""

from score import get
import csv

before = get("commands")
after = get("short_commands")
for split in ["dev", "holdout"]:
    before.extend(
        r
        for r in get(split)
        if (r["category"] == "call" and r["condition"] == "clean")
        or (split == "dev" and r["category"] == "silence")
    )
after += get("short_controls")
assert len(before) == len(after) == 66
with open("short_results.csv", "w", newline="", encoding="utf8") as f:
    writer = csv.writer(f)
    writer.writerow(
        [
            "i",
            "category",
            "reference",
            "baseline",
            "alternative",
            "baseline_errors",
            "alternative_errors",
        ]
    )
    for a, b in zip(before, after):
        assert a["audio"] == b["audio"] and a["ref"] == b["ref"]
        writer.writerow(
            [a["i"], a["category"], a["ref"], a["hyp"], b["hyp"], a["err"], b["err"]]
        )
for cat in ["commands", "call", "silence"]:
    pairs = [
        (x["err"], y["err"]) for x, y in zip(before, after) if x["category"] == cat
    ]
    print(
        cat,
        len(pairs),
        "exact before/after",
        sum(a == 0 for a, b in pairs),
        sum(b == 0 for a, b in pairs),
        "newly correct",
        sum(a > 0 and b == 0 for a, b in pairs),
        "newly wrong",
        sum(a == 0 and b > 0 for a, b in pairs),
    )
