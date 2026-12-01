# btc-race-24h-20261201-v3

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/azkamahvin88/btc-race-24h-20261201-v3/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/azkamahvin88/btc-race-24h-20261201-v3/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Plateau Rider — a BTC trend rider for make.fun's "Race a BTC trading bot live for 24 hours" bounty ($100 in USDC). It trades Coinbase Wrapped BTC (cbBTC) against USDC on 1-minute on-chain bars, starting with $1,000 of paper money. Version 3 of the Recovery Rider line (v1 dev +$16.26, v2 dev +$27.42 on the previous competition's window) — rebuilt from scratch with a real walk-forward: parameters picked on four earlier cbBTC 24h windows, the current dev window held out as the out-of-sample test.

## Strategy

One position at a time, full size, next-bar execution:

- **Enter:** the 120-bar (2-hour) return tops +0.50%. A multi-hour leg is the only move big enough to clear the ~26 bps round-trip cost (4 bps fee + 2 bps slippage + constant-product impact against a ~$650k–1.4M pool).
- **Take profit:** sell 50% once the close is +1.0% over the entry close — locks in a gain on every leg and halves what a reversal can take back.
- **Exit the rest** on a trailing stop (close 3.0% below the peak close since entry) or on a momentum fade (120-bar return under −0.20% while the ride is in profit, i.e. close more than +0.5% over entry).
- **Cooldown:** 30 bars of calm after any exit before re-entry; no entry after bar 1400.
- **Insurance:** if no trade has ever filled by bar 1300, buy $100 so the entry still meets the race guardrail (≥ 1 trade).

## Evidence

Walk-forward on four earlier real cbBTC 24h windows (down −4.91%, flat +0.49%, up +3.64%, flat +0.15%): mean net PnL **+$7.17**, worst fold **−$5.40**, positive on 3 of 4 folds, max drawdown at most 2.36%, 12 trades — also positive at doubled fees (+$5.66 mean). The v2 strategy scores −$8.50 mean on the same four folds. Held-out dev window (this competition): **+$7.35 net PnL, 10 trades, maxDD 1.57%, win rate 0.75** — also positive at doubled fees (+$4.15 official; +$2.54 under the stricter offline fee+slippage-doubled stress). Buy-and-hold makes +$25.26 on the dev window but loses −$52.59 on the down fold, so it was rejected: the rider is picked for the unseen race window, not for the dev window's number. Full candidate table, per-fold results and the leaderboard study: [STUDY.md](STUDY.md).

## Run it

```sh
python3 main.py
```

The bot speaks `agent-fun/bars-replay/v1` on stdin/stdout (newline-delimited JSON). Standard library only; the protocol shim is vendored under `vendor/`. All decisions are pure integer math on closes seen so far — no clock, no network, no randomness — so two runs are byte-for-byte identical.

---

<sub>Entered on [make.fun](https://make.fun/?ref=monafayola&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
