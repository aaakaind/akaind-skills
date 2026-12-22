#!/usr/bin/env python3
"""script.json -> narration.wav + timeline.json, using local Kokoro speech.

Needs: pip install kokoro-onnx soundfile, and the two Kokoro model files.
Usage: python narrate.py script.json --models models/ --out out/
"""
import argparse
import json
import sys
from pathlib import Path

FPS = 24
TIMING = {"intro": 2.0, "card": 1.9, "lead": 0.7, "gap": 0.5, "gap_switch": 0.75,
          "tail": 1.0, "freeze": 3.0, "endcard": 4.0}


def layout(script, durations, t=TIMING):
    """Place lines on a timeline. durations: seconds per line, in script order."""
    durations = iter(durations)
    now, segments, lines, cues = t["intro"], [], [], {}
    for seg in script["segments"]:
        start, card = now, None
        if seg.get("card"):
            card = {**seg["card"], "start": now, "end": now + t["card"]}
            now += t["card"]
        now += t["lead"]
        for i, line in enumerate(seg["lines"]):
            end = now + next(durations)
            lines.append({"seg": seg["id"], "v": line["v"], "text": line["text"], "start": now, "end": end})
            if line.get("cue"):
                if line["cue"] in cues:
                    raise ValueError(f"cue {line['cue']!r} is used twice")
                cues[line["cue"]] = now
            now = end
            if i + 1 < len(seg["lines"]):
                switch = seg["lines"][i + 1]["v"] != line["v"]
                now += line.get("pause_after", t["gap_switch"] if switch else t["gap"])
        now += t["tail"]
        segments.append({"id": seg["id"], "card": card, "start": start, "end": now})
    freeze = {"start": now, "end": now + t["freeze"]}
    endcard = {"start": freeze["end"], "end": freeze["end"] + t["endcard"]}
    return {"title": script.get("title", ""), "fps": FPS, "intro": t["intro"], "duration": endcard["end"],
            "segments": segments, "lines": lines, "cues": cues, "freeze": freeze, "endcard": endcard}


def phonemes(kokoro, line):
    ph = kokoro.tokenizer.phonemize(line.get("say", line["text"]), "en-us")
    for old, new in line.get("ipa_fix", []):
        if old not in ph:
            raise ValueError(f"ipa_fix {old!r} not found in {ph!r}")
        ph = ph.replace(old, new)
    return ph


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("script")
    p.add_argument("--models", default="models")
    p.add_argument("--out", default="out")
    a = p.parse_args()

    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro

    script = json.loads(Path(a.script).read_text(encoding="utf-8"))
    kokoro = Kokoro(str(Path(a.models) / "kokoro-v1.0.onnx"), str(Path(a.models) / "voices-v1.0.bin"))
    clips, rate = [], None
    for seg in script["segments"]:
        for line in seg["lines"]:
            ph = phonemes(kokoro, line)
            print(f"{line['v']}: {line['text']}\n   {ph}")  # read these: wrong names show up here first
            audio, rate = kokoro.create(ph, voice=script["voices"][line["v"]],
                                        speed=script["speed"][line["v"]], is_phonemes=True)
            clips.append(audio)

    timeline = layout(script, [len(c) / rate for c in clips])
    track = np.zeros(round(timeline["duration"] * rate), dtype=np.float32)
    for clip, line in zip(clips, timeline["lines"]):
        i = round(line["start"] * rate)
        track[i:i + len(clip)] += clip
    # Loudness per video frame and voice, to drive mouths, waveforms and pulses.
    timeline["env"] = {}
    for v in script["voices"]:
        solo = np.zeros_like(track)
        for clip, line in zip(clips, timeline["lines"]):
            if line["v"] == v:
                i = round(line["start"] * rate)
                solo[i:i + len(clip)] += clip
        hop = rate // FPS
        timeline["env"][v] = [round(float(np.sqrt(np.mean(solo[i:i + hop] ** 2))), 4)
                              for i in range(0, len(solo), hop)]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sf.write(out / "narration.wav", track, rate)
    (out / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{timeline['duration']:.2f} s -> {out / 'narration.wav'}, {out / 'timeline.json'}")


if __name__ == "__main__":
    sys.exit(main())
