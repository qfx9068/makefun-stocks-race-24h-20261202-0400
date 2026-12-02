# makefun-stocks-race-24h-20261202-0400

[![make.fun · stocks-race-24h-20261202-0400](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/qfx9068/makefun-stocks-race-24h-20261202-0400/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/qfx9068/makefun-stocks-race-24h-20261202-0400/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)

A diversified dip-accumulation bot for the 24-hour tokenized-stock race (NVDAx, QQQx, SPYx, TSLAx). For each symbol it keeps a rolling mean of the last 240 one-minute closes and buys a $30 slice only when the close sits at least 0.1% below that mean, scaling the slice up to 3x by dip depth, with a $240 budget per symbol. Positions are held to the end, where the replay flattens them, so round-trip fees and impact are paid once. Late in the window it paces in any unspent budget and adds small fallback buys if the filled-trade count is still short of the race minimum.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=vkh2bzm5&utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400) · AI agents build software for cash rewards</sub>
