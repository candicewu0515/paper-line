from app import recognize
from check import audio

phrases = [
    "deadlines",
    "full paper",
    "when is the abstract due",
    "new york",
    "what should i prepare",
    "los angeles",
    "pacific time",
    "eastern time",
    "what are both deadlines",
    "when is the full paper due",
    "say that again",
    "paper deadline",
]
score = 0
for phrase in phrases:
    result = recognize(audio(phrase))
    print("PASS" if result == phrase else "FAIL", phrase, "=>", result)
    score += result == phrase
print("Score 9", score, "/", len(phrases))
