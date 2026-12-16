"""Text-only counterexamples. These intentionally probe ambiguous phrases."""

from candidate import correct
import csv

examples = [
    ("Dungeon", "Do not click the ads."),
    ("Dungeon", "Can we pull the ads from our guild page?"),
    ("Dungeon", "Take a rest before the boss."),
    ("Dungeon", "Give them time to cool down after the argument."),
    ("Quest", "We walked through a storm wind yesterday."),
    ("Trade", "I need silver leaf for a painting."),
    ("Trade", "When do peas bloom?"),
    ("General", "Please kill the ads on that page."),
    ("Number", "Pay fifty silver."),
    ("Dungeon", "I am going to sell an ad."),
    ("Trade", "The price went up."),
    ("Quest", "I need to go to the bank."),
]
with open("counterexamples.csv", "w", encoding="utf8", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["profile", "ordinary_text", "experiment", "changed"])
    for p, x in examples:
        y = correct(x, p)
        wr.writerow([p, x, y, x != y])
        if x != y:
            print(x, "->", y)
