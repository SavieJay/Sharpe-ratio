# Research notes: looking for a change that raises the Sharpe ratio

Made against the campaign's head `aafda5b4c6c7b2895965ceee9ff869ad481bce4e`, 25 December 2026.

## What a change has to do

On 256 hidden paths of 504 scored hours, a candidate needs t = (gain − margin) / SE ≥ 4.25, where the margin is the larger
of 0.10 and 5% of the head's Sharpe ratio. It also needs a mean gross exposure of at least 0.50 and a gain that stays above 0
at doubled costs. With the head at 4.3 to 5.3 and the standard errors below, that is a gain of about 0.4 to 0.55.

## Result

No candidate comes close. `t@256` is the campaign's own test, scaled to 256 paths; gains are against the head on the same
paths. The simulated paths come from the stand-in generator here, **not** from the campaign's.

| Candidate | Paths | Gain | t@256 | Exposure | Gain at 2x costs |
|---|---|---|---|---|---|
| `r25`: older sleeves' weight 55 → 25 | 256 simulated | +0.27 | 0.24 | 0.486 | +0.16 |
| `r25g`: the same, more exposure | 256 simulated | +0.20 | −1.41 | 0.525 | +0.09 |
| `r10`: weight 10 | 256 simulated | +0.21 | −0.67 | 0.547 | +0.05 |
| `r25` | 32 public samples | −0.10 ± 0.13 | | 0.469 | −0.25 |
| `r25g` | 32 public samples | −0.15 ± 0.10 | | 0.508 | −0.30 |
| `r10` | 32 public samples | −0.49 ± 0.17 | | 0.523 | −0.74 |

Over the other simulated markets tried, `r25` gained 0.22 to 0.45 at an exposure of 0.45 to 0.52, with t between −0.9 and 2.5
on 256 paths. One run of 128 paths scaled to t = 5.33; the same market on 256 paths gave 2.47 and, on other seeds, −0.91.

## What was learned

1. **The noise inside an hour is every symbol's own.** In the samples the first five-minute step has a cross-symbol
   correlation of 0.00. The first version of `gen.mjs` shared it (0.68), which made bar widths far too noisy and inflated the
   gains of sizing changes. Results from before that fix are not quoted here.
2. **The fixed simulator roughly reproduces the campaign's credit history.** Shrunk gains of the last four credited changes,
   against the published class: 0.45 (class 0.25 to 0.5), 0.38 (0.5 to 1, so too low), 0.53 (0.5 to 1), 0.53 (0.5 to 1). Their
   t@256 is 3.3, 2.9, 3.8 and 4.9, and all four passed 4.25, so it errs low if anything.
3. **The public samples are a weak judge.** They score 336 hours against the check's 504, there are only 32, and the head was
   tuned on them (third round). The last
   credited change shows a gain of 0.00 ± 0.16 on them.
4. **The head's forecast is well calibrated.** In simulation the older sleeves' book adds nothing beyond it (0.01 ± 0.02);
   on the samples there is a weak hint that it does (0.22 ± 0.13). Leaning on the forecast lowers exposure, so the 0.50 floor
   takes back much of the gain.
5. **The head underuses the bar widths, but that is worth nothing.** It assumes a noise of 0.58 in an hour's log width; the
   samples show about 0.33. Sharper labels fit the drifts better (log likelihood 66.1 → 68.3) but change the Sharpe ratio by
   −0.02 ± 0.03 (`em`). The reading stays right for only 65 to 69% of hours, because clustered variance absorbs most of a new
   level and a path switches only a few times. Knowing the regime exactly is worth +0.28 (`jphase`).
6. **Reversion is there, and too weak to trade.** The samples favour slow reversion on some paths (0.4 to 0.8% of the gap an
   hour). On top of `r25`, a reader for it (`pull`) changes the gain by −0.16 where there is none and by −0.11 and −0.02 in two
   markets that have it.
