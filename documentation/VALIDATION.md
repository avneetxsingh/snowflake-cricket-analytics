# Validation plan and evidence

**Execution status: not started.** The criteria below are planned checks, not test results.

| Scenario | Expected evidence |
| --- | --- |
| Initial 10-file load | Selected file manifest, load results, accepted/rejected counts and one raw record per accepted document version |
| JSON transformation | Match, player participation and delivery counts reconciled with the actual source arrays |
| Run totals | Delivery totals reconciled to source runs, with discrepancies explained |
| Model integrity | Unique row keys and no unexpected missing dimension references |
| Unchanged batch rerun | No extra current matches, duplicate delivery facts or inflated totals |
| New match | Only expected new match records and related dimension/fact changes |
| Revised match | History preserved in RAW; current child rows and facts match the accepted revision, including removed events |
| Optional fields | Missing officials, absent winners and incomplete matches handled according to documented rules |
| Failure and recovery | Deliberate malformed or invalid input logged/isolated; recovery produces the expected final state |
| Automated arrival | File-arrival evidence, load history, task execution and final analytical reconciliation |

For each completed check, record the date, SQL used, dataset scope, observed result and pass/fail outcome. Capture only screenshots without credentials, tokens or sensitive account details.

## Evidence log

No Snowflake execution or dashboard evidence has been recorded yet.
