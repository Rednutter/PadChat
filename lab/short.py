"""Exploratory ASR test. Never use the expected label to select an individual hint."""

import bench as b
import json
from pathlib import Path

original = b.clips


def sample(split):
    if split == "short_commands":
        yield from original("commands")
    else:
        for group in ("dev", "holdout"):
            for i, cond, p, c, ref, x in original(group):
                if c == "call" and cond == "clean" or c == "silence" and group == "dev":
                    yield str(group) + "-" + str(i), cond, p, c, ref, x


# Single prompt for every clip, including the negatives and out-of-list calls.
b.w.recognition_prompt = (
    lambda vocabulary: "World of Warcraft. Go, stop, left, right, up, down, yes, no, heal, pull, kick, run, wait, help, defend, attack, retreat."
)
b.clips = sample
for name in ["short_commands", "short_controls"]:
    b.run(name, "base")
