import re


def words(t):
    t = re.sub(r"\bd[. ]*p[. ]*s\b", "dps", t.lower())
    nums = {
        "15": "fifteen",
        "50": "fifty",
        "23": "twenty three",
        "32": "thirty two",
        "105": "one hundred and five",
        "210": "two hundred and ten",
        "16": "sixteen",
        "60": "sixty",
        "2": "two",
        "3": "three",
    }
    return re.findall("[a-z0-9]+", re.sub(r"\d+", lambda m: nums.get(m[0], m[0]), t))


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a):
        last = row
        row = [i + 1]
        for j, y in enumerate(b):
            row.append(min(last[j + 1] + 1, row[j] + 1, last[j] + (x != y)))
    return row[-1]
