"""Offline rendering of app-authored English answers only."""

import re
import subprocess
import tempfile
from pathlib import Path


def spoken(answer):
    for short, long in [
        ("ICML", "I C M L"),
        (" UTC", " U T C"),
        (" AI ", " A I "),
        ("2027", "twenty twenty seven"),
        ("OpenReview", "Open Review"),
        ("January 14,", "January fourteenth,"),
        ("January 15,", "January fifteenth,"),
        ("January 22,", "January twenty second,"),
        ("January 23,", "January twenty third,"),
    ]:
        answer = answer.replace(short, long)
    return re.sub(r"\b0?(\d+):59 ([AP])M\b", r"\1 fifty nine \2 M,", answer)


def render(answer):
    with tempfile.TemporaryDirectory() as directory:
        Path(directory, "answer.txt").write_text(spoken(answer), encoding="utf-8")
        return subprocess.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "flite=textfile=answer.txt:voice=slt",
                "-ar",
                "16000",
                "-f",
                "wav",
                "-",
            ],
            cwd=directory,
            timeout=6,
            stderr=subprocess.DEVNULL,
        )
