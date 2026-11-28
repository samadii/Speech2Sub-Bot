# Voice2srt Bot

A Telegram bot that generates an SRT subtitle file from audio, voice messages, and videos.

## Current transcription engine

The current stable implementation uses the Google Speech Recognition web service through the `SpeechRecognition` package. It therefore requires an internet connection and is not an offline transcription engine. Faster-Whisper and Vosk are planned for the v2 engine layer and are not enabled yet.

## Requirements

- Python 3.11
- FFmpeg available in `PATH`
- Telegram bot token, API ID, and API hash

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `BOT_TOKEN` | Yes | Telegram bot token from BotFather |
| `API_ID` | Yes | Telegram API ID |
| `API_HASH` | Yes | Telegram API hash |
| `LANG_CODE` | No | Google recognition language code; defaults to `en-US` |
| `LOG_LEVEL` | No | Python logging level; defaults to `INFO` |

## Run locally

Install FFmpeg first, then:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python bot.py
```

On Windows, activate the environment with `.venv\\Scripts\\activate`.

## Deployment

The included `Procfile` starts the bot as a worker:

```text
worker: python3 bot.py
```

Make sure FFmpeg is installed by the hosting environment. Configure the required environment variables in the host's dashboard.

## v2 development

The `v2-development` branch is where the v2 refactor is being built. The `main` branch remains the stable original version until the new implementation has been tested.

Planned work:
1. Harden file handling, audio conversion, segmentation, and SRT output.
2. Add a shared transcription-engine interface with Faster-Whisper and Vosk.
3. Add bounded job scheduling and cancellation.
4. Add SRT, VTT, and TXT output options.
5. Improve bot commands and error reporting.
6. Validate Render and VPS deployment profiles.