7. **The drifts are modelled well.** Persistence, scaling with volatility, correlation between symbols, a market-wide drift and
   strength by regime were all tested by likelihood. None improves the log likelihood on the head's form by more than about 0.5,
   apart from the sharper labels above. Letting single symbols differ in strength gains at most 1.7 (WETH weaker), which is
   what chance gives over that many tries.
8. **Pool depth says nothing more.** It does not lead returns (correlation −0.005 ± 0.003 at best) and does not differ between
   calm and trending hours (+0.011 ± 0.012).
9. **Execution is close to its limit.** The book turns over about once per path, most of it the first entry.

Knowing every drift exactly would be worth about +2.6 (`oracle`), but that is not something prices reveal in time.

## Second round: how much room is left

A second search on the same day looked for anything the head misses, then measured the ceiling. It found no candidate either.

**The ceiling, on 256 simulated paths.** Each row replaces something the head has to estimate with the truth, which no real
strategy could do. The drifts themselves stay unknown.

| Strategy | Sharpe | Gain | t@256 | Exposure |
|---|---|---|---|---|
| Head | 4.55 | | | 0.583 |
| Forecast only, no older sleeves (`j_50_4.1`) | 4.90 | +0.35 | 1.14 | 0.478 |
| and regimes known (`jphase`) | 5.19 | +0.63 | 3.05 | 0.498 |
| and variances and betas known (`know`) | 5.26 | +0.71 | 3.86 | 0.500 |
| and each path's drift strength known (`knowt`) | 5.53 | +0.98 | 4.83 | 0.459 |

Only the last passes t = 4.25, and it falls short of the exposure floor. In a world like this simulator's there is no room for a
change that passes by estimating better.

**The best ideas together** (`stack`: forecast-led sizing, sharper regime labels, no fading) gain +0.27 at t = 0.41 on 256 fresh
paths, and −0.41 ± 0.23 on the public samples.

**Search for missed predictors.** About 45 regressions on the samples, with simulated paths as the control: past returns over 3 to
336 hours, ranks, peers, jumps, the market's own past, the hour of the day, the time after stress and the JITOSOL-SOL spread.
None shows a pattern of a size worth trading. The largest gaps are 2 to 3 standard errors, as expected from that many tries.

**Settings not tried before.** Deciding every 4 or 24 hours, the weight of long-run variance, fading and the outlook of a phase
(`ev4`, `ev24`, `lr4`, `lr1`, `fade0`, `last1`) each move the Sharpe ratio by less than 0.04.

**The spread.** The samples fit the head's assumption that 10% of paths revert best.

**One open question** was why the older sleeves do better on the samples than in simulation. The third round answers it.

## Third round: the older sleeves on the public samples

On the samples the older sleeves alone match the head (+0.09) and the forecast alone trails it (−0.95), where the simulator
expects about −0.45 and +0.25. **Most of that looks like tuning to those 32 paths, not a pattern the forecast misses.**

- **Where it starts.** Against the forecast, the gap between samples and simulator goes from +1.4 to +2.5 with the fourth
  credited version, which only gave more weight to the daily drift sleeve (`hist/h4/drift.js`).
- **Nudging the sleeve's 17 constants.** On the samples the published values beat all 100 randomly nudged versions (6.24 against
  a mean of 4.89). In simulation they beat 45 of 100 (1.74 against 1.73). A real effect would survive small changes.
- **The campaign's own check agrees with the simulator.** Nobody could tune to its hidden paths. Shrunk gains against the
  published class:

  | Credited change | Campaign's class | Public samples | Simulator |
  |---|---|---|---|
  | 1 | 1 to 2 | 1.29 | 1.09 |
  | 3 | 0.5 to 1 | 1.14 | 0.53 |
  | 4 | 0.5 to 1 | 1.14 | 0.45 |
  | 5 | 0.25 to 0.5 | 0.05 | 0.53 |
  | 6 | 0.5 to 1 | 0.18 | 0.40 |
  | 7 | 0.5 to 1 | 0.39 | 0.43 |
  | 8 | 0.5 to 1 | 0.00 | 0.52 |

  The samples miss the class by 1.41 in all, the simulator by 0.25. (Change 2 left the strategy as it was.)
