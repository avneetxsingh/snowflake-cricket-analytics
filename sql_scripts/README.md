# SQL execution order

Use Run all for each numbered file. Do not select only the last statement of a multi-statement file.

| Script | What it does |
| --- | --- |
| 00_InitialSetup.sql | Creates the warehouse, database and four schemas |
| 01_LandingLayer.sql | Creates the JSON format and internal stage |
| Manual upload | Upload actual numeric match JSON files into LAND.MY_STG |
| 02_RawLayer.sql | Creates the raw table, loads staged files and defines the latest-revision view |
| 03_CleanLayer.sql | Defines and runs clean-table refresh, including the wicket event view |
| 04_DataQuality.sql | Defines clean checks and the quality-gate procedure |
| 05_DimTables.sql | Creates dimensions and defines/runs their MERGE procedure |
| 06_FactTables.sql | Defines and runs fact refresh |
| 07_PipelineAutomation.sql | Defines the final quality report, pipeline procedure, run log and suspended task |
| 08_Analytics.sql | Defines reporting views and example business queries |
| 09_RunAndMonitor.sql | Runs the pipeline and inspects checks, log and task history |
| 10_ExportReport.sql | Exports one reporting dataset for the standalone report |

`00_context_check.sql` is an optional read-only session check. It is not a deployment prerequisite.

After setup, use `CALL CRICKET_DB.RAW.SP_RUN_PIPELINE()` for each new batch. Clean and fact refreshes replace derived tables, so these are not concurrent production migrations. RAW and dimensions are retained. Never replace RAW or use FORCE for routine ingestion.
