# Snowflake Cricket Analytics

A Snowflake SQL pipeline that turns ball-by-ball cricket JSON into tables for batting, bowling and match analysis. The source is a sample of men's ODIs from the 2023 Cricket World Cup.

**Verified in Snowflake:** 10 matches, 5,448 deliveries, 4,880 delivery runs and 19 passing data quality checks. The same files were processed twice, once by calling the procedure and once through a Snowflake task. Both runs produced the same row counts. [Validation results and evidence](documentation/VALIDATION.md)

## Pipeline

```mermaid
flowchart LR
    A["Cricsheet JSON"] --> B["LAND<br/>Internal stage"]
    B -->|COPY INTO| C["RAW<br/>Match versions and file metadata"]
    C -->|Latest revision| D["CLEAN<br/>Matches, players, deliveries and officials"]
    D -->|Quality checks| E["CONSUMPTION<br/>Facts and dimensions"]
    E -->|Reporting views| F["HTML report"]
```

- **Match identity.** The numeric source filename identifies a match. RAW keeps file metadata and loaded revisions. A view selects the current revision before transformation.
- **Delivery grain.** Three levels of `LATERAL FLATTEN` turn innings, overs and deliveries into rows. Wicket events are grouped at the delivery level before joining them back, so a delivery with multiple events still contributes its runs once.
- **Warehouse loads.** `MERGE` preserves dimension keys. The pipeline rebuilds derived tables for this small dataset, which also removes stale delivery rows when a revision changes the source.
- **Orchestration.** One procedure runs the load, refresh and checks, then records the result. A Snowflake task can call it. The task is suspended by default and was tested on demand.

See the [table grains and keys](documentation/ARCHITECTURE.md) and [metric definitions](documentation/METRICS.md).

## Report

Download [the HTML report](https://raw.githubusercontent.com/avneetxsingh/snowflake-cricket-analytics/main/dashboard/cricket_dashboard.html) and open the file in a browser. It contains the saved Snowflake results for batting, bowling, teams, venues and toss outcomes. It runs locally without credentials.

For example, David Warner (`DA Warner` in the source) led the verified sample with **187 runs**. The figures cover the loaded sample of 10 matches from 12–21 October 2023. The [source manifest](documentation/dataset_manifest.csv) lists 33 available match files, with 23 outside the verified run.

## Reproduce the run

1. Select a Snowflake role with permission to create the project objects. Run [initial setup](sql_scripts/00_InitialSetup.sql) and [landing setup](sql_scripts/01_LandingLayer.sql). The scripts use `CRICKET_DB` and an X-Small warehouse with 60-second auto-suspend.
2. Get the JSON files from [Cricsheet](https://cricsheet.org/downloads/). To reproduce the verified sample, use the match IDs and revisions in [verified_matches.csv](documentation/evidence/verified_matches.csv). Upload the numeric match files to `CRICKET_DB.LAND.MY_STG`. Skip archive metadata such as `__MACOSX` and `._*`.
3. Run [scripts 02–08](sql_scripts/README.md) in order using **Run all** in Snowsight. Then run [09_RunAndMonitor.sql](sql_scripts/09_RunAndMonitor.sql) to call the pipeline and inspect its quality checks and run log.
4. To refresh the report, export the results of [10_ExportReport.sql](sql_scripts/10_ExportReport.sql) as CSV and run `python dashboard/build_report.py path/to/export.csv`.

For a later batch, stage the new files and rerun script 09. For a corrected match, keep the numeric filename and use a new stage path. Run refreshes sequentially. Each refresh uses several DDL statements, so a failure can leave tables at different stages until the next successful run.

## Repository layout

| Path | Contents |
| --- | --- |
| [`sql_scripts/`](sql_scripts/) | Ordered Snowflake setup, ingestion, modeling, checks and reporting |
| [`dashboard/`](dashboard/) | Standalone HTML report, CSV export and Python builder |
| [`documentation/`](documentation/) | Architecture, metric definitions, match manifest and validation evidence |
| [`source_data/`](source_data/) | Dataset instructions. Raw JSON stays local. |

## License and credits

The original project code and documentation are available under the [MIT License](LICENSE). The cricket data and related outputs carry separate Cricsheet attribution and licensing terms. [Data and tutorial credits](NOTICE.md)