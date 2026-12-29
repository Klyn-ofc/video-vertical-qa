"""Caption (.srt) quality checks: overlaps, reading speed, line length."""
from __future__ import annotations

import re
from dataclasses import dataclass

_TIME = re.compile(
    r"(\d+):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{3})"
)


@dataclass
class Cue:
    index: int
    start: float
    end: float
    text: str

    @property
    def duration(self) -> float:
        return self.end - self.start

    @property
    def chars_per_second(self) -> float:
        plain = re.sub(r"<[^>]+>", "", self.text).replace("\n", " ")
        return len(plain) / self.duration if self.duration > 0 else float("inf")


def _seconds(h: str, m: str, s: str, ms: str) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def parse_srt(content: str) -> list[Cue]:
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", content.strip())
    for block in blocks:
        lines = [ln for ln in block.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        match = None
        text_lines: list[str] = []
        for ln in lines:
            m = _TIME.search(ln)
            if m:
                match = m
            elif match is not None:
                text_lines.append(ln.strip())
        if match is None:
            continue
        g = match.groups()
        cues.append(
            Cue(
                index=len(cues) + 1,
                start=_seconds(*g[:4]),
                end=_seconds(*g[4:]),
                text="\n".join(text_lines),
            )
        )
    return cues


def check_captions(
    cues: list[Cue],
    max_cps: float = 20.0,
    max_line_chars: int = 42,
    min_duration: float = 0.4,
) -> list[str]:
    """Return a list of human-readable problems (empty list = OK)."""
    problems: list[str] = []
    if not cues:
        return ["no captions found"]
    for i, cue in enumerate(cues):
        if cue.duration < min_duration:
            problems.append(
                f"cue {cue.index}: too short ({cue.duration:.2f}s < {min_duration}s)"
            )
        if cue.chars_per_second > max_cps:
            problems.append(
                f"cue {cue.index}: reading speed {cue.chars_per_second:.1f} chars/s "
                f"> {max_cps} (viewers may not finish reading)"
            )
        for line in cue.text.splitlines():
            if len(line) > max_line_chars:
                problems.append(
                    f"cue {cue.index}: line with {len(line)} chars > {max_line_chars}"
                )
        if i + 1 < len(cues) and cues[i + 1].start < cue.end:
            problems.append(
                f"cue {cue.index} overlaps cue {cues[i + 1].index} "
                f"({cue.end:.2f}s > {cues[i + 1].start:.2f}s)"
            )
    return problems
