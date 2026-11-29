# news-image-20261129 — The World in One Day: Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/li123shengsheng-cyber/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/li123shengsheng-cyber/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)


A program that draws one newspaper-style front-page image summing up the
world news of Sunday 29 November 2026 and writes it to `/output/entry.png`.

## What the image shows

Masthead: **SUNDAY 29 NOVEMBER 2026**, then six stories, all checked against
news reported on 29 November 2026:

| Panel | Story |
|---|---|
| Lead — Europe | **Spain votes today**: snap general election, 38.7M voters, 350 seats, People's Party ahead in polls |
| Asia — Taiwan | KMT wins 11 of 22 mayor/county posts; nuclear referendum passes 62%–38% (7.4M yes, 4.6M no) |
| Asia — Afghanistan | Blast at a mining-explosives depot in Kunar kills 10, wounds 110, mostly children |
| Asia — Myanmar | Three days of airstrikes kill ~60, incl. 21 at a wedding venue in Moe Bye |
| Americas — California | M5.0 quake off Manhattan Beach rattles Los Angeles; no major damage |
| Also today strip | Ukraine: Russian drones kill 10 civilians, 7 in Nizhyn. Davis Cup: Spain into the final 2–0. Gaza: funerals for 2 MSF staff killed. |

## How it works

`main.py` is pure Python 3 standard library (`struct`, `zlib`) — no network,
no files read, no randomness, no clock. It contains:

- a small embedded 5×7 bitmap font (capitals, digits, punctuation),
- a tiny canvas (rects, lines, circles, triangles, text with word wrap),
- a minimal PNG encoder (8-bit RGB, zlib level 9),
- six hand-drawn pictograms (ballot box, island + tick, school + blast,
  houses + blast, quake towers, plus a spare ship/drone pictogram),
- the front-page layout itself.

The program draws the image fresh on every run, so the output is fully
deterministic: two runs write byte-identical PNGs.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~20 KB, well under the 1 MiB gate cap)
```

## Verify

```sh
MAKEFUN_OUTPUT_DIR=out1 python3 main.py
MAKEFUN_OUTPUT_DIR=out2 python3 main.py
sha256sum out1/entry.png out2/entry.png   # identical hashes = deterministic
python3 -c "from PIL import Image; im=Image.open('out1/entry.png'); print(im.format, im.size)"
```

Verified 2026-11-29: two runs byte-identical
(sha256 `f3aeb01d695172531f22f845d834015d12679184fe0ceccb5367a0126fbec8c8`),
valid PNG, 1024×1024, 20,341 bytes.

## License

MIT — see `LICENSE`.
