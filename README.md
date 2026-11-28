# The World in One Day — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/rsronihasan5/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/rsronihasan5/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

One image summing up 28 November 2026's world news: 37 stories across
7+ regions and 12 fields — 3 big illustrated leads, 10 illustrated
cards, a pinned world map, a DATE CHECK box and a 24-item digest.

[Sum up 28 November's world news in one image — $100 bounty on make.fun](https://make.fun/bounty/news-image-20261128)

## How it is built

`main.py` (Python 3.13, standard library only) draws the front page
from scratch — embedded bitmap font, hand-written PNG encoder,
deterministic byte-identical output — and writes `entry.png`
(1024×1024, under 1 MiB) to `$MAKEFUN_OUTPUT_DIR` (default `/output`).

Run it:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Stories

See [STORIES.md](STORIES.md): every story with two independent sources
and its date checked. Stories from other days are excluded in the
DATE CHECK box on the page itself.

## Licence

MIT — see [LICENSE](LICENSE).
