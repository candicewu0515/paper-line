import sys
from guide import Guide, UNKNOWN

tests = {
    6: [
        ("full paper|abstract in CST|Beijing", "January 15", "January 23"),
        ("abstract|full paper in UTC and Beijing|UTC", "January 23", "January 15"),
        ("abstract in CST|new york", "January 15", "January 23"),
        ("full paper|fees|UTC", "January 23", "January 15"),
        ("abstract|full paper in CST|abstract", "January 14", "January 22"),
    ],
    7: [
        ("abstract in U T C", "11:59 AM UTC"),
        ("full paper A.O.E.", "January 22"),
        ("abstract in N Y C", "06:59 AM"),
        ("abstract in L.A.", "03:59 AM"),
        ("full paper in P S T", "03:59 AM"),
        ("abstract in E.S.T.", "06:59 AM"),
        ("full paper in London", UNKNOWN),
    ],
    8: [
        ("where do I submit", "OpenReview"),
        ("do I need an AI disclosure", "AI disclosure"),
        ("can I reorder authors after the abstract deadline", "reorder"),
        ("do references count toward the page limit", "References"),
        ("can I use a placeholder abstract", "No placeholders"),
        ("when is supplementary material due", "January 22"),
        ("where is the workshop", UNKNOWN),
    ],
}
for n, group in tests.items():
    if n > int(sys.argv[1]):
        break
    count = 0
    for case in group:
        g = Guide()
        for q in case[0].split("|"):
            a = g.respond(q)
        ok = case[1] in a and (len(case) == 2 or case[2] not in a)
        print("PASS" if ok else "FAIL", case[0], a)
        count += ok
    print("Score", n, count, "/", len(group))
