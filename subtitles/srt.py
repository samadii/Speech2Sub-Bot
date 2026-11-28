"""Utilities for writing valid SubRip (SRT) subtitle files."""

from __future__ import annotations


def format_timestamp(seconds: float) -> str:
    """Format seconds as HH:MM:SS,mmm without timedelta rounding errors."""
    value = float(seconds)
    if value < 0:
        raise ValueError("Subtitle timestamps cannot be negative.")

    total_ms = round(value * 1000)
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{milliseconds:03d}"


def write_cue(file_handle, text: str, index: int, start: float, end: float) -> None:
    """Write one SRT cue using millisecond-precision timestamps."""
    if index < 1:
        raise ValueError("Subtitle index must be greater than zero.")
    if start < 0 or end < 0 or end < start:
        raise ValueError("Invalid subtitle time range.")

    clean_text = str(text).strip()
    if not clean_text:
        return

    file_handle.write(f"{index}\n")
    file_handle.write(f"{format_timestamp(start)} --> {format_timestamp(end)}\n")
    file_handle.write(f"{clean_text}\n\n")
