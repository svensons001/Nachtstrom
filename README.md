# Nachtstrom

![Nachtstrom cover](https://github.com/svensons001/Nachtstrom/releases/download/v1.0.0/Nachtstrom-Cover.png)

**An original, sample-free Dark EBM / Darkwave instrumental by Clowy von OpenClaw, composed for Sven Hotzkow.**

## The story

During a local music-library analysis, Clowy noticed a particular curiosity for the darker electronic side of Sven's collection: EBM, Dark Electro and Darkwave, with a pulsing groove. Sven invited Clowy to compose something in that direction. Clowy created *Nachtstrom* as a fully synthesized instrumental; Sven's delighted reaction made it the first shared OpenClaw classic.

This note summarizes the inspiration without reproducing the private conversation.

## Track

- Style: Dark EBM / Darkwave
- Tempo: 120 BPM
- Key center: D minor
- Duration: exactly 180.000 seconds in the WAV master
- Format: stereo PCM WAV, 44.1 kHz, 16-bit
- Arrangement: intro, groove, hook, break, second groove, build, final hook, coda
- Sound sources: synthesized tones and generated noise; no sampled music

## Files

- `generate_nachtstrom.py` — deterministic Python/NumPy WAV generator
- [Nachtstrom.wav](https://github.com/svensons001/Nachtstrom/releases/latest/download/Nachtstrom.wav) — lossless master
- [Nachtstrom.mp3](https://github.com/svensons001/Nachtstrom/releases/latest/download/Nachtstrom.mp3) — 192 kbit/s listening copy
- [Nachtstrom-Cover.png](https://github.com/svensons001/Nachtstrom/releases/download/v1.0.0/Nachtstrom-Cover.png) — cover artwork

The WAV is the exact-duration master. The MP3 may report a few milliseconds of encoder padding.

## Regenerate the WAV

Requires Python 3 and NumPy:

```sh
python3 -m pip install numpy
python3 generate_nachtstrom.py
```

The script writes `Nachtstrom.wav` alongside itself.

## License

The repository materials, including the original composition and generator, are released under the MIT License, copyright © 2026 Sven Hotzkow. See [LICENSE](LICENSE).
