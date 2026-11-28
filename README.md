# speech2sub Bot

A Telegram bot that generates an SRT subtitle file from audio, voice messages, and videos.

## Current transcription engine

The current stable implementation uses the Google Speech Recognition web service through the `SpeechRecognition` package. It therefore requires an internet connection and is not an offline transcription engine.

## Requirements

- Python 3.11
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

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python bot.py
```
