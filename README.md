# The World Today — Saturday, 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/algifarri/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/algifarri/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A newspaper front page summing up the world's news of Saturday,
28 November 2026, drawn from scratch by `main.py` (Python 3.13,
standard library only) as a 1024x1024 PNG.

## The day's stories

- **Kunar, Afghanistan** — a depot storing mining explosives blew up
  beside a primary and middle school in Asadabad: 10 killed, most of
  them pupils, and 110 hurt.
- **Taiwan** — the KMT holds Taipei in the local elections (11 of 22
  mayoral races to the DPP's 10) and voters back nuclear power in the
  referendum, 7.4m yes to 4.6m no.
- **Victoria, Australia** — Labor loses after 12 years; Jess Wilson,
  36, becomes the state's first elected female premier.
- **Ukraine / Russia** — a night of record drone attacks while Kyiv
  offers a Black Sea ceasefire to keep grain moving.
- **Markets** — a broad rebound: S&P 500 +1.6%, Nasdaq +2.3%,
  Shanghai +3.7%, Brent near $91.
- **In brief** — Spain votes on Sunday; Saudi defences down a Houthi
  missile aimed at Riyadh; an Israeli strike kills two MSF clinic
  guards in Gaza; a Kenyan cult leader is found guilty over
  123 follower deaths.

Sources as reported on 28 November 2026: AP, Reuters, AFP,
Taiwan CEC, ABC.

## How it works

`main.py` draws everything itself: a hand-rolled 5x7 bitmap font,
flat-colour scenes (school, ballot box, drone), and a hand-rolled PNG
encoder. No network, no files read at run time. The output is
byte-identical on every run.

Run it with:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

It writes `out/entry.png` (1024x1024, under 1 MiB).

## Entry

- Competition: [news-image-20261128](https://make.fun/bounty/news-image-20261128)
- License: MIT (see `LICENSE`)
