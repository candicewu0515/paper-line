import os
from pathlib import Path
import tempfile, subprocess
from playwright.sync_api import sync_playwright, expect

with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
    fixture = Path(folder) / "mic.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "flite=text=when is the abstract due:voice=slt",
            "-af",
            "adelay=450,apad=pad_dur=4",
            "-ar",
            "48000",
            str(fixture),
        ],
        check=True,
    )
    b = p.chromium.launch(
        executable_path=os.getenv("CHROME_BIN"),
        args=[
            "--use-fake-device-for-media-stream",
            "--use-fake-ui-for-media-stream",
            "--use-file-for-fake-audio-capture=" + str(fixture),
        ],
    )
    page = b.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("http://127.0.0.1:8765")
    click = lambda name: page.get_by_role("button", name=name, exact=True).click()
    click("Start demo")
    expect(page.locator("#log")).to_contain_text("Welcome")
    page.wait_for_function(
        "player.currentTime > 0.1 || window.speechSynthesis?.speaking", timeout=5000
    )
    print("PASS playback started")
    click("Record 4s")
    expect(page.locator("#q")).to_have_value("when is the abstract due", timeout=10000)
    click("Ask")
    for action, value in [
        (None, "January 14"),
        ("New York", "January 15, 2027 at 06:59 AM"),
        ("Full paper", "January 23"),
        ("What should I prepare", "anonymized"),
        ("How many days apart", "8 days"),
        ("Fees", "don't know"),
    ]:
        if action:
            click(action)
        expect(page.locator("#log p").last).to_contain_text(value)
        if action == "New York":
            expect(page.locator("#date0")).to_have_text("Jan 15 · 6:59 AM")
            expect(page.locator("#date1")).to_have_text("Jan 23 · 6:59 AM")
        print(page.locator("#log p").last.inner_text())
    click("End demo")
    click("Start demo")
    click("Deadlines")
    expect(page.locator("#log p").last).to_contain_text("January 22")
    print(
        "PASS mobile browser, simulated microphone, context, fallback, reset.",
        page.locator("#state").inner_text(),
    )
    expect(page.locator("#date0")).to_have_text("Jan 14 · 11:59 PM")
    assert not errors, errors
    b.close()
