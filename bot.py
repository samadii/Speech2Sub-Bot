"""Telegram bot entry point for speech-to-subtitle conversion."""

import asyncio
import logging
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import speech_recognition as sr
import static_ffmpeg

from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from display_progress import progress_for_pyrogram
from segmentAudio import silenceRemoval
from subtitles.srt import write_cue


logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
API_ID = os.environ.get("API_ID")
API_HASH = os.environ.get("API_HASH")
LANG_CODE = os.environ.get("LANG_CODE", "en-US")

missing = [
    name for name, value in {
        "BOT_TOKEN": BOT_TOKEN,
        "API_ID": API_ID,
        "API_HASH": API_HASH,
    }.items() if not value
]
if missing:
    raise RuntimeError("Missing required environment variables: " + ", ".join(missing))

try:
    API_ID = int(API_ID)
except ValueError as exc:
    raise RuntimeError("API_ID must be an integer.") from exc

Bot = Client("Bot", bot_token=BOT_TOKEN, api_id=API_ID, api_hash=API_HASH)

static_ffmpeg.add_paths()

START_TXT = """
Hi {}
I am speech2sub Bot.

I can generate subtitles from speech in audio and video files.

Send a video, audio file, or voice message to get started.
"""

START_BTN = InlineKeyboardMarkup(
    [[InlineKeyboardButton("Source Code", url="https://github.com/samadii/Speech2Sub-Bot")]]
)

SEGMENT_PATTERN = re.compile(r"_(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\.wav$", re.IGNORECASE)


@Bot.on_message(filters.command(["start"]))
async def start(bot, update):
    await update.reply_text(
        text=START_TXT.format(update.from_user.mention),
        disable_web_page_preview=True,
        reply_markup=START_BTN,
    )


def _segment_times(path: Path):
    match = SEGMENT_PATTERN.search(path.name)
    if not match:
        raise ValueError(f"Cannot read segment timestamps from {path.name}")
    return float(match.group(1)), float(match.group(2))


def _transcribe_segments(audio_path: Path, output_path: Path) -> int:
    """Blocking audio work, executed in a worker thread per incoming request."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg is not installed or is not available in PATH.")

    converted_path = audio_path.with_name("converted.wav")
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(audio_path), "-vn", "-ac", "1", "-ar", "16000",
        str(converted_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0 or not converted_path.is_file():
        details = (result.stderr or "Unknown FFmpeg error").strip()
        raise RuntimeError("Could not extract audio: " + details[-1200:])

    logger.info("Splitting audio into speech segments: %s", converted_path)
    silenceRemoval(str(converted_path))

    segments = []
    for path in converted_path.parent.glob("converted_*.wav"):
        start, end = _segment_times(path)
        segments.append((start, end, path))
    segments.sort(key=lambda item: (item[0], item[1]))

    if not segments:
        raise RuntimeError("No speech segments were detected in this file.")

    recognizer = sr.Recognizer()
    written = 0
    with output_path.open("w", encoding="utf-8", newline="\n") as output:
        for start, end, segment_path in segments:
            try:
                with sr.AudioFile(str(segment_path)) as source:
                    audio_data = recognizer.record(source)
                transcript = recognizer.recognize_google(audio_data, language=LANG_CODE)
            except sr.UnknownValueError:
                logger.info("Speech was not understood in segment %s", segment_path.name)
                continue
            except sr.RequestError as exc:
                raise RuntimeError(
                    "The speech recognition service could not be reached: " + str(exc)
                ) from exc
            except (OSError, sr.AudioFileError) as exc:
                logger.warning("Skipping unreadable segment %s: %s", segment_path, exc)
                continue

            if transcript.strip():
                written += 1
                write_cue(output, transcript, written, start, end)

    if written == 0:
        raise RuntimeError("No speech could be transcribed from this file.")
    return written


@Bot.on_message(
    filters.private
    & (filters.video | filters.document | filters.audio | filters.voice)
    & ~filters.edited,
    group=-1,
)
async def speech2srt(bot, message):
    # Non-video documents are ignored, as in the original bot.
    if message.document:
        mime_type = message.document.mime_type or ""
        if not mime_type.startswith("video/"):
            return

    status = await message.reply_text("Downloading...")
    started_at = time.time()

    # Each request gets its own directory; simultaneous users cannot overwrite files.
    with tempfile.TemporaryDirectory(prefix="voice2srt_") as work_dir:
        work_path = Path(work_dir)
        media = message.audio or message.video or message.document or message.voice
        original_name = getattr(media, "file_name", None) or "input_media"
        safe_name = Path(original_name).name
        input_path = work_path / safe_name
        output_path = work_path / (Path(safe_name).stem + ".srt")

        try:
            downloaded = await bot.download_media(
                message=message,
                file_name=str(input_path),
                progress=progress_for_pyrogram,
                progress_args=("Downloading...", status, started_at),
            )
            if not downloaded:
                raise RuntimeError("Telegram did not provide a downloaded file.")
            input_path = Path(downloaded)

            await status.edit_text("Processing audio...")
            await asyncio.to_thread(_transcribe_segments, input_path, output_path)

            await status.edit_text("Uploading subtitles...")
            await message.reply_document(
                document=str(output_path),
                file_name=output_path.name,
                caption="Subtitles generated successfully.",
            )
            await status.delete()
        except Exception as exc:
            logger.exception("Subtitle job failed for chat %s", message.chat.id)
            user_error = str(exc).strip() or "An unexpected error occurred."
            try:
                await status.edit_text("Processing failed:\n" + user_error[:3500])
            except Exception:
                logger.warning("Could not update status message after failure.")


Bot.run()
