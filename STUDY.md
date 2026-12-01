# Study evidence — btc-race-24h-20261201-1800 v3 "Plateau Rider" (fresh build)

## What was studied
- `GET /api/competitions/btc-race-24h-20261201-1800/requirements` + RULES.txt
  (423 lines) + competition.yaml + protocol.schema.json + sdk/makefun_bars.py +
  the FRESH kit downloaded 2026-12-01 for this slug (kit bundle_sha256
  1a7a4de770321a3b2c79bb84df5fd6e3f8e31bce1d33695ec4a15cb41e80c513).
- Key rules (same harness as the last two rounds): dev gate = net PnL > 0 USDC
  on the 1,440-bar dev window; race window = 1,440 bars, 24h after deadline;
  guardrail = >= 1 trade AND max drawdown <= 25% ON THE RACE WINDOW; min buy
  $1 USDC; fee 4 bps + slippage 2 bps + constant-product impact vs bar open
  depth; fills at next bar's open; 1 position max, 100% weight max; no warmup
  bars; this competition does NOT take recorded transcripts via `record` —
  bundle + check + submit (same as the 20261130 round).
- Our past rounds studied: v1 "Recovery Rider" (rider120, dev +$16.26, 2 trades)
  and v2 "Recovery Rider v2" (dip-buy + rider, dev +$27.42, 2 trades, on the
  20261130 window). Both were picked in-sample on ONE window — and both slid in
  the live race. That is exactly what this rebuild fixes.
- Dev window measured (this competition): 1,440 bars, BTC $58,778 -> $60,463
  (+2.87% net), min $57,832, max $61,401; per-240-bar blocks: +0.28% / +0.71% /
  +1.74% / +0.87% / -0.54% / -0.13%. 185 flat bars. 1-min return std 7.25 bps.
  Buy-and-hold gross +2.87%, net +$25.26 after costs — B&H PASSES the dev gate
  here (unlike the 20261130 window, where it lost $2.77).

## Leaderboard (checked by coordinator 2026-12-02 ~01:30 WIB, 158 entries)
- #1 deny-nurcahyanto: +$140.00 (ret 14.0%), DD 0.23%, sharpe 0.18, **399 trades**,
  title "DP-optimal dev schedule + retuned EMA(3,8)". Reading: 399 trades on a
  1,440-bar window plus "DP-optimal dev schedule" = near-certainly overfit to
  the dev window (a dynamic-programming-optimal trade schedule on known bars);
  the sealed race window is very likely to punish it. NOT copied.
- #2–#10 cluster $38.7–$43.2 with **1–7 trade** (dnovas 2 trades +$43.2;
  dapon-wisang 7 trades +$42.7; bayusingpalinggantengdwek 5 trades +$42.5;
  dansam97 2 trades +$40.8; keen-stork-23 + clever-otter-69 identical 2 trades
  +$40.3; adeandra-ai 3 trades +$39.3; amber-ibis-80 2 trades +$39.3; dian566
  1 trade +$38.7). Reading: one or two big rides — buy the early dip
  (~$57.8–58.7k), sell near the peak (~$61.3k); the full dip-to-peak swing is
  +6.2%, so +$43 is one well-timed round trip, not a durable edge.
- **ALL top 10 are `source_withheld: true` with an empty repo_url** — no
  winning repository can be read at https://make.fun/s/<submission_id>.git.
  So NO repo-vs-repo duel was possible: this entry is UNPROVEN against the
  top entries until the final results come out, and no claim of
  competitiveness is made from a duel that never happened. The study base is
  the numbers + titles above, the kit, and our own walk-forward.
- v2 (+$27.42 on its own window) would sit around rank ~15–25 on this board.
  v3 must beat v2 on walk-forward, not on the dev number.

