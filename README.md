# news-image-20261127 v2 — THE DAY IN FOUR ACTS

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/mekzibnn/news-world-today-27/reward.svg)](https://make.fun/bounty/news-image-20261127)

Sum up 27 November 2026's world news in one image — make.fun news-image-20261127 entry.

**v2: 40 stories, 9 regions.** Four chronological acts (OVERNIGHT / MORNING / AFTERNOON / EVENING UTC):
EU summit ends with no deal, Asia markets surge, US markets rally on Black Friday — plus
the Mackenzie verdict (123 dead), Canada's Bill 21 ruling (6–1), Malinin's world record
(114.81), Germany's €556bn budget, the Bogor mine search end, and the Malang case
(4 teens named ABH). Every timeline entry carries a verified time; every big lead
carries a WHY IT MATTERS line.

## Run

```bash
python3 main.py            # renders entry.png (honours $MAKEFUN_OUTPUT_DIR)
python3 verify.py          # self-checks: 40 stories, layout, traps, badges
```

## Files

- `main.py` — renderer (Pillow; no top-level Pillow import, falls back to the committed `entry.png`)
- `verify.py` — self-checks
- `entry.png` — the rendered 1024×1024 entry
- `fonts/PlayfairDisplay.ttf` — Playfair Display (title)
- `LICENSE` — MIT
