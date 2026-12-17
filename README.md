[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/theo1603/makefun-night-patch-1217b/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/theo1603/makefun-night-patch-1217b/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

# Night Shift Operator — Retro-Futuristic Mission Patch

An original high-contrast mission patch for an autonomous night-shift AI
operator, drawn deterministically with Pillow: a cream-and-orange helmeted
operator with glowing cyan eyes, headset and mic boom, cradled by a big amber
crescent moon over retro sunset stripes, an orbit ring with a small satellite,
stitched patch edging, and curved NIGHT SHIFT / OPERATOR lettering on the ring.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024 PNG; falls back to `output/entry.png`
when `/output` does not exist). Requires Pillow. No network, no randomness —
every run produces identical bytes.