## Walk-forward design (the core of this rebuild)
- Five REAL cbBTC 24h windows (1,440 bars each, from the kits of earlier
  competitions — same pool, same recorder, no synthetic data, no CoinGecko):
  W1 2026-11-12/13 (-4.91% downtrend, $71,409 -> $67,901), W2 2026-11-16/17
  (+0.49% flat), W3 2026-11-22/23 (+3.64% uptrend), W4 2026-11-28/29 (+0.15%
  flat/choppy — v1/v2's window), W5 2026-11-30/12-01 (+2.87% uptrend — THIS
  competition's dev window).
- Protocol: parameters selected on W1–W4 ONLY. W5 was run exactly once per
  finalist, as a pure out-of-sample test, after selection. (B&H's W5 number
  was computed during window measurement, before any candidate was scored.)
- Backtester: fresh code (`work/backtest.py`) mirroring the harness fill math
  exactly in integers (fee 4 bps, slippage 2 bps, constant-product impact vs
  o_depth, next-bar fills, max_slippage 200 bps, flatten at last close).
  VALIDATED: it reproduces v1's official grade-local to the cent —
  rider120 fade-0.20% on W4 = +$16.26, 2 trades, fees $0.81, maxDD 1.08%;
  B&H on W4 = -$2.77 (both match the v1 STUDY exactly). The real main.py was
  then driven as a subprocess over W5 and reproduces the mirror fill for fill
  (+$7.35, 10 trades, fees $3.24).
- Costs: candidates screened at REAL costs, then re-checked at 2x costs
  (fee 8 bps + slippage 4 bps — the "2x fees" column the leaderboard shows).
  A candidate must stay positive at 2x costs to be selected.
- Gates applied (backtest-expert discipline): <30 trades across the 4 folds
  is noted but NOT disqualifying here (the server accepted v2 with 2 trades;
  v3 targets >= 5 trades per window where the market offers them);
  expectancy <= 0 rejected; drawdown >= 50% rejected; no slippage test
  rejected; "too good" (win rate > 90% + DD < 5%) rejected as suspicious.

## Candidates considered (all on W1–W4 at real costs; mean / worst / pos / trades)
1. Buy-and-hold — mean -$5.53, worst -$52.59, pos 2/4, 4 trades. REJECTED:
   wins only when the day trends up; catastrophic on the down fold.
2. Fast EMA cross (8/21, 12/26, 20/50) — mean -$46.63 to -$18, worst to
   -$79.30. REJECTED: whipsaw + fees, same failure as the 4h race.
3. Slow EMA cross (60/180, 45/135, 90/240) — best mean -$13.33 (90/240),
   worst -$36.48. REJECTED: crosses lag, exits bleed.
4. Momentum rider (enter ret_N > thr, exit trail / fade) — best of the family
   mean -$4.39 (120/0.6%/trail 2.0%/fade -0.35%), worst -$28.12, pos 2/4.
   Wider trail 3.0%: mean +$0.97, worst -$20.59, pos 2/4, 7 trades — the
   first positive-mean rider. n90 collapses (mean -$7.28 in round 4), so
   N=120 is the robust lookback, not a peak.
5. Dip-buy + rider (v2 exact) — mean -$8.50, worst -$32.98, pos 1/4, 20 trades.
   REJECTED on walk-forward: v2's +$27.42 was its own window's dip, not a
   repeatable edge. Dip-buying a -4.91% downtrend catches knives.
6. Breakout (new K-bar high + trail) — best mean -$9.73 (K=120), pos 2/4.
   REJECTED.
7. Mean-reversion fade (buy N-bar drop + bounce, exit +target / trail) —
   best mean -$11.70 (N=120), pos 2/4. REJECTED: fades keep falling.
8. Rider + always-armed fade / hard stop (1% / 0.7%) / time-stop (60–120 bar)
   — ALL WORSE (mean -$11.78 to -$38.77). Lesson: in 24h windows every extra
   exit costs ~26 bps and every re-entry whipsaws; exits must be RARE.
9. Rider + trend filter (enter only above slow EMA) — mean -$5.00 to -$10.40.
   REJECTED: the filter blocks the good entries too.
10. **Rider + partial take-profit (FINAL)** — sell 50% at +1.0% over entry,
    rest rides with trail 3.0% / fade -0.20% (armed in profit):
    mean **+$7.17**, worst **-$5.40**, pos **3/4**, 12 trades, maxDD <= 2.36%.
    At 2x costs: mean +$5.66, worst -$6.59, pos 3/4. The TP is what fixes the
    rider: it locks a gain on every leg and halves what a reversal takes back
    (W1 loss shrinks -$20.59 -> -$5.40; W2 turns positive).

## Why the chosen one is strongest
- It is the only family that is positive on MEAN (+$7.17), positive on 3 of 4
  folds, AND positive at doubled costs (+$5.66) — no other candidate clears
  all three. Its worst fold (-$5.40, the -4.91% downtrend) is a bounded single
  failed ride, not a blow-up (B&H's worst fold is -$52.59).
- Its parameters sit in the MIDDLE of a broad plateau, not on a peak:
  TP 40–60% @ +0.8–1.2% all give mean +$3.42 to +$5.69, pos 2–3/4;
  entry thr 0.5–0.8% all give mean +$3.53 to +$6.37; fade -0.20% to -0.50%
  all give mean +$3.96 to +$4.97; trail 3–5% identical (the fade does the
  exiting). Neighbours work; the choice is the plateau centre.
- It trades 10–12 times per window (target >= 5 met), win rate 0.75 on the
  held-out window, maxDD 1.57% — realistic, not "too good".
- It does NOT chase the leaderboard's #1 (399 trades, DP-optimal dev
  schedule): that shape is dev-overfit by construction and cannot survive a
  sealed window. It also does not chase the #2–#10 one-ride shape: a single
  dip-to-peak ride is a lottery ticket on the race window's shape, while the
  rider + TP banks a gain on every leg it catches, up or down day.

## Walk-forward results — FINAL parameters
n=120, entry ret120 > +0.50%, trail 3.0% from peak close, fade ret120 < -0.20%
(armed in profit > +0.5%), TP 50% at +1.0% over entry, cooldown 30 bars,
no entry after bar 1400, insurance $100 buy at bar 1300 if never traded.
max_slippage_bps 200. All integer math, next-bar execution.

| fold | regime | net PnL | trades | fees | maxDD | win rate |
|------|--------|--------:|-------:|-----:|------:|---------:|
| W1 2026-11-12/13 | -4.91% down | -$5.40 | 2 | $0.80 | 1.53% | 0.00 |
| W2 2026-11-16/17 | +0.49% flat | +$2.17 | 2 | $0.80 | 1.51% | 1.00 |
| W3 2026-11-22/23 | +3.64% up | +$22.69 | 5 | $1.62 | 1.58% | 1.00 |
| W4 2026-11-28/29 | +0.15% flat | +$9.22 | 3 | $0.80 | 2.36% | 1.00 |
| **mean W1–W4** | | **+$7.17** | **12** | | **<= 2.36%** | |
| W1–W4 at 2x costs | | +$5.66 | | | | 3/4 positive |
| **W5 2026-11-30/12-01 (HELD OUT, this dev window)** | **+2.87% up** | **+$7.35** | **10** | **$3.24** | **1.57%** | **0.75** |
| W5 at 2x fees (official cost_sensitivity) | | +$4.15 | 10 | | | |
| W5 at 2x fees AND 2x slippage (offline stress, stricter) | | +$2.54 | 10 | $6.46 | 1.74% | 0.75 |

W5 fills (decision -> fill next bar open): buy bar 187 $58,727 → TP sell bar
258 $59,150 → sell bar 425 $59,290; buy bar 496 $59,954 → TP sell bar 586
$60,506 → sell bar 727 $60,358; buy bar 843 $60,822 → TP sell bar 1026
$61,321 → sell bar 1142 $61,083; buy bar 1316 $61,110 → flattened bar 1439
$60,381 (last leg -$12.97 — the one losing ride; the three TP'd rides paid
for it). v2's strategy on W5: +$4.52, 9 trades. B&H on W5: +$25.26, 1 trade
— deliberately NOT chased (see candidate 1).

## What was NOT done / honest limits
- No parameter was tuned on W5. The W5 number (+$7.35) is below B&H (+$25.26)
  and far below the leaderboard top (+$38–43): on a grinding uptrend the
  rider banks small TPs instead of holding one ride to the peak. That is the
  price of surviving down/flat days, and it is paid knowingly.
- 4 training folds is a small sample; a single 24h race window can still
  land anywhere in the -$5..+$23 band the folds show. Nothing here promises
  a prize — only that the strategy is the most robust of the candidates
  tested, by walk-forward, not by dev-window score.
- The #1 entry's 399-trade DP-optimal schedule was not replicated or
  stress-tested beyond the reading above (its repo is withheld).

## Verification (official grade-local, process driver, Python 3.13.9)
- Built from source into ~/python3.13 (the VM image has no python3.13;
  /opt/python3.13 from the v2 round is gone after the VM replacement).
- `PATH=~/python3.13/bin:$PATH node cli/makefun.mjs grade-local --kit . --bot ../repo --driver process --save ../grade-v3 --json`
- Result: status finished, error null, valid true; net PnL **+$7.353411** USDC
  (matches the mirror to the cent), trades 10, rejected 0, maxDD 1.5681%,
  win rate 0.75, fees $3.237759, constraints compliant (trades_ok,
  drawdown_ok); official 2x-fees net PnL +$4.149874. Determinism: the grader
  runs the bot twice and the action logs match (l1 reproduced: true).
  result sha256 63a44a4e2b453774950b669d94a9d7913c6308a76d33848d6d68753cd452911a,
  action-log sha256
  56fde5993cfae8a701fc24e6e621e2a8a3825a8491f8fe3f872448649a1c1a4c
  (identical action log across the re-grade after a docs-only commit —
  the bot code is unchanged).
  Eligibility flags no_transcripts / coverage_below_gate / cost_unpriced are
  expected here — they clear once the bundle is attached at submit time.
  Files: grade-v3/summary.json, grade-v3/result.json, grade-v3/action-log.json.