- **No part of the forecast is to blame.** Switching off its strengths, regimes, stress discount, tail weights, volatility
  weights or pair link one at a time (`a_*`) never recovers the gap.
- **Pool depth** matters more to the sleeve on the samples (−0.91 without it, +0.05 in simulation), but it leads neither
  volatility nor returns there. The samples have a little more stress (15% of hours against 12%); matching that does not close
  the gap.
- **Carrying the sleeve's idea over fails.** Sizing the forecast by its own recent success (`conf`) lowers the gain from +0.24 to
  +0.14 in simulation and from −0.10 to −0.44 on the samples.

What is not settled: tuned constants explain a bit under half of the sleeve's gap (3.0 falls to 1.7). The rest is 1.8 standard
errors, so chance could produce it, as could choices of form that were also made on these samples. Nine momentum rules nobody
tuned (`v/m_*`) show no gap, but they are too noisy to exclude a moderate one.

**What follows.** The public samples are biased towards the present head, so a loss on them is weak evidence against a change that
leans on the forecast. That does not rescue any candidate: in simulation, which the samples' bias does not touch, the best ones
still reach only t = 0.1 to 1.8 on most runs, against 4.25.

## Fourth round: trading costs, the exposure floor and an automatic search

The search went on along lines not tried before. It found a better trading rule, but nothing near passing.

**Where the Sharpe ratio goes.** On 160 simulated paths the forecast alone reaches 5.08 after costs. Trading it freely at no cost
would give 6.53 (`cost.mjs`). That gap is larger than what knowing the hidden settings adds, so this round looked at trading.

- **The head's trading rule is close to ideal.** For one symbol alone, dynamic programming gives the best possible rule under
  costs (`dp1.py`). The head's rule reaches 0.80 to 0.91 of the free-trading value where drifts are of usual strength or more,
  against 0.81 to 0.91 for the best rule (for CBBTC and JITOSOL 0.66 to 0.81 against 0.73 to 0.83). It falls behind mainly where
  drifts are weak and pay little.
- **The exposure floor is expensive.** Without the bonus that keeps exposure above 0.50, the forecast alone gains 0.48 and 0.61
  in two sets of 400 paths, at an exposure near 0.31. With it, 0.29 and 0.43.

**An automatic search** (`cma.mjs`) tuned 17 settings of the trading rule for the campaign's own test score, on recorded decisions
replayed in milliseconds (`pol.mjs`). Results on paths the search did not use:

| Rule | Fresh set 1 | Fresh set 2 | Fresh set 3, other reversion | All 1,200 paths | Public samples |
|---|---|---|---|---|---|
| `r25` | 0.31, t 1.60 | 0.30, t 0.62 | 0.20, t −1.08 | 0.27, t 0.39 | −0.09 |
| Searched, 800 paths | 0.40, t 2.41 | 0.32, t 0.79 | 0.21, t −0.70 | 0.31, t 0.84 | −0.28 |
| Searched longer, 1,200 paths | 0.40, t 2.42 | 0.36, t 1.34 | 0.22, t −0.57 | 0.32, t 1.08 | −0.23 |

Each cell is the gain and t@256. Drawing 256-path checks out of the 1,200 paths (`pass.mjs`), the best rule passes about 1 in
1,000; on the first set alone it would have looked like 1 in 20. Letting it leave the head only where the forecast is confident
(`CONF=1`) changes little: t = 0.46 against 0.38 on sets 2 and 3.

**Other ideas, all closed:**

