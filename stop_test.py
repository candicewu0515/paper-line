import os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=os.getenv("CHROME_BIN"),
        args=["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"],
    )
    page = b.new_page()
    page.add_init_script(
        """const get=navigator.mediaDevices?.getUserMedia.bind(navigator.mediaDevices);
    if(get)navigator.mediaDevices.getUserMedia=async options=>{
      const stream=await get(options);window.track=stream.getTracks()[0];return stream
    }"""
    )
    page.goto("http://127.0.0.1:8765/")
    page.locator("#speak").uncheck()
    page.locator("#call").click()
    page.locator("#mic").click()
    page.wait_for_function("window.track?.readyState==='live'")
    page.locator("#call").click()
    page.wait_for_timeout(300)
    checks = [
        page.evaluate("track.readyState==='ended'"),
        page.locator("#mic").is_disabled(),
    ]
    page.locator("#call").click()
    page.locator("#q").fill("new session")
    page.wait_for_timeout(4200)
    checks.extend(
        [
            page.locator("#q").input_value() == "new session",
            page.locator("#mic").is_enabled(),
        ]
    )
    print(
        "stopped within 300ms after click, disabled, draft preserved, enabled", checks
    )
    print("Score 10", sum(checks), "/", len(checks))
    b.close()
