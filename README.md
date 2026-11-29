# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/guoda0852/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/guoda0852/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A newspaper front page for Sunday 29 November 2026: six verified stories — Spain votes, Netanyahu–Eisenkot unity talks, Myanmar strikes, Pakistan troops to Saudi Arabia, KMT holds Taipei, and the Philippines challenges a Chinese survey ship — drawn entirely in code, with no photos.

## Run it

```sh
python3 main.py
```

Writes `output/entry.png` (1024 x 1024, under 1 MiB).

## Standard library only

This is deliberate, not a preference: the judging container installs nothing before it runs, so Pillow and every other third-party package are unavailable there. `main.py` imports only:

- `math` — circles, starburst and star geometry
- `os` — output directory handling
- `struct` — PNG chunk headers
- `zlib` — image compression and CRC32

The PNG encoder, the 5x7 bitmap font and all drawing primitives (rectangles, lines, circles, icons) are implemented in the file. See `NOTES.md` for the full breakdown.

## Deterministic

No network, no randomness, no timestamps, no metadata in the PNG. Two runs produce byte-identical output (checked with sha256).

## Facts

Every story was verified against reporting dated 29 Nov 2026 (Reuters, BBC, NPR). Spain is shown as voting, not as won — polls close 20:00 CET. Myanmar casualty figures are attributed to residents; Reuters could not verify them, and no single toll is stated as fact. Full sourcing: `VERIFICATION-20261129.md` (in `~/workspace/makefun/`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=gftsjz4e&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
