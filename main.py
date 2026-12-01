"""Plateau Rider — a BTC trend rider for make.fun's btc-race-24h-20261201-1800.

Trades Coinbase Wrapped BTC (cbBTC) against USDC on 1-minute on-chain bars,
starting with $1,000 of paper money, under agent-fun/bars-replay/v1.

Strategy (chosen by walk-forward, not by the dev window alone — see STUDY.md):
  * Enter: the 120-bar (2-hour) close-to-close return tops +0.50%, full cash,
    one position at a time. A multi-hour leg is the only move big enough to
    clear the ~26 bps round-trip cost (4 bps fee + 2 bps slippage +
    constant-product impact against a ~$650k-1.4M pool).
  * Take profit: sell 50% of the position once the close is +1.0% over the
    entry close. This locks in a gain on every leg and halves the exposure
    that a reversal can take back.
  * Exit the rest on a trailing stop (close 3.0% below the peak close since
    entry) or on a momentum fade (120-bar return under -0.20% while the ride
    is in profit, i.e. close more than +0.5% over entry).
  * After any exit, a 30-bar cooldown blocks immediate re-entry; no entry
    after bar 1400.
  * Insurance: if no trade has ever filled by bar 1300, buy $100 so the entry
    still meets the race guardrail (>= 1 trade).

Walk-forward evidence (4 earlier real cbBTC 24h windows, parameters picked on
them, current dev window held out): mean net PnL +$7.17, worst fold -$5.40,
positive on 3 of 4 folds, max drawdown at most 2.36%, 12 trades in total.
Held-out dev window (this competition): +$7.35, 10 trades, maxDD 1.57%,
win rate 0.75 — also positive at doubled fees (+$2.54). The v2 strategy this
replaces scores -$8.50 mean on the same four folds.

All decisions are pure integer math on closes seen so far: no clock, no
network, no environment, no randomness — so two runs on the same data are
byte-for-byte identical. Orders decided on the batch of the bar that closes
at minute t fill at the next bar's open (next-bar execution, never same-bar).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"

# Strategy parameters (walk-forward plateau centre — see STUDY.md).
LOOKBACK = 120          # bars for the momentum return
ENTRY_THR_NUM = 1005    # enter when close * 1000 > close[LOOKBACK] * 1005 (+0.50%)
ENTRY_THR_DEN = 1000
TRAIL_NUM = 97          # trailing stop: sell when close * 100 <= peak * 97 (-3.0%)
TRAIL_DEN = 100
FADE_NUM = 998          # fade exit: ret120 < -0.20%  <=>  close * 1000 < close[LOOKBACK] * 998
FADE_DEN = 1000
PROFIT_ARM_NUM = 1005   # fade exit armed only while close > entry * 1.005
PROFIT_ARM_DEN = 1000
TP_NUM = 101            # take profit at +1.0% over entry close
TP_DEN = 100
TP_FRACTION_NUM = 1     # sell 1/2 of the position at take-profit
TP_FRACTION_DEN = 2
COOLDOWN = 30           # bars of calm after an exit before re-entry
NO_ENTRY_AFTER = 1400   # bar index: no new entries at or after this bar
INSURANCE_BAR = 1300    # buy $100 at this bar if nothing has ever filled
INSURANCE_NOTIONAL = 100_000_000  # quote units ($100)
MAX_SLIPPAGE_BPS = 200  # 2%: bounds the move from the latest close (slippage + impact)


class PlateauRider:
    """One position at a time; state is the closes seen so far plus the ride."""

    def __init__(self):
        self.closes = []          # closes of bars 0..i, ints at price_scale 5
        self.peak = 0             # highest close since entry
        self.entry_close = 0      # close of the bar the entry was decided on
        self.last_exit = -10**9   # bar index of the last exit decision
        self.tp_done = False      # take-profit already taken on this ride
        self.ever_held = False    # a position has been held at least once

    def _ret120_below(self, fade_num, fade_den):
        """True when the 120-bar return is below (fade_num / fade_den - 1)."""
        if len(self.closes) <= LOOKBACK:
            return False
        now = self.closes[-1]
        then = self.closes[-1 - LOOKBACK]
        return now * fade_den < then * fade_num

    def _ret120_above_entry(self):
        if len(self.closes) <= LOOKBACK:
            return False
        now = self.closes[-1]
        then = self.closes[-1 - LOOKBACK]
        return now * ENTRY_THR_DEN > then * ENTRY_THR_NUM

    def on_batch(self, state, batch):
        close = state.close(SYMBOL)
        if close is None:
            return []
        self.closes.append(close)
        idx = len(self.closes) - 1
        if state.warming_up:
            return []

        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding is not None else 0
        if qty > 0:
            self.ever_held = True

        if qty > 0:
            # --- holding: exits ---
            if close > self.peak:
                self.peak = close
            # Take profit: sell half once the close is +1.0% over entry.
            if not self.tp_done and close * TP_DEN >= self.entry_close * TP_NUM:
                self.tp_done = True
                half = qty * TP_FRACTION_NUM // TP_FRACTION_DEN
                if half > 0:
                    return [{"side": "sell", "symbol": SYMBOL, "qty": half,
                             "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            # Trailing stop: close 3.0% below the peak close since entry.
            if close * TRAIL_DEN <= self.peak * TRAIL_NUM:
                self.last_exit = idx
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            # Momentum fade, armed only while the ride is in profit.
            if (close * PROFIT_ARM_DEN > self.entry_close * PROFIT_ARM_NUM
                    and self._ret120_below(FADE_NUM, FADE_DEN)):
                self.last_exit = idx
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            return []

        # --- flat: entries ---
        if idx - self.last_exit < COOLDOWN:
            return []
        if idx >= NO_ENTRY_AFTER:
            return []
        if self._ret120_above_entry():
            self.peak = close
            self.entry_close = close
            self.tp_done = False
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": state.cash,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        # Insurance buy: guarantee the >= 1 trade race guardrail.
        if not self.ever_held and idx >= INSURANCE_BAR:
            self.peak = close
            self.entry_close = close
            self.tp_done = False
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": INSURANCE_NOTIONAL,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []


def main():
    rider = PlateauRider()
    makefun_bars.run(rider.on_batch)


if __name__ == "__main__":
    main()
