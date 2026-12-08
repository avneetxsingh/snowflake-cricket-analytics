# Snowflake Cricket Analytics

A SQL pipeline that turns nested cricket match JSON into tables for batting, bowling, team and venue analysis.

I built this project to practise loading semi-structured data in Snowflake, flattening nested arrays, modelling facts and dimensions, and checking that reporting totals agree with the source. It follows the structure of the Data Engineering Simplified tutorial, with a smaller orchestration setup and explicit data checks.

## How it works

```mermaid
flowchart LR
    A[Cricsheet match JSON] --> B[LAND: internal stage]
    B -->|COPY INTO| C[RAW: match documents and file metadata]
    C --> D[Latest revision per match]
    D --> E[CLEAN: matches, players, deliveries, officials]
    E --> F[Data quality gate]
    F --> G[CONSUMPTION: dimensions and facts]
    G --> H[Reporting views and dashboard]
    T[One optional Snowflake task] -. calls .-> P[SP_RUN_PIPELINE]
    P -. orchestrates .-> C
```

The first version uses an internal stage, so it does not need an Azure account, storage integration or Snowpipe. Files are uploaded manually. One procedure loads new files and refreshes the warehouse. A task can run the procedure hourly, but scheduling is left suspended.

## Verified result

The verified Snowflake run contains **10 matches, 5,448 delivery events and 4,880 delivery runs**. All **19 data quality checks passed**. A direct procedure call and an on-demand task rerun both succeeded without increasing those counts. The saved dashboard uses that 10-match run.

## Dataset

The local dataset contains **33 men's ODI matches**, dated **12 October to 10 November 2023**, from a 2023 World Cup sample. This is a partial tournament sample, so the rankings do not describe the full World Cup.

The source files contain **17,585 delivery events** and **16,259 delivery runs**. The archive also included 33 `._` macOS metadata files. Those are not match data and must not be uploaded.

The [file manifest](documentation/dataset_manifest.csv) records the exact match IDs, revisions and source totals. [Validation evidence](documentation/VALIDATION.md) records what was actually executed in Snowflake.

## What is included

- JSON ingestion with filename, content key, source modification time and load timestamp.
- A latest-revision view using the match ID from the filename.
- Relational match, player participation, delivery and official tables.
- Six dimensions and match/delivery fact tables.
- Data quality gates before and after warehouse loading.
- One pipeline procedure, an optional task, and a run log.
- Six reporting views and a standalone dashboard snapshot.

## Run it

1. Use a Snowflake account and a role allowed to create a warehouse, database, tables, views, procedures and tasks. The scripts use `CRICKET_DB` and an X-Small `CRICKET_WH` with 60-second auto-suspend.
2. Run `sql_scripts/00_InitialSetup.sql`, then `01_LandingLayer.sql`.
3. Upload numeric match files, such as `1384401.json`, into `CRICKET_DB.LAND.MY_STG`. Keep the JSON unchanged. Do not upload the ZIP or `__MACOSX` folder.
4. Run scripts `02` through `08` in numeric order, using **Run all** for each file. Script `03` refreshes clean tables; `05` initializes dimensions; `06` refreshes facts.
5. Run the pipeline and inspect the quality report:

```sql
USE WAREHOUSE CRICKET_WH;
CALL CRICKET_DB.RAW.SP_RUN_PIPELINE();
SELECT * FROM CRICKET_DB.CONSUMPTION.DATA_QUALITY_V ORDER BY CHECK_NAME;
SELECT * FROM CRICKET_DB.RAW.PIPELINE_RUN_LOG ORDER BY STARTED_AT DESC;
```

For later loads, upload new match files and call the same procedure. `09_RunAndMonitor.sql` contains the commands and task history query. Run only one pipeline execution at a time.

## Repository

```text
sql_scripts/     Ordered setup, loading, validation and reporting SQL
source_data/     Dataset instructions; local JSON is ignored by Git
documentation/   Architecture, metric definitions, manifest and evidence
dashboard/       Standalone report and its exported result data
```

Open `dashboard/cricket_dashboard.html` in a browser for the saved report. It is a snapshot of exported query results, not a live Snowflake connection. To refresh it, run the query in `sql_scripts/10_ExportReport.sql`, download the result as CSV, and run `python dashboard/build_report.py path/to/export.csv`. Python is only needed to rebuild the report.

## Design choices and limits

- **Full refresh for derived tables:** this dataset is small. Rebuilding clean and fact tables is easier to understand and handles source revisions that remove deliveries. Dimensions use `MERGE` to preserve their IDs.
- **Incremental file loading:** `COPY INTO` normally skips files already recorded in its load history. The latest-revision view prevents multiple raw versions from becoming multiple current matches. This is not row-level CDC or an unlimited exactly-once ingestion guarantee.
- **Revised matches:** upload a correction under a new path, such as `revision_2/1384401.json`, retaining the numeric basename and the source revision. Do not routinely use `FORCE = TRUE`.
- **Reporting:** player and innings views exclude super overs. Team win percentage uses matches with a recorded winner. The venue average includes shortened and incomplete recorded innings.
- **Recovery:** failed runs are logged and can be rerun after the cause is fixed. Refreshes span several DDL statements and are not a single transaction; do not refresh during report use. Production publishing would need stronger isolation.
- **Scope:** no Snowpipe, streams, external cloud storage, real-time feed or live dashboard hosting is claimed.

See [architecture](documentation/ARCHITECTURE.md), [metrics](documentation/METRICS.md) and [validation](documentation/VALIDATION.md) for details.

## Sources

- [Tutorial: Data Engineering Simplified](https://data-engineering-simplified.medium.com/end-to-end-data-engineering-project-using-snowflake-8f8e4f0fd1d0).
- [Cricsheet downloads](https://cricsheet.org/downloads/) and [JSON specification](https://cricsheet.org/format/json/).
- Cricket data and data-derived outputs are attributed to Cricsheet under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). See [Cricsheet licensing](https://cricsheet.org/licensing/). The analysis and transformations here do not imply Cricsheet endorsement.
