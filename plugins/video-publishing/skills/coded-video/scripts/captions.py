#!/usr/bin/env python3
"""timeline.json -> .srt, .vtt and a YouTube chapter list.

Usage: python captions.py out/timeline.json --name out/last-lamp
"""
import argparse
import json
from pathlib import Path

HOLD = 0.25  # keep a caption up briefly after the voice stops
MIN_CHAPTER = 10  # seconds


def stamp(seconds, sep):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def cues(timeline):
    """(start, end, text), with no caption running into the next one."""
    lines = timeline["lines"]
    for i, line in enumerate(lines):
        end = min(line["end"] + HOLD, timeline["duration"])
        if i + 1 < len(lines):
            end = min(end, lines[i + 1]["start"])
        yield line["start"], end, line["text"]


def srt(timeline):
    return "\n".join(f"{i}\n{stamp(a, ',')} --> {stamp(b, ',')}\n{text}\n"
                     for i, (a, b, text) in enumerate(cues(timeline), 1))


def vtt(timeline):
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return "WEBVTT\n\n" + "\n".join(f"{stamp(a, '.')} --> {stamp(b, '.')}\n{esc(text)}\n"
                                    for a, b, text in cues(timeline))


def chapters(timeline):
    """YouTube chapter list. The first must be 0:00, so a short intro joins chapter one."""
    rows = [(int(s["card"]["start"]), s["card"]["title"].title()) for s in timeline["segments"] if s["card"]]
    if rows and rows[0][0] < MIN_CHAPTER:
        rows[0] = (0, rows[0][1])
    else:
        rows.insert(0, (0, "Intro"))
    ends = [t for t, _ in rows[1:]] + [timeline["duration"]]
    if len(rows) < 3 or any(b - a < MIN_CHAPTER for (a, _), b in zip(rows, ends)):
        print("Note: YouTube needs at least 3 chapters of 10 s or more; this list may be ignored.")
    return "\n".join(f"{t // 60}:{t % 60:02d} {title}" for t, title in rows)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("timeline")
    p.add_argument("--name", required=True, help="output path without extension")
    a = p.parse_args()
    t = json.loads(Path(a.timeline).read_text(encoding="utf-8"))
    for ext, text in ((".srt", srt(t)), (".vtt", vtt(t)), (".chapters.txt", chapters(t) + "\n")):
        Path(a.name + ext).write_text(text, encoding="utf-8")
        print(a.name + ext)


if __name__ == "__main__":
    main()
