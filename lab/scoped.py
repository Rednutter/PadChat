"""Lab-only variant. Skip oversized custom terms, keep the original base-term stopping rule."""

import bench as b
import runpy, json
from speech_vocabulary import BASE_TERMS, custom_terms


def scoped(value=""):
    output = []
    seen = set()
    for is_base, terms in [(False, custom_terms(value)), (True, BASE_TERMS)]:
        for term in terms:
            if term.casefold() in seen:
                continue
            text = "World of Warcraft. " + ", ".join(output + [term]) + "."
            if len(text.encode("utf8")) > 125:
                if is_base:
                    break
                continue
            output.append(term)
            seen.add(term.casefold())
    return "World of Warcraft. " + ", ".join(output) + "."


if __name__ == "__main__":
    original = b.w.recognition_prompt
    pr4 = runpy.run_path("../forge/Helper/speech_vocabulary.py")["recognition_prompt"]
    assert all(original(v) == scoped(v) for v in b.profiles.values())
    sample = "Thunder Bluff, Orgrimmar, Ironforge, Darnassus, Silvermoon, Stormwind, Blackrock Depths, Scarlet Monastery, DPS, MC"
    assert "DPS, MC" in scoped(sample) and len(scoped(sample).encode()) <= 125
    x = next(
        x for i, cond, p, c, ref, x in b.clips("holdout") if i == 32 and cond == "noise"
    )
    model = b.w.load_model()
    with open("repeat.jsonl", "w") as out:
        for trial in range(3):
            options = [("original", original), ("pr4", pr4), ("scoped", scoped)]
            for name, fn in options[trial:] + options[:trial]:
                b.w.recognition_prompt = fn
                v = b.profiles["Trade"]
                hyp = b.w.transcribe(model, x, vocabulary=v)
                print(
                    json.dumps(dict(trial=trial, variant=name, prompt=fn(v), hyp=hyp)),
                    file=out,
                    flush=True,
                )
                print(name, hyp, flush=True)