- **Shape of the drifts** (`sh.py`). A bell curve across a path's symbols fits the samples better than equal-sized drifts of random
  sign (log likelihood −11.6), a uniform spread (−2.6) or drifts in half of the symbols (−10.3). Fatter tails gain 0.9, which is
  noise.
- **What a bar says about its own hour** (`br.mjs`, `br.py`). If its noise grew with the hour's shock, wild hours could be
  discounted exactly. It does not, up to shocks of two standard deviations; beyond that only jumps show.
- **A forecast for a wider range of markets** (`wide`). In markets with much stronger drifts, much weaker ones, long regimes and
  no regimes it is never better than `r25` by more than 0.01. `r25` itself reaches t = 2.8 at most, with drifts about twice as
  strong.

The desk's hidden settings were not estimated from its published grades to tune a change: its rules forbid recovering them.

## Limits

- `gen.mjs` is a guess at the process, built from the campaign's DESIGN.md and measurements on the public samples. Its drift
  model has the same form as the head's, so it cannot show gains from structure that neither of them has.
- Many settings were tried on the same 32 samples. Treat small differences there as noise.
- The fourth round's rules were scored by replaying recorded decisions, which reproduces the head to within 0.005. They were not
  written as strategy code.
- Nothing here was run through the campaign's code gate or its real check.

## Running it

Needs Node 22, Python 3 with numpy and scipy, git and `patch`. Run everything from this folder.

```bash
bash setup.sh
```

```bash
node run.mjs 256 500000 '{}' ./v/head ./v/r25 ./v/r25g ./v/r10
```

```bash
node run.mjs 32 0 '{"samples":1}' ./v/head ./v/r25 ./v/r25g ./v/r10
```

The arguments are the number of paths, the first seed, changes to the generator's settings, then the strategies, with the
baseline first. `CHAIN=1` compares each strategy with the one before it. The credit history is:

```bash
CHAIN=1 node run.mjs 192 90000 '{}' ./hist/h4 ./hist/h5 ./hist/h6 ./hist/h7 ./hist/h8
```

The regime ceiling, and the reversion reader in one of its three markets:

```bash
node run.mjs 256 80000 '{}' ./v/j_50_4.1 ./v/jem ./v/jphase ./v/oracle
```

```bash
node run.mjs 128 400000 '{"revMix":[[0.1,1e9,0.005],[0.3,12,0.009]]}' ./v/head ./v/r25 ./v/pull
```

The other two markets are `{"rev":0}` and `{"revMix":[[0.12,1e9,0.008],[0.12,72,0.012]]}`.

### Files

| File | Purpose |
|---|---|
| `setup.sh` | Fetches the campaign, builds the variants into `v/` and every credited version into `hist/` |
| `variants/*.patch` | Each strategy as a difference from the head |
| `gen.mjs` | Stand-in market generator |
| `run.mjs` | Runs strategies on the same paths and applies the campaign's paired test |
| `cache.mjs`, `tune.mjs`, `book.mjs` | Record each decision's inputs once, then replay sizing rules quickly |
| `t3.mjs`, `s2.mjs`, `h1.mjs` | Scan sizing settings, search them with held-out paths, split gains by window |
| `c1.mjs`, `att.mjs` | Forecast calibration by group, profit by symbol |
| `dump.mjs`, `dumpb.mjs`, `dumps.mjs` | Write the head's volatility fits for the samples and for simulated paths |
| `d1.py`, `e1.py`, `e2.py` | Likelihood tests of the drift model |
| `g1.mjs`, `g2.mjs`, `w1.mjs`, `x1.mjs`, `x2.py`, `x3.py` | Regime reading and bar widths |
| `a3.py`, `a7.py`, `a8.py`, `b1.py` | Reversion |
| `dp.mjs`, `dp.py` | Pool depth |
| `k1.mjs`, `k2.mjs`, `e3.py` | Why the older sleeves do better on the samples than in simulation |
| `sleeve.sh`, `nudge.py`, `rank.py`, `slope.py`, `momentum/` | The older drift sleeve with nudged or neutral constants, and untuned rules |
| `cost.mjs`, `dp1.py` | Sharpe ratio lost to costs, and the ideal trading rule for one symbol |
| `pol.mjs`, `cma.mjs`, `pass.mjs` | Flexible trading rule on recorded decisions, the search over its settings, and the chance of passing a check |
| `sh.py`, `br.mjs`, `br.py` | Shape of the drifts, and what a bar says about its own hour |
| `lead.sh` | Gains on the samples against the simulator's, with the gap in standard errors |
| `st.mjs`, `dv.py` | Stress in samples and simulator, depth against volatility |
| `ft.mjs`, `ft.py`, `pr.py`, `cr.py` | Search for missed predictors, the spread, correlations between symbols |

