import unittest

from video_vertical_qa.captions import check_captions, parse_srt
from video_vertical_qa.video import VideoInfo, check_video

GOOD = """1
00:00:00,000 --> 00:00:02,000
Esse caso chocou o Brasil.

2
00:00:02,000 --> 00:00:04,500
E ninguem sabe o final.
"""

BAD = """1
00:00:00,000 --> 00:00:01,000
Uma legenda longa demais para ler em um segundo so, correndo muito.

2
00:00:00,500 --> 00:00:02,000
Sobreposta.
"""


class TestCaptions(unittest.TestCase):
    def test_good_captions_pass(self):
        self.assertEqual(check_captions(parse_srt(GOOD)), [])

    def test_bad_captions_are_flagged(self):
        problems = check_captions(parse_srt(BAD))
        self.assertTrue(any("reading speed" in p for p in problems))
        self.assertTrue(any("overlaps" in p for p in problems))


class TestVideo(unittest.TestCase):
    def test_good_video_passes(self):
        info = VideoInfo(1080, 1920, 30.0, 58.0, 8.5, True)
        self.assertEqual(check_video(info), [])

    def test_low_bitrate_and_wrong_size_flagged(self):
        info = VideoInfo(720, 1280, 30.0, 58.0, 1.2, False)
        problems = check_video(info)
        self.assertTrue(any("resolution" in p for p in problems))
        self.assertTrue(any("bitrate" in p for p in problems))
        self.assertTrue(any("audio" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
