"""Local simulated conversation lifecycle with a fixture token."""

from check import create, RequestValidator, TestClient, TestServer, asyncio
from aiohttp import WSMsgType


async def verify():
    host = "example.invalid"
    number = "+12025550100"
    headers = {
        "X-Twilio-Signature": RequestValidator("fixture").compute_signature(
            "wss://" + host + "/relay", {}
        )
    }
    setup = dict(type="setup", direction="inbound", to=number)
    prompt = dict(type="prompt", last=True, voicePrompt="full paper")
    cases = [
        ("ordinary turn", [setup], True),
        ("partial then final", [setup, dict(prompt, last=False)], True),
        ("interruption", [setup, dict(type="interrupt")], True),
        ("no setup", [], False),
        ("wrong number", [dict(setup, to="+12025550101")], False),
        ("outbound", [dict(setup, direction="outbound-api")], False),
        ("second setup", [setup, setup], False),
        (
            "missing final flag",
            [setup, dict(type="prompt", voicePrompt="abstract")],
            False,
        ),
        ("nonboolean final flag", [setup, dict(prompt, last="false")], False),
    ]
    score = 0
    async with TestClient(TestServer(create(host, "fixture", number))) as client:
        for title, events, expected in cases:
            async with client.ws_connect("/relay", headers=headers) as ws:
                for event in events + [prompt]:
                    await ws.send_json(event)
                result = await ws.receive(timeout=2)
                ok = (
                    (result.type == WSMsgType.TEXT and "January 22" in result.data)
                    if expected
                    else result.type == WSMsgType.CLOSE
                )
                print(title, ok)
                score += ok
    print("Score 5", score, "/", len(cases))


asyncio.run(verify())
