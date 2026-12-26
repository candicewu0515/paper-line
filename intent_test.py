"""Handwritten challenge cases. Run with --baseline to compare against the previous guide."""

import sys
from guide import Guide, UNKNOWN

CASES = [
    ("full paper|could you repeat that please", "January 22"),
    ("abstract|please say it again", "January 14"),
    ("abstract|could you give me the checklist please", "OpenReview"),
    ("full paper|what materials should I get ready", "anonymized"),
    ("abstract|when is the cutoff please", "January 14"),
    ("full paper|could you tell me the due date", "January 22"),
    ("how many days are there between the two deadlines", "8 days"),
    ("what is the gap between the abstract and full paper deadlines", "8 days"),
    ("could you tell me where to upload my submission", "OpenReview"),
    ("which portal do I use to submit", "OpenReview"),
    ("where did you get those dates", "Call for Papers"),
    ("what is your official source for the deadlines", "Call for Papers"),
    ("when is the workshop cutoff", UNKNOWN),
    ("which portal do I use for registration", UNKNOWN),
    ("what materials should I get ready for my visa", UNKNOWN),
    ("how many days until my trip", UNKNOWN),
    ("what is the fee for the full paper", UNKNOWN),
    ("how many days between the rebuttal and full paper", UNKNOWN),
    ("source for NeurIPS deadlines", UNKNOWN),
    ("when is the cutoff in Tokyo", UNKNOWN),
    ("full paper|repeat the workshop deadline", UNKNOWN),
    ("when is the cutoff for ICML 2028", UNKNOWN),
    ("what is the time gap between Beijing and New York", UNKNOWN),
    ("please upload my submission", UNKNOWN),
]
if __name__ == "__main__":
    n = 0
    for chain, expected in CASES:
        g = Guide()
        for prompt in chain.split("|"):
            answer = g.respond(prompt)
        ok = expected in answer
        print("PASS" if ok else "FAIL", chain, answer)
        n += ok
    print("Intent challenge", n, "/", len(CASES))
    if "--baseline" not in sys.argv:
        assert n == len(CASES)
