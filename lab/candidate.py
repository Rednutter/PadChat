"""Offline experiment only. No clipboard, model changes, chat sends or saved settings."""

import re

# Keep rules scoped to the already-available companion profile. Do not infer
# destinations or rewrite standalone homophones such as "rest", "heal" or "adds".
RULES = {
    "Dungeon": [
        (
            r"\b(pull|kill|kite|tank|stun|clear|focus|grab|handle) (the |those |these )?ads\b",
            r"\1 \2adds",
        ),
        (
            r"\b(get|got|lost|lose|pull|hold|keep|drop|take|steal|have|has) agro\b",
            r"\1 aggro",
        ),
        (r"\b(cool) down(s?)\b(?= (?:for|on|before|after|during)\b)", r"\1down\2"),
        (r"\b(on|your|my|our|their) cool down(s?)\b", r"\1 cooldown\2"),
        (r"\b(for|to|in|outside|at) (the )?dead minds\b", r"\1 \2Deadmines"),
    ],
    "Quest": [
        (r"\bwhaling caverns\b", "Wailing Caverns"),
        (r"\b(to|from|in|at|outside) storm wind\b", r"\1 Stormwind"),
        (r"\b(to|from|in|at|outside) orgroomer\b", r"\1 Orgrimmar"),
    ],
    "Trade": [(r"\bsilver leaf\b", "silverleaf"), (r"\bpeas bloom\b", "peacebloom")],
}


def correct(text, profile, route="chat"):
    if route != "chat" or text.lstrip().startswith("/") or "|" in text:
        return text
    for pattern, replacement in RULES.get(profile, ()):
        text = re.sub(pattern, replacement, text, flags=re.I)
    return text
