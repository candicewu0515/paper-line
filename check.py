from aiohttp.test_utils import TestClient, TestServer
from aiohttp import WSServerHandshakeError
from app import create, recognize, RequestValidator
from guide import Guide, UNKNOWN
from xml.etree import ElementTree as ET
import asyncio, subprocess, sys


def audio(s):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "flite=text=" + s + ":voice=slt",
            "-ar",
            "16000",
            "-f",
            "s16le",
            "-",
        ]
    )


async def integration():
    host = "example.invalid"
    number = "+12025550100"
    signer = RequestValidator("test-fixture")

    def header(url, form=None):
        return {"X-Twilio-Signature": signer.compute_signature(url, form or {})}

    async with TestClient(TestServer(create(host, "test-fixture", number))) as client:
        assert (await client.post("/voice")).status == 403
        assert (await client.get("/")).status == 404
        for direction in ["outbound-api", "inbound"]:
            f = dict(Direction=direction, To=number)
            res = await client.post(
                "/voice", data=f, headers=header("https://" + host + "/voice", f)
            )
            if direction != "inbound":
                assert res.status == 403
                continue
            url = (
                ET.fromstring(await res.text())
                .find("Connect/ConversationRelay")
                .get("url")
            )
            assert url == "wss://example.invalid/relay"
        try:
            await client.ws_connect("/relay")
            raise AssertionError("unsigned upgrade succeeded")
        except WSServerHandshakeError as e:
            assert e.status == 403
        async with client.ws_connect("/relay", headers=header(url)) as ws:
            await ws.send_json(dict(type="setup", direction="inbound", to=number))
            for last in [False, True]:
                await ws.send_json(
                    dict(
                        type="prompt",
                        voicePrompt="abstract" if last else "full paper",
                        last=last,
                    )
                )
            ans = await ws.receive_json(timeout=3)
            assert (
                ans["type"] == "text" and ans["last"] and "January 14" in ans["token"]
            )
            for utterance, fragment in [
                ("New York", "January 15"),
                ("how many days apart", "8 days"),
                ("which portal do I use to submit", "OpenReview"),
                ("when is the workshop cutoff", UNKNOWN),
            ]:
                await ws.send_json(
                    dict(type="prompt", voicePrompt=utterance, last=True)
                )
                response = await ws.receive_json(timeout=3)
                assert set(response) == {"type", "token", "last"}
                assert fragment in response["token"]
                if fragment == "8 days":
                    assert (
                        "January 23" in response["token"]
                        and "New York" in response["token"]
                    )
            print(
                "PASS signed fixture through intent model, calendar, portal and unknown"
            )
    print("PASS simulated signed webhook, TwiML, WebSocket and rejection checks")


if __name__ == "__main__":
    for q in [
        "neurips deadline",
        "workshop deadline",
        "fees",
        "ICML 2026",
        "London local time",
        "I want a visa",
        "SIGMOD deadline",
        "paper submission price",
    ]:
        assert Guide().respond(q) == UNKNOWN, q
    print("PASS unknowns")
    asyncio.run(integration())
    if "--audio" in sys.argv:
        for s in [
            "deadlines",
            "full paper",
            "when is the abstract due",
            "new york",
            "what should i prepare",
            "how many days apart",
            "which submission portal",
        ]:
            assert recognize(audio(s)) == s
            print("PASS synthetic speech:", s)
