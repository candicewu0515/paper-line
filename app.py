from speech import render
import subprocess
import os, re, asyncio, json
from pathlib import Path
from aiohttp import web, WSMsgType
from guide import Guide, WELCOME
from twilio.request_validator import RequestValidator


def create(host="", token="", number=""):
    app = web.Application(client_max_size=32768)
    live = bool(host or token or number)
    if live and not (
        re.fullmatch(r"[a-z0-9.-]+", host)
        and token
        and re.fullmatch(r"\+[1-9]\d{6,14}", number)
    ):
        raise ValueError(
            "Set PUBLIC_HOST, TWILIO_AUTH_TOKEN and INBOUND_NUMBER together"
        )

    def signed(req, form=None):
        if not live or req.query_string:
            return False
        signature = req.headers.get("X-Twilio-Signature", "")
        schemes = ["https"] if form is not None else ["https", "wss"]
        return any(
            RequestValidator(token).validate(
                f"{s}://{host}{req.path}", form or {}, signature
            )
            for s in schemes
        )

    async def voice(req):
        form = await req.post()
        if (
            not signed(req, form)
            or form.get("Direction") != "inbound"
            or form.get("To") != number
        ):
            raise web.HTTPForbidden()
        return web.Response(
            content_type="application/xml",
            text=f'<Response><Connect><ConversationRelay url="wss://{host}/relay" welcomeGreeting="{WELCOME}" language="en-US" /></Connect></Response>',
        )

    async def relay(req):
        if live and not signed(req):
            raise web.HTTPForbidden()
        if not live and (
            req.host.split(":")[0] not in ("localhost", "127.0.0.1")
            or req.headers.get("Origin") != "http://" + req.host
        ):
            raise web.HTTPForbidden()
        ws = web.WebSocketResponse(max_msg_size=300000, receive_timeout=90)
        await ws.prepare(req)
        guide = Guide()
        answer = WELCOME
        ready = False
        turns = 0
        try:
            async with asyncio.timeout(300):
                async for msg in ws:
                    if not live and ready and msg.type == WSMsgType.BINARY:
                        transcript = await asyncio.to_thread(recognize, msg.data)
                        await ws.send_json(dict(type="heard", text=transcript))
                        continue
                    if msg.type != WSMsgType.TEXT or len(msg.data) > 16384:
                        break
                    event = json.loads(msg.data)
                    if not isinstance(event, dict):
                        break
                    kind = event.get("type")
                    if not live and ready and kind == "speak":
                        try:
                            audio = await asyncio.to_thread(render, answer)
                        except (OSError, subprocess.SubprocessError):
                            await ws.send_json(dict(type="silent"))
                        else:
                            await ws.send_bytes(audio)
                        continue
                    if ready and kind == "setup":
                        break
                    if kind == "prompt" and not isinstance(event.get("last"), bool):
                        break
                    if kind == "setup" and not ready:
                        if (
                            event.get("direction") != "inbound"
                            or live
                            and event.get("to") != number
                        ):
                            break
                        ready = True
                        if not live:
                            await ws.send_json(
                                dict(
                                    type="text",
                                    token=WELCOME,
                                    last=True,
                                    calendar=guide.calendar(),
                                    zone=guide.zone,
                                )
                            )
                    elif ready and kind == "prompt" and event.get("last") is True:
                        text = event.get("voicePrompt")
                        if not isinstance(text, str) or len(text) > 500:
                            break
                        answer = guide.respond(text)
                        reply = dict(type="text", token=answer, last=True)
                        if not live:
                            reply.update(calendar=guide.calendar(), zone=guide.zone)
                        await ws.send_json(reply)
                        turns += 1
                        if turns >= 30:
                            break
                    elif not ready or kind == "error":
                        break
        except (ValueError, TimeoutError, ConnectionError):
            pass
        finally:
            await ws.close()
        return ws

    async def index(req):
        return web.FileResponse(Path(__file__).with_name("index.html"))

    if not live:
        app.router.add_get("/", index)
    app.router.add_post("/voice", voice)
    app.router.add_get("/relay", relay)
    return app


def recognize(data):
    from pocketsphinx import Decoder

    decoder = Decoder(lm=None, loglevel="ERROR")
    decoder.add_jsgf_string(
        "questions",
        """#JSGF V1.0;
    grammar questions;
    public <request> = [what are the] deadlines | [when is the] (abstract | full paper) [due] | what should i prepare | new york | beijing | repeat | both | source | fees | los angeles | pacific time | eastern time | what are both deadlines | say that again | paper deadline | how many days apart | which submission portal;
    """,
    )
    decoder.activate_search("questions")
    decoder.start_utt()
    decoder.process_raw(data, False, True)
    decoder.end_utt()
    return decoder.hyp().hypstr if decoder.hyp() else ""


if __name__ == "__main__":
    web.run_app(
        create(
            *(
                os.getenv(k, "")
                for k in ("PUBLIC_HOST", "TWILIO_AUTH_TOKEN", "INBOUND_NUMBER")
            )
        ),
        host="127.0.0.1",
        port=8765,
        access_log=None,
    )
