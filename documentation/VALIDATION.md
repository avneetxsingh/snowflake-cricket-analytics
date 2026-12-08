# Validation results

Checked on **8 December 2026** in Snowflake using the 10 files listed in [verified_matches.csv](evidence/verified_matches.csv). The local inventory contains 33 matches, but only these 10 were loaded for this verification. The other 23 have not been validated in Snowflake.

## Observed results

| Measurement | Result |
| --- | ---: |
| Raw source versions | 10 |
| Current clean matches / match facts | 10 / 10 |
| Clean deliveries / delivery facts | 5,448 / 5,448 |
| Delivery runs | 4,880 |
| Legal balls | 5,290 |
| Dismissal events | 156 |
| Bowler-credited wickets | 150 |
| Player / team / venue dimensions | 117 / 10 / 7 |
| Final data quality checks | 19 PASS, 0 FAIL |

The verified matches run from 12 to 21 October 2023. They are a partial World Cup sample.

## Checks performed

1. Ran the ordered setup, ingestion, clean, quality, dimension, fact and reporting scripts against the existing project database.
2. Called `RAW.SP_RUN_PIPELINE()` directly. The run log records SUCCEEDED with 10 matches and 5,448 deliveries.
3. Executed `RAW.TASK_RUN_PIPELINE` once. Task history records SUCCEEDED with no error. The second pipeline log record has the same match and delivery counts.
4. Confirmed the unchanged-file rerun retained 10 raw rows and did not multiply current match or delivery facts.
5. Exported all 19 final quality checks. They cover source-to-clean reconciliation, business-key duplicates, required fields, run components, legal-ball flags, dismissal counts, source-to-fact values and dimension references. All returned zero violations.
6. Independently parsed the same 10 local JSON files in Python. Their 5,448 delivery events and 4,880 delivery runs agree with Snowflake. All 105 exported batter run totals and all 69 exported bowler run, legal-ball and wicket totals agree with the local source calculations.
7. Confirmed both `TASK_RUN_PIPELINE` and the older `TASK_LOAD_RAW` root were suspended after the test.

## Evidence

- [Quality checks](evidence/quality_checks.csv)
- [Two successful pipeline runs](evidence/pipeline_runs.csv)
- [Task execution history](evidence/task_history.csv)
- [Task scheduling states](evidence/task_states.csv)
- [Loaded match IDs and revisions](evidence/verified_matches.csv)
- [Independent source totals per match](evidence/source_reconciliation.csv)
- [Complete reporting export](../dashboard/export.csv)

The CSVs are saved evidence, not live status. Source data and data-derived outputs are attributed to Cricsheet under the Open Data Commons Attribution License 1.0.

## Limits of this verification

- The browser extension did not permit local file upload. The test used the 10 matches already staged in Snowflake; loading the remaining 23 local match files is pending.
- Setup was run in the existing project database, not an empty Snowflake account.
- Revised-match deletion handling is implemented by full refresh from the latest revision, but a deliberately corrected source file was not injected in this test.
- Failure logging and exception propagation are implemented; a deliberate malformed-file/failure recovery test was not performed.
- Optional hourly scheduling was not enabled or observed over time. Only one on-demand task execution was verified.
- This version does not implement source-download automation, Snowpipe, streams, external storage or production atomic publication.
