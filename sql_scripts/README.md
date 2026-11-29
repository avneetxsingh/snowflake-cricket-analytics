# SQL scripts

Only `00_context_check.sql` currently exists. It is a read-only session check, not a pipeline deployment script.

Planned script order:

| Prefix | Purpose | Status |
| --- | --- | --- |
| 00 | Inspect session context | Added; Snowflake execution pending |
| 01 | Warehouse, database and schemas | Planned |
| 02 | Internal stage and JSON file format | Planned |
| 03 | Raw table and historical ingestion | Planned |
| 04 | Clean matches, players, deliveries and officials | Planned |
| 05 | Quality checks | Planned |
| 06 | Dimensions and facts | Planned |
| 07 | Incremental transformations and procedures | Planned |
| 08 | Streams, tasks and orchestration | Planned |
| 09 | Azure external stage and Snowpipe | Planned |
| 10 | Monitoring and business queries | Planned |

Each script will document prerequisites, execution order and expected checks. Select the intended role and environment before running object-creation scripts. Store credentials in Snowflake's supported secret and integration mechanisms, outside this repository.
