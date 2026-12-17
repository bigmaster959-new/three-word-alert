"""Write one three-word production outage alert to /output/entry.txt.

The contest form is strict: exactly three words before a brief
parenthetical reason, all in a single line of at most 140 characters.
This program keeps a small bench of candidate alerts, scores them for
form and punch, and writes the winner. Keeping the bench in code makes
the choice auditable: every candidate is checked the same way, and a
candidate that breaks the form can never win, however funny it looks.
"""

import os
import re

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 140

# Each candidate is (alert, reason). The alert must be exactly three
# words; the reason is the brief parenthetical that should sharpen the
# joke, not explain it. The bench mixes deploy, pager, cache, queue and
# health-check angles so the scoring below has something real to choose
# between instead of rubber-stamping a single hard-coded line.
CANDIDATES = [
    ("Production Ghosted Us", "health checks left on read"),
    ("Yesterday It Worked", "then someone improved it"),
    ("Rollback Needs Rollback", "the emergency fix became the incident"),
    ("Cache Remembering Lies", "stale data, confident delivery"),
    ("Pager Achieved Harmony", "every service screaming in tune"),
    ("Queue Eating Jobs", "retries are just dessert"),
    ("Friday Deploy Landed", "the weekend now has a pager"),
    ("Latency Achieved Sentience", "p99 is writing memoirs"),
]

# Words that make an alert read as production trouble rather than a
# generic complaint. A candidate earns points for each one it uses,
# because the judge rewards reasons specific to real incident life:
# deploys, pagers, rollbacks, latency, health checks and friends.
PRODUCTION_WORDS = {
    "deploy",
    "pager",
    "rollback",
    "latency",
    "p99",
    "health",
    "checks",
    "cache",
    "queue",
    "retries",
    "production",
    "stale",
    "incident",
    "fix",
}

# Fresh-angle words: the image or slang twist that stops a line from
# reading like a recycled outage meme. "Ghosted" plus "left on read"
# turns a health check into a snubbed text message; "harmony" turns a
# pager storm into a choir. These earn more than plain production
# vocabulary because the sharpest laugh, not the most jargon, wins.
FRESH_WORDS = {
    "ghosted",
    "read",
    "harmony",
    "screaming",
    "tune",
    "dessert",
    "memoirs",
    "sentience",
    "lies",
    "confident",
}

# Recycled angles every on-call engineer has already seen pinned in a
# team chat. They are not banned -- a cliche can still land -- but a
# candidate leaning on one starts with a handicap, so a fresher line
# of similar strength beats it. "It worked yesterday" is the classic
# example: true, beloved, and quoted to death.
CLICHE_PHRASES = (
    "yesterday it worked",
    "friday deploy",
    "worked on my machine",
    "it was dns",
    "turn it off",
)


def render(alert, reason):
    """Render one candidate in the exact contest form."""
    return f"{alert} ({reason})"


def form_errors(line):
    """Return every way a rendered line breaks the contest form."""
    errors = []
    if not line.strip():
        errors.append("empty line")
    if len(line) > MAX_CHARS:
        errors.append(f"{len(line)} chars exceeds {MAX_CHARS}")
    if "\n" in line or "\r" in line:
        errors.append("more than one line")
    match = re.fullmatch(r"(.+?) \((.+)\)", line)
    if not match:
        errors.append("missing parenthetical reason")
        return errors
    alert, reason = match.groups()
    if len(alert.split()) != 3:
        errors.append(f"alert has {len(alert.split())} words, not three")
    if not reason.strip():
        errors.append("empty reason")
    if "(" in reason or ")" in reason:
        errors.append("nested parenthesis in reason")
    return errors


def score(line):
    """Score a valid line the way the brief weighs a laugh.

    Order of importance, mirrored from the judging criteria: a fresh
    angle first, then production-specific detail, then wordplay, then
    brevity. A repeated word in the alert (rollback / rollback) earns
    a small echo bonus because the repetition is the joke. Shorter
    lines read faster mid-incident, so length past a tight banner
    size earns nothing. A recycled phrase starts with a handicap: it
    must be much funnier than a fresh line to win, not just familiar.
    """
    lowered = line.lower()
    words = re.findall(r"[a-z0-9]+", lowered)
    fresh = sum(1 for word in words if word in FRESH_WORDS)
    flavour = sum(1 for word in words if word in PRODUCTION_WORDS)
    alert_words = lowered.split(" (", 1)[0].split()
    echo = 1 if len(set(alert_words)) < len(alert_words) else 0
    brevity = max(0, 70 - len(line)) / 70
    cliche = sum(3 for phrase in CLICHE_PHRASES if phrase in lowered)
    return fresh * 3 + flavour * 2 + echo + brevity - cliche


def ranked(candidates):
    """Return every form-valid candidate, best first, deterministically.

    Ties break toward the shorter line, then alphabetically, so two
    runs in two sandboxes always write byte-identical output. A
    candidate that breaks the form is dropped here, before scoring,
    because the gate judges form first: a four-word alert loses to
    any genuine three-word alert however funny it is.
    """
    valid = []
    for alert, reason in candidates:
        line = render(alert, reason)
        if not form_errors(line):
            valid.append(line)
    return sorted(valid, key=lambda line: (-score(line), len(line), line))


def choose(candidates):
    """Pick the highest-scoring candidate that passes the form gate."""
    lines = ranked(candidates)
    if not lines:
        raise ValueError("no candidate passes the three-word form gate")
    return lines[0]


def write_entry(line, path=OUTPUT_PATH):
    """Write the winning line as one UTF-8 line, rechecked on the way.

    The recheck guards the exact bytes that reach the judge: at most
    140 characters, exactly three words before the parenthesis, one
    brief parenthetical reason, and nothing else on the line.
    """
    errors = form_errors(line)
    if errors:
        raise ValueError(f"winning line breaks the form: {errors}")
    if len(line.encode("utf-8")) > MAX_CHARS:
        raise ValueError("winning line exceeds the byte-safe length")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def main():
    line = choose(CANDIDATES)
    write_entry(line)
    print(line)


if __name__ == "__main__":
    main()