The Python scripts read files the Node ones write. Build those first:

```bash
node dump.mjs && node dumpb.mjs && node dp.mjs && node x1.mjs smp && node x1.mjs sim
```

```bash
node dumps.mjs '{"rev":0}' fs0.json && node dumps.mjs '{"rev":1,"revG":[0.4,1]}' fs1.json && node dumps.mjs '{"rev":1,"revG":[0.15,0.4]}' fs2.json
```

```bash
node cache.mjs B 400 130000 '{}' && node cache.mjs C 400 140000 '{}' && node cache.mjs samples && node cache.mjs warp
```

The second round's scripts also need:

```bash
node ft.mjs ft_smp.json 32 0 samples && node ft.mjs ft_sim.json 256 950000 '{}' && node cache.mjs E 320 900000 '{"noDrift":0.03,"taus":[[2,0.32],[5.8,0.5],[8,0.15]]}'
```

The ceiling and the combined candidate:

```bash
node run.mjs 256 80000 '{}' ./v/head ./v/j_50_4.1 ./v/jphase ./v/know ./v/knowt
```

```bash
node run.mjs 256 1100000 '{}' ./v/head ./v/r0 ./v/stack
```

The third round's controls, then the nudge test:

```bash
bash sleeve.sh
```

```bash
V="./v/j_50_4.1 ./v/refo ./v/n4 $(ls -d ./v/n4_*)"; node run.mjs 32 0 '{"samples":1}' $V > na.txt; node run.mjs 160 1500000 '{"window":336}' $V > nb.txt; python3 rank.py na.txt nb.txt n4; python3 slope.py
```

```bash
K=128 bash lead.sh ./v/j_50_4.1 ./hist/h1 ./hist/h3 ./hist/h4 ./hist/h5 ./hist/h6 ./hist/h7 ./v/refo ./v/head
```

The fourth round, from recorded decisions to the chance of passing (the search takes seven minutes):

```bash
for x in "B 130000" "C 140000" "D 210000" "G 310000" "H 410000"; do set -- $x; node cache.mjs $1 400 $2 '{}'; done; node cache.mjs I 400 510000 '{"revMix":[[0.12,1e9,0.008],[0.12,72,0.012]]}'
```

```bash
node cma.mjs B,C,D G 420 2 .512
```

```bash
node pass.mjs G,H,I "[{\"A\":55,\"R\":25,\"nu\":0.000046},$(cat cma_2_0.512.json)]"
```

```bash
node cost.mjs 160 2000000 '{}' ./v/head ./v/j_50_4.1 ./v/knowt ./v/j_free && python3 dp1.py && python3 sh.py
```

The search stops on time, not on rounds, so its result varies a little between machines.

`t3.mjs` and `att.mjs` read a cache called `A`, built the same way: `node cache.mjs A 400 10000 '{}'`.

## Licence of the campaign's code

The patches, `book.mjs` and the generated `blocks.mjs` come from the campaign's strategy, which is under the MIT licence in
`LICENSE-campaign`. Its sample data has no licence yet, so none of it, nor anything derived path by path, is stored here.
