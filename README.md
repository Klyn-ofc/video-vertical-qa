# video-vertical-qa

**English** · [Português](#português)

Small, free QA checker for vertical short-form videos (TikTok / Reels /
Shorts) and their `.srt` captions — run it *before* posting, so a blurry
export or an unreadable caption doesn't kill your retention.

I'm an independent creator from Brazil building open tools for code-driven
animation and short-form storytelling. Most tooling and documentation in
this space assumes English speakers with a budget for paid software; this
project documents everything openly, in Portuguese too, so other solo
creators with limited resources can reproduce the workflow for free.

## What it checks

Video (via `ffprobe`):
- Resolution is 1080×1920 (9:16)
- Bitrate ≥ 5 Mbps (below that, platforms recompress and it looks blurry)
- Duration, frame rate (≥ 24 fps) and that an audio track exists

Captions (`.srt`):
- Overlapping cues
- Reading speed (chars/second) — captions people can't finish reading
- Lines that are too long for a phone screen
- Cues that flash by too quickly

## Install

Requires Python 3.10+ and `ffmpeg`/`ffprobe` on your PATH.

```bash
pip install .
```

## Usage

```bash
video-vertical-qa meu-video.mp4 --captions legendas.srt
```

```
meu-video.mp4: 1080x1920, 30 fps, 58.0s, 8.50 Mbps, audio=yes
legendas.srt: 24 caption cues

All checks passed. Ready to post.
```

Exit code is `1` when problems are found, so it fits in scripts/CI.
Options: `--min-bitrate`, `--max-cps`. Try it on the sample captions:

```bash
python -m video_vertical_qa.cli --captions examples/legendas-exemplo.srt
```

## Tests

```bash
python -m unittest discover -s tests
```

## Roadmap

- Loudness check (LUFS) for narration
- Safe-zone overlay preview (where platform UI covers the video)
- Word-by-word caption timing validation

Issues and pull requests are welcome — especially from other independent
creators. MIT licensed.

---

## Português

Verificador gratuito de qualidade para vídeos verticais curtos (TikTok /
Reels / Shorts) e suas legendas `.srt` — rode *antes* de postar, pra um
export borrado ou uma legenda ilegível não matar sua retenção.

Sou um criador independente do Brasil construindo ferramentas abertas para
animação por código e historinhas curtas. A maior parte das ferramentas e
da documentação dessa área pressupõe quem fala inglês e tem orçamento pra
software pago; aqui tudo é documentado abertamente, também em português,
pra outros criadores solo com poucos recursos reproduzirem o fluxo de graça.

Ele confere resolução 1080×1920, bitrate ≥ 5 Mbps, duração, fps, trilha de
áudio, e nas legendas: sobreposição, velocidade de leitura, linhas longas
demais pra tela do celular e legendas rápidas demais.

```bash
pip install .
video-vertical-qa meu-video.mp4 --captions legendas.srt
```

Issues e pull requests são bem-vindos. Licença MIT.
