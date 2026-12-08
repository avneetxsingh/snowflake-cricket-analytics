# Reporting definitions

All figures describe only loaded matches. The supplied 33-match manifest is a partial 2023 World Cup sample.

| Metric | Definition |
| --- | --- |
| Batter runs | Sum of `runs.batter`; extras do not belong to a batter |
| Balls faced | Count delivery events without wides, including no-balls faced |
| Strike rate | 100 × batter runs / balls faced |
| Fours and sixes | Counts of events where batter runs equal 4 or 6 |
| Legal balls | Deliveries with neither wides nor no-balls |
| Bowler runs conceded | Batter runs + wides + no-balls; excludes byes, leg-byes and penalty extras |
| Bowler wickets | Bowled, caught, caught and bowled, lbw, stumped, hit wicket; excludes run-outs and other non-bowler dismissals |
| Economy | Runs conceded / sum of legal-ball fractions of an over, using each match's balls-per-over value |
| Bowling ranking | At least 60 legal balls; lower economy first, then more wickets |
| Team win percentage | 100 × wins / matches with a recorded winner; ties/no-results without a winner are excluded from the denominator |
| Toss win percentage | Percentage of decided matches where toss winner equals match winner, grouped by toss decision; this describes association, not causation |
| Venue average | Average recorded delivery-run total per non-super-over innings; shortened and incomplete innings are included |
| Player trend | Batter runs grouped by calendar year and month; the sample is too short for long-term conclusions |

Super-over deliveries stay in the fact table for traceability but are excluded from player, venue and trend reporting views. The total run reconciliation includes all recorded delivery events. Innings-level penalty adjustments outside delivery records are not added to these delivery-run totals. These aggregates should not be described as official scorecard totals without further reconciliation.

Zero denominators return NULL. Matches batted/bowled count participation in delivery events, not every match in the squad list. No batting average is published because dismissals need a separate batter-level denominator.
