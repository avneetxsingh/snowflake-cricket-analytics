# Architecture

The pipeline uses four schemas in `CRICKET_DB`.

| Schema | Objects | Purpose |
| --- | --- | --- |
| LAND | `MY_STG`, `JSON_FILE_FORMAT` | Store uploaded source files and describe their JSON format |
| RAW | `MATCH_RAW_TBL`, `MATCH_LATEST_V`, pipeline procedure, task and run log | Append raw match sections and select one current revision |
| CLEAN | Match, player participation, delivery and official tables; wicket and quality views | Extract typed columns and retain the delivery grain |
| CONSUMPTION | Six dimensions, two facts, reporting and quality views | Support business queries |

## Row grains and keys

| Object | One row represents | Key |
| --- | --- | --- |
| MATCH_RAW_TBL | One loaded source document version | Filename, content key and load metadata |
| MATCH_LATEST_V / MATCH_DETAIL_CLEAN | One current match | MATCH_ID derived from numeric filename |
| PLAYER_CLEAN_TBL | One match/team/player participation | MATCH_ID, TEAM_NAME, PLAYER_REGISTRY_ID |
| DELIVERY_CLEAN_TBL / DELIVERY_FACT | One delivery event | MATCH_ID, INNINGS_NUMBER, OVER_NUMBER, DELIVERY_NUMBER |
| OFFICIAL_CLEAN_TBL | One official's match role | MATCH_ID, OFFICIAL_TYPE, OFFICIAL_REGISTRY_ID |
| WICKET_EVENT_V | One dismissal event on a delivery | Delivery key plus WICKET_EVENT_NUMBER |
| MATCH_FACT | One current match | MATCH_ID |

Innings numbers start at 1. Source over numbers start at 0. `DELIVERY_NUMBER` is the delivery's array position plus 1, so wides and no-balls do not collapse onto legal-ball numbers.

Dimensions are `TEAM_DIM`, `PLAYER_DIM`, `VENUE_DIM`, `DATE_DIM`, `MATCH_TYPE_DIM` and `OFFICIAL_DIM`. Player identities come from the Cricsheet registry. Names are descriptive, not keys. The current name rule uses `MAX(name)` as a deterministic representative when a registry ID has multiple spellings; it is not a timestamp-based latest-name rule. Venue plus null-safe city is the venue business key. The date dimension contains 30,000 dates from 1970-01-01.

The player dimension is joined separately for batter, bowler and non-striker. Team keys are also role-specific. Wicket events are aggregated to delivery grain before joining the fact, avoiding duplicated runs on deliveries with multiple events. Official roles remain available in the clean table; they are not joined directly into delivery facts.

## Source preservation and revisions

RAW retains `META`, `INFO`, `INNINGS` and source metadata. Original uploaded files remain on the stage; the SQL does not purge them. RAW is transient, so the source files and their own backup remain important for recovery.

`MATCH_LATEST_V` selects the highest source revision per filename-based match ID, then source modification time, load timestamp and content key. Lower revisions remain in RAW. Corrected files should use a new stage path. Full refresh of derived tables removes old child events when the new revision has fewer deliveries. Same-revision conflicting files need investigation; the deterministic tie-breaker does not establish which source is semantically correct.

## Running and recovery

`SP_RUN_PIPELINE` writes a RUNNING log record, loads raw data, refreshes clean tables, checks clean data, updates dimensions, refreshes facts, checks final data, and marks the run SUCCEEDED. An exception marks the run FAILED and is raised to the caller/task.

The optional task calls this procedure using `CRICKET_WH`. It is created suspended and prevents overlapping scheduled task executions. Manual calls must also be serialized by the operator. The older tutorial root task is suspended to avoid competing pipelines. Its source scripts are preserved in the original workspace.

DDL refreshes commit separately. A failure can leave a partially refreshed warehouse; fix the input or SQL, rerun, and confirm every final check passes before using reports. This implementation is for a small portfolio dataset, not a production atomic publication system.
