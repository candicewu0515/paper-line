from guide import Guide, UNKNOWN
import sys

cases = [
    [
        ("what do I need to submit the abstract", "OpenReview"),
        ("what should I prepare for the full paper", "anonymized"),
        ("how many pages for the full paper", "eight main pages"),
        ("can I add authors after the abstract deadline", "cannot add"),
        ("what is required for the abstract", "OpenReview"),
        ("what do I need for a workshop", UNKNOWN),
    ],
    [
        ("abstract in new york and beijing", "one time zone"),
        ("full paper in UTC and eastern", "one time zone"),
        ("abstract in Pacific time", "03:59 AM"),
        ("full paper in Los Angeles", "January 23"),
        ("abstract in Beijing", "07:59 PM"),
        ("abstract in utc", "11:59 AM"),
        ("deadline in CST", "ambiguous"),
    ],
    [
        ("abstract|fees|repeat", UNKNOWN),
        ("abstract|source|repeat", "Call for Papers"),
        ("abstract|repeat the workshop deadline", UNKNOWN),
        ("abstract|fees|new york", "January 15"),
        ("full paper|say that again", "January 22"),
        ("abstract|when is the paper due", "January 22"),
        ("full paper|what about the abstract", "January 14"),
    ],
]
for i, group in enumerate(cases[: int(sys.argv[1])], 1):
    score = 0
    for sequence, key in group:
        g = Guide()
        for q in sequence.split("|"):
            a = g.respond(q)
        ok = key in a
        print("PASS" if ok else "FAIL", sequence, "=>", a)
        score += ok
    print("Score", i, score, "/", len(group))
