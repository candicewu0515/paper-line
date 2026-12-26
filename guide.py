"""Snapshot of https://icml.cc/Conferences/2027/CallForPapers on Dec 21 2026."""

from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import re
from intents import classify

WELCOME = "Welcome to Paper Line, an automated guide to ICML 2027 main papers. Ask about deadlines, preparation, or time zones."
UNKNOWN = "I don't know that from my ICML 2027 notes. Please check the official call for papers."
ZONES = {
    "Anywhere on Earth": timezone(timedelta(hours=-12)),
    "New York": ZoneInfo("America/New_York"),
    "Beijing": ZoneInfo("Asia/Shanghai"),
    "UTC": timezone.utc,
    "Los Angeles": ZoneInfo("America/Los_Angeles"),
}
DATES = {"Abstract": 14, "Full paper": 22}


class Guide:
    def __init__(self):
        self.stage = list(DATES)
        self.zone = "Anywhere on Earth"
        self.previous = WELCOME

    def deadline(self, stage):
        return datetime(
            2027, 1, DATES[stage], 23, 59, tzinfo=ZONES["Anywhere on Earth"]
        ).astimezone(ZONES[self.zone])

    def calendar(self):
        return [
            dict(
                date=self.deadline(name)
                .strftime("%b %d · %I:%M %p")
                .replace("· 0", "· "),
                focus=self.stage == [name],
            )
            for name in DATES
        ]

    def respond(self, text):
        self.previous = self.answer(text)
        return self.previous

    def answer(self, text):
        q = re.sub("[^a-z0-9 ]", " ", text.lower()).strip()
        q = re.sub(r"\bi\s*c\s*m\s*l\b", "icml", q)
        q = " ".join(q.split())
        for short in ("utc", "aoe", "nyc", "la", "pst", "est", "cst"):
            expanded = {"nyc": "new york", "la": "los angeles"}.get(short, short)
            q = re.sub(r"\b" + r"\s*".join(short) + r"\b", expanded, q)

        def has(pattern):
            return re.search(r"\b(?:" + pattern + r")\b", q)

        if re.fullmatch(r"(please )?(repeat|say that again)( please)?", q):
            return self.previous
        q = re.sub(r"how many pages", "pages", q)
        q = re.sub(
            r"(can|may) (i|we) (add|remove) (an |new |an additional )?authors? after (the )?abstract deadline",
            "abstract requirements",
            q,
        )
        # Scope these intents to entire utterances to avoid answering other venues.
        topic = re.sub(r"^(?:for )?icml 2027 | for icml 2027$", "", q)
        if re.fullmatch(
            r"where (?:do|can|should) (?:i|we) submit(?: (?:my |the )?(?:abstract|paper|full paper))?",
            topic,
        ):
            return "Submit both stages through OpenReview. Use the ICML 2027 Conference link in the official call."
        if re.fullmatch(
            r"(?:do (?:i|we) need (?:an )?ai disclosure(?: statement)?|is ai disclosure required)",
            topic,
        ):
            self.stage = ["Full paper"]
            return "Yes. Include an AI disclosure statement even if you did not use AI. It is outside the main page limit."
        if re.fullmatch(
            r"(?:can|may) (?:i|we) reorder (?:the )?authors after (?:the )?abstract deadline",
            topic,
        ):
            self.stage = ["Abstract"]
            return "Yes. You can reorder the authors after the abstract deadline, but cannot add or remove anyone."
        if re.fullmatch(
            r"do references count (?:towards?|against) (?:the )?(?:eight |8 )?page limit",
            topic,
        ):
            self.stage = ["Full paper"]
            return "No. References are outside the eight main pages."
        if re.fullmatch(r"can (?:i|we) (?:use|submit) a placeholder abstract", topic):
            self.stage = ["Abstract"]
            return "No placeholders. Submit a complete abstract. Substantial rewrites of a placeholder risk rejection."
        if re.fullmatch(
            r"when (?:is|are) (?:the )?supplementary materials? due", topic
        ):
            return "There is no separate supplementary deadline. " + self.answer(
                "full paper deadline"
            )
        allowed = set(
            """i me my we our a the and or are is s what when how do does can you tell please remind give should have to that this it those about for of on at by in as now convert from into both first second icml 2027 main track conference paper papers full abstract abstracts manuscript pdf complete submission submissions submit date dates deadline deadlines time times zone zones due versus vs difference between prepare need bring checklist ready include required format pages materials requirements anonymize anonymized source verify reference new york eastern est et beijing shanghai china utc cst los angeles pacific pst pt anywhere earth aoe""".split()
        )
        if set(q.split()) - allowed:
            intent = classify(topic)
            if intent == "repeat":
                return self.previous
            if intent == "gap":
                days = (self.deadline("Full paper") - self.deadline("Abstract")).days
                return (
                    f"The full paper is due {days} days after the abstract. "
                    + self.answer("both deadlines")
                )
            canonical = {
                "checklist": "checklist",
                "deadline": "deadline",
                "portal": "where do i submit",
                "source": "source",
            }.get(intent)
            return self.answer(canonical) if canonical else UNKNOWN
        if has("source|verify|reference"):
            return "See the ICML 2027 Call for Papers on I C M L dot C C, under Important Dates and Policies. My notes are from December 21, 2026."
        abstract, full = has("abstracts?"), has("full|manuscript|pdf")
        prep = has(
            "prepare|need|bring|checklist|ready|include|required|format|pages?|materials|requirements|anonymize|anonymized"
        )
        when = has(
            "when|due|deadlines?|time|dates?|both|first|second|submit|submission|paper|papers"
        )
        if has("both") or (abstract and full):
            self.stage = list(DATES)
        elif abstract or has("first"):
            self.stage = ["Abstract"]
        elif (
            full
            or has("second")
            or has("paper|papers")
            and has("what about|when|due|deadline")
        ):
            self.stage = ["Full paper"]
        elif has("deadlines|dates"):
            self.stage = list(DATES)
        if has("cst"):
            return "CST is ambiguous. Please specify Beijing, or give a supported city or UTC."
        matches = [
            name
            for name, pattern in zip(
                ZONES,
                [
                    "aoe|anywhere on earth",
                    "new york|eastern|est|et",
                    "beijing|shanghai|china",
                    "utc",
                    "los angeles|pacific|pst|pt",
                ],
            )
            if has(pattern)
        ]
        if len(matches) > 1:
            return "Please choose one time zone at a time. I can convert the same deadline again."
        zone = matches[0] if matches else None
        if has("in") and not zone and re.search(r"\bin (?!the |icml|2027)", q):
            return UNKNOWN
        if not (abstract or full or prep or when or zone):
            return UNKNOWN
        self.zone = zone or self.zone
        answer = []
        if not prep or has("deadline|deadlines|when|due"):
            for stage in self.stage:
                dt = self.deadline(stage)
                local = dt
                expired = dt + timedelta(minutes=1) <= datetime.now(timezone.utc)
                answer.append(
                    f"{stage} {'was' if expired else 'is'} due January {local.day}, 2027 at {local:%I:%M %p} {self.zone}."
                )
        if prep or has("difference|versus|vs"):
            if "Abstract" in self.stage:
                answer.append(
                    "In OpenReview, enter a title, all authors and a complete abstract. No placeholders. After that deadline you cannot add or remove authors."
                )
            if "Full paper" in self.stage:
                answer.append(
                    "Prepare one anonymized file with up to eight main pages. Include an impact statement and AI disclosure. Supplementary material has no later deadline."
                )
        return " ".join(answer)
