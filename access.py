import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv("CHROME_BIN"))
    page = b.new_page(viewport=dict(width=360, height=800))
    page.goto("http://127.0.0.1:8765/")
    page.locator("#speak").uncheck()
    page.locator("#call").click()
    page.locator("#log p").first.wait_for()
    tests = {
        "status announcements": page.locator("#state").get_attribute("role")
        == "status",
        "named transcript": bool(page.locator("#log").get_attribute("aria-label")),
        "keyboard scroll": page.locator("#log").get_attribute("tabindex") == "0",
        "mobile target height": page.evaluate(
            "Array.from(document.querySelectorAll('button')).every(b=>b.getBoundingClientRect().height>=44)"
        ),
        "no horizontal overflow": page.evaluate(
            "document.documentElement.scrollWidth<=innerWidth"
        ),
        "mic instructions linked": bool(
            page.locator("#mic").get_attribute("aria-describedby")
        ),
    }
    for k, v in tests.items():
        print(k, v)
    print("Score 4", sum(tests.values()), "/", len(tests))
    b.close()
