# makefun-news-image-20261128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/algifarri/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/algifarri/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-page newspaper front page that sums up Saturday 28 November 2026: a blast at a mining-explosives depot beside a middle school in Kunar, Afghanistan, kills 7 students and injures about 99 — plus Taiwan's local elections (KMT holds Taipei, the nuclear-power referendum passes) under Chinese warplane pressure, Labor losing Victoria after 12 years, and the Russia–Ukraine drone war, with the day in brief. Drawn by a deterministic, standard-library-only Python program: a hand-rolled 5x7 bitmap font (integer bitmasks) rasterised into an RGB buffer and encoded as PNG with zlib. No network, no fonts on disk, no files read.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, under 1 MiB, byte-identical on every run).

---

<sub>Entered on [make.fun](https://make.fun/?ref=ajkq5baq&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
