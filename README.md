# Snowflake Cricket Analytics

An end-to-end data engineering project that will turn nested ODI cricket JSON files into an analytics-ready warehouse using Snowflake SQL.

**Status: Planning and repository setup.** Pipeline implementation, Snowflake execution, automation and dashboard validation are pending. This repository records the work from the beginning; planned features below are not claims of completed functionality.

## Project objective

Build a system that ingests historical and newly arriving match files, preserves source data, transforms nested JSON into relational tables, and provides reliable data for cricket analytics.

The final goal is for a newly uploaded match file to flow through ingestion and transformation without manually running SQL. Downloading files from Cricsheet is a separate responsibility unless a source acquisition process is implemented later.

## Planned architecture

```mermaid
flowchart TD
    A[Cricsheet ODI JSON files] --> B[LAND: internal stage]
    B -->|COPY INTO| C[RAW: original JSON and ingestion metadata]
    C -->|SQL, FLATTEN, casting and validation| D[CLEAN: matches, players, deliveries and officials]
    D -->|MERGE, joins and aggregation| E[CONSUMPTION: dimensions and facts]
    E --> F[Business queries and dashboard]
    G[Tasks, streams and procedures: later phase] -.-> C
    G -.-> D
    G -.-> E
    H[Azure storage and Snowpipe: later phase] -.-> C
```

LAND holds files. RAW, CLEAN and CONSUMPTION correspond to the bronze, silver and gold layers. The initial batch pipeline will be built and validated before introducing automation.

## Planned capabilities

- Historical JSON ingestion with source-file lineage.
- Complete raw payload retention for auditing and reprocessing.
- Nested JSON transformations using `LATERAL FLATTEN`.
- Data quality checks and duplicate prevention.
- Fact and dimension tables with explicit row grains.
- Incremental processing and revised-match handling.
- Task orchestration, failure handling and monitoring.
- Azure external storage and event-driven Snowpipe ingestion.
- Business analytics and a dashboard.

## Business questions

- Who are the top run scorers?
- Which bowlers have the best economy rates?
- Which teams have the highest winning percentages?
- How does winning the toss relate to winning the match?
- Which venues have the highest average innings scores?
- How does player performance change over time?

Metric definitions and exclusions will be documented before results are published.

## Repository structure

```text
sql_scripts/          Ordered Snowflake SQL scripts
source_data/          Dataset instructions; local match files are ignored
documentation/        Architecture, decisions, roadmap and validation evidence
dashboard/            Dashboard definitions and screenshots when available
```

## Start here

1. Follow [dataset preparation](source_data/README.md) and select 10 men's ODI JSON files for initial development.
2. Connect this repository to your Snowflake Git workspace using the clone URL below.
3. Open [the context check](sql_scripts/00_context_check.sql) in Snowflake to identify the current role, warehouse, database and schema. It creates no objects.
4. Follow the [roadmap](documentation/ROADMAP.md). Environment creation scripts will be added after dataset exploration.

```text
https://github.com/avneetxsingh/snowflake-cricket-analytics.git
```

Commit and push changes from the Snowflake Git workspace so the remote repository records each working milestone. Keep account credentials, tokens and connection secrets outside Git.

## Validation status

No match files have been loaded or validated by this repository yet. No Snowflake objects, tasks, pipes or Azure resources have been deployed from it. SQL execution evidence, row counts and dashboard screenshots will be recorded as milestones are completed.

See [validation criteria](documentation/VALIDATION.md) and [design decisions](documentation/ARCHITECTURE.md).

## Sources and acknowledgements

- Tutorial inspiration: [End To End Data Engineering Project Using Snowflake — Data Engineering Simplified](https://data-engineering-simplified.medium.com/end-to-end-data-engineering-project-using-snowflake-8f8e4f0fd1d0).
- Dataset: [Cricsheet downloads](https://cricsheet.org/downloads/).
- Data reference: [Cricsheet JSON specification](https://cricsheet.org/format/json/).
- Dataset terms: [Cricsheet licensing](https://cricsheet.org/licensing/). Check the applicable terms and attribution requirements before redistributing source data.

This is a tutorial-inspired learning and portfolio project. Implementation decisions, validation evidence and extensions will be documented as the project develops. Source data retains its own licensing terms.
