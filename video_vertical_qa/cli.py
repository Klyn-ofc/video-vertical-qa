"""Command line: video-vertical-qa video.mp4 [--captions legendas.srt]"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .captions import check_captions, parse_srt
from .video import check_video, probe


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="video-vertical-qa",
        description="Check a vertical short video (and its .srt captions) "
        "before posting: resolution, bitrate, duration, audio, "
        "caption overlaps and reading speed.",
    )
    parser.add_argument("video", nargs="?", help="video file to check (mp4/mov)")
    parser.add_argument("--captions", help=".srt caption file to check")
    parser.add_argument("--min-bitrate", type=float, default=5.0,
                        help="minimum bitrate in Mbps (default: 5)")
    parser.add_argument("--max-cps", type=float, default=20.0,
                        help="max caption reading speed, chars/second (default: 20)")
    args = parser.parse_args(argv)

    if not args.video and not args.captions:
        parser.error("give me a video file and/or --captions file.srt")

    problems: list[str] = []

    if args.video:
        info = probe(args.video)
        print(f"{args.video}: {info.width}x{info.height}, {info.fps:.0f} fps, "
              f"{info.duration:.1f}s, {info.bitrate_mbps:.2f} Mbps, "
              f"audio={'yes' if info.has_audio else 'no'}")
        problems += check_video(info, min_bitrate_mbps=args.min_bitrate)

    if args.captions:
        cues = parse_srt(Path(args.captions).read_text(encoding="utf-8-sig"))
        print(f"{args.captions}: {len(cues)} caption cues")
        problems += check_captions(cues, max_cps=args.max_cps)

    if problems:
        print("\nProblems found:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("\nAll checks passed. Ready to post.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
