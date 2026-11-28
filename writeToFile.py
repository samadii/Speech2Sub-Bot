#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""Backward-compatible wrapper for writing SRT cues."""

from subtitles.srt import write_cue


def write_to_file(file_handle, inferred_text, line_count, limits):
    """Write a subtitle cue from [start, end] seconds."""
    if len(limits) != 2:
        raise ValueError("limits must contain start and end seconds")
    write_cue(file_handle, inferred_text, line_count, float(limits[0]), float(limits[1]))
