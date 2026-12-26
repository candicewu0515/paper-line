"""Small supervised text classifier for English follow-ups.

Fit TF-IDF from the labeled phrases below. Rank labels using their two
nearest examples under cosine similarity. Scores are not probabilities.
No prompts, training examples or features leave the process.
"""

import math
from collections import Counter, defaultdict

EXAMPLES = {
    "gap": [
        "how many days between submissions",
        "what is the gap between deadlines",
        "days between abstract and full paper",
        "how far apart are the two deadlines",
        "what is the gap from abstract to full paper",
    ],
    "repeat": [
        "could you repeat it",
        "say that one more time",
        "can you say that again",
        "please repeat your answer",
        "repeat that",
    ],
    "checklist": [
        "show me a checklist",
        "what do i get ready",
        "walk me through the materials",
        "give me the submission checklist",
        "which materials do i need",
    ],
    "deadline": [
        "what is the cutoff",
        "tell me the due date",
        "remind me of the deadline",
        "when exactly is it due",
        "can you tell me the cutoff date",
    ],
    "portal": [
        "where should i upload my paper",
        "which submission portal should i use",
        "what portal do we use",
        "where to submit",
        "where do i upload the submission",
    ],
    "source": [
        "where did you find the dates",
        "where did you get the deadlines",
        "what is your source",
        "show the official source",
        "where can i verify those dates",
    ],
}
FILLERS = set(
    "a an the to of for please could can you tell me we do i is should my your it those there are that in".split()
)


def terms(sentence):
    return [w for w in sentence.split() if w not in FILLERS]


def fit():
    docs = [
        (label, terms(phrase))
        for label, phrases in EXAMPLES.items()
        for phrase in phrases
    ]
    counts = Counter(t for _, tokens in docs for t in set(tokens))
    weights = {
        token: 1 + math.log((1 + len(docs)) / (1 + df)) for token, df in counts.items()
    }

    def vector(tokens):
        v = {w: count * weights[w] for w, count in Counter(tokens).items()}
        norm = math.sqrt(sum(n * n for n in v.values()))
        return {w: n / norm for w, n in v.items()}

    training = [(label, vector(tokens)) for label, tokens in docs]

    def classify(text):
        tokens = terms(text)
        if not tokens or not set(tokens) <= weights.keys():
            return None
        query = vector(tokens)
        by_class = defaultdict(list)
        for label, example in training:
            by_class[label].append(
                sum(val * example.get(w, 0) for w, val in query.items())
            )
        ranks = sorted(
            (
                (sum(sorted(scores)[-2:]) / 2, label)
                for label, scores in by_class.items()
            ),
            reverse=True,
        )
        (score, label), (runner_up, _) = ranks[:2]
        if score < 0.48 or score - runner_up < 0.13:
            return None
        # Never interpret an upload request as permission to act.
        if label == "portal" and not {"where", "which", "what"}.intersection(tokens):
            return None
        if (
            label != "gap"
            and ({"full", "abstract", "paper"} & set(tokens))
            and label != "portal"
        ):
            return None
        if label == "gap" and not {"days", "gap", "apart"}.intersection(tokens):
            return None
        return label

    return classify


classify = fit()
