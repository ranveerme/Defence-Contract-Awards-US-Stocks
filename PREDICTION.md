# Phase 2 prediction

**Frozen on:** 20 December 2026

This file sets out what I expect the live test to show, before it starts. The date of the Git commit that adds it proves it was written before the data came in. Once it is committed, I will not edit it. Any changes will go in a separate "Changes after the freeze" section at the bottom, with a date and a reason.

## Why I expect this

In Phase 1 (2015 to 2026), new contracts worth 1% or more of the winning company's market value moved its share price by +0.81% (t = 2.2) on the first trading day, and about three-quarters of that happened between the 4pm close and the next 9:30am open. Smaller new contracts showed no reaction. Since 6 December 2026, US exchanges trade 23 hours a day, so Phase 2 tests whether that move can now be captured outside regular hours.

## Test period

Monday 4 January 2027 to Wednesday 30 June 2027.

## What counts as an event

A contract in a war.gov daily contracts list that:

1. is a **new contract**: not a modification, an option exercise or an order under a previously awarded contract (using the same text rules as `contract_functions.py`),
2. is awarded to **one company**,
3. is matched by `tickers.csv` to a company **listed in the US** and still trading, and
4. is worth **at least 0.1%** of the company's market value (shares outstanding times that day's 4pm closing price), using the amount war.gov announces.

If a company wins several qualifying contracts on the same day, they are added together into one event.

- **Test group:** contracts worth 1% or more of the company's market value.
- **Control group:** contracts worth 0.1% to 1%.

The amounts war.gov announces are often bigger than the USAspending amounts used in Phase 1, so some contracts will be in the test group now that would not have been then.

## What I measure

All moves are market-adjusted: the company's percentage change minus SPY's percentage change over the same period. The price at a given time is the last traded price at or before that minute.

- **Time zero** is the minute the day's list went live, from war.gov's email alert (5:00pm New York time if the alert is missing).
- **Close-to-open move:** from the 4pm close on the announcement day to the 9:30am open the next trading day.
- **Speed:** the move from the 4pm close to 5:30pm, 6pm, 8pm and the next 9:30am open.
- **Paper trade:** buy at the first price at least 10 minutes after time zero, sell at the next 9:30am open, minus an assumed round-trip cost of 0.50% for after-hours bid-ask spreads. For test-group events, I will also check the actual after-hours spreads on a Bloomberg Terminal and report the result with those costs as well.

## Predictions

| | Prediction | Hypothesis |
|---|---|---|
| **P1** | The test group's average close-to-open move is positive. | H1 to H3 |
| **P2** | The control group's average close-to-open move is not significantly different from zero (t-statistic between -2 and +2). | H2 |
| **P3** | In the test group, at least half of the average close-to-open move has happened by 5:30pm. | H7 |
| **P4** | The paper trade in the test group averages zero or less after the 0.50% cost: the move cannot be captured profitably. | H8 |

## What I will report

Every qualifying event, including any that go against these predictions. For the test group, a chart of each event's price path from 4pm to the next morning. For the control group, the average with its t-statistic.

The test group will probably only have a handful of events, so its results are case studies, not statistical proof. The control group should have enough events for a proper test.

## Changes after the freeze

**21 December 2026, before the test started.** Time zero is now 5:00pm New York time, the release time printed at the top of every list ("FOR RELEASE AT 5 PM ET"), instead of the time war.gov's email alert arrives. The first alert, for 21 December, arrived at 5:28pm, so the email shows when subscribers are told, not when the list goes live. The paper trade therefore buys at the first price at or after 5:10pm. I will also report the result of buying 10 minutes after the email arrives, as what someone relying on the email alone could have done.
