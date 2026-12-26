# Paper Line

Ask **“When is the abstract due?”** Then say **“New York”** and **“Full paper.”** Paper Line remembers the stage and time zone, so you can check both dates without starting over. It covers the ICML 2027 main track in English.

**Status** · Local browser demo with offline speech and an inbound-only Twilio adapter tested against fixtures. No public phone service is provided. You can run the demo without a Twilio account, API keys or cloud speech credits.

## Run on your computer

Use Python 3.12. The demo uses a local English browser voice if available. Otherwise install FFmpeg with the Flite filter for spoken replies. On Linux you may also need a C compiler, CMake and Python development headers to install PocketSphinx.

From the project directory in a POSIX shell, leave the three phone settings unset and run

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [the local app](http://127.0.0.1:8765/) in Chrome or Chromium. Select **Start demo**. Tap a shortcut or type a question. For voice input select **Record 4s**, allow the microphone, speak a short phrase, review the transcript and press **Ask**. Use **End demo** to release the microphone and disconnect. Start again to clear the previous transcript.

| Try | What to check |
|---|---|
| When is the abstract due? | January 14 at 11:59 PM Anywhere on Earth |
| New York | The same instant is January 15 at 6:59 AM in New York |
| Full paper | January 23 at 6:59 AM in New York |
| What should I prepare | A checklist for the current stage |
| Fees | Acknowledgment that the guide lacks this information |

The speech recognizer uses a small grammar. Unfamiliar speech may map to a different shortcut. Review the transcript before sending. Type longer questions such as “Do references count toward the page limit?” or “Can I reorder authors after the abstract deadline?” The assistant does not look up new facts or submit papers.

## Scope and provenance

[ICML 2027 Call for Papers](https://icml.cc/Conferences/2027/CallForPapers) is the source of the dates and summarized requirements. This independent guide uses a December 21, 2026 snapshot. Confirm deadlines and full policies with the organizers. Anywhere on Earth is UTC−12. Python zoneinfo converts dates for New York, Beijing, Los Angeles and UTC. The interface and spoken replies use the same deadline function.

The local client sends four seconds of audio over a loopback WebSocket to PocketSphinx. The app keeps conversation state in memory. It does not save call recordings or transcripts. Browser and device settings can affect microphone capture and speech. Keep personal data out of the demo.

## Test

Run `python check.py` for a quick check of unknown answers and simulated signed webhook and WebSocket traffic. To run the full suite on Linux, install FFmpeg with Flite and use a free port 8765. Stop any server already running on that port. Then run

```sh
python -m pip install playwright
python -m playwright install chromium
bash verify.sh
```

Set CHROME_BIN to a compatible Chromium executable to use an existing browser instead. Checks include a synthetic microphone in a mobile-sized viewport, playback progress, deadline conversions, disconnect handling and simulated call events. They do not measure human speech accuracy, public availability or real telephone behavior.

## Optional inbound integration

The adapter is disabled by default. Live telephony, speech services and hosting can incur charges. Do not activate it for a zero-cost demo. No outbound calling code is included.

For an independently provisioned installation, set PUBLIC_HOST to the external DNS name without scheme or port, INBOUND_NUMBER to the incoming E.164 number and TWILIO_AUTH_TOKEN via a secret manager. Never put these values into source control. The browser demo is disabled when these settings are active. Terminate TLS at a proxy forwarding HTTPS POST /voice and secure WebSocket /relay to the loopback process. Configure the incoming voice URL on the number to use that POST endpoint. Keep the local demo off the public internet.

The server validates Twilio signatures, number and direction. It sends [ConversationRelay TwiML](https://www.twilio.com/docs/voice/twiml/connect/conversationrelay), handles [setup and final prompts](https://www.twilio.com/docs/voice/conversationrelay/websocket-messages) and returns text. Speech processing for this path is handled by the provider. The dialogue engine is deterministic. Sessions are limited to 90 seconds idle, 30 answers and five minutes total.

Before live use, check [handshake validation](https://www.twilio.com/docs/voice/conversationrelay/onboarding), permissions, privacy, rate limits, proxy logging, actual caller access, costs and real hangups. Only the local path and mock interactions have been verified.

## License

[MIT](LICENSE) applies to this project's code and documentation. Third-party software, conference materials and services retain their own terms. AI assistance was used for development, testing and documentation.
