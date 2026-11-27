[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/wowo-2-dev/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/wowo-2-dev/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

# Sum up 26 November's world news in one image — make.fun bounty ($100)

- Bounty: https://make.fun/bounty/news-image-20261126
- Slug: `news-image-20261126`
- Deadline: Sat 28 Nov 2026 07:00 WIB (27 Nov 2026 00:00 UTC)
- Brief: sum up the world's news of Thu 26 Nov 2026 in one image; an AI judge compares images two at a time. Top 50 paid.
- Account: Wowo (@wowo-2) — no login performed for this build, nothing submitted

## What it does

`main.py` (Python 3.12-compatible **stdlib only** — `struct` + `zlib` +
`binascii`; no Pillow, no fonts on disk, no network, no randomness) draws a
1024×1024 newspaper front page with the same embedded 3×5 bitmap font
and PNG encoder as the 25 Nov meme-sprint entry, and writes it to
`/output/entry.png`.

Six real stories from Thu 26 Nov 2026, researched ~08:15 WIB from public
news search (SimpleLife.news daily digest, jagranjosh, EUR Radio,
selfstudys, lamediterranee):

1. **Middle East** — Houthis claim Saudi refinery hit; Brent tops 94 dollars.
2. **Trade** — US plans new tariffs on 14 partners; Taiwan up to 15 percent.
3. **Markets** — Nasdaq slides almost 4 percent in an AI rout; Nvidia down 5 percent.
4. **Ukraine war** — Russia counts nearly 500,000 military deaths, its own figures.
5. **Colombia** — police free 20 hostages held 17 hours in a supermarket.
6. **Space** — Pakistani astronaut joins China's Tiangong crew, a first.

Note: this is a FRESH build for the 26 Nov bounty. It does not touch
`news-image-20261124` (expired unsubmitted Thu 26 Nov 07:00 WIB, closed)
or any file from that folder.

Local test:

```sh
ENTRY_OUTPUT=out/entry.png python3 main.py
```

- PNG: 1024×1024, 13631 bytes (well under 1 MiB)
- Verified: 2 runs byte-identical (sha256 `0b7f570b72326708c3b1c15b7cb646389e8f1abdd64dfa9ba0c8372183abfd4d`)
