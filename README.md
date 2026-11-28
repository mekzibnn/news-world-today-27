# The World in One Day — Friday 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/reward.svg)](https://make.fun/bounty/news-image-20261127)

One image summing up Friday 27 November 2026's world news: 29 stories, 9 regions.

## Design — "THE DAY IN FOUR ACTS"

The day itself is the backbone: four horizontal act bands (OVERNIGHT 00–06 UTC,
MORNING 06–12 UTC, AFTERNOON 12–18 UTC, EVENING 18–24 UTC), each with a left
time rail and a continuous vertical timeline spine, and story cards on the
right in a rigid grid. 3 big leads (EU summit ends with no deal · Asia markets
surge · US stocks rally on Black Friday) + 10 medium pictorials, each with a
1–2 line summary, source and status tag. Then 16 briefs, a DATE CHECK box
naming stories first reported on earlier days, and a footer.

## Run

```sh
python3 main.py        # renders entry.png (1024x1024)
python3 verify.py      # self-checks: 29 stories, 9 regions, wraps, traps
```

`main.py` honours `$MAKEFUN_OUTPUT_DIR` (then `$ENTRY_OUTPUT`, then
`/output/entry.png`) and falls back to the committed `entry.png` if rendering
fails. All pictorials are flat vector illustrations drawn in code — no
external images. Title type is Playfair Display Bold, bundled in `fonts/`.
