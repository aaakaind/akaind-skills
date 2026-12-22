"""Run: python3 -m unittest discover tests"""
import contextlib
import csv
import importlib.util
import io
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

SKILLS = Path(__file__).resolve().parent.parent / "plugins/video-publishing/skills"


def load(rel):
    spec = importlib.util.spec_from_file_location(Path(rel).stem, SKILLS / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


narrate = load("coded-video/scripts/narrate.py")
captions = load("coded-video/scripts/captions.py")
yt = load("youtube-batch-publish/scripts/yt_batch.py")
SCRIPT = json.loads((SKILLS / "coded-video/assets/script.example.json").read_text(encoding="utf-8"))


class Timeline(unittest.TestCase):
    def setUp(self):
        self.t = narrate.layout(SCRIPT, [3.0, 1.0, 2.0])

    def test_order_and_cues(self):
        lines = self.t["lines"]
        for a, b in zip(lines, lines[1:]):
            self.assertLess(a["end"], b["start"])
        self.assertEqual(self.t["cues"]["reveal"], lines[2]["start"])
        self.assertAlmostEqual(lines[1]["start"] - lines[0]["end"], narrate.TIMING["gap_switch"])
        self.assertEqual(self.t["duration"], self.t["endcard"]["end"])

    def test_duplicate_cue_refused(self):
        s = {"segments": [{"id": "a", "lines": [{"v": "N", "text": "x", "cue": "c"}] * 2}]}
        with self.assertRaises(ValueError):
            narrate.layout(s, [1, 1])

    def test_captions(self):
        self.assertEqual(captions.stamp(3661.9996, ","), "01:01:02,000")
        t = {"duration": 5, "lines": [{"start": 0, "end": 1, "text": "a < b"}, {"start": 1.1, "end": 2, "text": "c"}]}
        self.assertEqual(list(captions.cues(t))[0][1], 1.1)
        self.assertIn("a &lt; b", captions.vtt(t))
        self.assertIn("a < b", captions.srt(t))

    def test_chapters_start_at_zero(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(captions.chapters(self.t).startswith("0:00 The Harbour\n"))


class FakeApi:
    """Stands in for the YouTube client and records what it was sent."""

    def __init__(self, fail=None, thumb_fail=False):
        self.sent, self.fail, self.thumb_fail, self.items = [], fail, thumb_fail, {}

    def videos(self): return self
    def thumbnails(self): return self
    def playlistItems(self): return self

    def insert(self, part, body, media_body=None):
        if part == "snippet":
            return self
        self.body = body
        return self

    def next_chunk(self, num_retries=0):
        if self.fail:
            raise self.fail
        self.sent.append(self.body)
        vid = f"v{len(self.sent)}"
        self.items[vid] = {"snippet": dict(self.body["snippet"]),
                           "status": {**self.body["status"], "uploadStatus": "processed"}}
        return None, {"id": vid}

    def set(self, videoId, media_body):
        if self.thumb_fail:
            raise RuntimeError("thumb")
        return self

    def list(self, part, id):
        return mock.Mock(execute=lambda: {"items": [self.items[id]] if id in self.items else []})

    def execute(self): return {}


class Batch(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)
        self.csv = str(self.dir / "b.csv")
        soon = datetime.now(timezone(timedelta(hours=-4))) + timedelta(days=1)
        self.rows = []
        for i in range(2):
            f = self.dir / f"{i}.mp4"
            f.write_bytes(b"video%d" % i)
            self.rows.append(dict(zip(yt.FIELDS, [str(f), f"Title {i}", "Desc", "a;b c", "", "", "28",
                             (soon + timedelta(hours=4 * i)).isoformat(timespec="seconds"), "false", "false", "pending", ""])))
        yt.save(self.csv, self.rows)

    def main(self, *args, api=None):
        out = io.StringIO()
        with mock.patch.object(yt, "connect", return_value=api) as c, contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = yt.main([self.csv, *args])
        return code, out.getvalue(), c.called

    def upload(self, api):
        with contextlib.redirect_stdout(io.StringIO()):
            yt.upload(api, self.csv, self.rows, media=str)

    def test_check_never_connects(self):
        code, out, connected = self.main()
        self.assertEqual((code, connected), (0, False))
        self.assertIn(yt.approval_code(self.rows), out)

    def test_edits_after_approval_are_refused(self):
        code = yt.approval_code(self.rows)
        for change in ("title", "file contents"):
            with self.subTest(change):
                self.setUp()
                code = yt.approval_code(self.rows)
                if change == "title":
                    self.rows[0]["title"] += "!"
                    yt.save(self.csv, self.rows)
                else:
                    Path(self.rows[0]["file"]).write_bytes(b"other!")
                rc, out, connected = self.main("--upload", "--channel", "UC1", "--approval", code)
                self.assertEqual((rc, connected), (1, False))
                self.assertIn("Refused", out)

    def test_progress_does_not_void_approval(self):
        code = yt.approval_code(self.rows)
        self.rows[0].update(status="uploaded", video_id="v1")
        self.assertEqual(yt.approval_code(self.rows), code)

    def test_problems_found(self):
        cases = {"title": "x" * 101, "description": "a<b", "tags": "x" * 501, "publish_at": "2030-01-01T10:00:00",
                 "made_for_kids": "", "synthetic": "maybe", "category_id": "", "file": "/nope.mp4", "thumbnail": "/nope.jpg"}
        self.assertEqual(yt.check(self.rows), [])
        for field, value in cases.items():
            with self.subTest(field):
                self.assertTrue(yt.check([{**self.rows[0], field: value}]))
        self.assertTrue(yt.check([self.rows[0], {**self.rows[1], "publish_at": self.rows[0]["publish_at"]}]))
        self.assertTrue(yt.check(self.rows, now=yt.when(self.rows[0]) - timedelta(minutes=29)))

    def test_uploads_private_and_verifies(self):
        api = FakeApi()
        self.upload(api)
        self.assertEqual([b["status"]["privacyStatus"] for b in api.sent], ["private"] * 2)
        self.assertEqual(api.sent[0]["snippet"]["tags"], ["a", "b c"])
        self.assertTrue(api.sent[0]["status"]["publishAt"].endswith("Z"))
        self.assertEqual([r["status"] for r in yt.read(self.csv)], ["uploaded"] * 2)
        self.assertEqual(self.main("--verify", "--channel", "UC1", api=api)[0], 0)
        api.items["v1"]["status"]["privacyStatus"] = "public"
        self.assertEqual(self.main("--verify", "--channel", "UC1", api=api)[0], 1)
        self.assertEqual(yt.read(self.csv)[0]["status"], "mismatch: privacy")

    def test_crash_is_not_retried(self):
        with self.assertRaises(KeyboardInterrupt):
            self.upload(FakeApi(fail=KeyboardInterrupt()))
        self.rows = yt.read(self.csv)
        self.assertEqual([r["status"] for r in self.rows], ["uploading", "pending"])
        api = FakeApi()
        self.upload(api)
        self.assertEqual([b["snippet"]["title"] for b in api.sent], ["Title 1"])

    def test_quota_stops_and_keeps_pending(self):
        e = RuntimeError("quota")
        e.error_details = [{"reason": "quotaExceeded"}]
        self.upload(FakeApi(fail=e))
        self.assertEqual([r["status"] for r in yt.read(self.csv)], ["pending"] * 2)

    def test_thumbnail_failure_keeps_video_id(self):
        self.rows[0]["thumbnail"] = self.rows[0]["file"]
        self.upload(FakeApi(thumb_fail=True))
        row = yt.read(self.csv)[0]
        self.assertTrue(row["status"].startswith("incomplete"))
        self.assertEqual(row["video_id"], "v1")


if __name__ == "__main__":
    unittest.main()
