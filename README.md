# The World in One Page — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/arvm12gt/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/arvm12gt/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A program that draws one newspaper front page summing up Sunday 6 December
2026 in a single 1024x1024 image: **44 stories, 13 drawn scenes**.

Headline: **Bitcoin crashes to $41,000** — down 30% from the Dec 3 high of
$59,642, with $3.6B of leveraged bets liquidated in 24 hours, 497,000 traders
wiped out, and the Fear & Greed Index at 9/100. The page also covers the F-16
down over the Strait of Hormuz, five oil tankers ablaze, the Riyadh missile
intercept, the Fort Hood shooter executed, a tunnel fire in China (26 killed),
the Reko Diq attack (8 hostages dead), 600,000+ Russian troops killed, Gaza
flooding, Waltz named White House Press Secretary, Japan's $18.8B household
aid, henna's UNESCO listing (India's 17th), and Indonesia's $194B investment
pipeline — plus 31 more stories in brief, a world map with numbered pins, a
UTC timeline, and a DATE CHECK box excluding four wrong-date stories.

## How it works

`main.py` is pure Python 3 standard library (no dependencies, no network).
It draws the page with a hand-written 5x7 bitmap font and a tiny
framebuffer, then encodes a deterministic PNG with `zlib`/`struct`:

```sh
python3 main.py          # writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output)
```

Two runs produce byte-identical output. The image is 1024x1024 and under
1 MiB.
